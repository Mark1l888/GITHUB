"""
tests/test_import_graph_closure.py — F-04 / F-12 import-graph completeness.

The import graph of every security- or statistics-relevant module in the
runner / Gate / identity / universe path must be known and declared. This
module:

1. Walks the AST of every declared closure module and collects the top-level
   local modules it imports.
2. Asserts that every local import target is inside the declared closure
   (PACKAGE_MODULES + Gate + root verifiers + bootstrap launchers) — i.e. the
   verifier does not simply reproduce the implementation's assumptions; an
   undeclared relevant import fails the check.
3. Provides mutation tests: copying the package tree, adding an undeclared
   import to the runner or a verifier, and checking that verification fails.

These tests inspect source only; they do not execute any module.
"""

from __future__ import annotations

import ast
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_DIR = REPO_ROOT / "code"
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import trust_bootstrap  # noqa: E402

# Declared dependency closures (F-04 / F-12).
PACKAGE_MODULES = tuple(trust_bootstrap.PACKAGE_MODULES)
GATE_DEPENDENCY = trust_bootstrap.GATE_DEPENDENCY
ROOT_VERIFIER_MODULES = tuple(trust_bootstrap.ROOT_VERIFIER_MODULES)
LAUNCHER_MODULES = (
    trust_bootstrap.PY_LAUNCHER_REL_PATH,
    trust_bootstrap.PS_LAUNCHER_REL_PATH,
)

LOCAL_STEMS = (
    {Path(m).stem for m in PACKAGE_MODULES}
    | {Path(m).stem for m in ROOT_VERIFIER_MODULES}
    | {Path(m).stem for m in LAUNCHER_MODULES}
)

STDLIB = {
    "__future__", "typing", "abc", "argparse", "ast", "base64", "binascii",
    "collections", "contextlib", "copy", "csv", "dataclasses", "datetime",
    "email", "enum", "fcntl", "fnmatch", "functools", "glob", "hashlib",
    "hmac", "importlib", "inspect", "io", "itertools", "json", "logging",
    "math", "msvcrt", "numbers", "operator", "os", "pathlib", "pickle",
    "pkgutil", "platform", "posixpath", "queue", "re", "secrets", "shutil",
    "stat", "statistics", "string", "stringprep", "struct", "subprocess",
    "sys", "sysconfig", "tempfile", "textwrap", "threading", "time", "types",
    "typing", "uuid", "warnings", "zipfile", "zlib",
}
KNOWN_THIRD_PARTY = {"numpy", "scipy", "cryptography"}


def _top_level_imported_names(source: str) -> set[str]:
    """Top-level module names imported by one source file (AST walk)."""
    names: set[str] = set()
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return names
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                names.add(node.module.split(".")[0])
    return names


def _module_source(module_rel: str, root: Path = REPO_ROOT) -> str:
    """Read one module's source, resolving code/ and package-root layouts."""
    for cand in (root / module_rel, root / "code" / module_rel):
        if cand.is_file():
            return cand.read_text(encoding="utf-8", errors="replace")
    raise FileNotFoundError(f"module not found: {module_rel}")


def declared_closure_modules(root: Path = REPO_ROOT) -> list[str]:
    """Every module in the declared transitive closure."""
    return (
        list(PACKAGE_MODULES) + [GATE_DEPENDENCY]
        + list(ROOT_VERIFIER_MODULES) + list(LAUNCHER_MODULES)
    )


def check_import_graph_closure(root: Path = REPO_ROOT) -> list[str]:
    """Return problem descriptions (empty = closure is complete).

    Every local import of every declared closure module must resolve to
    another declared closure module, a standard-library module, or a known
    third-party package. Anything else is an undeclared relevant dependency.
    """
    problems: list[str] = []
    declared = set(declared_closure_modules(root))

    for mod in declared_closure_modules(root):
        try:
            source = _module_source(mod, root)
        except FileNotFoundError:
            problems.append(f"{mod}: declared closure module missing on disk")
            continue
        for name in sorted(_top_level_imported_names(source)):
            if name in STDLIB or name in KNOWN_THIRD_PARTY:
                continue
            local = (
                name in LOCAL_STEMS
                or name == Path(GATE_DEPENDENCY).stem
                or any(name == Path(rv).stem for rv in ROOT_VERIFIER_MODULES)
            )
            if not local:
                problems.append(
                    f"{mod}: imports undeclared local module {name!r} "
                    f"(not in the declared closure)")
    return problems


def test_import_graph_closure_is_complete():
    """The declared closure covers every local import (F-04 #1-3, F-12 #1-3)."""
    problems = check_import_graph_closure()
    assert not problems, "undeclared local imports:\n" + "\n".join(
        sorted(problems))


def test_closure_modules_match_sha256_manifest():
    """Every declared closure module has a manifest entry (F-04 #3)."""
    manifest_path = CODE_DIR / "SHA256_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = {k for k in manifest if k != "_manifest_hash"}
    expected = set(PACKAGE_MODULES) | {GATE_DEPENDENCY}
    missing = expected - entries
    extra = entries - expected
    assert not missing, f"manifest missing closure modules: {sorted(missing)}"
    assert not extra, f"manifest has non-closure entries: {sorted(extra)}"


def test_trust_bootstrap_pins_root_verifiers():
    """Root verifier/identity modules are pinned in the bootstrap module (F-04 #4)."""
    for mod in ROOT_VERIFIER_MODULES:
        assert mod in trust_bootstrap.ROOT_VERIFIER_SHA256, \
            f"{mod} missing from ROOT_VERIFIER_SHA256"
        val = trust_bootstrap.ROOT_VERIFIER_SHA256[mod]
        assert len(val) == 64 and all(
            c in "0123456789abcdef" for c in val.lower()), \
            f"{mod}: invalid pin {val!r}"


def _copy_tree_for_mutation() -> tuple[Path, Path]:
    """Copy the package tree (code/, gate/, root modules) into a temp dir."""
    tmp_base = Path(tempfile.mkdtemp(prefix="ac11_closure_mutant_"))
    dst = tmp_base / "mutant_pkg"
    dst.mkdir(parents=True)
    shutil.copytree(CODE_DIR, dst / "code")
    shutil.copytree(REPO_ROOT / "gate", dst / "gate")
    for name in ("bootstrap_launcher.py", "bootstrap_launcher.ps1",
                 "verify_dq2_membership.py", "verify_dependency_identity.py"):
        src = REPO_ROOT / name
        if src.is_file():
            shutil.copy2(src, dst / name)
    return dst, tmp_base


def test_mutation_undeclared_import_fails_closure_check():
    """Adding an undeclared relevant import to the runner fails the check
    (F-12 #6: mutation test)."""
    dst, tmp_base = _copy_tree_for_mutation()
    try:
        runner = dst / "code" / "run_ac11_confirmatory.py"
        source = runner.read_text(encoding="utf-8")
        marker = "    import argparse\n"
        assert marker in source
        mutant = source.replace(
            marker, marker + "    import decoy_module_not_declared_9f3a\n", 1)
        runner.write_text(mutant, encoding="utf-8")
        problems = check_import_graph_closure(dst)
        assert any(
            "decoy_module_not_declared_9f3a" in p
            for p in problems), \
            f"undeclared import was not detected: {problems}"
    finally:
        shutil.rmtree(tmp_base, ignore_errors=True)


def test_mutation_undeclared_import_in_verifier_fails():
    """An undeclared import in a verifier module also fails (F-12 #6)."""
    dst, tmp_base = _copy_tree_for_mutation()
    try:
        v = dst / "verify_dq2_membership.py"
        source = v.read_text(encoding="utf-8")
        marker = "import json\n"
        assert marker in source
        mutant = source.replace(
            marker, marker + "import decoy_verifier_module_7e1b\n", 1)
        v.write_text(mutant, encoding="utf-8")
        problems = check_import_graph_closure(dst)
        assert any(
            "decoy_verifier_module_7e1b" in p
            for p in problems), \
            f"undeclared verifier import was not detected: {problems}"
    finally:
        shutil.rmtree(tmp_base, ignore_errors=True)


def test_archive_ships_closure_modules(request):
    """The exact package ZIP ships every declared closure module (F-04 #3)."""
    archive_path = request.config.getoption("--archive-path")
    if not archive_path:
        pytest.skip("requires --archive-path")
    with zipfile.ZipFile(archive_path) as zf:
        names = set(zf.namelist())
    # Modules under code/ are stored as "code/<mod>"; the Gate lives at the
    # package root as "gate/experiment_gate.py" (it is also listed inside
    # PACKAGE_MODULES because trust_bootstrap authenticates it at root).
    def _zip_member_name(m: str) -> str:
        return m if m == GATE_DEPENDENCY else f"code/{m}"
    expected_zip = (
        {_zip_member_name(m) for m in PACKAGE_MODULES}
        | set(ROOT_VERIFIER_MODULES)
        | set(LAUNCHER_MODULES)
    )
    missing = sorted(expected_zip - names)
    assert not missing, f"ZIP missing closure modules: {missing}"
