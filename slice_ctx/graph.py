"""
graph.py — resolves references *between* Symbols to build the dependency
graph the slicer walks.

Resolution strategy (deliberately simple and auditable, not full type
inference):
  1. Same-module names resolve directly against the module's symbol table.
  2. Imported names resolve via the module's explicit import map
     (`import x`, `from x import y`).
  3. `self.foo()` resolves against the enclosing class (and, best-effort,
     its statically-known bases).
  4. `var.foo()` resolves if `var` was assigned `ClassName(...)` earlier in
     the *same function body* (simple intra-procedural type hint).
  5. Anything else is left unresolved rather than guessed — an unresolved
     call is not the same as an *unsound* one (see soundness.py): it just
     means the graph has a gap, and the slicer will report that gap.

This is intentionally a "best-effort name resolution" pass, not a type
checker. It resolves the large majority of straight-line, non-dynamic
Python code correctly, which is exactly the subset the soundness pass
(soundness.py) certifies as safe to slice.
"""

from __future__ import annotations

import ast
import builtins

from .parser import ModuleInfo, Symbol, assignment_names
from .soundness import check_function, check_module_star_imports, SoundnessReport

BUILTIN_NAMES = set(dir(builtins))


def _flatten_annotation_names(node: ast.AST | None) -> list[str]:
    """Pull every bare Name out of a (possibly subscripted/generic) annotation,
    e.g. `Dict[str, Foo]` -> ['Dict', 'str', 'Foo']."""
    names: list[str] = []
    if node is None:
        return names
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        try:
            node = ast.parse(node.value, mode="eval").body
        except (SyntaxError, ValueError):
            return names
    for child in ast.walk(node):
        if isinstance(child, ast.Name):
            names.append(child.id)
        elif isinstance(child, ast.Attribute):
            names.append(child.attr)
    return names


def _assigned_names(fn_node: ast.AST) -> set[str]:
    """Approximate the set of local names bound within a function (params,
    assignment targets, comprehension vars, for-loop vars) so we don't
    mistake locals for module globals when resolving Name loads."""
    names: set[str] = set()
    if isinstance(fn_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        for a in fn_node.args.args + fn_node.args.posonlyargs + fn_node.args.kwonlyargs:
            names.add(a.arg)
        if fn_node.args.vararg:
            names.add(fn_node.args.vararg.arg)
        if fn_node.args.kwarg:
            names.add(fn_node.args.kwarg.arg)
    for child in ast.walk(fn_node):
        if isinstance(child, ast.Assign):
            for t in child.targets:
                names.update(assignment_names(t))
        elif isinstance(child, ast.Delete):
            for target in child.targets:
                names.update(assignment_names(target))
        elif isinstance(child, ast.NamedExpr):
            names.update(assignment_names(child.target))
        elif isinstance(child, ast.AugAssign):
            names.update(assignment_names(child.target))
        elif isinstance(child, ast.AnnAssign) and isinstance(child.target, ast.Name):
            names.add(child.target.id)
        elif isinstance(child, (ast.For, ast.AsyncFor, ast.comprehension)):
            names.update(assignment_names(child.target))
        elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and child is not fn_node:
            names.add(child.name)
        elif isinstance(child, (ast.Import, ast.ImportFrom)):
            for alias in child.names:
                if alias.name != "*":
                    names.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(child, (ast.MatchAs, ast.MatchStar)) and child.name is not None:
            names.add(child.name)
        elif isinstance(child, ast.MatchMapping) and child.rest is not None:
            names.add(child.rest)
        elif isinstance(child, ast.ExceptHandler) and child.name is not None:
            names.add(child.name)
        elif isinstance(child, (ast.With, ast.AsyncWith)):
            for item in child.items:
                if item.optional_vars is not None:
                    names.update(assignment_names(item.optional_vars))
    pending = list(getattr(fn_node, 'body', []))
    while pending:
        child = pending.pop()
        if isinstance(child, ast.Global):
            names.difference_update(child.names)
        elif not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            pending.extend(ast.iter_child_nodes(child))
    return names


def _local_type_hints(fn_node: ast.AST, resolve_name) -> dict[str, str]:
    """Best-effort intra-procedural type hints for `var.method()` resolution:
      - parameter annotations: `def f(cart: Cart)` -> {'cart': '<Cart id>'}
      - local instantiation: `var = ClassName(...)` -> {'var': '<Class id>'}
    """
    hints: dict[str, str] = {}

    if isinstance(fn_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        for a in list(fn_node.args.args) + list(fn_node.args.posonlyargs) + list(fn_node.args.kwonlyargs):
            if a.annotation is not None:
                for n in _flatten_annotation_names(a.annotation):
                    sid = resolve_name(n)
                    if sid:
                        hints[a.arg] = sid
                        break

    for child in ast.walk(fn_node):
        if isinstance(child, (ast.Assign, ast.AnnAssign)) and isinstance(child.value, ast.Call):
            callee = child.value.func
            if isinstance(callee, ast.Name):
                sid = resolve_name(callee.id)
                if sid:
                    targets = child.targets if isinstance(child, ast.Assign) else [child.target]
                    for t in targets:
                        if isinstance(t, ast.Name):
                            hints[t.id] = sid
    return hints


class RepoGraph:
    def __init__(self, modules: dict[str, ModuleInfo], symbols: dict[str, Symbol]):
        self.modules = modules
        self.symbols = symbols
        self.callers: dict[str, set[str]] = {sid: set() for sid in symbols}
        self.soundness: dict[str, SoundnessReport] = {}
        self.module_soundness: dict[str, SoundnessReport] = {}
        for sym in self.symbols.values():
            sym.calls.clear()
            sym.unresolved_calls.clear()
            sym.type_refs.clear()
            sym.global_refs.clear()
            sym.bases.clear()
        self._build()

    # -- resolution helpers --------------------------------------------------

    def _resolver_for(self, module: str):
        mod_info = self.modules[module]

        def resolve_name(name: str) -> str | None:
            local_id = f"{module}.{name}"
            if local_id in self.symbols:
                return local_id
            if name in mod_info.import_map:
                target = mod_info.import_map[name]
                if target in self.symbols:
                    return target
                # points outside the parsed repo (stdlib / third-party) — not a graph node
                return None
            return None

        return resolve_name

    def _class_owner(self, sym: Symbol) -> Symbol | None:
        if sym.kind != "method":
            return None
        class_id = f"{sym.module}.{sym.qualname.split('.')[0]}"
        return self.symbols.get(class_id)

    def _inherited_method(self, owner: Symbol, name: str) -> str | None:
        """Return a method only when the nearest candidate is unambiguous."""
        frontier = set(owner.bases)
        visited = {owner.id}
        while frontier:
            frontier -= visited
            if not frontier:
                break
            visited.update(frontier)
            if len(frontier) != 1:
                # Without a full MRO, a nearer method on one branch can be
                # preceded by an ancestor on another branch.
                return None
            sid = next(iter(frontier))
            candidate = f"{sid}.{name}"
            if candidate in self.symbols:
                return candidate
            frontier = {base for sid in frontier for base in self.symbols[sid].bases}
        return None

    def _qualified_import(self, module: str, node: ast.AST, local_names: set[str]) -> str | None:
        parts = []
        while isinstance(node, ast.Attribute):
            parts.append(node.attr)
            node = node.value
        if not isinstance(node, ast.Name) or node.id in local_names:
            return None
        if f"{module}.{node.id}" in self.symbols:
            return None
        imported = self.modules[module].import_map.get(node.id)
        if imported is None:
            return None
        candidate = ".".join([imported, *reversed(parts)])
        return candidate if candidate in self.symbols else None

    # -- main pass -------------------------------------------------------------

    def _build(self):
        for module, mod_info in self.modules.items():
            self.module_soundness[module] = check_module_star_imports(mod_info.star_imports)

        for sid, sym in self.symbols.items():
            resolve_name = self._resolver_for(sym.module)

            if sym.kind == "class":
                self.soundness[sid] = check_function(sym.node)
                for base in sym.node.bases:
                    base_names = _flatten_annotation_names(base)
                    for bn in base_names:
                        resolved = resolve_name(bn)
                        if resolved and self.symbols[resolved].kind == "class":
                            sym.bases.add(resolved)
                            sym.type_refs.add(resolved)

        for sid, sym in self.symbols.items():
            if sym.kind == "class":
                continue
            resolve_name = self._resolver_for(sym.module)

            # function or method: full pass
            self.soundness[sid] = check_function(sym.node)

            local_names = set() if sym.kind == "global" else _assigned_names(sym.node)
            def resolve_class(name: str) -> str | None:
                candidate = resolve_name(name)
                if candidate and self.symbols[candidate].kind == "class":
                    return candidate
                return None

            local_type_hints = _local_type_hints(sym.node, resolve_class)
            owner_class = self._class_owner(sym)
            receiver_names = set()
            if owner_class and isinstance(sym.node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                positional = sym.node.args.posonlyargs + sym.node.args.args
                is_static = any(isinstance(d, ast.Name) and d.id == "staticmethod" for d in sym.node.decorator_list)
                if positional and not is_static:
                    receiver_names.add(positional[0].arg)

            # annotations -> type_refs
            fn = sym.node
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                parameters = fn.args.args + fn.args.posonlyargs + fn.args.kwonlyargs
                parameters += [a for a in (fn.args.vararg, fn.args.kwarg) if a is not None]
                for a in parameters:
                    for n in _flatten_annotation_names(a.annotation):
                        r = resolve_name(n)
                        if r and self.symbols[r].kind == "class":
                            sym.type_refs.add(r)
                for n in _flatten_annotation_names(fn.returns):
                    r = resolve_name(n)
                    if r and self.symbols[r].kind == "class":
                        sym.type_refs.add(r)

            for child in ast.walk(sym.node):
                # calls
                if isinstance(child, ast.Call):
                    callee = child.func
                    target_id = None

                    if isinstance(callee, ast.Name):
                        target_id = None if callee.id in local_names else resolve_name(callee.id)
                        if target_id is None and (callee.id in local_names or callee.id not in BUILTIN_NAMES):
                            sym.unresolved_calls.add(callee.id)

                    elif isinstance(callee, ast.Attribute):
                        if isinstance(callee.value, ast.Name) and callee.value.id in receiver_names and owner_class:
                            mid = f"{sym.module}.{owner_class.qualname}.{callee.attr}"
                            if mid in self.symbols:
                                target_id = mid
                            else:
                                target_id = self._inherited_method(owner_class, callee.attr)
                                if target_id is None:
                                    sym.unresolved_calls.add(f"{callee.value.id}.{callee.attr}")
                        elif isinstance(callee.value, ast.Name) and callee.value.id in local_type_hints:
                            base_sym = self.symbols[local_type_hints[callee.value.id]]
                            cand = f"{base_sym.module}.{base_sym.qualname}.{callee.attr}"
                            if cand in self.symbols:
                                target_id = cand
                            else:
                                target_id = self._inherited_method(base_sym, callee.attr) if base_sym.kind == "class" else None
                                if target_id is None:
                                    sym.unresolved_calls.add(f"{callee.value.id}.{callee.attr}")
                        else:
                            if isinstance(callee.value, ast.Name) and callee.value.id not in local_names:
                                receiver = resolve_name(callee.value.id)
                                if receiver and self.symbols[receiver].kind == "class":
                                    candidate = f"{receiver}.{callee.attr}"
                                    if candidate in self.symbols:
                                        target_id = candidate
                            if target_id is None:
                                target_id = self._qualified_import(sym.module, callee, local_names)
                            if target_id is None:
                                name_hint = getattr(callee.value, "id", "<expr>")
                                sym.unresolved_calls.add(f"{name_hint}.{callee.attr}")

                    if target_id:
                        target_sym = self.symbols[target_id]
                        if target_sym.kind == "class":
                            sym.type_refs.add(target_id)
                        else:
                            sym.calls.add(target_id)
                            self.callers.setdefault(target_id, set()).add(sid)

                elif isinstance(child, ast.Attribute) and isinstance(child.ctx, ast.Load):
                    gid = self._qualified_import(sym.module, child, local_names)
                    if gid and self.symbols[gid].kind == "global":
                        sym.global_refs.add(gid)

                # global reads (same-module or imported, e.g. `from x import SOME_CONST`)
                elif isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
                    if child.id not in local_names:
                        gid = resolve_name(child.id)
                        if gid and self.symbols[gid].kind == "global":
                            sym.global_refs.add(gid)

    def is_sound(self, sid: str) -> bool:
        sym = self.symbols.get(sid)
        if sym is None:
            return False
        rep = self.soundness.get(sid)
        if rep and not rep.sound:
            return False
        if self.module_soundness.get(sym.module) and not self.module_soundness[sym.module].sound:
            return False
        return True

    def soundness_reasons(self, sid: str) -> list[str]:
        sym = self.symbols.get(sid)
        if sym is None:
            return [f"unknown symbol: {sid}"]
        reasons = []
        rep = self.soundness.get(sid)
        if rep:
            reasons += rep.reasons
        mrep = self.module_soundness.get(sym.module)
        if mrep:
            reasons += mrep.reasons
        return reasons
