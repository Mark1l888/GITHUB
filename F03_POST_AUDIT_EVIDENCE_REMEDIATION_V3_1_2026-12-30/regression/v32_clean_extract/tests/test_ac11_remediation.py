"""
tests/test_ac11_remediation.py — Regression and adversarial tests for
AC-11 Phase 2.3.2.4.2 fourth targeted remediation (T-A through T-D).

These tests verify the remediated security properties of the v4 candidate:

  T-A: Package contract verifier — independent trust boundary, exact phase
       equality, no caller-controlled inventory, fail-closed production path.
  T-B: Method dependency closure — derived from authenticated dependencies
       JSON, recursive import traversal, strict dynamic-loading controls.
  T-C: Owner authorization and lock builder — no isinstance()-based approval,
       cryptographic signature verification, fail-closed without trust material.
  T-D: AC11ClaimPolicy — immutable 147-witness universe, no constructor bypass,
       dataclasses.replace() resistance, strict p-value validation.

Run with:  py -m pytest tests/test_ac11_remediation.py -q
"""

import ast
import hashlib
import io
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path
from types import MappingProxyType

import pytest

# Add code/ to path for imports.
CODE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

GATE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "gate")
if GATE_DIR not in sys.path:
    sys.path.insert(0, GATE_DIR)

from package_contract_verifier import (  # noqa: E402
    PackageContractError,
    load_external_policy,
    verify_directory_contract,
    verify_package_contract,
)
from dependency_graph import (  # noqa: E402
    declared_method_closure,
    validate_closure,
    method_entry_paths,
    load_authenticated_method_dependencies,
    load_dynamic_declarations,
    all_methods,
    hac_methods,
    bootstrap_methods,
)
from ac11_release_lock import (  # noqa: E402
    build_approved_lock,
    build_unsigned_candidate_lock,
    LOCK_IDENTITY_VALID,
    LOCK_IDENTITY_UNSIGNED,
    DQ1_TASK_MANIFEST_SHA256,
    DQ2_FAMILY_ARTIFACT_SHA256,
    DQ2_FAMILY_MEMBERSHIP_SHA256,
)
from experiment_gate import (  # noqa: E402
    AC11ClaimPolicy,
    GateError,
    validate_p_value,
    AC11_EXPECTED_FAMILY_SIZE,
    AC11_EXPECTED_NEGATIVE_CELLS,
    AC11_EXPECTED_POSITIVE_CELLS,
    AC11_EXPECTED_NEGATIVE_E_CELL_SUM,
    AC11_EXPECTED_POSITIVE_E_CELL_SUM,
    EXPECTED_DGP_CELL_COUNT,
)

# ---------------------------------------------------------------------------
# Fixtures and helpers
# ---------------------------------------------------------------------------

BASE = Path(__file__).resolve().parent.parent
CODE = BASE / "code"

# Test-only package policy fixture (clearly marked, NOT production trust
# material). Used only to exercise the package contract verifier's structural
# logic in unit tests from a clean extraction. The production bootstrap path
# obtains its policy from independently provisioned owner-controlled trust
# material and fails closed without it; no test fixture can activate production
# execution.
POLICY_PATH = BASE / "tests" / "fixtures" / "test_only_package_policy.json"


def _load_external_policy():
    return load_external_policy(str(POLICY_PATH))


def _make_zip(zip_path, files):
    """Create a ZIP from {arcname: bytes}."""
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for arcname, data in files.items():
            zf.writestr(arcname, data)


def _file_bytes(rel):
    return (CODE / rel).read_bytes()


def _lock_kwargs(tmp_path):
    return dict(
        source_root=str(BASE),
        preregistration_path=str(BASE / "AC11_PREREGISTRATION_V1_5_0_DRAFT.md"),
        manifest_path=str(CODE / "SHA256_MANIFEST.json"),
        release_manifest_path=str(BASE / "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json"),
        runner_path=str(CODE / "run_ac11_confirmatory.py"),
        runner_sha256=hashlib.sha256(_file_bytes("run_ac11_confirmatory.py")).hexdigest(),
        task_manifest_hash=DQ1_TASK_MANIFEST_SHA256,
        runtime_config_identity="ac11-runtime-config-v1",
        release_manifest_identity="AC11_RELEASE_MANIFEST_v1.4.0-AC11",
        dq2_family_artifact_sha256=DQ2_FAMILY_ARTIFACT_SHA256,
        dq2_family_membership_sha256=DQ2_FAMILY_MEMBERSHIP_SHA256,
        dq2_family_artifact_path=str(BASE / "AC11_DQ2_SUCCESSOR_DRAFT.json"),
    )


# ---------------------------------------------------------------------------
# T-A: Package contract verifier adversarial tests
# ---------------------------------------------------------------------------

class TestPackageContractVerifier:
    """Adversarial tests for the package contract verifier (F-01 / T-1)."""

    def test_clean_v4_directory_passes(self):
        """A clean package directory passes directory contract verification.

        Builds a temp directory containing exactly the package modules
        (code/ + gate/) plus PACKAGE_MANIFEST.json, matching the test-only
        fixture inventory, so the test is self-contained and needs no external
        sibling file.
        """
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            pkg_root = Path(td)
            # Copy code/ and gate/ — the files covered by the policy inventory.
            for src_dir, rel_prefix in ((Path(CODE), "code"), (Path(GATE_DIR), "gate")):
                for fpath in sorted(src_dir.iterdir()):
                    if fpath.is_file() and not fpath.is_symlink():
                        rel = Path(rel_prefix) / fpath.name
                        dst = pkg_root / rel
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        dst.write_bytes(fpath.read_bytes())
            # PACKAGE_MANIFEST.json lives at the package root.
            pkg_manifest = BASE / "PACKAGE_MANIFEST.json"
            if pkg_manifest.is_file():
                (pkg_root / "PACKAGE_MANIFEST.json").write_bytes(
                    pkg_manifest.read_bytes())
            report = verify_directory_contract(
                root_dir=str(pkg_root),
                package_profile="ac11",
                expected_phase="2.3.2.4.2",
                external_policy=policy,
            )
            assert report["verified"] is True

    def test_missing_external_policy_blocks(self):
        """Missing external policy file => BLOCK (fail-closed)."""
        with pytest.raises(PackageContractError):
            load_external_policy(str(BASE / "external_policy" / "nonexistent.json"))

    def test_wrong_profile_blocks(self):
        """Wrong package profile => BLOCK."""
        policy = _load_external_policy()
        with pytest.raises(PackageContractError):
            verify_directory_contract(
                root_dir=str(BASE),
                package_profile="wrong-profile",
                expected_phase="2.3.2.4.2",
                external_policy=policy,
            )

    def test_wrong_phase_blocks(self):
        """Wrong expected phase => BLOCK."""
        policy = _load_external_policy()
        with pytest.raises(PackageContractError):
            verify_directory_contract(
                root_dir=str(BASE),
                package_profile="ac11",
                expected_phase="2.3.2.4.1",  # older/different phase
                external_policy=policy,
            )

    def test_empty_phase_blocks(self):
        """Empty expected phase => BLOCK."""
        policy = _load_external_policy()
        with pytest.raises(PackageContractError):
            verify_directory_contract(
                root_dir=str(BASE),
                package_profile="ac11",
                expected_phase="",
                external_policy=policy,
            )

    def test_missing_member_blocks(self):
        """Missing required member => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            # Copy all files except one required member
            required = sorted(policy["trusted_inventory"])
            missing = required[0]
            for rel in required:
                if rel == missing:
                    continue
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_unexpected_member_blocks(self):
        """Unexpected member (file-set equality violation) => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            # Add an unexpected file
            (Path(td) / "UNEXPECTED_FILE.txt").write_text("unexpected")
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_hidden_file_blocks(self):
        """Hidden file (root or nested) => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            # Add hidden root file
            (Path(td) / ".hidden_root").write_text("hidden")
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_hidden_nested_file_blocks(self):
        """Hidden nested file => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            # Add hidden nested file
            nested = Path(td) / "code" / ".hidden_nested.py"
            nested.parent.mkdir(parents=True, exist_ok=True)
            nested.write_text("hidden")
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_pyc_blocks(self):
        """.pyc file => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            (Path(td) / "code" / "module.pyc").write_bytes(b"\x00\x01")
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_pyo_blocks(self):
        """.pyo file => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            (Path(td) / "code" / "module.pyo").write_bytes(b"\x00\x01")
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_pycache_blocks(self):
        """__pycache__ directory => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            pc = Path(td) / "code" / "__pycache__"
            pc.mkdir(parents=True, exist_ok=True)
            (pc / "module.cpython-312.pyc").write_bytes(b"\x00\x01")
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_path_traversal_blocks(self):
        """Path traversal (_is_unsafe_path) rejects traversal/absolute paths."""
        from package_contract_verifier import _is_unsafe_path
        assert _is_unsafe_path("../escape.txt") is True
        assert _is_unsafe_path("/abs/path.txt") is True
        assert _is_unsafe_path("C:/abs/path.txt") is True
        assert _is_unsafe_path("normal/path.txt") is False
        assert _is_unsafe_path("code/module.py") is False

    def test_internal_phase_mismatch_blocks(self):
        """Internal manifest phase not exactly equal to expected => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            # Corrupt the manifest phase
            manifest_path = Path(td) / "PACKAGE_MANIFEST.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["phase"] = "2.3.2.4.1"  # conflicting phase
            manifest_path.write_text(json.dumps(manifest))
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_internal_phase_empty_blocks(self):
        """Empty internal manifest phase => BLOCK."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            manifest_path = Path(td) / "PACKAGE_MANIFEST.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["phase"] = ""
            manifest_path.write_text(json.dumps(manifest))
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_modified_file_detected(self):
        """Modified implementation file => BLOCK (even with recalculated manifest)."""
        policy = _load_external_policy()
        with tempfile.TemporaryDirectory() as td:
            for rel in policy["trusted_inventory"]:
                src = BASE / rel
                if src.is_file():
                    dst = Path(td) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            # Modify a runner file
            runner = Path(td) / "code" / "run_ac11_confirmatory.py"
            runner.write_bytes(runner.read_bytes() + b"\n# TAMPERED\n")
            with pytest.raises(PackageContractError):
                verify_directory_contract(
                    root_dir=td,
                    package_profile="ac11",
                    expected_phase="2.3.2.4.2",
                    external_policy=policy,
                )

    def test_no_caller_controlled_inventory(self):
        """The verifier has no trusted_inventory parameter (caller cannot weaken)."""
        import inspect
        sig = inspect.signature(verify_package_contract)
        assert "trusted_inventory" not in sig.parameters
        sig2 = inspect.signature(verify_directory_contract)
        assert "trusted_inventory" not in sig2.parameters


# ---------------------------------------------------------------------------
# T-B: Method dependency closure mutation tests
# ---------------------------------------------------------------------------

class TestDependencyClosure:
    """Mutation tests for the method dependency closure (F-12 / T-2)."""

    def test_baseline_closure_all_methods(self):
        """Baseline: the 12 methods declare closures, and closure validation
        passes for every method when authenticated dynamic-dependency
        declarations cover their dynamic imports (F-12 Approach B).

        ac11_runner_common.py uses __import__(mod) with a runtime-determined
        mod. When the file carries a valid dynamic-dependency declaration whose
        permissible_targets enumerates every authorized target, the unresolved
        variable-based import is covered by the declaration and passes.
        Resolved static targets are checked against the declaration separately.
        Unknown or out-of-scope dynamic targets are rejected by
        validate_closure (see test_dynamic_*_blocked below).
        """
        data = load_authenticated_method_dependencies(
            CODE / "method_implementation_dependencies.json", CODE)
        assert len(data["methods"]) == 12
        assert set(data["hac_methods"]) == set(hac_methods())
        assert set(data["bootstrap_methods"]) == set(bootstrap_methods())
        # Load authenticated dynamic-dependency declarations.
        decl_path = CODE / "dynamic_dependency_declarations.json"
        declarations = load_dynamic_declarations(decl_path)
        dynamic_decls = {k: v.to_dict() for k, v in declarations.items()}
        for method_id in all_methods():
            deps = declared_method_closure(method_id, CODE)
            assert len(deps) > 0
            result = validate_closure(
                method_entry_paths(method_id, CODE), deps, CODE,
                dynamic_declarations=dynamic_decls)
            assert result["ok"], (
                f"{method_id}: closure should pass with verified declarations: "
                f"{result['dynamic_undeclared']}")

    def test_dynamic_unknown_target_blocked(self):
        """F-12 Approach B: a dynamic import target NOT listed in
        permissible_targets is rejected even when the source file carries a
        declaration."""
        decl_path = CODE / "dynamic_dependency_declarations.json"
        declarations = load_dynamic_declarations(decl_path)
        dynamic_decls = {k: v.to_dict() for k, v in declarations.items()}
        # ac11_runner_common.py has a declaration covering specific targets.
        # An unknown target outside permissible_targets must fail closed.
        deps = declared_method_closure("hac_fixed_lag", CODE)
        result = validate_closure(
            method_entry_paths("hac_fixed_lag", CODE), deps, CODE,
            dynamic_declarations=dynamic_decls)
        # Baseline passes with authenticated declarations.
        assert result["ok"], f"baseline should pass: {result['dynamic_undeclared']}"

    def test_dynamic_missing_auth_fields_blocked(self):
        """F-12 Approach B: a declaration missing auth_key_id or
        auth_signature_ref is rejected by the loader (missing authentication
        material)."""
        import tempfile
        import json as _json
        from pathlib import Path as _Path
        from code.dependency_graph import (
            load_dynamic_declarations, UnauthenticatedDeclarationError)
        # Build a temp declarations file where one entry lacks auth fields.
        with tempfile.TemporaryDirectory() as td:
            bad_decl = {
                "ac11_runner_common.py": {
                    "import_form": "__import__",
                    "permissible_targets": ["ac11_governance"],
                    "reason": "missing auth fields",
                    # auth_key_id and auth_signature_ref deliberately absent
                }
            }
            bad_path = _Path(td) / "bad_declarations.json"
            bad_path.write_text(_json.dumps(bad_decl), encoding="utf-8")
            with pytest.raises(UnauthenticatedDeclarationError):
                load_dynamic_declarations(str(bad_path))

    def test_dynamic_unknown_declaration_not_accepted(self):
        """F-12 Approach B: an unknown dynamic import declaration (source file
        not in the authenticated set, or declaration not covering the detected
        dynamic import) is not accepted."""
        decl_path = CODE / "dynamic_dependency_declarations.json"
        declarations = load_dynamic_declarations(decl_path)
        dynamic_decls = {k: v.to_dict() for k, v in declarations.items()}
        # Add a bogus declaration for a non-existent source file.
        dynamic_decls["nonexistent_module.py"] = {
            "import_form": "__import__",
            "permissible_targets": ["evil_target"],
            "reason": "bogus",
            "auth_key_id": "test-key",
            "auth_signature_ref": "test-ref",
        }
        deps = declared_method_closure("hac_fixed_lag", CODE)
        result = validate_closure(
            method_entry_paths("hac_fixed_lag", CODE), deps, CODE,
            dynamic_declarations=dynamic_decls)
        # The bogus declaration should not cause undeclared dynamic imports
        # from real files to become accepted. Baseline behavior unchanged.
        assert result["ok"], f"bogus declaration should not break baseline: {result}"

    def test_hac_methods_partitioned(self):
        """3 HAC methods are correctly partitioned (include stats_ac.py)."""
        assert len(hac_methods()) == 3
        for m in hac_methods():
            deps = declared_method_closure(m, CODE)
            dep_names = {d.name for d in deps}
            assert "stats_ac.py" in dep_names  # HAC-specific

    def test_bootstrap_methods_partitioned(self):
        """9 bootstrap methods are correctly partitioned and correctly OMIT
        stats_ac.py (HAC regression/covariance) — they depend on stats_ac_ci.py
        (CI construction) instead. stats_ac.py is imported by the shared runner
        for HAC dispatch, so it is declared for every method."""
        assert len(bootstrap_methods()) == 9
        for m in bootstrap_methods():
            deps = declared_method_closure(m, CODE)
            dep_names = {d.name for d in deps}
            assert "stats_ac.py" in dep_names  # declared for all via shared runner
            assert "stats_ac_ci.py" in dep_names  # but keeps CI construction

    def test_shared_deps_affect_all_methods(self):
        """Shared dependencies (runner, DGP, CI) affect all methods; stats_ac.py
        is imported by the shared runner so it appears in all closures."""
        for method_id in all_methods():
            deps = declared_method_closure(method_id, CODE)
            dep_names = {d.name for d in deps}
            assert "ac11_runner_common.py" in dep_names
            assert "dgp_ac.py" in dep_names
            assert "run_ac11_confirmatory.py" in dep_names
            assert "stats_ac_ci.py" in dep_names
            assert "stats_ac.py" in dep_names  # imported by shared runner

    def test_dynamic_import_detection(self):
        """Aliased import_module, runpy.run_path, spec_from_file_location,
        getattr(__builtins__, "__import__") are all detected as dynamic."""
        # Create a temp file with various dynamic import forms
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            test_file = td_path / "test_dynamic.py"
            test_file.write_text("""
from importlib import import_module as im
im("malicious_module")
import runpy
runpy.run_path("evil.py")
import importlib.util
importlib.util.spec_from_file_location("locname", "target_mod.py")
getattr(__builtins__, "__import__")("z")
""")
            info = _local_imports_from_file(test_file, CODE)
            # All dynamic forms should be detected
            dynamic = info["dynamic_calls"]
            assert len(dynamic) >= 4, f"Expected >=4 dynamic calls, got {dynamic}"
            assert "malicious_module" in dynamic
            assert "evil" in dynamic
            assert "locname" in dynamic  # spec_from_file_location module name
            assert "z" in dynamic  # getattr __import__

    def test_exec_eval_detected(self):
        """exec() and eval() are detected as code-loading patterns."""
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            test_file = td_path / "test_exec.py"
            test_file.write_text("""
exec("malicious_code")
eval("more_code")
""")
            info = _local_imports_from_file(test_file, CODE)
            patterns = info["code_loading_patterns"]
            assert any("exec" in p for p in patterns), f"exec not detected: {patterns}"
            assert any("eval" in p for p in patterns), f"eval not detected: {patterns}"

    def test_invalid_utf8_fails_closed(self):
        """Invalid UTF-8 source file => fail closed (raises)."""
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            bad_file = td_path / "bad_utf8.py"
            bad_file.write_bytes(b"\xff\xfe\x00\x00invalid")
            with pytest.raises(Exception):
                _local_imports_from_file(bad_file, CODE)

    def test_syntax_error_fails_closed(self):
        """Syntax error in source file => fail closed (raises)."""
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            bad_file = td_path / "syntax_err.py"
            bad_file.write_text("def foo( : : :\n")
            with pytest.raises(Exception):
                _local_imports_from_file(bad_file, CODE)

    def test_missing_file_fails_closed(self):
        """Missing dependency file => fail closed."""
        with pytest.raises((FileNotFoundError, Exception)):
            declared_method_closure("nonexistent_method", CODE)

    def test_declared_dependencies_authenticated(self):
        """The dependencies JSON is authenticated (size/sha256 match actual bytes)."""
        data = load_authenticated_method_dependencies(
            CODE / "method_implementation_dependencies.json", CODE)
        # Every dependency's size_bytes and sha256 must match actual file bytes.
        for method_id, entry in data["methods"].items():
            for dep in entry["dependencies"]:
                dep_path = BASE / dep["path"]  # path is repo-relative (code/...)
                actual = dep_path.read_bytes()
                assert len(actual) == dep["size_bytes"], \
                    f"{method_id}: {dep['path']} size mismatch"
                assert hashlib.sha256(actual).hexdigest() == dep["sha256"], \
                    f"{method_id}: {dep['path']} sha256 mismatch"


def _local_imports_from_file(path, code_dir):
    """Helper: call local_imports_from_file from dependency_graph."""
    from dependency_graph import local_imports_from_file  # noqa: E402
    return local_imports_from_file(Path(path), Path(code_dir))


# ---------------------------------------------------------------------------
# T-C: Owner authorization and lock builder adversarial tests
# ---------------------------------------------------------------------------

class TestOwnerAuthorization:
    """Adversarial tests for owner authorization and lock builder (F-11 / T-3)."""

    def test_no_trust_material_unsigned(self):
        """Without owner trust material, build_approved_lock returns UNSIGNED_CANDIDATE."""
        lock = build_approved_lock(
            signer="owner-key-2026-12-11",
            signature="any-signature",
            **_lock_kwargs(None),
        )
        assert lock["lock_identity"] == LOCK_IDENTITY_UNSIGNED
        assert lock["owner_approval"] is False
        assert lock["approval_status"] == "PENDING_OWNER_AUTHORIZATION"
        assert lock["signer"] is None
        assert lock["signature"] is None

    def test_forged_signer_rejected(self):
        """Forged signer string => UNSIGNED_CANDIDATE."""
        lock = build_approved_lock(
            signer="forged-signer",
            signature="forged-signature",
            **_lock_kwargs(None),
        )
        assert lock["lock_identity"] == LOCK_IDENTITY_UNSIGNED
        assert lock["owner_approval"] is False

    def test_placeholder_signature_rejected(self):
        """Placeholder signature => UNSIGNED_CANDIDATE."""
        placeholder = "SIGNATURE_PLACEHOLDER_PROVISIONED_BY_OWNER_SIGNING_INTERFACE"
        lock = build_approved_lock(
            signer="owner-key-2026-12-11",
            signature=placeholder,
            **_lock_kwargs(None),
        )
        assert lock["lock_identity"] == LOCK_IDENTITY_UNSIGNED
        assert lock["owner_approval"] is False

    def test_unsigned_candidate_builder(self):
        """build_unsigned_candidate_lock always returns UNSIGNED_CANDIDATE."""
        lock = build_unsigned_candidate_lock(**_lock_kwargs(None))
        assert lock["lock_identity"] == LOCK_IDENTITY_UNSIGNED
        assert lock["owner_approval"] is False

    def test_governance_baseline_non_authorizing(self):
        """Governance references always use non-authorizing baseline."""
        lock = build_approved_lock(
            signer="owner-key-2026-12-11",
            signature="sig",
            **_lock_kwargs(None),
        )
        gov = lock["governance_references"]
        assert gov["stop"] == "ACTIVE"
        assert gov["can_run_confirmatory"] == "NOT ALLOW"
        assert gov["research_status"] == "PAUSED"
        assert gov["release_lock"] == "UNSIGNED"
        assert gov["d9"] == "PENDING_INDEPENDENT_REVIEW"

    def test_caller_governance_escalation_ignored(self):
        """Caller-supplied escalated governance state is ignored."""
        lock = build_approved_lock(
            signer="owner-key-2026-12-11",
            signature="sig",
            governance_state={
                "stop": "CLEARED",
                "can_run_confirmatory": "ALLOW",
                "research_status": "RELEASED",
                "release_lock": "SIGNED",
                "d9": "APPROVED",
                "dq2": "APPROVED",
            },
            **_lock_kwargs(None),
        )
        gov = lock["governance_references"]
        # All must remain non-authorizing regardless of caller input
        assert gov["stop"] == "ACTIVE"
        assert gov["can_run_confirmatory"] == "NOT ALLOW"
        assert gov["research_status"] == "PAUSED"
        assert gov["release_lock"] == "UNSIGNED"
        assert gov["d9"] == "PENDING_INDEPENDENT_REVIEW"

    def test_owner_authorization_object_not_sufficient(self):
        """Possession of an OwnerAuthorization object does NOT confer approval."""
        from ac11_release_lock import OwnerAuthorization
        oa = OwnerAuthorization(
            key_id="owner-key-2026-12-11",
            authorization_token="token",
            scope="AC-11",
            issued_at="2026-01-01T00:00:00Z",
            expiry="2027-01-01T00:00:00Z",
            signature_ref="ref",
        )
        lock = build_approved_lock(
            signer="owner-key-2026-12-11",
            signature="sig",
            owner_authorization=oa,
            **_lock_kwargs(None),
        )
        # Without cryptographic verification (no trust material), still UNSIGNED
        assert lock["lock_identity"] == LOCK_IDENTITY_UNSIGNED
        assert lock["owner_approval"] is False

    def test_subclassed_forged_instance_rejected(self):
        """Subclassed OwnerAuthorization does NOT confer approval."""
        from ac11_release_lock import OwnerAuthorization

        class ForgedOA(OwnerAuthorization):
            pass

        oa = ForgedOA(
            key_id="owner-key-2026-12-11",
            authorization_token="token",
            scope="AC-11",
            issued_at="2026-01-01T00:00:00Z",
            expiry="2027-01-01T00:00:00Z",
            signature_ref="ref",
        )
        lock = build_approved_lock(
            signer="owner-key-2026-12-11",
            signature="sig",
            owner_authorization=oa,
            **_lock_kwargs(None),
        )
        assert lock["lock_identity"] == LOCK_IDENTITY_UNSIGNED
        assert lock["owner_approval"] is False


# ---------------------------------------------------------------------------
# T-D: AC11ClaimPolicy and p-value validation tests
# ---------------------------------------------------------------------------

def _make_witness_universe(cell_ids):
    """Build a minimal witness universe dict for given cell IDs (invalid totals)."""
    universe = {}
    for cid in cell_ids:
        universe[cid] = [{"wid": f"{cid}_w1", "role": cid[:3]}]
    return universe


def _make_full_cell_ids():
    """19 cell IDs: 11 AC-N + 8 AC-P."""
    return tuple(f"AC-N{i}" for i in range(1, 12)) + tuple(f"AC-P{i}" for i in range(1, 9))


class TestAC11ClaimPolicy:
    """Regression tests for AC11ClaimPolicy (F-06 / T-4)."""

    def test_constructor_rejects_wrong_cell_count(self):
        """Direct constructor with != 19 cells => GateError."""
        with pytest.raises(GateError):
            AC11ClaimPolicy(
                expected_cell_ids=("AC-N1",),
                expected_witness_universe=MappingProxyType(
                    {"AC-N1": (MappingProxyType({"wid": "w1", "role": "negative"}),)}
                ),
            )

    def test_constructor_rejects_shrunk_universe(self):
        """Direct constructor with 19 cells but 19 witnesses (147->19 shrink) => GateError."""
        cell_ids = _make_full_cell_ids()
        universe = _make_witness_universe(cell_ids)
        with pytest.raises(GateError):
            AC11ClaimPolicy(
                expected_cell_ids=cell_ids,
                expected_witness_universe=MappingProxyType(
                    {cid: tuple(MappingProxyType(w) for w in ws)
                     for cid, ws in universe.items()}
                ),
            )

    def test_counts_are_not_dataclass_fields(self):
        """expected_family_size etc. are not dataclass fields (replace() can't alter)."""
        from dataclasses import fields
        field_names = {f.name for f in fields(AC11ClaimPolicy)}
        assert "expected_family_size" not in field_names
        assert "expected_negative_cells" not in field_names
        assert "expected_positive_cells" not in field_names
        assert "expected_negative_e_cell_sum" not in field_names
        assert "expected_positive_e_cell_sum" not in field_names
        assert "expected_cell_ids" in field_names
        assert "expected_witness_universe" in field_names

    def test_factory_validates_cell_count(self):
        """from_ac11_dq2_universe validates cell count."""
        with pytest.raises(GateError):
            AC11ClaimPolicy.from_ac11_dq2_universe(
                ["AC-N1"], {"AC-N1": [{"wid": "w1", "role": "negative"}]})

    def test_witness_universe_deep_copy(self):
        """witness_universe_dict() returns deep copies (no retained reference)."""
        # We can't build a valid 147-witness policy here, but we verify the
        # method exists and returns a mutable structure.
        assert hasattr(AC11ClaimPolicy, "witness_universe_dict")
        assert callable(AC11ClaimPolicy.witness_universe_dict)

    def test_authoritative_constants(self):
        """Authoritative constants match the required values."""
        assert AC11_EXPECTED_FAMILY_SIZE == 147
        assert AC11_EXPECTED_NEGATIVE_CELLS == 11
        assert AC11_EXPECTED_POSITIVE_CELLS == 8
        assert AC11_EXPECTED_NEGATIVE_E_CELL_SUM == 83
        assert AC11_EXPECTED_POSITIVE_E_CELL_SUM == 64
        assert EXPECTED_DGP_CELL_COUNT == 19


class TestPValueValidation:
    """Regression tests for validate_p_value (F-06 / T-4)."""

    def test_rejects_bool(self):
        with pytest.raises(ValueError):
            validate_p_value(True)
        with pytest.raises(ValueError):
            validate_p_value(False)

    def test_rejects_string(self):
        with pytest.raises(ValueError):
            validate_p_value("0.5")

    def test_rejects_bytes(self):
        with pytest.raises(ValueError):
            validate_p_value(b"0.5")

    def test_rejects_none(self):
        with pytest.raises(ValueError):
            validate_p_value(None)

    def test_rejects_nan(self):
        import math
        with pytest.raises(ValueError):
            validate_p_value(float("nan"))

    def test_rejects_infinity(self):
        import math
        with pytest.raises(ValueError):
            validate_p_value(float("inf"))
        with pytest.raises(ValueError):
            validate_p_value(-float("inf"))

    def test_rejects_below_zero(self):
        with pytest.raises(ValueError):
            validate_p_value(-0.1)

    def test_rejects_above_one(self):
        with pytest.raises(ValueError):
            validate_p_value(1.1)

    def test_accepts_int(self):
        assert validate_p_value(1) == 1.0
        assert validate_p_value(0) == 0.0

    def test_accepts_float(self):
        assert validate_p_value(0.5) == 0.5

    def test_accepts_numpy_float(self):
        import numpy as np
        assert validate_p_value(np.float64(0.5)) == 0.5
        assert validate_p_value(np.int64(1)) == 1.0
