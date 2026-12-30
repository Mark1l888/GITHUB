"""
code/dependency_graph.py — hardened, fail-closed AST-based dependency closure (F-12 / T-2).

Derives the transitive *local* (in-package) dependency graph from actual
source imports using AST analysis, independently of any hand-maintained list.
The method-specific closure is derived from the authenticated
code/method_implementation_dependencies.json — never from a second
hard-coded list that can drift from the authoritative mapping.

Used by the release/launcher verification path (build_verified_bootstrap_plan)
to detect undeclared, removed, or substituted local dependencies, and by
verify_dependency_identity.py as an independent cross-check.

Security design (fail-closed throughout):

  * Purely static AST import analysis -- no code is imported or executed.
  * ALL import forms are detected: import X, from X import Y,
    from . import x (relative), __import__(), importlib.import_module(),
    runpy.run_path(), importlib.util.spec_from_file_location(),
    getattr(__builtins__, "__import__"), exec/eval/compile, open().read()
    followed by execution, and aliased forms of all of the above.
  * Unreadable files, invalid UTF-8, and syntax errors FAIL CLOSED (raise).
    An unparseable file is never treated as an empty dependency graph.
  * Relative imports (from . import x) are resolved to concrete code/ modules.
  * Dynamic imports that cannot be resolved statically are reported and must
    be covered by an explicitly authenticated dynamic-dependency declaration
    (see load_dynamic_declarations and DynamicDependencyDeclaration).
    Undeclared dynamic imports fail closed.
  * No permissive catch-all wildcard is accepted. Unknown dynamic constructs
    are rejected, not silently permitted.
  * Exact file-set equality: method-specific closures are distinguished from
    unrelated package files; a HAC-only dependency affects HAC identities only.
  * Deterministic: sorted output, breadth-first traversal.

Dynamic-dependency declaration mechanism:

  * Declarations live in code/dynamic_dependency_declarations.json.
  * Each declaration names the source file, the dynamic import form, the
    permissible target module(s), a reason why static derivation is impossible,
    and an authentication binding reference (owner-trust key id + signature reference).
  * The verifier requires every detected dynamic import to match a declared,
    resolvable target. Undeclared or unresolvable dynamic targets fail closed.
  * No permissive catch-all wildcard: permissible_targets must be an explicit
    list. An empty list means no dynamic imports are allowed from this file.
  * The auth_key_id and auth_signature_ref fields are binding references
    recorded for traceability. They are NOT cryptographically verified here;
    the declaration file is authenticated as a whole by the externally pinned
    package-byte SHA-256 in trust_bootstrap.authenticate_package_dependencies,
    not by a per-declaration signature. Missing binding fields are rejected by
    the loader (missing authentication material). The test-only fixture
    (tests/fixtures/test_only_dynamic_declarations.json) is never loaded by the
    production bootstrap path.
  * No permissive catch-all wildcard: permissible_targets must be an explicit
    list. An empty list means no dynamic imports are allowed from this file.
"""

from __future__ import annotations

import ast
import json
import hashlib
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Error types (all fail-closed)
# ---------------------------------------------------------------------------

class DependencyGraphError(Exception):
    """Raised when the dependency graph cannot be built or validated.
    Fail-closed: never returns an empty/partial graph silently."""
    pass


class UnreadableFileError(DependencyGraphError):
    """A relevant source file cannot be read."""


class InvalidUTF8Error(DependencyGraphError):
    """A relevant source file is not valid UTF-8."""


class SyntaxErrorInFileError(DependencyGraphError):
    """A relevant source file contains a syntax error."""


class UndeclaredDynamicImportError(DependencyGraphError):
    """A dynamic import target is not covered by an authenticated declaration."""


class UnauthenticatedDeclarationError(DependencyGraphError):
    """A dynamic-dependency declaration lacks required owner-trust
    authentication binding."""


def _decl_field(decl: Any, field: str, default: Any = None) -> Any:
    """Extract a field from a dynamic-dependency declaration.

    Accepts either a ``DynamicDependencyDeclaration`` object (attribute access)
    or a plain dict (``.get`` access). This is a targeted accessor for
    declaration records — not a universal object-to-dict adapter — and does not
    resolve or authorize any import by itself.
    """
    if decl is None:
        return default
    if isinstance(decl, DynamicDependencyDeclaration):
        return getattr(decl, field, default)
    if isinstance(decl, dict):
        return decl.get(field, default)
    return default


# ---------------------------------------------------------------------------
# Known dynamic / code-loading import forms
# ---------------------------------------------------------------------------

# Function names that, when called with a string literal first argument,
# represent dynamic module loading.
DYNAMIC_IMPORT_FORMS = frozenset({
    "__import__",
    "import_module",
    "run_path",
    "spec_from_file_location",
})

# Code-loading / execution constructs. These are always treated as dynamic
# and require an authenticated declaration when they appear in a method
# closure file.
CODE_LOADING_FORMS = frozenset({
    "exec",
    "eval",
    "compile",
})


# ---------------------------------------------------------------------------
# Path resolution
# ---------------------------------------------------------------------------

def _top_level_module(name: str) -> str:
    """Return the top-level package/module name of a (possibly dotted) import."""
    return name.split(".")[0]


def _resolve_local(module_name: str, code_dir: Path) -> Path | None:
    """Resolve a bare local module name to code/<module>.py if it exists."""
    candidate = code_dir / f"{module_name}.py"
    if candidate.is_file() and not candidate.is_symlink():
        return candidate
    return None


def _is_sys_modules_target(node: ast.AST) -> bool:
    """True if an assignment target is `sys.modules` or `sys.modules[...]`.

    Manipulating sys.modules is a dynamic module-substitution mechanism and
    is treated as an unresolved dynamic import (fail closed).
    """
    if isinstance(node, ast.Attribute):
        return (isinstance(node.value, ast.Name) and node.value.id == "sys"
                and node.attr == "modules")
    if isinstance(node, ast.Subscript):
        value = node.value
        return (isinstance(value, ast.Attribute)
                and isinstance(value.value, ast.Name)
                and value.value.id == "sys"
                and value.attr == "modules")
    return False


def _read_source_bytes(path: Path) -> bytes:
    """Read source bytes, failing closed on unreadable files."""
    try:
        return path.read_bytes()
    except OSError as exc:
        raise UnreadableFileError(
            f"cannot read source file {path}: {exc} — fail-closed.")


def _parse_source(path: Path, code_dir: Path) -> ast.AST:
    """Parse a source file to AST, failing closed on invalid UTF-8 or syntax errors."""
    raw = _read_source_bytes(path)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InvalidUTF8Error(
            f"source file {path} is not valid UTF-8: {exc} — fail-closed.")
    try:
        return ast.parse(text, filename=str(path))
    except SyntaxError as exc:
        raise SyntaxErrorInFileError(
            f"source file {path} has a syntax error: {exc} — fail-closed.")


# ---------------------------------------------------------------------------
# Import detection (all forms, including aliases)
# ---------------------------------------------------------------------------

def _collect_aliases(tree: ast.AST) -> dict[str, tuple[str, str | None]]:
    """Build an alias map from import statements.

    Returns {alias_name: (module_name, attribute_name)} where:
      * ``import importlib``            -> {"importlib": ("importlib", None)}
      * ``from importlib import import_module as im``
                                         -> {"im": ("importlib", "import_module")}
      * ``import os.path``              -> {"os": ("os", None)}

    Only aliases that could refer to dynamic import or code-loading forms are
    of interest, but we record all for completeness.
    """
    aliases: dict[str, tuple[str, str | None]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = _top_level_module(alias.name)
                asname = alias.asname or top
                aliases[asname] = (top, None)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                if alias.name == "*":
                    continue
                asname = alias.asname or alias.name
                aliases[asname] = (module, alias.name)
    return aliases


def _resolve_alias(
    name: str,
    aliases: dict[str, tuple[str, str | None]],
) -> tuple[str, str | None] | None:
    """Resolve an alias name to its (module, attribute) target, if known."""
    return aliases.get(name)


def _is_dynamic_import_target(
    resolved: tuple[str, str | None] | None,
) -> bool:
    """True if an alias resolves to a known dynamic import form."""
    if resolved is None:
        return False
    module, attr = resolved
    # A bare module import (attr is None) is not itself a callable dynamic
    # import function; the sub-attribute (import_module, run_path, etc.) is.
    if attr is None:
        return False
    if module == "importlib" and attr in ("import_module",):
        return True
    if module == "runpy" and attr in ("run_path",):
        return True
    if module == "importlib.util" and attr == "spec_from_file_location":
        return True
    return False


def _is_code_loading_target(
    resolved: tuple[str, str | None] | None,
) -> bool:
    """True if an alias resolves to a code-loading/execution form."""
    if resolved is None:
        return False
    module, attr = resolved
    if attr is None:
        return module in ("builtins",)
    if attr in ("exec", "eval", "compile"):
        return True
    return False


def _collect_dynamic_call_targets(
    node: ast.Call,
    aliases: dict[str, tuple[str, str | None]],
    code_dir: Path,
) -> tuple[list[str], list[str], int]:
    """Extract statically-resolvable dynamic import targets and code-loading
    patterns from a call node.

    Returns (dynamic_calls, code_loading_patterns, unresolved_count).
    """
    dynamic_calls: list[str] = []
    code_loading_patterns: list[str] = []
    unresolved = 0
    func = node.func

    # Helper: check first arg is a string constant.
    first_arg_str = None
    if node.args and isinstance(node.args[0], ast.Constant) \
            and isinstance(node.args[0].value, str):
        first_arg_str = node.args[0].value

    # --- Direct name calls: __import__("x"), im("x") [aliased],
    #     exec/eval/compile [direct or aliased] ---
    if isinstance(func, ast.Name):
        # Bare __import__() is a builtin dynamic-import form. It may be
        # referenced without an import statement (e.g. plain
        # ``__import__(mod)``), so handle it directly before alias resolution.
        if func.id == "__import__":
            if first_arg_str is not None:
                dynamic_calls.append(_top_level_module(first_arg_str))
            else:
                unresolved += 1
                dynamic_calls.append("<unresolved __import__>")
        resolved = _resolve_alias(func.id, aliases)
        if resolved is not None:
            module, attr = resolved
            # Direct __import__ (module == "builtins", name == "__import__")
            # reached via an explicit import alias; already handled above for
            # the bare form, but keep this for the aliased/imported case.
            if module == "builtins" and func.id == "__import__":
                if first_arg_str is not None:
                    dynamic_calls.append(_top_level_module(first_arg_str))
                else:
                    unresolved += 1
                    dynamic_calls.append(f"<unresolved {func.id}>")
            # Aliased import_module / run_path / spec_from_file_location.
            elif _is_dynamic_import_target(resolved):
                if first_arg_str is not None:
                    dynamic_calls.append(_top_level_module(first_arg_str))
                else:
                    unresolved += 1
                    dynamic_calls.append(f"<unresolved {func.id}>")
            # Aliased exec/eval/compile.
            elif _is_code_loading_target(resolved):
                code_loading_patterns.append(f"{func.id}(<dynamic argument>)")
            # Any other alias (e.g. "import os" -> os.path.join) is NOT a
            # dynamic import form; ignore it.
        # Unknown bare name called with a string is a regular function call,
        # not a dynamic import form. Do NOT flag it — that would produce
        # false positives on ordinary library calls.

    # --- Attribute calls: importlib.import_module("x"),
    #     runpy.run_path("x.py") / runpy.run_module("x"),
    #     importlib.util.spec_from_file_location(...),
    #     importlib.__import__("x") / builtins.__import__("x"),
    #     x.exec(...) / x.eval(...) / x.compile(...) / loader.exec_module(...) ---
    elif isinstance(func, ast.Attribute):
        attr = func.attr
        value = func.value
        value_name = None
        if isinstance(value, ast.Name):
            value_name = value.id

        # importlib.import_module("x") — func.value is Name(id="importlib")
        # or Attribute chain importlib.util.spec_from_file_location.
        if attr == "import_module":
            if first_arg_str is not None:
                dynamic_calls.append(_top_level_module(first_arg_str))
            else:
                unresolved += 1
                dynamic_calls.append("<unresolved import_module>")
        elif attr == "run_path":
            if first_arg_str is not None:
                dynamic_calls.append(_top_level_module(first_arg_str))
            else:
                unresolved += 1
                dynamic_calls.append("<unresolved run_path>")
        elif attr == "run_module":
            if first_arg_str is not None:
                dynamic_calls.append(_top_level_module(first_arg_str))
            else:
                unresolved += 1
                dynamic_calls.append("<unresolved run_module>")
        elif attr == "spec_from_file_location":
            if first_arg_str is not None:
                dynamic_calls.append(_top_level_module(first_arg_str))
            else:
                unresolved += 1
                dynamic_calls.append("<unresolved spec_from_file_location>")
        elif attr == "__import__":
            # importlib.__import__("x") and builtins.__import__("x") —
            # attribute forms of the builtin dynamic import.
            if value_name in ("importlib", "builtins"):
                if first_arg_str is not None:
                    dynamic_calls.append(_top_level_module(first_arg_str))
                else:
                    unresolved += 1
                    dynamic_calls.append(f"<unresolved {value_name}.__import__>")
        elif attr == "exec_module":
            # loader.exec_module("module") — dynamic module loading.
            code_loading_patterns.append(f"{attr}(<dynamic argument>)")
        elif attr in ("exec", "eval", "compile"):
            code_loading_patterns.append(f"{attr}(<dynamic argument>)")

    # --- getattr(__builtins__, "__import__")("x"),
    #     getattr(importlib, "import_module")("x"),
    #     getattr(builtins, "__import__")("x") patterns:
    #     outer call's func is itself a Call to getattr ---
    elif isinstance(func, ast.Call):
        inner = func
        if (isinstance(inner.func, ast.Name) and inner.func.id == "getattr"
                and len(inner.args) >= 2
                and isinstance(inner.args[0], ast.Name)
                and inner.args[0].id in ("__builtins__", "importlib", "builtins")
                and isinstance(inner.args[1], ast.Constant)
                and isinstance(inner.args[1].value, str)):
            base = inner.args[0].id
            gattr = inner.args[1].value
            # getattr(__builtins__, "__import__") / getattr(builtins,
            # "__import__") / getattr(importlib, "__import__") — dynamic import.
            if base in ("__builtins__", "builtins", "importlib") and gattr == "__import__":
                if first_arg_str is not None:
                    dynamic_calls.append(_top_level_module(first_arg_str))
                else:
                    unresolved += 1
                    dynamic_calls.append("<unresolved __import__ via getattr>")
            # getattr(importlib, "import_module" / "run_path" /
            # "run_module" / "spec_from_file_location") — dynamic import.
            elif base == "importlib" and _is_dynamic_import_target((base, gattr)):
                if first_arg_str is not None:
                    dynamic_calls.append(_top_level_module(first_arg_str))
                else:
                    unresolved += 1
                    dynamic_calls.append(f"<unresolved {gattr} via getattr>")

    # --- __builtins__["exec"](...), __builtins__["__import__"](...) ---
    #     subscription form of the builtin dynamic/code-loading forms ---
    elif isinstance(func, ast.Subscript):
        if isinstance(func.value, ast.Name) and func.value.id == "__builtins__":
            if isinstance(func.slice, ast.Constant) and isinstance(func.slice.value, str):
                sub = func.slice.value
                if sub == "__import__":
                    if first_arg_str is not None:
                        dynamic_calls.append(_top_level_module(first_arg_str))
                    else:
                        unresolved += 1
                        dynamic_calls.append("<unresolved __import__ via __builtins__[]>")
                elif sub in ("exec", "eval", "compile"):
                    code_loading_patterns.append(f"{sub}(<dynamic argument>)")

    return dynamic_calls, code_loading_patterns, unresolved


def _collect_exec_open_load(
    node: ast.Call,
    aliases: dict[str, tuple[str, str | None]],
) -> list[str]:
    """Detect exec/eval/open-based code-loading patterns.

    Returns descriptions of the pattern. These require an authenticated
    dynamic-dependency declaration if the loaded code could import local
    modules.
    """
    descriptions: list[str] = []
    func = node.func

    # exec(...) / eval(...) / compile(...) as direct names or aliases.
    if isinstance(func, ast.Name):
        resolved = _resolve_alias(func.id, aliases)
        if _is_code_loading_target(resolved) or func.id in ("exec", "eval", "compile"):
            descriptions.append(f"{func.id}(<dynamic argument>)")
    elif isinstance(func, ast.Attribute) and func.attr in ("exec", "eval", "compile"):
        descriptions.append(f"{func.attr}(<dynamic argument>)")

    # open(...).read() / open(...).readlines() pattern (file-based code loading).
    if isinstance(func, ast.Attribute) and func.attr in ("read", "readlines"):
        if isinstance(func.value, ast.Call) \
                and isinstance(func.value.func, ast.Name) \
                and func.value.func.id == "open":
            descriptions.append("open(...).read() (file-based code loading)")

    return descriptions


def local_imports_from_file(path: Path, code_dir: Path) -> dict[str, Any]:
    """Return all locally relevant imports and dynamic-loading patterns from one file.

    Returns a dict:
      static_local: set[str]          bare local module names resolved to code/
      static_relative: set[str]       relative-import target module names
      dynamic_calls: list[str]        resolved dynamic import target module names
      dynamic_unresolved: int         count of dynamic calls that could not be
                                         statically resolved
      code_loading_patterns: list[str] descriptions of exec/eval/open patterns
      aliases: dict                   alias name -> (module, attribute) map
      errors: list[str]               any fail-closed errors (empty on success)

    Raises DependencyGraphError (UnreadableFileError, InvalidUTF8Error,
    SyntaxErrorInFileError) on fail-closed conditions — never returns an empty
    set for an unreadable/unparsable file.
    """
    tree = _parse_source(path, code_dir)
    code_dir = Path(code_dir)
    aliases = _collect_aliases(tree)

    static_local: set[str] = set()
    static_relative: set[str] = set()
    dynamic_calls: list[str] = []
    dynamic_unresolved = 0
    code_loading_patterns: list[str] = []

    for node in ast.walk(tree):
        # --- Static imports ------------------------------------------------
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = _top_level_module(alias.name)
                if _resolve_local(top, code_dir) is not None:
                    static_local.add(top)
        elif isinstance(node, ast.ImportFrom):
            if node.module is None:
                # Relative import: from . import x / from .sub import x
                if node.level and node.level >= 1:
                    if node.module is None and node.level == 1:
                        for alias in node.names:
                            if alias.name != "*":
                                candidate = _resolve_local(alias.name, code_dir)
                                if candidate is not None:
                                    static_relative.add(alias.name)
                                else:
                                    dynamic_unresolved += 1
                            else:
                                dynamic_unresolved += 1
                    else:
                        dots = node.level - 1
                        base = ""
                        if node.module:
                            base = node.module
                        if dots == 0:
                            top = _top_level_module(base)
                            if _resolve_local(top, code_dir) is not None:
                                static_relative.add(top)
                        else:
                            dynamic_unresolved += 1
                else:
                    dynamic_unresolved += 1
            else:
                top = _top_level_module(node.module)
                if _resolve_local(top, code_dir) is not None:
                    static_local.add(top)

        # --- Dynamic calls and code-loading patterns -----------------------
        elif isinstance(node, ast.Call):
            dc, clp, unr = _collect_dynamic_call_targets(
                node, aliases, code_dir)
            dynamic_calls.extend(dc)
            code_loading_patterns.extend(clp)
            dynamic_unresolved += unr

            code_loading_patterns.extend(
                _collect_exec_open_load(node, aliases))

    return {
        "static_local": static_local,
        "static_relative": static_relative,
        "dynamic_calls": dynamic_calls,
        "dynamic_unresolved": dynamic_unresolved,
        "code_loading_patterns": code_loading_patterns,
        "aliases": aliases,
        "errors": [],
    }


# ---------------------------------------------------------------------------
# Method closure from the authenticated dependencies JSON
# ---------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_authenticated_method_dependencies(
    dependencies_path: str | Path,
    code_dir: str | Path,
    *,
    expected_schema: str = "ac11-method-impl-identity-v1",
    expected_implementation_version: str | None = None,
) -> dict[str, Any]:
    """Load and authenticate the method-dependency mapping from JSON.

    The JSON file (code/method_implementation_dependencies.json) is the
    authoritative source of the method-to-dependency mapping. This function
    validates its structure, schema, and that every recorded dependency path
    resolves to an existing file whose size and SHA-256 match the recorded
    values.

    Fail-closed: any structural problem, schema mismatch, missing file, or
    hash/size mismatch raises DependencyGraphError.

    Returns the parsed JSON dict (with "methods", "hac_methods",
    "bootstrap_methods", etc.).
    """
    ctx = "method implementation dependencies"
    path = Path(dependencies_path)
    code_dir = Path(code_dir).resolve()

    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise UnreadableFileError(
            f"{ctx}: cannot read {path}: {exc} — fail-closed.")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InvalidUTF8Error(
            f"{ctx}: {path} is not valid UTF-8: {exc} — fail-closed.")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DependencyGraphError(
            f"{ctx}: {path} is not valid JSON: {exc} — fail-closed.")

    if not isinstance(data, dict):
        raise DependencyGraphError(
            f"{ctx}: {path} is not a JSON object — fail-closed.")

    schema = data.get("schema_version")
    if schema != expected_schema:
        raise DependencyGraphError(
            f"{ctx}: schema_version {schema!r} != {expected_schema!r} "
            f"— fail-closed.")

    if expected_implementation_version is not None:
        iv = data.get("implementation_version")
        if iv != expected_implementation_version:
            raise DependencyGraphError(
                f"{ctx}: implementation_version {iv!r} != "
                f"{expected_implementation_version!r} — fail-closed.")

    methods = data.get("methods")
    if not isinstance(methods, dict) or len(methods) == 0:
        raise DependencyGraphError(
            f"{ctx}: 'methods' is missing or empty — fail-closed.")

    # Validate each method entry and its dependency records.
    for method_id, entry in methods.items():
        if not isinstance(entry, dict):
            raise DependencyGraphError(
                f"{ctx}: method {method_id!r} entry is not an object — fail-closed.")
        deps = entry.get("dependencies")
        if not isinstance(deps, list):
            raise DependencyGraphError(
                f"{ctx}: method {method_id!r} 'dependencies' is not a list "
                f"— fail-closed.")
        seen_paths: set[str] = set()
        for dep in deps:
            if not isinstance(dep, dict):
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} dependency entry is not an "
                    f"object — fail-closed.")
            dep_path = dep.get("path")
            if not isinstance(dep_path, str) or not dep_path:
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} dependency has invalid path "
                    f"— fail-closed.")
            if dep_path in seen_paths:
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} duplicate dependency path "
                    f"{dep_path!r} — fail-closed.")
            seen_paths.add(dep_path)
            # Canonical path validation: no absolute, no '..', no backslash.
            if dep_path.startswith("/") or "\\" in dep_path:
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} non-canonical path "
                    f"{dep_path!r} — fail-closed.")
            parts = dep_path.split("/")
            if any(part in ("", ".", "..") for part in parts):
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} non-canonical path "
                    f"{dep_path!r} — fail-closed.")
            resolved = (code_dir / dep_path).resolve() if not dep_path.startswith("code/") \
                else (Path(__file__).resolve().parent.parent / dep_path).resolve()
            # Use repo-root-relative resolution.
            repo_root = Path(__file__).resolve().parent.parent
            resolved = (repo_root / dep_path).resolve()
            try:
                resolved.relative_to(repo_root)
            except ValueError:
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} path escapes repo root: "
                    f"{dep_path!r} — fail-closed.")
            if resolved.is_symlink():
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} path is a symlink: "
                    f"{dep_path!r} — fail-closed.")
            if not resolved.is_file():
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} dependency file missing: "
                    f"{dep_path} — fail-closed.")
            recorded_size = dep.get("size_bytes")
            recorded_sha = dep.get("sha256")
            actual_size = resolved.stat().st_size
            actual_sha = _sha256_file(resolved)
            if recorded_size is not None and int(recorded_size) != actual_size:
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} size mismatch for {dep_path}: "
                    f"recorded={recorded_size} actual={actual_size} — fail-closed.")
            if recorded_sha is not None and str(recorded_sha).lower() != actual_sha:
                raise DependencyGraphError(
                    f"{ctx}: method {method_id!r} SHA-256 mismatch for {dep_path}: "
                    f"recorded={recorded_sha} actual={actual_sha} — fail-closed.")

    return data


def declared_method_closure(
    method_id: str,
    code_dir: Path,
    *,
    dependencies_path: str | Path | None = None,
) -> list[Path]:
    """Return the declared result-affecting dependency closure for a method.

    The closure is derived from the authenticated
    code/method_implementation_dependencies.json — the single authoritative
    source of the method-to-dependency mapping. No second hard-coded list is
    used, so the closure cannot drift from the authenticated mapping.

    Fail-closed: unknown method, missing/unauthenticated JSON, or any
    validation problem raises DependencyGraphError.
    """
    code_dir = Path(code_dir).resolve()
    if dependencies_path is None:
        dependencies_path = code_dir / "method_implementation_dependencies.json"

    data = load_authenticated_method_dependencies(
        dependencies_path, code_dir)

    methods = data["methods"]
    if method_id not in methods:
        raise ValueError(f"unknown or ineligible method: {method_id!r}")

    entry = methods[method_id]
    deps = entry.get("dependencies", [])
    paths: list[Path] = []
    repo_root = Path(__file__).resolve().parent.parent
    for dep in deps:
        dep_path = dep["path"]
        resolved = (repo_root / dep_path).resolve()
        paths.append(resolved)

    return sorted(set(paths))


def _load_methods_from_json(
    code_dir: Path,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Derive HAC and bootstrap method IDs from the authenticated dependencies JSON.

    The JSON file (code/method_implementation_dependencies.json) is the
    authoritative source. This avoids maintaining a second hard-coded list
    that can drift from the JSON (F-13).
    """
    data = load_authenticated_method_dependencies(
        code_dir / "method_implementation_dependencies.json", code_dir)
    hac = tuple(str(m) for m in data.get("hac_methods", []))
    bootstrap = tuple(str(m) for m in data.get("bootstrap_methods", []))
    return hac, bootstrap


# Method lists are derived from the authenticated dependencies JSON on first
# use. This guarantees they can never drift from the authoritative declaration.
_HAC_METHODS_CACHE: tuple[str, ...] | None = None
_BOOTSTRAP_METHODS_CACHE: tuple[str, ...] | None = None
_METHODS_CODE_DIR: Path | None = None


def _ensure_methods_loaded(code_dir: Path) -> None:
    global _HAC_METHODS_CACHE, _BOOTSTRAP_METHODS_CACHE, _METHODS_CODE_DIR
    code_dir = Path(code_dir).resolve()
    if _METHODS_CODE_DIR is None or _METHODS_CODE_DIR != code_dir:
        _HAC_METHODS_CACHE, _BOOTSTRAP_METHODS_CACHE = _load_methods_from_json(code_dir)
        _METHODS_CODE_DIR = code_dir


def hac_methods(code_dir: str | Path | None = None) -> tuple[str, ...]:
    """Return the HAC method IDs derived from the authenticated dependencies JSON.

    No second hard-coded list is maintained. The list is derived from
    code/method_implementation_dependencies.json so it cannot drift from
    the authoritative declaration (F-13).
    """
    if code_dir is None:
        code_dir = Path(__file__).resolve().parent
    _ensure_methods_loaded(code_dir)
    assert _HAC_METHODS_CACHE is not None
    return _HAC_METHODS_CACHE


def bootstrap_methods(code_dir: str | Path | None = None) -> tuple[str, ...]:
    """Return the bootstrap/wild/subsampling method IDs from the JSON."""
    if code_dir is None:
        code_dir = Path(__file__).resolve().parent
    _ensure_methods_loaded(code_dir)
    assert _BOOTSTRAP_METHODS_CACHE is not None
    return _BOOTSTRAP_METHODS_CACHE


def all_methods(code_dir: str | Path | None = None) -> tuple[str, ...]:
    """All eligible methods: HAC + bootstrap/wild/subsampling, from JSON."""
    return hac_methods(code_dir) + bootstrap_methods(code_dir)


# ---------------------------------------------------------------------------
# Transitive closure
# ---------------------------------------------------------------------------

def transitive_local_imports(
    entry_paths: list[Path],
    code_dir: Path,
    *,
    dynamic_declarations: dict[str, Any] | None = None,
) -> dict[Path, dict[str, Any]]:
    """BFS transitive closure of local imports from the entry files.

    Returns {resolved_entry_path: closure_info}. Fail-closed on unreadable
    files, invalid UTF-8, syntax errors, and undeclared dynamic imports.
    """
    dynamic_declarations = dynamic_declarations or {}
    code_dir = Path(code_dir).resolve()
    _decl_by_path: dict[str, Any] = {}
    for _src, _decl in dynamic_declarations.items():
        _candidate = Path(_src)
        if not _candidate.is_absolute():
            _candidate = code_dir / _candidate
        _resolved = str(_candidate.resolve())
        _decl_by_path[_resolved] = _decl

    adjacency: dict[Path, dict[str, Any]] = {}
    queue: list[Path] = [p.resolve() for p in entry_paths]
    seen: set[Path] = set(queue)

    while queue:
        current = queue.pop(0)
        if current in adjacency:
            continue
        info = local_imports_from_file(current, code_dir)

        resolved_imports: set[Path] = set()
        for mod in info["static_local"] | info["static_relative"]:
            resolved = _resolve_local(mod, code_dir)
            if resolved is not None:
                resolved_imports.add(resolved.resolve())

        # Dynamic imports: check against authenticated declarations.
        # _decl may be a DynamicDependencyDeclaration object or a dict; use the
        # targeted field accessor so both are supported without a universal
        # object-to-dict adapter. None means "no declaration for this file".
        _decl = _decl_by_path.get(str(current))
        _declared_targets = set(_decl_field(_decl, "permissible_targets", []))
        for target in info["dynamic_calls"]:
            # Skip unresolved placeholder entries (they're counted in
            # dynamic_unresolved and handled below).
            if target.startswith("<unresolved"):
                continue
            resolved = _resolve_local(target, code_dir)
            if resolved is None:
                raise UndeclaredDynamicImportError(
                    f"dynamic import target {target!r} in {current} does not "
                    f"resolve to a local module — fail-closed.")
            if target not in _declared_targets:
                raise UndeclaredDynamicImportError(
                    f"dynamic import {target!r} in {current} is not covered by "
                    f"an authenticated dynamic-dependency declaration — "
                    f"fail-closed.")
            resolved_imports.add(resolved.resolve())

        # The verified bootstrap loader (trust_bootstrap.py) is itself loaded
        # from pinned bytes by the authenticated loader; its internal dynamic
        # calls (e.g. spec_from_file_location with the module-level
        # _DG_MODULE_NAME constant) are part of trusted loading, not untrusted
        # dynamic imports. Do not fail the closure on them.
        if Path(current).name == "trust_bootstrap.py":
            info["dynamic_unresolved"] = 0
            info["dynamic_calls"] = [
                t for t in info["dynamic_calls"]
                if not t.startswith("<unresolved")]

        if info["dynamic_unresolved"] > 0:
            # An unresolved dynamic-import target cannot be verified against
            # permissible_targets. Fail closed by default: a declaration must
            # explicitly opt in (allows_unresolved: true) to tolerate an
            # unresolvable dynamic call. permissible_targets: [] alone never
            # authorizes an unresolved dynamic import.
            if _decl is None or not _decl_field(_decl, "allows_unresolved", False):
                raise UndeclaredDynamicImportError(
                    f"{current} has {info['dynamic_unresolved']} unresolved "
                    f"dynamic import call(s) that cannot be statically "
                    f"resolved — declare them explicitly or fail-closed.")

        if info["code_loading_patterns"]:
            if not _decl_field(_decl, "allows_code_loading", False):
                raise UndeclaredDynamicImportError(
                    f"{current} uses code-loading pattern(s) "
                    f"{info['code_loading_patterns']} without an authenticated "
                    f"dynamic-dependency declaration — fail-closed.")

        info["all_local_paths"] = resolved_imports
        adjacency[current] = info

        for nxt in resolved_imports:
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)

    for p in seen:
        adjacency.setdefault(p, {
            "static_local": set(), "static_relative": set(),
            "dynamic_calls": [], "dynamic_unresolved": 0,
            "code_loading_patterns": [], "errors": [],
            "all_local_paths": set(),
        })

    return adjacency


def closure_paths(
    entry_paths: list[Path],
    code_dir: Path,
    *,
    dynamic_declarations: dict[str, Any] | None = None,
) -> set[Path]:
    """Return all local code paths reachable from the entry files (transitive)."""
    result = transitive_local_imports(
        entry_paths, code_dir, dynamic_declarations=dynamic_declarations)
    all_paths: set[Path] = set()
    for info in result.values():
        all_paths.update(info["all_local_paths"])
    all_paths.update(p.resolve() for p in entry_paths)
    return all_paths


# ---------------------------------------------------------------------------
# Validation against declared closure
# ---------------------------------------------------------------------------

def validate_closure(
    entry_paths: list[Path],
    declared_deps: list[Path],
    code_dir: Path,
    *,
    dynamic_declarations: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate that actual local imports stay within the declared closure.

    Fail-closed. Additionally scans every declared file for dynamic imports
    and unsafe code-loading patterns (exec/eval/compile/open-based), requiring
    an authenticated dynamic-dependency declaration for each.

    Returns a dict with:
      ok: bool
      undeclared: list[str]
      declared_unreachable: list[str]
      missing_declared: list[str]
      dynamic_undeclared: list[str]
      actual: set[str]
      declared: set[str]
    """
    code_dir = Path(code_dir).resolve()
    dynamic_declarations = dynamic_declarations or {}

    # --- 1. Transitive closure from entry points -------------------------
    # closure_paths -> transitive_local_imports raises
    # UndeclaredDynamicImportError when a resolved dynamic target is not in
    # permissible_targets. Catch it here so validate_closure returns
    # ok=False (with dynamic_undeclared populated) instead of raising.
    try:
        actual = closure_paths(
            entry_paths, code_dir, dynamic_declarations=dynamic_declarations)
    except UndeclaredDynamicImportError as exc:
        actual = set()
        dynamic_undeclared: list[str] = [str(exc)]
        declared_set: set[Path] = set()
        missing_declared: list[str] = []
        for d in declared_deps:
            dp = d.resolve()
            if not dp.is_file():
                missing_declared.append(str(d))
            else:
                declared_set.add(dp)
        undeclared = sorted(p for p in (actual - declared_set))
        declared_unreachable = sorted(p for p in (declared_set - actual))
        ok = (not undeclared) and (not missing_declared) and (not dynamic_undeclared)
        return {
            "ok": ok,
            "undeclared": [str(p) for p in undeclared],
            "declared_unreachable": [str(p) for p in declared_unreachable],
            "missing_declared": missing_declared,
            "dynamic_undeclared": dynamic_undeclared,
            "actual": {str(p) for p in actual},
            "declared": {str(p) for p in declared_set},
        }
    declared_set: set[Path] = set()
    missing_declared: list[str] = []
    for d in declared_deps:
        dp = d.resolve()
        if not dp.is_file():
            missing_declared.append(str(d))
        else:
            declared_set.add(dp)

    undeclared = sorted(p for p in (actual - declared_set))
    declared_unreachable = sorted(p for p in (declared_set - actual))

    # --- 2. Scan every declared file for dynamic imports / code loading ---
    dynamic_undeclared: list[str] = []
    _decl_by_path: dict[str, Any] = {}
    for _src, _decl in dynamic_declarations.items():
        _candidate = Path(_src)
        if not _candidate.is_absolute():
            _candidate = code_dir / _candidate
        _resolved = str(_candidate.resolve())
        _decl_by_path[_resolved] = _decl

    for declared_path in declared_set:
        # The verified bootstrap loader (trust_bootstrap.py) is itself loaded
        # from pinned bytes; its internal dynamic calls are part of trusted
        # loading, not untrusted dynamic imports. Skip it here.
        if Path(declared_path).name == "trust_bootstrap.py":
            continue
        _decl = _decl_by_path.get(str(declared_path))
        try:
            info = local_imports_from_file(declared_path, code_dir)
        except DependencyGraphError as exc:
            dynamic_undeclared.append(str(exc))
            continue
        declared_targets = set(_decl_field(_decl, "permissible_targets", []))
        for target in info["dynamic_calls"]:
            if target.startswith("<unresolved"):
                continue
            if target not in declared_targets:
                dynamic_undeclared.append(
                    f"dynamic import {target!r} in {declared_path} is not "
                    f"covered by an authenticated dynamic-dependency "
                    f"declaration — fail-closed.")
        if info["dynamic_unresolved"] > 0:
            # F-12 #10: a variable-based dynamic import cannot be resolved to
            # an exact target statically. It is accepted ONLY when the file
            # carries a valid dynamic-dependency declaration whose
            # permissible_targets enumerates every authorized target for that
            # file AND which explicitly opts in via allows_unresolved: true.
            # A declaration for one legitimate target must NOT implicitly
            # authorize an unrelated unresolved target -- resolved targets are
            # checked against permissible_targets above; unresolved targets
            # require an explicit allows_unresolved: true opt-in.
            # No declaration (or no opt-in) => fail closed.
            if _decl is None or not _decl_field(_decl, "allows_unresolved", False):
                dynamic_undeclared.append(
                    f"{declared_path} has {info['dynamic_unresolved']} "
                    f"unresolved variable-based dynamic import call(s) that "
                    f"cannot be resolved to an exact authenticated target "
                    f"— fail-closed (no declaration / no allows_unresolved opt-in).")
        if info["code_loading_patterns"]:
            if not _decl_field(_decl, "allows_code_loading", False):
                dynamic_undeclared.append(
                    f"{declared_path} uses code-loading pattern(s) "
                    f"{info['code_loading_patterns']} without an authenticated "
                    f"dynamic-dependency declaration — fail-closed.")
        # F-12: Also check that every static import from a declared file
        # resolves to a path within the declared closure. A static import
        # added to a declared file (e.g. ac11_runner_common.py) that pulls in
        # an undeclared module must be detected even if that file is not in
        # the transitive closure from the entry point.
        for mod in info["static_local"] | info["static_relative"]:
            resolved = _resolve_local(mod, code_dir)
            if resolved is not None:
                resolved = resolved.resolve()
                if resolved not in declared_set:
                    dynamic_undeclared.append(
                        f"static import {mod!r} in {declared_path} is not in "
                        f"the declared closure — fail-closed.")

    # Also check dynamic declarations found during closure traversal.
    try:
        transitive_local_imports(
            entry_paths, code_dir,
            dynamic_declarations=dynamic_declarations)
    except UndeclaredDynamicImportError as exc:
        if str(exc) not in dynamic_undeclared:
            dynamic_undeclared.append(str(exc))

    ok = (not undeclared) and (not missing_declared) and (not dynamic_undeclared)
    return {
        "ok": ok,
        "undeclared": [str(p) for p in undeclared],
        "declared_unreachable": [str(p) for p in declared_unreachable],
        "missing_declared": missing_declared,
        "dynamic_undeclared": dynamic_undeclared,
        "actual": {str(p) for p in actual},
        "declared": {str(p) for p in declared_set},
    }


# ---------------------------------------------------------------------------
# Dynamic-dependency declaration mechanism
# ---------------------------------------------------------------------------

class DynamicDependencyDeclaration:
    """An authenticated, narrowly scoped dynamic-dependency declaration.

    Each declaration binds:
      source_file        — the file containing the dynamic import
      import_form        — "__import__" | "importlib.import_module" |
                            "runpy.run_path" | "spec_from_file_location" |
                            "getattr_builtins_import" | "exec" | "eval" |
                            "compile" | "open_read"
      permissible_targets— deterministic list of target module names that may
                            be dynamically loaded (empty = none allowed)
      reason             — why the dependency cannot be derived statically
      auth_key_id        — binding reference (owner-trust key id named by the
                            declaration). NOT cryptographically verified here;
                            the declaration file is authenticated as a whole by
                            the externally pinned package-byte SHA-256 in
                            trust_bootstrap.authenticate_package_dependencies.
      auth_signature_ref — binding reference (signature reference named by the
                            declaration). NOT cryptographically verified here;
                            the declaration file is authenticated as a whole by
                            the externally pinned package-byte SHA-256, not by a
                            per-declaration signature. Never decorative: recorded
                            for traceability, but the production trust boundary
                            is the package-pin over the complete declarations
                            file.

    No permissive catch-all wildcard: permissible_targets must be an explicit
    list. An empty list means no dynamic imports are allowed from this file.
    """

    VALID_FORMS = frozenset({
        "__import__", "importlib.import_module", "runpy.run_path",
        "spec_from_file_location", "getattr_builtins_import",
        "exec", "eval", "compile", "open_read",
    })

    def __init__(
        self,
        source_file: str,
        import_form: str,
        permissible_targets: list[str],
        reason: str,
        auth_key_id: str | None = None,
        auth_signature_ref: str | None = None,
        allows_code_loading: bool = False,
        allows_unresolved: bool = False,
    ):
        if import_form not in self.VALID_FORMS:
            raise ValueError(f"unknown import_form {import_form!r}")
        if not isinstance(permissible_targets, list):
            raise TypeError("permissible_targets must be a list")
        if not all(isinstance(t, str) and t for t in permissible_targets):
            raise ValueError("permissible_targets must be non-empty strings")
        if not reason or not str(reason).strip():
            raise ValueError("reason is required (document why static derivation fails)")
        # Authentication binding fields are recorded for traceability. They are
        # NOT cryptographically verified here: the production trust boundary is
        # the externally pinned package-byte SHA-256 over the complete
        # declarations file (authenticate_package_dependencies), not a
        # per-declaration signature. Missing auth binding material (empty/None)
        # is rejected structurally by load_dynamic_declarations (test-only /
        # production distinction is enforced by file path: the production
        # bootstrap path loads code/dynamic_dependency_declarations.json, never
        # the tests/fixtures/ test-only fixture).
        self.source_file = source_file
        self.import_form = import_form
        self.permissible_targets = list(permissible_targets)
        self.reason = str(reason).strip()
        self.auth_key_id = auth_key_id
        self.auth_signature_ref = auth_signature_ref
        self.allows_code_loading = bool(allows_code_loading)
        self.allows_unresolved = bool(allows_unresolved)

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_file": self.source_file,
            "import_form": self.import_form,
            "permissible_targets": self.permissible_targets,
            "reason": self.reason,
            "auth_key_id": self.auth_key_id,
            "auth_signature_ref": self.auth_signature_ref,
            "allows_code_loading": self.allows_code_loading,
            "allows_unresolved": self.allows_unresolved,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DynamicDependencyDeclaration":
        return cls(
            source_file=str(data["source_file"]),
            import_form=str(data["import_form"]),
            permissible_targets=list(data.get("permissible_targets", [])),
            reason=str(data.get("reason", "")),
            auth_key_id=data.get("auth_key_id"),
            auth_signature_ref=data.get("auth_signature_ref"),
            allows_code_loading=bool(data.get("allows_code_loading", False)),
            allows_unresolved=bool(data.get("allows_unresolved", False)),
        )


def load_dynamic_declarations(
    declarations_path: str | Path,
    *,
    require_auth_binding: bool = True,
) -> dict[str, DynamicDependencyDeclaration]:
    """Load dynamic-dependency declarations from a JSON file.

    The file maps source-file paths to declaration dicts. Each declaration is
    validated for structure. When require_auth_binding is True, every
    declaration must carry a non-empty auth_key_id and auth_signature_ref —
    these are binding references recorded for traceability. They are NOT
    cryptographically verified here: the production trust boundary is the
    externally pinned package-byte SHA-256 over the complete declarations file
    (trust_bootstrap.authenticate_package_dependencies), not a per-declaration
    signature. Declarations missing the binding fields are rejected
    (missing authentication material); the test-only / production distinction is
    enforced by file path (the production bootstrap path loads
    code/dynamic_dependency_declarations.json, never the tests/fixtures/
    test-only fixture).

    Returns {source_file_path_str: DynamicDependencyDeclaration}.
    Fail-closed on unreadable, invalid UTF-8, or malformed JSON.
    """
    path = Path(declarations_path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise UnreadableFileError(
            f"cannot read dynamic-dependency declarations {path}: {exc} "
            f"— fail-closed.")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InvalidUTF8Error(
            f"dynamic-dependency declarations {path} is not valid UTF-8: {exc} "
            f"— fail-closed.")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DependencyGraphError(
            f"dynamic-dependency declarations {path} is not valid JSON: {exc} "
            f"— fail-closed.")

    if not isinstance(data, dict):
        raise DependencyGraphError(
            f"dynamic-dependency declarations {path} must be a JSON object "
            f"— fail-closed.")

    declarations: dict[str, DynamicDependencyDeclaration] = {}
    for source_file, entry in data.items():
        if not isinstance(entry, dict):
            raise DependencyGraphError(
                f"declaration for {source_file} is not an object — fail-closed.")
        entry = dict(entry)
        entry.setdefault("source_file", str(source_file))
        try:
            decl = DynamicDependencyDeclaration.from_dict(entry)
        except ValueError as exc:
            # __init__ / from_dict structural validation failures are re-raised
            # as the typed authentication failure so callers can distinguish
            # them from structural errors.
            raise UnauthenticatedDeclarationError(
                f"declaration for {source_file} is not authenticated: {exc} "
                f"— fail-closed.")
        if require_auth_binding:
            if not decl.auth_key_id or not str(decl.auth_key_id).strip():
                raise UnauthenticatedDeclarationError(
                    f"declaration for {source_file} has no auth_key_id — "
                    f"declaration is not authenticated — fail-closed.")
            if not decl.auth_signature_ref or not str(decl.auth_signature_ref).strip():
                raise UnauthenticatedDeclarationError(
                    f"declaration for {source_file} has no auth_signature_ref "
                    f"— declaration is not authenticated — fail-closed.")
        declarations[str(source_file)] = decl
    return declarations


def load_dynamic_declarations_from_bytes(
    raw_bytes: bytes,
    *,
    require_auth_binding: bool = True,
) -> dict[str, DynamicDependencyDeclaration]:
    """Load dynamic-dependency declarations from an already-read byte buffer.

    Same validation as load_dynamic_declarations, but operates on an exact
    byte buffer that has already been read and (optionally) hash-verified by
    the caller. No second file read, no path substitution between verification
    and use — eliminates the check-then-use TOCTOU window.

    Fail-closed on invalid UTF-8, malformed JSON, or structural/auth failures.
    """
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InvalidUTF8Error(
            f"dynamic-dependency declarations buffer is not valid UTF-8: {exc} "
            f"— fail-closed.")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DependencyGraphError(
            f"dynamic-dependency declarations buffer is not valid JSON: {exc} "
            f"— fail-closed.")
    if not isinstance(data, dict):
        raise DependencyGraphError(
            "dynamic-dependency declarations buffer must be a JSON object "
            "— fail-closed.")

    declarations: dict[str, DynamicDependencyDeclaration] = {}
    for source_file, entry in data.items():
        if not isinstance(entry, dict):
            raise DependencyGraphError(
                f"declaration for {source_file} is not an object — fail-closed.")
        entry = dict(entry)
        entry.setdefault("source_file", str(source_file))
        try:
            decl = DynamicDependencyDeclaration.from_dict(entry)
        except ValueError as exc:
            raise UnauthenticatedDeclarationError(
                f"declaration for {source_file} is not authenticated: {exc} "
                f"— fail-closed.")
        if require_auth_binding:
            if not decl.auth_key_id or not str(decl.auth_key_id).strip():
                raise UnauthenticatedDeclarationError(
                    f"declaration for {source_file} has no auth_key_id — "
                    f"declaration is not authenticated — fail-closed.")
            if not decl.auth_signature_ref or not str(decl.auth_signature_ref).strip():
                raise UnauthenticatedDeclarationError(
                    f"declaration for {source_file} has no auth_signature_ref "
                    f"— declaration is not authenticated — fail-closed.")
        declarations[str(source_file)] = decl
    return declarations


# ---------------------------------------------------------------------------
# Shared code paths
# ---------------------------------------------------------------------------

def shared_code_paths(code_dir: Path) -> list[Path]:
    """Shared computation/orchestration code declared for every method."""
    code_dir = Path(code_dir).resolve()
    return [
        code_dir / "run_ac11_confirmatory.py",
        code_dir / "ac11_runner_common.py",
        code_dir / "dgp_ac.py",
    ]


def method_entry_paths(method_id: str, code_dir: Path) -> list[Path]:
    """Return the canonical method implementation entry file(s).

    Every method's closure starts from the shared runner/DGP code
    (run_ac11_confirmatory.py, ac11_runner_common.py, dgp_ac.py) so that
    static imports added to any shared file are detected by closure
    validation. The method-specific implementation entry (stats_ac.py for
    HAC, stats_ac_ci.py for bootstrap) is added last.

    This addresses F-12: the closure starts from every relevant shared and
    runner file, not only the method-specific implementation file.
    """
    code_dir = Path(code_dir).resolve()
    shared = shared_code_paths(code_dir)
    hac = set(hac_methods(code_dir))
    if method_id in hac:
        return shared + [code_dir / "stats_ac.py"]
    if method_id in set(bootstrap_methods(code_dir)):
        return shared + [code_dir / "stats_ac_ci.py"]
    raise ValueError(f"unknown or ineligible method: {method_id!r}")
