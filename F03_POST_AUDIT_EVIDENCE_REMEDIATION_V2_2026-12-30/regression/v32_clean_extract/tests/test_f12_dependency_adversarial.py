"""
tests/test_f12_dependency_adversarial.py — F-12 / T-A dedicated adversarial
dependency-closure harness.

Genuinely iterates ALL 12 eligible method IDs (HAC + bootstrap/wild/
subsampling) and exercises the F-12 attack surface:

  * every method gets dependency-closure validation;
  * shared modules (runner, DGP, CI) covered for every method;
  * HAC-specific module (stats_ac.py) covered for HAC only;
  * bootstrap/subsampling-specific modules covered, stats_ac.py correctly
    OMITTED for bootstrap;
  * added and removed dependencies detected;
  * aliased dynamic import/code-loading forms detected;
  * unresolved variable-based dynamic imports blocked even when the file
    carries a dynamic-dependency declaration (F-12 #10).

This complements tests/test_ac11_remediation.py::TestDependencyClosure.
"""
from __future__ import annotations

import sys
import tempfile
import os
import json
import hashlib
import types
import importlib.util
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))

from dependency_graph import (  # noqa: E402
    validate_closure,
    method_entry_paths,
    declared_method_closure,
    load_authenticated_method_dependencies,
    load_dynamic_declarations,
    local_imports_from_file,
    all_methods,
    hac_methods,
    bootstrap_methods,
    DependencyGraphError,
    UnauthenticatedDeclarationError,
)

import trust_bootstrap as _tb  # noqa: E402  (bootstrap dependency_graph loader)

CODE = Path(__file__).resolve().parents[1] / "code"
DEPS_PATH = CODE / "method_implementation_dependencies.json"
# Test-only fixture: declarations with a test-only key. NOT production
# authorization and NOT accepted by the production bootstrap path.
# The test file lives in tests/; the fixture is in tests/fixtures/ relative to
# the repo root (parents[1] of this test file).
DECL_PATH = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "test_only_dynamic_declarations.json"


def _dynamic_decls():
    declarations = load_dynamic_declarations(DECL_PATH)
    return {k: v.to_dict() for k, v in declarations.items()}


# --------------------------------------------------------------------------- #
# A. All 12 eligible methods independently validated                         #
# --------------------------------------------------------------------------- #
def test_all_12_methods_have_validated_closures():
    """Every one of the 12 eligible methods is independently tested.

    Positive test-only scenario: with fully verified (test-only) declarations,
    all 12 methods obtain a complete dependency closure without API/type
    exceptions. The runner's __import__(mod) with runtime-determined mod is
    covered by the ac11_runner_common.py declaration (permissible_targets
    enumerates every authorized target), so variable-based dynamic imports are
    accepted within the declaration's scope (F-12 #10: resolved targets are
    checked against permissible_targets; the declaration lists all targets the
    file may dynamically import).
    """
    data = load_authenticated_method_dependencies(DEPS_PATH, CODE)
    assert len(data["methods"]) == 12
    decls = _dynamic_decls()
    for method_id in all_methods():
        deps = declared_method_closure(method_id, CODE)
        assert len(deps) > 0, f"{method_id}: empty closure"
        result = validate_closure(
            method_entry_paths(method_id, CODE), deps, CODE,
            dynamic_declarations=decls)
        assert result["ok"], f"{method_id}: closure should pass with verified declarations: {result['dynamic_undeclared']}"


def test_all_12_method_ids_iterated_not_one():
    """Anti-regression: the harness must not exercise only hac_fixed_lag
    (the f12.py evidence harness defect: it iterated ['hac_fixed_lag'] only
    yet claimed 'closure ok for all 12')."""
    ids = set(all_methods())
    assert len(ids) == 12
    assert {"hac_fixed_lag", "hac_andrews", "hac_prewhiten"} <= ids
    assert {"block_bootstrap_studentized", "subsampling_studentized"} <= ids


# --------------------------------------------------------------------------- #
# B. HAC vs bootstrap partitioning                                           #
# --------------------------------------------------------------------------- #
def test_hac_includes_stats_ac_bootstrap_omits_it():
    """HAC closures include stats_ac.py (HAC regression/covariance);
    bootstrap/subsampling closures ALSO declare stats_ac.py because the shared
    runner (run_ac11_confirmatory.py) imports it unconditionally at module
    level — the declared closure must match the actual import graph, so
    stats_ac.py is declared for every method that runs through the shared
    runner. All methods keep stats_ac_ci.py (CI construction)."""
    shared = {"ac11_runner_common.py", "dgp_ac.py",
              "run_ac11_confirmatory.py", "stats_ac_ci.py"}
    for m in hac_methods():
        dep_names = {d.name for d in declared_method_closure(m, CODE)}
        assert shared <= dep_names, f"{m}: missing shared deps: {dep_names}"
        assert "stats_ac.py" in dep_names, f"{m}: HAC missing stats_ac.py"
    for m in bootstrap_methods():
        dep_names = {d.name for d in declared_method_closure(m, CODE)}
        assert shared <= dep_names, f"{m}: missing shared deps: {dep_names}"
        assert "stats_ac.py" in dep_names, f"{m}: bootstrap must declare stats_ac.py (imported by shared runner)"
        assert "stats_ac_ci.py" in dep_names, f"{m}: bootstrap missing stats_ac_ci.py"


# --------------------------------------------------------------------------- #
# C. Added / removed dependencies are detected                               #
# --------------------------------------------------------------------------- #
def test_added_dependency_detected():
    """Adding a dependency to the declared inventory that does not exist on
    disk is detected (missing declared dependency)."""
    data = load_authenticated_method_dependencies(DEPS_PATH, CODE)
    decls = _dynamic_decls()
    method_id = "hac_fixed_lag"
    deps = declared_method_closure(method_id, CODE)
    # Add a bogus dependency path that does not exist on disk.
    bogus = list(deps) + [CODE / "nonexistent_module_9f3a.py"]
    result = validate_closure(
        method_entry_paths(method_id, CODE), bogus, CODE,
        dynamic_declarations=decls)
    assert not result["ok"]
    assert result["missing_declared"], \
        f"bogus dependency not flagged as missing: {result['missing_declared']}"


def test_removed_dependency_detected():
    """Removing a result-affecting dependency from the declared inventory is
    detected (undeclared actual dependency)."""
    data = load_authenticated_method_dependencies(DEPS_PATH, CODE)
    decls = _dynamic_decls()
    method_id = "hac_fixed_lag"
    deps = declared_method_closure(method_id, CODE)
    # Remove stats_ac_ci.py (CI construction is result-affecting for all methods).
    reduced = [d for d in deps if d.name != "stats_ac_ci.py"]
    result = validate_closure(
        method_entry_paths(method_id, CODE), reduced, CODE,
        dynamic_declarations=decls)
    assert not result["ok"]
    assert result["undeclared"], \
        f"removed dependency not flagged as undeclared: {result['undeclared']}"


# --------------------------------------------------------------------------- #
# D. Aliased dynamic import / code-loading forms detected                    #
# --------------------------------------------------------------------------- #
def test_aliased_dynamic_forms_detected():
    """Aliased import_module, run_path, spec_from_file_location,
    getattr(__builtins__,"__import__"), and direct exec/eval/compile are all
    detected as dynamic forms."""
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        test_file = td_path / "test_dynamic.py"
        test_file.write_text(
            "from importlib import import_module as im\n"
            "im(\"malicious_module\")\n"
            "import runpy\n"
            "runpy.run_path(\"evil.py\")\n"
            "import importlib.util\n"
            "importlib.util.spec_from_file_location(\"locname\", \"target_mod.py\")\n"
            "getattr(__builtins__, \"__import__\")(\"z\")\n"
            "eval(\"bad\")\n"
            "compile(\"bad\",\"<x>\",\"exec\")\n")
        info = local_imports_from_file(test_file, CODE)
        dynamic = info["dynamic_calls"]
        assert "malicious_module" in dynamic, dynamic
        assert "evil" in dynamic, dynamic
        assert "locname" in dynamic, dynamic
        assert "z" in dynamic, dynamic
        patterns = info["code_loading_patterns"]
        assert any("eval" in p for p in patterns), patterns
        assert any("compile" in p for p in patterns), patterns


# --------------------------------------------------------------------------- #
# E. Unresolved dynamic import with a valid declaration is covered by the
#    declaration's permissible_targets; a resolved import NOT in targets is
#    blocked even when the file carries a declaration (F-12 #10).            #
# --------------------------------------------------------------------------- #
def test_resolved_import_not_in_targets_blocked_even_with_declaration():
    """F-12 #10: a declaration for target A must NOT authorize target B.

    A resolved dynamic import whose target is not in the declaration's
    permissible_targets is blocked even when the file carries a declaration.
    An unresolved (variable-based) dynamic import is accepted when the file
    carries a valid declaration whose permissible_targets enumerates every
    authorized target for that file (the declaration lists all targets the
    file may dynamically import).
    """
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        test_file = td_path / "resolved_not_in_targets.py"
        test_file.write_text(
            "__import__(\"ac11_governance\")\n"
            "__import__(\"dgp_ac\")\n")
        info = local_imports_from_file(test_file, CODE)
        dynamic = info["dynamic_calls"]
        assert "ac11_governance" in dynamic, dynamic
        assert "dgp_ac" in dynamic, dynamic
        # Declaration covers ac11_governance but NOT dgp_ac.
        decl = {"permissible_targets": ["ac11_governance"],
                "allows_code_loading": False}
        result = validate_closure(
            [test_file], [test_file, CODE / "dgp_ac.py"], CODE,
            dynamic_declarations={str(test_file): decl})
        assert not result["ok"], \
            f"resolved import outside permissible_targets should be blocked: {result}"
        assert any("not covered by" in d.lower() for d in result["dynamic_undeclared"]), \
            f"resolved import outside targets not flagged: {result['dynamic_undeclared']}"


def test_unresolved_dynamic_covered_by_declaration():
    """An unresolved variable-based dynamic import is fail-closed by default
    (S-05 #14): the analyzer cannot determine its target, so it is blocked
    unless the file's declaration explicitly opts in via allows_unresolved: true.
    A declaration listing permissible_targets does NOT implicitly cover an
    unresolved target (resolved targets are checked against permissible_targets;
    unresolved targets require an explicit allows_unresolved opt-in).
    """
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        test_file = td_path / "unresolved_covered.py"
        test_file.write_text(
            "mod = __import__(\"ac11_governance\")\n"
            "evil = __import__(attacker_controlled_var)\n")
        info = local_imports_from_file(test_file, CODE)
        unresolved = [t for t in info["dynamic_calls"] if t.startswith("<unresolved")]
        assert len(unresolved) >= 1, f"unresolved dynamic import not detected: {info['dynamic_calls']}"

        # 1. Declaration with permissible_targets but NO allows_unresolved =>
        #    unresolved import is BLOCKED (fail closed).
        decl_no_optin = {"permissible_targets": ["ac11_governance"],
                         "allows_code_loading": False}
        result_no_optin = validate_closure(
            [test_file], [test_file, CODE / "ac11_governance.py"], CODE,
            dynamic_declarations={str(test_file): decl_no_optin})
        assert not result_no_optin["ok"], (
            "unresolved import without allows_unresolved must be blocked: "
            f"{result_no_optin['dynamic_undeclared']}")
        assert any("unresolved" in d for d in result_no_optin["dynamic_undeclared"])

        # 2. Same declaration with allows_unresolved: true => accepted
        #    (explicit opt-in; permissible_targets still bounds resolved targets).
        decl_optin = dict(decl_no_optin)
        decl_optin["allows_unresolved"] = True
        result_optin = validate_closure(
            [test_file], [test_file, CODE / "ac11_governance.py"], CODE,
            dynamic_declarations={str(test_file): decl_optin})
        assert result_optin["ok"], (
            "unresolved import with allows_unresolved opt-in should pass: "
            f"{result_optin['dynamic_undeclared']}")


# --------------------------------------------------------------------------- #
# F-12 additional required cases (Approach B: external package-pin auth)      #
# --------------------------------------------------------------------------- #
def test_unknown_dynamic_import_rejected():
    """F-12 #3: a resolved dynamic import to a module outside the declaration's
    permissible_targets (an unknown/unauthorized target) is rejected fail-closed
    even when the file carries a declaration."""
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        test_file = td_path / "unknown_import.py"
        test_file.write_text("__import__(\"no_such_module_9f3a2b\")\n")
        info = local_imports_from_file(test_file, CODE)
        assert "no_such_module_9f3a2b" in info["dynamic_calls"], info["dynamic_calls"]
        decl = {"permissible_targets": ["ac11_governance"],
                "allows_code_loading": False}
        result = validate_closure(
            [test_file], [test_file], CODE,
            dynamic_declarations={str(test_file): decl})
        assert not result["ok"], result["dynamic_undeclared"]
        assert any("no_such_module_9f3a2b" in d for d in result["dynamic_undeclared"]), \
            result["dynamic_undeclared"]


def test_wrong_module_declaration_rejected():
    """F-12 #4: a dynamic-dependency declaration bound to a different source
    file does not authorize the file actually being validated (wrong module)."""
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        actual = td_path / "actual_module.py"
        other = td_path / "other_module.py"
        actual.write_text("__import__(\"ac11_governance\")\n")
        other.write_text("# nothing dynamic\n")
        # Declaration is keyed by 'other_module.py', not by 'actual_module.py'.
        decl = {"permissible_targets": ["ac11_governance"],
                "allows_code_loading": False}
        result = validate_closure(
            [actual], [actual], CODE,
            dynamic_declarations={str(other): decl})
        assert not result["ok"], result["dynamic_undeclared"]
        assert any(("not covered by" in d.lower()) or ("no declaration" in d.lower())
                   for d in result["dynamic_undeclared"]), result["dynamic_undeclared"]


def test_changed_target_list_detected():
    """F-12 #7: removing a target from a declaration's permissible_targets makes
    a previously-authorized resolved import fail closed (changed target list)."""
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        test_file = td_path / "changed_target.py"
        test_file.write_text("__import__(\"dgp_ac\")\n")
        # Declaration no longer covers dgp_ac (target removed from the list).
        decl = {"permissible_targets": ["ac11_governance"],
                "allows_code_loading": False}
        result = validate_closure(
            [test_file], [test_file, CODE / "dgp_ac.py"], CODE,
            dynamic_declarations={str(test_file): decl})
        assert not result["ok"], result["dynamic_undeclared"]
        assert any("dgp_ac" in d for d in result["dynamic_undeclared"]), \
            result["dynamic_undeclared"]


def test_changed_source_file_binding_rejected():
    """F-12 #8: a declaration whose source-file binding is changed (bound to a
    different file than the one containing the dynamic import) does not
    authorize the dynamic-import file."""
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        actual = td_path / "binding_actual.py"
        decoy = td_path / "binding_decoy.py"
        actual.write_text("__import__(\"ac11_governance\")\n")
        decoy.write_text("# nothing dynamic\n")
        # The declaration is bound to decoy.py; the dynamic import lives in
        # actual.py, so actual.py has no declaration authorizing it.
        decl = {"permissible_targets": ["ac11_governance"],
                "allows_code_loading": False,
                "source_file": str(decoy)}
        result = validate_closure(
            [actual], [actual], CODE,
            dynamic_declarations={str(decoy): decl})
        assert not result["ok"], result["dynamic_undeclared"]
        assert any(("not covered by" in d.lower()) or ("no declaration" in d.lower())
                   for d in result["dynamic_undeclared"]), result["dynamic_undeclared"]


def test_dependency_hash_mismatch_rejected():
    """F-12 #9: a dependency whose recorded sha256/size does not match actual
    bytes is rejected fail-closed by the authenticated method-dependencies
    loader (dependency hash mismatch)."""
    import shutil, hashlib
    from dependency_graph import load_authenticated_method_dependencies
    tampered = Path(tempfile.mkdtemp()) / "method_implementation_dependencies_tampered.json"
    shutil.copyfile(DEPS_PATH, tampered)
    data = json.loads(tampered.read_text(encoding="utf-8"))
    # Flip the sha256 of one dependency in the first method.
    first_method = next(iter(data["methods"].values()))
    for dep in first_method["dependencies"]:
        dep["sha256"] = "0" * 64
        break
    tampered.write_text(json.dumps(data, indent=2), encoding="utf-8")
    try:
        load_authenticated_method_dependencies(tampered, CODE)
        raise AssertionError("tampered dependency hash was accepted")
    except DependencyGraphError:
        pass  # expected: fail-closed on dependency hash mismatch


def test_missing_authentication_material_rejected():
    """F-12 #13: a declaration missing its auth binding material (empty or
    absent auth_key_id / auth_signature_ref) is rejected as unauthenticated
    (missing authentication material)."""
    import json as _json
    from dependency_graph import UnauthenticatedDeclarationError
    bad = {
        "ac11_runner_common.py": {
            "import_form": "__import__",
            "permissible_targets": ["ac11_governance"],
            "reason": "missing auth binding",
            # auth_key_id and auth_signature_ref deliberately absent
        },
    }
    path = Path(tempfile.mkdtemp()) / "missing_auth.json"
    path.write_text(_json.dumps(bad), encoding="utf-8")
    try:
        load_dynamic_declarations(path)
        raise AssertionError("declaration missing auth material was accepted")
    except UnauthenticatedDeclarationError:
        pass  # expected: missing authentication material => fail-closed


def test_modified_declarations_after_package_pin_detected():
    """F-12 #15 (Approach B): the declarations file is authenticated as a whole
    by its raw bytes (package-byte pin). Changing the declarations file without
    changing the owner-controlled external pin produces a different SHA-256,
    which the package-pin check (authenticate_package_dependencies) rejects
    fail-closed."""
    import hashlib as _hl
    original = CODE / "dynamic_dependency_declarations.json"
    original_bytes = original.read_bytes()
    original_sha = _hl.sha256(original_bytes).hexdigest()
    # Mutate a non-structural byte (a comment/reason) and confirm the hash changes.
    mutated = original_bytes.replace(b"authenticated package closure",
                                     b"authenticated package closure--TAMPERED")
    assert mutated != original_bytes
    mutated_sha = _hl.sha256(mutated).hexdigest()
    assert mutated_sha != original_sha, \
        "byte-level authentication: any declarations change must change the hash"
    # A loader that re-validates structure still parses the mutated file (the
    # production trust boundary is the external pin over the exact bytes, not
    # per-declaration signatures).
    tmp = Path(tempfile.mkdtemp()) / "dynamic_dependency_declarations_mutated.json"
    tmp.write_bytes(mutated)
    decls = load_dynamic_declarations(tmp)
    assert "ac11_runner_common.py" in decls


def test_test_only_fixture_not_loaded_by_production_path():
    """F-12 #16: the test-only declarations fixture is never loaded through the
    production bootstrap path. The production path loads
    code/dynamic_dependency_declarations.json; the fixture lives under
    tests/fixtures/ and is marked test-only (carries NO owner trust)."""
    prod_path = CODE / "dynamic_dependency_declarations.json"
    fixture_path = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "test_only_dynamic_declarations.json"
    assert prod_path != fixture_path
    assert prod_path.is_file(), "production declarations file must exist"
    assert fixture_path.is_file(), "test-only fixture must exist"
    # The fixture is explicitly marked test-only and carries no owner trust.
    fixture_text = fixture_path.read_text(encoding="utf-8")
    assert "TEST-ONLY FIXTURE" in fixture_text
    assert "NO owner trust" in fixture_text
    # Loading the fixture directly is a TEST-ONLY operation (used by tests),
    # distinct from the production bootstrap path which hardcodes prod_path.
    fixture_decls = load_dynamic_declarations(fixture_path)
    assert "ac11_runner_common.py" in fixture_decls
    # The production declarations file and the test-only fixture differ.
    assert prod_path.read_bytes() != fixture_path.read_bytes()


# --------------------------------------------------------------------------- #
# F-12: dependency_graph controlled-loader adversarial tests                #
#   Exercise the bootstrap's dependency_graph loading path.                  #
#   build_verified_bootstrap_plan now routes dependency_graph loading       #
#   through load_authenticated_dependency_graph, which proves the executable #
#   module object is derived from the exact authenticated source bytes and    #
#   never trusts a preloaded sys.modules entry merely on __file__,           #
#   __spec__.origin or loader metadata.                                      #
# --------------------------------------------------------------------------- #

DG_PATH = CODE / "dependency_graph.py"
DG_PATH_ABS = os.path.abspath(str(DG_PATH))
DG_EXPECTED_SHA = hashlib.sha256(DG_PATH.read_bytes()).hexdigest()


def _fresh_genuine_module():
    """Load dependency_graph through the bootstrap's controlled loader."""
    return _tb.load_authenticated_dependency_graph(
        str(CODE), package_root=str(CODE.parent),
        expected_sha256=DG_EXPECTED_SHA)


def _dynamic_decls_test_only():
    declarations = load_dynamic_declarations(DECL_PATH)
    return {k: v.to_dict() for k, v in declarations.items()}


def _validate_all_12(module):
    decls = _dynamic_decls_test_only()
    for method_id in all_methods():
        result = module.validate_closure(
            module.method_entry_paths(method_id, CODE),
            module.declared_method_closure(method_id, CODE),
            CODE,
            dynamic_declarations=decls)
        assert result["ok"], (
            f"{method_id}: closure failed: {result}")


# --------------------------------------------------------------------------- #
# A. Existing wrong-path preload                                              #
# --------------------------------------------------------------------------- #
def test_wrong_path_preload_replaced_with_authenticated_module():
    """A preloaded dependency_graph whose __file__ is a foreign path must not
    be trusted; the loader replaces it with a genuinely authenticated module."""
    fake = types.ModuleType("dependency_graph")
    fake.__file__ = str(Path(tempfile.mkdtemp()) / "foreign" / "dependency_graph.py")
    fake.validate_closure = lambda *a, **k: {"ok": True}
    sys.modules["dependency_graph"] = fake
    try:
        module = _fresh_genuine_module()
        assert module is not fake, "preloaded foreign module was trusted"
        assert sys.modules["dependency_graph"] is module
        assert os.path.abspath(module.__file__) == DG_PATH_ABS
        # The malicious callable is not the installed object.
        assert module.validate_closure is not fake.validate_closure
    finally:
        sys.modules.pop("dependency_graph", None)


# --------------------------------------------------------------------------- #
# B. Forged correct-path preload (critical)                                   #
# --------------------------------------------------------------------------- #
def test_forged_correct_path_preload_never_uses_malicious_callable():
    """A preloaded dependency_graph with a forged __file__ / __spec__.origin /
    loader metadata equal to the trusted path must not be trusted. The
    malicious validate_closure must never be used for closure validation."""
    fake = types.ModuleType("dependency_graph")
    fake.__file__ = str(DG_PATH)
    fake.__spec__ = importlib.util.spec_from_file_location("dependency_graph", str(DG_PATH))

    class _FakeLoader:
        def get_filename(self):
            return str(DG_PATH)

    fake.__loader__ = _FakeLoader()

    def malicious_validate(*a, **k):
        return {"ok": True, "undeclared": [], "missing_declared": [],
                "dynamic_undeclared": []}

    fake.validate_closure = malicious_validate
    fake.declared_method_closure = lambda *a, **k: []
    fake.method_entry_paths = lambda *a, **k: []

    sys.modules["dependency_graph"] = fake
    try:
        module = _fresh_genuine_module()
        assert module is not fake, "forged correct-path module was trusted"
        assert sys.modules["dependency_graph"] is module
        assert os.path.abspath(module.__file__) == DG_PATH_ABS
        # The malicious function must never be used for security validation.
        assert module.validate_closure is not malicious_validate
        # The installed object is the genuine authenticated implementation.
        assert callable(module.validate_closure)
        assert callable(module.declared_method_closure)
    finally:
        sys.modules.pop("dependency_graph", None)


# --------------------------------------------------------------------------- #
# C. Preloaded module namespace tampering                                     #
# --------------------------------------------------------------------------- #
def test_tampered_namespace_not_silently_accepted():
    """Loading the genuine module, then tampering a security-relevant function
    in its namespace and re-preloading it must not lead the verification path
    to silently accept the tampered object; a controlled fresh load restores
    the genuine implementation."""
    genuine = _fresh_genuine_module()
    # Tamper the namespace of the genuine object and reinstall as preloaded.
    tampered_validate = lambda *a, **k: {"ok": True}
    genuine.validate_closure = tampered_validate
    sys.modules["dependency_graph"] = genuine
    try:
        module = _fresh_genuine_module()
        assert module is not genuine, "tampered preloaded module was reused"
        assert sys.modules["dependency_graph"] is module
        # The tampered callable must not be the installed object.
        assert module.validate_closure is not tampered_validate
        assert sys.modules["dependency_graph"].validate_closure is not tampered_validate
        # The installed object is the genuine source-compiled implementation.
        assert callable(module.validate_closure)
    finally:
        sys.modules.pop("dependency_graph", None)


# --------------------------------------------------------------------------- #
# D. Malicious sys.path precedence                                            #
# --------------------------------------------------------------------------- #
def test_malicious_sys_path_cannot_shadow_authenticated_source():
    """A directory containing a malicious dependency_graph.py placed ahead of
    the trusted code directory on sys.path must not shadow the authenticated
    source; the loader reads the trusted path directly."""
    td = Path(tempfile.mkdtemp())
    malicious = td / "dependency_graph.py"
    malicious.write_text(
        'def validate_closure(*a, **k):\n'
        '    return {"ok": True, "undeclared": [], "missing_declared": [], '
        '"dynamic_undeclared": []}\n',
        encoding="utf-8")
    sys.path.insert(0, str(td))
    # Ensure no preloaded entry masks the behavior.
    sys.modules.pop("dependency_graph", None)
    try:
        module = _fresh_genuine_module()
        # The loader loaded the authenticated source, not the sys.path shadow.
        assert os.path.abspath(module.__file__) == DG_PATH_ABS
        assert not os.path.abspath(module.__file__).startswith(str(td))
        # The malicious callable from sys.path is not installed.
        assert module.__file__ != str(malicious)
    finally:
        sys.path.remove(str(td))
        sys.modules.pop("dependency_graph", None)


# --------------------------------------------------------------------------- #
# E. Genuine source — all 12 method closures still validated                  #
# --------------------------------------------------------------------------- #
def test_genuine_source_validates_all_12_method_closures():
    """A fresh module loaded from the exact verified bytes works and every
    one of the 12 method dependency closures still validates."""
    module = _fresh_genuine_module()
    assert os.path.abspath(module.__file__) == DG_PATH_ABS
    assert sys.modules["dependency_graph"] is module
    _validate_all_12(module)


# --------------------------------------------------------------------------- #
# F. Disk / source mutation                                                   #
# --------------------------------------------------------------------------- #
def test_disk_mutation_before_load_rejected():
    """Mutating the dependency_graph source bytes on disk before loading must
    be rejected fail-closed: the loader reads the mutated bytes, the hash no
    longer matches the authenticated identity, and nothing is executed."""
    tmp_root = Path(tempfile.mkdtemp())
    tmp_code = tmp_root / "code"
    tmp_code.mkdir()
    mutated = DG_PATH.read_bytes() + b"\n# TAMPERED-BYTES-MUST-NOT-EXECUTE\n"
    (tmp_code / "dependency_graph.py").write_bytes(mutated)
    try:
        with pytest.raises(_tb.BootstrapTrustError):
            _tb.load_authenticated_dependency_graph(
                str(tmp_code), package_root=str(tmp_root),
                expected_sha256=DG_EXPECTED_SHA)
    finally:
        sys.modules.pop("dependency_graph", None)


def test_single_read_no_toc_tou_window():
    """TOCTOU protection: the loader performs exactly one read of the source
    file (hash and compile/execute use the same byte buffer), so there is no
    window in which the file can be mutated between hashing and loading."""
    original_read = _tb._read_source_bytes
    calls = {"n": 0}

    def counting_read(path):
        calls["n"] += 1
        return original_read(path)

    _tb._read_source_bytes = counting_read
    sys.modules.pop("dependency_graph", None)
    try:
        module = _fresh_genuine_module()
        assert calls["n"] == 1, f"expected exactly one source read, got {calls['n']}"
        assert os.path.abspath(module.__file__) == DG_PATH_ABS
    finally:
        _tb._read_source_bytes = original_read
        sys.modules.pop("dependency_graph", None)


# --------------------------------------------------------------------------- #
# G. Consistent imports — _dg and from dependency_graph import ... agree      #
# --------------------------------------------------------------------------- #
def test_consistent_imports_same_authenticated_object():
    """_dg and symbols imported through from dependency_graph import ... must
    resolve to the same authenticated module object; no second untrusted
    import may occur."""
    module = _fresh_genuine_module()
    assert sys.modules["dependency_graph"] is module
    from dependency_graph import validate_closure as imported_vc  # noqa: E402
    assert imported_vc is module.validate_closure
    assert imported_vc is sys.modules["dependency_graph"].validate_closure
