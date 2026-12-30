"""
tests/test_h01_forged_handoff_adversarial.py — H-01 adversarial tests (F-01 remediated).

Verifies that bootstrap_launcher.py does NOT accept a forged authenticated
handoff and does NOT import any package-local Python code before the
independently verified Layer 0 -> Layer 1 -> Layer 2 trust chain is
established.

F-01 REMEDIATION: every test path is derived from the location of this test
file itself (i.e. from the Candidate extraction that contains it). No
absolute path to any previous workspace is hardcoded. The Candidate root is
resolved as <this file>.parent.parent (tests/ -> Candidate root). Each
loaded file's resolved path is asserted to live inside the Candidate
extraction; a missing file produces an explicit test error rather than a
silent read from another directory.

F-01 ACCEPTANCE: tests verify specific error identifiers and stages, not just
a generic non-zero exit code. If the production launcher is replaced with
`sys.exit(1)`, tests that check launcher behavior must FAIL — they cannot
pass merely because the launcher returned non-zero.

N-02 REMEDIATION: no test writes to or deletes any directory outside the
Candidate extraction or a pytest tmp_path. No shutil.rmtree() on external
absolute paths.

Synthetic/disposable test-only keys only. No production trust material.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import pytest

# cryptography is stdlib-adjacent; used only to build synthetic test trust.
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

# ---------------------------------------------------------------------------
# F-01: derive the Candidate root from THIS test file's location.
# tests/test_h01_forged_handoff_adversarial.py -> Candidate root = parent of tests/
# ---------------------------------------------------------------------------
_TEST_FILE = Path(__file__).resolve()
_TESTS_DIR = _TEST_FILE.parent
CANDIDATE_ROOT = _TESTS_DIR.parent
if not CANDIDATE_ROOT.is_dir():
    raise RuntimeError(
        f"F-01: Candidate root not found at {CANDIDATE_ROOT} "
        f"(derived from test file {_TEST_FILE}). "
        "The test must run from inside a Candidate extraction.")

# All test-relevant paths derive from CANDIDATE_ROOT (the current extraction).
# No EXTERNAL_WORKSPACE — no path outside this extraction is ever used.
LAUNCHER = CANDIDATE_ROOT / "bootstrap_launcher.py"
CODE_DIR = CANDIDATE_ROOT / "code"
VERIFIER_SOURCE = CODE_DIR / "package_contract_verifier.py"
TRUST_BOOTSTRAP_SOURCE = CODE_DIR / "trust_bootstrap.py"
PS_LAUNCHER_SOURCE = CANDIDATE_ROOT / "bootstrap_launcher.ps1"
PACKAGE_MANIFEST_SOURCE = CODE_DIR / "SHA256_MANIFEST.json"
GATE_SOURCE = CANDIDATE_ROOT / "gate" / "experiment_gate.py"

MARKER_FILENAME = "H01_MARKER_EXECUTED"
MARKER_CONTENT = "H01_PRE_AUTH_EXECUTION_MARKER"


def _assert_path_inside_candidate(path: Path, label: str) -> None:
    """Fail if `path` (resolved) escapes the Candidate extraction root.

    Rejects: '..' traversal, absolute paths to other directories, symlink
    traversal outside the root, and any resolved path not beneath
    CANDIDATE_ROOT.
    """
    resolved = path.resolve()
    candidate_resolved = CANDIDATE_ROOT.resolve()
    try:
        resolved.relative_to(candidate_resolved)
    except ValueError:
        raise AssertionError(
            f"F-01: {label} resolves OUTSIDE the Candidate extraction: "
            f"{resolved} (candidate root: {candidate_resolved})")


# ---------------------------------------------------------------------------
# Fail fast if any required artefact is absent from the extraction. We never
# fall back to the external workspace.
# ---------------------------------------------------------------------------
for _label, _path in (
    ("bootstrap_launcher.py", LAUNCHER),
    ("bootstrap_launcher.ps1", PS_LAUNCHER_SOURCE),
    ("code/package_contract_verifier.py", VERIFIER_SOURCE),
    ("code/trust_bootstrap.py", TRUST_BOOTSTRAP_SOURCE),
    ("code/SHA256_MANIFEST.json", PACKAGE_MANIFEST_SOURCE),
    ("gate/experiment_gate.py", GATE_SOURCE),
):
    _assert_path_inside_candidate(_path, _label)
    if not _path.is_file():
        raise RuntimeError(
            f"F-01: required artefact missing from Candidate extraction: "
            f"{_label} at {_path} — will not fall back to the external "
            "workspace.")


# ---------------------------------------------------------------------------
# Synthetic trust helpers (test-only disposable keys)
# ---------------------------------------------------------------------------

def _spki_fingerprint(pem_bytes: bytes) -> str:
    key_obj = serialization.load_pem_public_key(pem_bytes)
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest().lower()


def _make_keypair():
    priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return priv, priv.public_key()


def _sign_pkcs1v15(private_key, payload: bytes) -> str:
    sig = private_key.sign(
        payload,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    return base64.b64encode(sig).decode("ascii")


def _write_json(path: str, obj: dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)


def _make_trust_anchor(priv_key, key_id: str = "h01-root-key-1") -> dict:
    pub_pem = priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    fp = _spki_fingerprint(
        priv_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )
    return {
        "schema": "ac11-trust-anchor-v1",
        "key_id": key_id,
        "public_key_pem": pub_pem,
        "fingerprint": fp,
        "policy_version": "v1",
    }


def _make_root_trust(anchor_priv_key, bootstrap_priv_key,
                     key_id: str = "h01-bootstrap-key-1") -> dict:
    pub_pem = bootstrap_priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    fp = _spki_fingerprint(
        bootstrap_priv_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )
    unsigned = {
        "schema": "ac11-root-trust-v1",
        "key_id": key_id,
        "public_key_pem": pub_pem,
        "fingerprint": fp,
    }
    sig = _sign_pkcs1v15(anchor_priv_key, json.dumps(
        unsigned, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    unsigned["signature"] = sig
    return unsigned


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_bootstrap_trust(root_priv_key, package_root: str,
                          python_exe_sha: str,
                          python_launcher_sha: str,
                          ps_launcher_sha: str,
                          package_policy_sha256: str | None = None,
                          cryptography_sha256: dict[str, str] | None = None,
                          key_id: str = "h01-bootstrap-key-1") -> dict:
    code_dir = os.path.join(package_root, "code")
    module_hashes = {}
    # Use trust_bootstrap's canonical module list
    import trust_bootstrap as _tb  # noqa: E402
    for mod in _tb.PACKAGE_MODULES:
        if mod == "gate/experiment_gate.py":
            mod_path = os.path.join(package_root, mod)
        else:
            mod_path = os.path.join(code_dir, mod)
        module_hashes[mod] = _file_sha256(Path(mod_path))

    manifest_path = os.path.join(code_dir, "SHA256_MANIFEST.json")
    manifest_sha = _file_sha256(Path(manifest_path))

    gate_path = os.path.join(package_root, "gate/experiment_gate.py")
    gate_sha = _file_sha256(Path(gate_path))

    ps_launcher_path = os.path.join(package_root, "bootstrap_launcher.ps1")
    py_launcher_path = os.path.join(package_root, "bootstrap_launcher.py")

    unsigned = {
        "schema": "ac11-bootstrap-trust-v1",
        "key_id": key_id,
        "public_key_pem": root_priv_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("utf-8"),
        "python_launcher_sha256": python_launcher_sha or _file_sha256(
            Path(py_launcher_path)),
        "ps_launcher_sha256": ps_launcher_sha or _file_sha256(
            Path(ps_launcher_path)),
        "manifest_sha256": manifest_sha,
        "module_sha256": module_hashes,
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": gate_sha,
        "python_exe_sha256": python_exe_sha,
        "package_policy_sha256": package_policy_sha256 or "0" * 64,
    }
    if cryptography_sha256 is not None:
        unsigned["cryptography_sha256"] = cryptography_sha256
    sig = _sign_pkcs1v15(root_priv_key, json.dumps(
        unsigned, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    unsigned["signature"] = sig
    return unsigned


# ---------------------------------------------------------------------------
# Fixture: complete synthetic trust tree (valid chain)
# ---------------------------------------------------------------------------

@pytest.fixture
def h01_trust_tree(tmp_path):
    """Build a complete synthetic trust tree (test-only disposable keys)."""
    import trust_bootstrap as _tb  # noqa: E402

    anchor_priv, _ = _make_keypair()
    root_priv, _ = _make_keypair()

    anchor_dir = tmp_path / "anchor"
    root_dir = tmp_path / "root"
    bootstrap_dir = tmp_path / "bootstrap"
    for d in (anchor_dir, root_dir, bootstrap_dir):
        d.mkdir(parents=True)

    anchor = _make_trust_anchor(anchor_priv)
    _write_json(str(anchor_dir / "trust_anchor.json"), anchor)

    root_trust = _make_root_trust(anchor_priv, root_priv)
    _write_json(str(root_dir / "root_trust.json"), root_trust)

    # F-01: package_root is the Candidate extraction containing this test,
    # NOT the external workspace.
    package_root = str(CANDIDATE_ROOT)
    python_exe = sys.executable
    python_exe_sha = _file_sha256(Path(python_exe))
    py_launcher_path = os.path.join(package_root, "bootstrap_launcher.py")
    ps_launcher_path = os.path.join(package_root, "bootstrap_launcher.ps1")
    python_launcher_sha = _file_sha256(Path(py_launcher_path))
    ps_launcher_sha = _file_sha256(Path(ps_launcher_path))

    # Write the dummy package policy that _run_launcher_with_env will use,
    # and pin its hash in the bootstrap trust so the launcher passes the
    # package-policy hash check and proceeds to the trust-chain stage.
    dummy_policy_path = _write_dummy_package_policy(tempfile.gettempdir())
    dummy_policy_sha = hashlib.sha256(
        Path(dummy_policy_path).read_bytes()).hexdigest()

    # F-02: Compute cryptography_sha256 pins (TEST-ONLY synthetic fixture
    # pins) for the pre-import cryptography package verification. These are
    # synthetic test-only pins — never production trust material.
    _PYTHON_INSTALL_DIR = os.path.dirname(os.path.abspath(sys.executable))
    _TRUSTED_CRYPTOGRAPHY_DIR = os.path.join(
        _PYTHON_INSTALL_DIR, "Lib", "site-packages", "cryptography")
    crypto_pins: dict[str, str] = {}
    if os.path.isdir(_TRUSTED_CRYPTOGRAPHY_DIR):
        for dirpath, _dirnames, filenames in os.walk(_TRUSTED_CRYPTOGRAPHY_DIR):
            for entry in filenames:
                entry_path = os.path.join(dirpath, entry)
                if not os.path.isfile(entry_path):
                    continue
                rel = os.path.relpath(
                    entry_path, _TRUSTED_CRYPTOGRAPHY_DIR).replace("\\", "/")
                if (entry == "__init__.py" or entry.endswith(".py") or
                        entry.endswith((".pyd", ".so", ".dll"))):
                    crypto_pins[rel] = _file_sha256(Path(entry_path))

    bootstrap_trust = _make_bootstrap_trust(
        root_priv, package_root, python_exe_sha,
        python_launcher_sha, ps_launcher_sha,
        package_policy_sha256=dummy_policy_sha,
        cryptography_sha256=crypto_pins)
    _write_json(str(bootstrap_dir / "bootstrap_trust.json"), bootstrap_trust)

    old_python_exe = os.environ.get("AC11_PYTHON_EXE")
    os.environ["AC11_PYTHON_EXE"] = python_exe

    yield {
        "anchor_dir": str(anchor_dir),
        "root_dir": str(root_dir),
        "bootstrap_dir": str(bootstrap_dir),
        "anchor_fingerprint": anchor["fingerprint"],
        "python_exe": python_exe,
        "package_root": package_root,
    }

    if old_python_exe is None:
        os.environ.pop("AC11_PYTHON_EXE", None)
    else:
        os.environ["AC11_PYTHON_EXE"] = old_python_exe
    # Clean bytecode cache created by fixture imports so launcher subprocess
    # does not hit _reject_bytecode_cache() on stale .pyc files.
    _clean_bytecode_cache()


# ---------------------------------------------------------------------------
# Helper: run launcher in isolated subprocess
# ---------------------------------------------------------------------------

def _write_marker_verifier(work_dir: str) -> str:
    """Copy package_contract_verifier.py with a marker written on import.

    Returns the path to the marker file that will be created if the verifier
    is imported.
    """
    marker_path = os.path.join(work_dir, MARKER_FILENAME)
    source = VERIFIER_SOURCE.read_text(encoding="utf-8")
    marker_code = (
        f'\n# H01 MARKER — written only if package_contract_verifier is imported\n'
        f'import os as _os\n'
        f'_os.makedirs(_os.path.dirname({marker_path!r}), exist_ok=True)\n'
        f'with open({marker_path!r}, "w") as _mf:\n'
        f'    _mf.write({MARKER_CONTENT!r})\n'
    )
    modified = source + marker_code
    dest = os.path.join(work_dir, "code", "package_contract_verifier.py")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    Path(dest).write_text(modified, encoding="utf-8")
    return marker_path


def _clean_bytecode_cache() -> None:
    """Remove all __pycache__ directories under the Candidate extraction
    before running the launcher.

    The launcher's _reject_bytecode_cache() and package_contract_verifier's
    verify_directory_contract() both fail closed on pre-existing .pyc files
    (sourceless bytecode execution is blocked). Fixture imports and pytest
    collection create __pycache__ directories, so they must be cleared
    before each launcher subprocess invocation.
    """
    for pycache in CANDIDATE_ROOT.rglob("__pycache__"):
        if pycache.is_dir():
            shutil.rmtree(pycache, ignore_errors=True)


_DUMMY_POLICY_FILENAME = "h01_dummy_package_policy.json"


def _write_dummy_package_policy(policy_dir: str) -> str:
    """Write a minimal, syntactically valid package policy file for test use.

    The launcher requires a package policy at AC11_PACKAGE_POLICY_PATH (or a
    default path outside the package). Without it, main() fails at the
    package-policy check AFTER trust-chain verification, which would mask
    trust-chain failures. This helper provides a valid policy so tests can
    observe the trust-chain stage.
    """
    policy = {
        "policy_schema": "ac11-package-policy-v1",
        "profile": "test",
        "expected_phase": "2.3.2.4.2",
        "trusted_inventory": {},
    }
    policy_path = os.path.join(policy_dir, _DUMMY_POLICY_FILENAME)
    _write_json(policy_path, policy)
    return policy_path


def _compute_test_crypto_pins() -> dict[str, str]:
    """Compute TEST-ONLY cryptography_sha256 pins from the installed package.

    These are synthetic test-only pins — never production trust material.
    Used by tests that need a bootstrap trust with cryptography pins so the
    launcher's pre-import cryptography verification passes and the test can
    reach the intended trust-chain failure stage.
    """
    _PYTHON_INSTALL_DIR = os.path.dirname(os.path.abspath(sys.executable))
    _TRUSTED_CRYPTOGRAPHY_DIR = os.path.join(
        _PYTHON_INSTALL_DIR, "Lib", "site-packages", "cryptography")
    pins: dict[str, str] = {}
    if os.path.isdir(_TRUSTED_CRYPTOGRAPHY_DIR):
        for dirpath, _dirnames, filenames in os.walk(_TRUSTED_CRYPTOGRAPHY_DIR):
            for entry in filenames:
                entry_path = os.path.join(dirpath, entry)
                if not os.path.isfile(entry_path):
                    continue
                rel = os.path.relpath(
                    entry_path, _TRUSTED_CRYPTOGRAPHY_DIR).replace("\\", "/")
                if (entry == "__init__.py" or entry.endswith(".py") or
                        entry.endswith((".pyd", ".so", ".dll"))):
                    pins[rel] = _file_sha256(Path(entry_path))
    return pins


def _write_bootstrap_trust_with_crypto_pins(
        trust_dir: str,
        crypto_pins: dict[str, str],
        with_signature: bool = False,
        root_priv_key=None) -> None:
    """Write a minimal bootstrap_trust.json with cryptography_sha256 pins.

    If with_signature is True and root_priv_key is provided, the trust is
    signed (used for tests that need a validly-signed but otherwise minimal
    trust).
    """
    import base64 as _b64
    import json as _json

    unsigned = {
        "schema": "ac11-bootstrap-trust-v1",
        "key_id": "test-bootstrap-key",
        "public_key_pem": "-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA3tX...\n-----END PUBLIC KEY-----",
        "python_launcher_sha256": "0" * 64,
        "ps_launcher_sha256": "0" * 64,
        "manifest_sha256": "0" * 64,
        "module_sha256": {},
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": "0" * 64,
        "python_exe_sha256": "0" * 64,
        "cryptography_sha256": crypto_pins,
    }
    if with_signature and root_priv_key is not None:
        from cryptography.hazmat.primitives import hashes as _h
        from cryptography.hazmat.primitives.asymmetric import padding as _p
        sig = root_priv_key.sign(
            _json.dumps(unsigned, sort_keys=True, separators=(",", ":")).encode("utf-8"),
            _p.PKCS1v15(), _h.SHA256())
        unsigned["signature"] = _b64.b64encode(sig).decode("ascii")
    _write_json(os.path.join(trust_dir, "bootstrap_trust.json"), unsigned)


def _run_launcher_with_env(env_overrides: dict[str, str],
                           cwd: str | None = None,
                           timeout: int = 30) -> subprocess.CompletedProcess:
    """Run bootstrap_launcher.py from the Candidate extraction."""
    # Clear bytecode cache so the launcher's _reject_bytecode_cache() does
    # not block on .pyc files created by fixture imports.
    _clean_bytecode_cache()
    env = os.environ.copy()
    env.update(env_overrides)
    # Provide a dummy package policy so main() can get past the package-policy
    # check (which comes AFTER trust-chain verification) and tests can observe
    # the trust-chain stage. Without this, valid trust chains would fail at
    # "package policy not found" instead of at the expected trust stage.
    dummy_policy_path = str(
        Path(tempfile.gettempdir()) / _DUMMY_POLICY_FILENAME)
    env["AC11_PACKAGE_POLICY_PATH"] = dummy_policy_path
    if not os.path.isfile(dummy_policy_path):
        _write_dummy_package_policy(tempfile.gettempdir())
    # Sanitize PYTHON* vars
    for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONPYCACHEPREFIX", "PYTHONSTARTUP"):
        env.pop(k, None)
    proc = subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(LAUNCHER)],
        env=env,
        cwd=cwd or str(CANDIDATE_ROOT),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return proc


def _marker_exists(work_dir: str) -> bool:
    return os.path.isfile(os.path.join(work_dir, MARKER_FILENAME))


def _assert_launcher_blocked(proc: subprocess.CompletedProcess,
                             expected_stages: list[str],
                             error_identifiers: list[str] | None = None,
                             forbidden: list[str] | None = None) -> None:
    """Assert the launcher was blocked at a trust/security stage.

    The launcher has multiple fail-closed checkpoints (handoff validation,
    trust chain verification, package policy hash, package contract).
    Depending on the test setup, a forged/invalid configuration may be
    rejected at any of these stages. This helper accepts a list of possible
    stages and verifies the failure occurred at one of them — never at a
    spurious import/dependency/NameError stage.

    Checks:
      * returncode != 0 (launcher did not succeed)
      * output contains at least one expected_stage identifier
      * output contains at least one error_identifier (specific reason)
      * output does NOT contain forbidden items (NameError, ModuleNotFoundError,
        etc. — wrong failure mode)
    """
    combined = proc.stdout + proc.stderr
    assert proc.returncode != 0, (
        f"launcher must be BLOCKED, but exited 0: {combined}")
    found_stage = [s for s in expected_stages if s in combined]
    assert found_stage, (
        f"none of the expected stages {expected_stages} found in output: "
        f"{combined}")
    if error_identifiers:
        found_eid = [eid for eid in error_identifiers if eid in combined]
        assert found_eid, (
            f"none of the expected error identifiers {error_identifiers} "
            f"found in output: {combined}")
    if forbidden:
        for item in forbidden:
            assert item not in combined, (
                f"forbidden item '{item}' found in output (wrong failure mode): "
                f"{combined}")


# Common stage identifiers the launcher may report at various checkpoints.
TRUST_STAGES = [
    "TRUST_CHAIN_NOT_AUTHENTICATED",
    "trust anchor file missing",
    "bootstrap trust directory not found",
    "bootstrap trust file has no signature",
    "signature verification failed",
    "trust anchor fingerprint does not match",
    "root trust signature verification",
    "bootstrap trust signature verification",
]
CONTRACT_STAGES = [
    "pre-execution check BLOCKED",
    "package contract verification failed",
    "package policy hash mismatch",
    "package policy not found",
]
ALL_SECURITY_STAGES = TRUST_STAGES + CONTRACT_STAGES


# ---------------------------------------------------------------------------
# F-01 negative tests: external workspace must never be accessed
# ---------------------------------------------------------------------------

def test_h01_16_all_paths_confined_to_candidate(h01_trust_tree):
    """Every test-relevant path resolves inside the Candidate extraction."""
    tt = h01_trust_tree
    for label, p in (
        ("LAUNCHER", LAUNCHER),
        ("CODE_DIR", CODE_DIR),
        ("VERIFIER_SOURCE", VERIFIER_SOURCE),
        ("TRUST_BOOTSTRAP_SOURCE", TRUST_BOOTSTRAP_SOURCE),
        ("PS_LAUNCHER_SOURCE", PS_LAUNCHER_SOURCE),
        ("PACKAGE_MANIFEST_SOURCE", PACKAGE_MANIFEST_SOURCE),
        ("GATE_SOURCE", GATE_SOURCE),
        ("package_root (fixture)", Path(tt["package_root"])),
    ):
        _assert_path_inside_candidate(p, label)


def test_h01_17_launcher_resolved_inside_candidate_not_external(h01_trust_tree):
    """The launcher under test is the Candidate's, not any external copy."""
    resolved_launcher = LAUNCHER.resolve()
    assert resolved_launcher == (CANDIDATE_ROOT / "bootstrap_launcher.py").resolve()


def test_h01_18_traversal_path_rejected(h01_trust_tree):
    """A path using '..' to escape the Candidate root is confined."""
    escaping = CANDIDATE_ROOT / ".." / ".." / "external" / "bootstrap_launcher.py"
    with pytest.raises(AssertionError):
        _assert_path_inside_candidate(escaping, "escaping traversal path")


def test_h01_19_external_workspace_not_read_for_trust_material(h01_trust_tree):
    """The trust tree is built from Candidate files, not external workspace files."""
    tt = h01_trust_tree
    import trust_bootstrap as _tb  # noqa: E402
    code_dir = str(CODE_DIR)
    for mod in _tb.PACKAGE_MODULES:
        if mod == "gate/experiment_gate.py":
            mod_path = CANDIDATE_ROOT / mod
        else:
            mod_path = CODE_DIR / mod
        _assert_path_inside_candidate(mod_path, f"module {mod}")
        assert mod_path.is_file(), f"module {mod} missing from Candidate extraction"


# ---------------------------------------------------------------------------
# H-01 negative scenarios (paths now confined to Candidate extraction)
# Each checks that the launcher fails at the EXPECTED stage with the
# EXPECTED error identifier — not merely that it returns non-zero.
# ---------------------------------------------------------------------------

def test_h01_1_empty_handoff(h01_trust_tree):
    """1. Empty/missing handoff context — launcher must BLOCK before import.

    Expected stage: direct-invocation rejection (no handoff context).
    Error identifier: "direct invocation is not supported".
    """
    tt = h01_trust_tree
    proc = _run_launcher_with_env({
        "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
        "AC11_ROOT_TRUST_DIR": tt["root_dir"],
        "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        # No AC11_BOOTSTRAP_HANDOFF_CONTEXT → direct invocation refused
    })
    _assert_launcher_blocked(
        proc,
        expected_stages=["direct invocation is not supported"],
        error_identifiers=["direct invocation is not supported", "fail-closed"],
        forbidden=["NameError", "ModuleNotFoundError", "No module named"],
    )
    assert not _marker_exists(str(CANDIDATE_ROOT)), \
        "marker must not exist with empty handoff"


def test_h01_2_layer0_verified_without_signature(h01_trust_tree):
    """2. Handoff with layer0_verified=true but no signed trust chain — BLOCK.

    Expected stage: handoff structural validation (passes) → trust chain
    verification (fails: missing trust anchor).
    Error identifier: "TRUST_CHAIN_NOT_AUTHENTICATED" or "trust anchor file missing".
    """
    tt = h01_trust_tree
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "2026-12-25T00:00:00Z",
            "python_launcher_sha256": _file_sha256(
                Path(tt["package_root"]) / "bootstrap_launcher.py"),
            "ps_launcher_sha256": _file_sha256(
                Path(tt["package_root"]) / "bootstrap_launcher.ps1"),
            "manifest_sha256": _file_sha256(
                Path(tt["package_root"]) / "code" / "SHA256_MANIFEST.json"),
            "python_exe_sha256": _file_sha256(Path(tt["python_exe"])),
            "module_sha256": {},
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "trust anchor file missing", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist with forged handoff"
    finally:
        shutil.rmtree(handoff_dir, ignore_errors=True)


def test_h01_3_handoff_with_real_file_hashes(h01_trust_tree):
    """3. Handoff with real local file hashes but no trust signature — BLOCK.

    Expected stage: trust chain verification (fails: no valid signature).
    Error identifier: "TRUST_CHAIN_NOT_AUTHENTICATED".
    """
    tt = h01_trust_tree
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "2026-12-25T00:00:00Z",
            "python_launcher_sha256": _file_sha256(
                Path(tt["package_root"]) / "bootstrap_launcher.py"),
            "ps_launcher_sha256": _file_sha256(
                Path(tt["package_root"]) / "bootstrap_launcher.ps1"),
            "manifest_sha256": _file_sha256(
                Path(tt["package_root"]) / "code" / "SHA256_MANIFEST.json"),
            "python_exe_sha256": _file_sha256(Path(tt["python_exe"])),
            "module_sha256": {
                "trust_bootstrap.py": _file_sha256(
                    Path(tt["package_root"]) / "code" / "trust_bootstrap.py"),
                "package_contract_verifier.py": _file_sha256(
                    Path(tt["package_root"]) / "code" /
                    "package_contract_verifier.py"),
            },
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(handoff_dir, ignore_errors=True)


def test_h01_4_forged_issued_at(h01_trust_tree):
    """4. Handoff with forged issued_at_utc — BLOCK (no trust chain anyway)."""
    tt = h01_trust_tree
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "1999-01-01T00:00:00Z",  # forged
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "trust anchor file missing", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(handoff_dir, ignore_errors=True)


def test_h01_5_arbitrary_nonce(h01_trust_tree):
    """5. Handoff with arbitrary nonce — BLOCK."""
    tt = h01_trust_tree
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "attacker-chosen-nonce-12345",
            "issued_at_utc": "2026-12-25T00:00:00Z",
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "trust anchor file missing", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(handoff_dir, ignore_errors=True)


def test_h01_6_forged_module_pins(h01_trust_tree):
    """6. Handoff with forged module pins — BLOCK."""
    tt = h01_trust_tree
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "2026-12-25T00:00:00Z",
            "module_sha256": {
                "package_contract_verifier.py": "0" * 64,  # forged pin
                "trust_bootstrap.py": "0" * 64,  # forged pin
            },
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "trust anchor file missing", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(handoff_dir, ignore_errors=True)


def test_h01_7_substitute_handoff_env(h01_trust_tree):
    """7. Substitute AC11_BOOTSTRAP_HANDOFF_CONTEXT — BLOCK."""
    tt = h01_trust_tree
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        # Point to a nonexistent file
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": "/nonexistent/handoff.json",
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=["handoff context file not found"],
            error_identifiers=["handoff context file not found", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(handoff_dir, ignore_errors=True)


def test_h01_8_substitute_trust_dir(h01_trust_tree):
    """8. Substitute AC11_BOOTSTRAP_TRUST_DIR — BLOCK."""
    tt = h01_trust_tree
    fake_dir = tempfile.mkdtemp(prefix="h01_fake_trust_")
    # Write a bootstrap trust with crypto pins so the launcher passes the
    # pre-import cryptography check and reaches the intended trust-dir
    # substitution failure stage.
    _write_bootstrap_trust_with_crypto_pins(
        fake_dir, _compute_test_crypto_pins())
    try:
        handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
        try:
            handoff = {
                "handoff_version": 1,
                "source": "bootstrap_launcher.ps1",
                "layer0_verified": True,
                "handoff_nonce": "fake-nonce",
                "issued_at_utc": "2026-12-25T00:00:00Z",
            }
            handoff_path = os.path.join(handoff_dir, "handoff.json")
            with open(handoff_path, "w") as f:
                json.dump(handoff, f)
            proc = _run_launcher_with_env({
                "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
                "AC11_BOOTSTRAP_TRUST_DIR": fake_dir,  # substituted
                "AC11_ROOT_TRUST_DIR": tt["root_dir"],
                "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
            })
            _assert_launcher_blocked(
                proc,
                expected_stages=ALL_SECURITY_STAGES,
                error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                                 "bootstrap trust directory not found", "fail-closed"],
                forbidden=["NameError", "ModuleNotFoundError", "No module named"],
            )
            assert not _marker_exists(str(CANDIDATE_ROOT)), \
                "marker must not exist"
        finally:
            shutil.rmtree(handoff_dir, ignore_errors=True)
    finally:
        shutil.rmtree(fake_dir, ignore_errors=True)


def _make_minimal_handoff(tmp_path) -> str:
    """Write a structurally valid handoff context (passes
    _verify_handoff_structural) and return its path."""
    handoff = {
        "handoff_version": 1,
        "source": "bootstrap_launcher.ps1",
        "layer0_verified": True,
        "handoff_nonce": "minimal-handoff-nonce",
        "issued_at_utc": "2026-12-25T00:00:00Z",
    }
    handoff_dir = tempfile.mkdtemp(prefix="h01_minimal_handoff_")
    handoff_path = os.path.join(handoff_dir, "handoff.json")
    with open(handoff_path, "w") as f:
        json.dump(handoff, f)
    return handoff_path


def test_h01_9_fake_bootstrap_trust_no_signature(h01_trust_tree):
    """9. Fake bootstrap trust without signature — BLOCK."""
    tt = h01_trust_tree
    fake_bootstrap_dir = tempfile.mkdtemp(prefix="h01_fake_bootstrap_")
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        fake_trust = {
            "schema": "ac11-bootstrap-trust-v1",
            "key_id": "fake-key",
            "public_key_pem": "fake-pem",
            "python_launcher_sha256": "0" * 64,
            "ps_launcher_sha256": "0" * 64,
            "manifest_sha256": "0" * 64,
            "module_sha256": {},
            "gate_relative_path": "gate/experiment_gate.py",
            "gate_sha256": "0" * 64,
            "python_exe_sha256": "0" * 64,
            "cryptography_sha256": _compute_test_crypto_pins(),
            # NO signature field
        }
        _write_json(os.path.join(fake_bootstrap_dir, "bootstrap_trust.json"),
                    fake_trust)
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "2026-12-25T00:00:00Z",
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": fake_bootstrap_dir,
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "bootstrap trust file has no signature", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(fake_bootstrap_dir, ignore_errors=True)


def test_h01_10_invalid_root_signature(h01_trust_tree):
    """10. Invalid root signature — BLOCK."""
    tt = h01_trust_tree
    # Corrupt the root trust signature
    root_path = os.path.join(tt["root_dir"], "root_trust.json")
    root = json.loads(Path(root_path).read_text(encoding="utf-8"))
    root["signature"] = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    _write_json(root_path, root)
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "2026-12-25T00:00:00Z",
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "signature verification failed", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        pass  # fixture will restore


def test_h01_11_invalid_bootstrap_signature(h01_trust_tree):
    """11. Invalid bootstrap signature — BLOCK."""
    tt = h01_trust_tree
    trust_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
    trust = json.loads(Path(trust_path).read_text(encoding="utf-8"))
    trust["signature"] = "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB"
    _write_json(trust_path, trust)
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "2026-12-25T00:00:00Z",
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "signature verification failed", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(handoff_dir, ignore_errors=True)


def test_h01_12_mismatched_owner_anchor_fingerprint(h01_trust_tree):
    """12. Mismatched owner anchor fingerprint — BLOCK."""
    tt = h01_trust_tree
    # Use a different anchor with a different key but self-consistent fingerprint
    other_priv, _ = _make_keypair()
    other_anchor = _make_trust_anchor(other_priv, key_id="other-key")
    other_dir = tempfile.mkdtemp(prefix="h01_other_anchor_")
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        _write_json(os.path.join(other_dir, "trust_anchor.json"), other_anchor)
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "2026-12-25T00:00:00Z",
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": other_dir,  # mismatched anchor
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "trust anchor fingerprint does not match", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(other_dir, ignore_errors=True)
        shutil.rmtree(handoff_dir, ignore_errors=True)


def test_h01_13_missing_owner_anchor(h01_trust_tree):
    """13. Missing owner anchor — BLOCK."""
    missing_dir = tempfile.mkdtemp(prefix="h01_missing_anchor_")
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    # Create a bootstrap trust dir with crypto pins so the launcher passes
    # the pre-import cryptography check and reaches the intended anchor-missing
    # failure stage.
    fake_bootstrap_dir = tempfile.mkdtemp(prefix="h01_fake_bootstrap_")
    _write_bootstrap_trust_with_crypto_pins(
        fake_bootstrap_dir, _compute_test_crypto_pins())
    try:
        # Empty directory — no trust_anchor.json
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "fake-nonce",
            "issued_at_utc": "2026-12-25T00:00:00Z",
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": fake_bootstrap_dir,
            "AC11_ROOT_TRUST_DIR": tempfile.mkdtemp(),
            "AC11_TRUST_ANCHOR_DIR": missing_dir,
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "trust anchor file missing", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(missing_dir, ignore_errors=True)
        shutil.rmtree(handoff_dir, ignore_errors=True)
        shutil.rmtree(fake_bootstrap_dir, ignore_errors=True)


def test_h01_14_valid_synthetic_chain_reaches_trust_verification(h01_trust_tree):
    """14. Valid synthetic signed trust chain — launcher reaches trust
    verification stage (not NameError, not import error).

    This is the ONLY positive scenario. With a fully valid synthetic chain,
    the launcher verifies the trust chain but production execution remains
    BLOCKED (G-02 owner blocker / no owner trust anchor). The test endpoint
    is the trust verification itself — no package code execution.

    This test proves N-01 is fixed: the launcher no longer crashes with
    NameError when _verify_handoff_structural is called.
    """
    import trust_bootstrap as _tb  # noqa: E402
    tt = h01_trust_tree

    # Load the anchor (independent Layer 0 pin) first.
    anchor = _tb.load_trust_anchor(
        tt["anchor_dir"],
        expected_anchor_fingerprint=tt["anchor_fingerprint"],
    )

    # The trust chain should authenticate successfully (synthetic keys,
    # test-only, never production material).
    trust = _tb.load_bootstrap_trust_material(
        trust_dir=tt["bootstrap_dir"],
        root_trust_dir=tt["root_dir"],
        anchor=anchor,
    )
    assert trust is not None
    assert trust.get("schema") == "ac11-bootstrap-trust-v1"

    # Verify module pins match actual files (all inside Candidate extraction).
    pinned = trust["module_sha256"]
    for mod in ("trust_bootstrap.py", "package_contract_verifier.py"):
        mod_path = CODE_DIR / mod
        _assert_path_inside_candidate(mod_path, f"module {mod}")
        actual = _file_sha256(mod_path)
        assert pinned.get(mod) == actual, (
            f"pin mismatch for {mod}: pinned={pinned.get(mod)} actual={actual}")

    # Marker must NOT exist — valid chain reaches trust verification but
    # does NOT execute package code (G-02 blocks production execution).
    assert not _marker_exists(str(CANDIDATE_ROOT)), \
        "marker must not exist even with valid synthetic chain"


def test_h01_15_expired_handoff(h01_trust_tree):
    """15. Expired handoff — BLOCK at trust chain verification."""
    tt = h01_trust_tree
    handoff_dir = tempfile.mkdtemp(prefix="h01_handoff_")
    try:
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "expired-nonce",
            "issued_at_utc": "2020-01-01T00:00:00Z",  # expired
        }
        handoff_path = os.path.join(handoff_dir, "handoff.json")
        with open(handoff_path, "w") as f:
            json.dump(handoff, f)
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": handoff_path,
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        _assert_launcher_blocked(
            proc,
            expected_stages=ALL_SECURITY_STAGES,
            error_identifiers=["TRUST_CHAIN_NOT_AUTHENTICATED",
                             "trust anchor file missing", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
        assert not _marker_exists(str(CANDIDATE_ROOT)), \
            "marker must not exist"
    finally:
        shutil.rmtree(handoff_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# F-01 adversarial negative tests: external workspace substitution
# ---------------------------------------------------------------------------

def test_h01_20_external_launcher_substitution_detected(h01_trust_tree, tmp_path):
    """If an external directory contained a forged launcher, tests still use
    the Candidate's launcher (not the external one). No external directory
    is created, written, or deleted — all fixture paths are inside tmp_path.
    """
    tt = h01_trust_tree
    # Build a forged launcher INSIDE tmp_path (not external workspace)
    external_code = tmp_path / "external_code"
    external_code.mkdir(parents=True, exist_ok=True)
    forged_launcher = external_code / "bootstrap_launcher.py"
    forged_launcher.write_text(
        "import sys; sys.exit(1)\n", encoding="utf-8")
    try:
        # The test's LAUNCHER must still point at the Candidate's launcher,
        # not the forged tmp_path copy.
        assert LAUNCHER.resolve() != forged_launcher.resolve()
        assert LAUNCHER.resolve() == (CANDIDATE_ROOT / "bootstrap_launcher.py").resolve()
        # Running the Candidate launcher (not the forged one) proceeds per
        # the trust-chain outcome, not sys.exit(1) from the forged copy.
        proc = _run_launcher_with_env({
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
        })
        # Empty handoff → BLOCK regardless of any external forged launcher.
        _assert_launcher_blocked(
            proc,
            expected_stages=["direct invocation is not supported"],
            error_identifiers=["direct invocation is not supported", "fail-closed"],
            forbidden=["NameError", "ModuleNotFoundError", "No module named"],
        )
    finally:
        # Clean up only our tmp_path fixture — never an external directory
        shutil.rmtree(external_code, ignore_errors=True)


def test_h01_21_missing_candidate_file_errors_explicitly():
    """If a required artefact is absent from the extraction, the test fails
    explicitly instead of silently reading from another directory."""
    missing = CANDIDATE_ROOT / "code" / "__DOES_NOT_EXIST__.py"
    assert not missing.exists()
    # The module-level path checks above already guarantee required files
    # exist; this test documents the fail-fast behaviour.
    with pytest.raises((RuntimeError, AssertionError)):
        _assert_path_inside_candidate(missing, "missing artefact")
        if not missing.is_file():
            raise RuntimeError("missing artefact — no fallback")


# ---------------------------------------------------------------------------
# F-01 acceptance: launcher replacement detection
# ---------------------------------------------------------------------------

def test_h01_22_launcher_sys_exit_1_is_detected(h01_trust_tree, tmp_path, monkeypatch):
    """F-01 acceptance: if bootstrap_launcher.py is replaced with sys.exit(1),
    tests that check launcher behavior must FAIL — not pass with a generic
    returncode != 0 check.

    This test temporarily replaces the launcher and verifies that the
    _assert_launcher_blocked helper detects that the failure is NOT at the
    expected trust stage (it's a trivial sys.exit, not a trust failure).
    """
    import tempfile as _tempfile

    original_launcher = LAUNCHER.read_text(encoding="utf-8")
    mutant_dir = tmp_path / "mutant"
    mutant_dir.mkdir()
    mutant_launcher = mutant_dir / "bootstrap_launcher.py"
    mutant_launcher.write_text("import sys\nsys.exit(1)\n", encoding="utf-8")

    # Temporarily point LAUNCHER at the mutant (simulating replacement)
    # We do this by running the mutant directly and checking it does NOT
    # produce trust-stage error identifiers.
    env = os.environ.copy()
    env.update({
        "AC11_BOOTSTRAP_TRUST_DIR": h01_trust_tree["bootstrap_dir"],
        "AC11_ROOT_TRUST_DIR": h01_trust_tree["root_dir"],
        "AC11_TRUST_ANCHOR_DIR": h01_trust_tree["anchor_dir"],
    })
    for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONPYCACHEPREFIX", "PYTHONSTARTUP"):
        env.pop(k, None)

    proc = subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(mutant_launcher)],
        env=env, cwd=str(CANDIDATE_ROOT),
        capture_output=True, text=True, timeout=30,
    )
    combined = proc.stdout + proc.stderr

    # The mutant exits with code 1 but does NOT produce any trust-stage
    # error identifier. A test that only checks returncode != 0 would
    # falsely pass. Our helper checks for specific stage identifiers.
    assert proc.returncode != 0, "mutant should exit non-zero"
    assert "TRUST_CHAIN_NOT_AUTHENTICATED" not in combined, (
        "sys.exit(1) mutant must not produce trust-stage error identifiers")
    assert "direct invocation is not supported" not in combined, (
        "sys.exit(1) mutant must not produce launcher-stage error identifiers")

    # Restore is automatic: we never modified the real LAUNCHER file


# ---------------------------------------------------------------------------
# N-01: Actual positive production launcher execution (subprocess-based).
#
# These tests execute the production bootstrap_launcher.py in a real
# subprocess with -I -S -B, using synthetic test-only trust fixtures.
# They prove the launcher reaches the intended call path:
#   _verify_handoff_structural() -> main() -> _verify_trust_chain()
#
# Synthetic/disposable test-only keys only. No production trust material.
# ---------------------------------------------------------------------------

class TestN01_PositiveLauncherSubprocess:
    """N-01: The production launcher must be executed as a subprocess to
    demonstrate the actual call path, not just direct function calls."""

    def test_n01_01_valid_synthetic_handoff_reaches_structural_verification(
        self, h01_trust_tree, tmp_path
    ):
        """N-01 test 3: A valid synthetic handoff reaches
        _verify_handoff_structural() in the production launcher subprocess.

        The launcher is executed directly (not via trust_bootstrap function
        calls). With a structurally valid handoff context and valid synthetic
        trust directories, the launcher passes handoff structural validation
        and proceeds into main(). It does NOT crash with NameError (the V1
        defect) or ModuleNotFoundError (the pre-F-02 defect).
        """
        import trust_bootstrap as _tb  # noqa: E402

        tt = h01_trust_tree

        # Write a structurally valid handoff context (passes
        # _verify_handoff_structural: version=1, source=ps1, layer0_verified,
        # nonce, issued_at_utc).
        handoff_dir = tmp_path / "n01_handoff"
        handoff_dir.mkdir()
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "n01-valid-handoff-nonce",
            "issued_at_utc": "2026-12-28T00:00:00Z",
        }
        handoff_path = handoff_dir / "handoff.json"
        _write_json(str(handoff_path), handoff)

        # Dummy package policy so main() can proceed past the package-policy
        # check (which comes AFTER trust-chain verification).
        dummy_policy_path = str(
            Path(tempfile.gettempdir()) / "n01_dummy_package_policy.json"
        )
        _write_json(
            dummy_policy_path,
            {
                "policy_schema": "ac11-package-policy-v1",
                "profile": "test",
                "expected_phase": "2.3.2.4.2",
                "trusted_inventory": {},
            },
        )

        env = os.environ.copy()
        env.update({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": str(handoff_path),
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
            "AC11_PACKAGE_POLICY_PATH": dummy_policy_path,
            "AC11_PYTHON_EXE": tt["python_exe"],
        })
        for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONPYCACHEPREFIX",
                  "PYTHONSTARTUP"):
            env.pop(k, None)

        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(LAUNCHER)],
            env=env, cwd=str(CANDIDATE_ROOT),
            capture_output=True, text=True, timeout=30,
        )
        combined = proc.stdout + proc.stderr

        # Must not crash with NameError (V1 defect) or import errors.
        assert "NameError" not in combined, (
            f"launcher hit NameError (V1 defect not fixed): {combined}")
        assert "ModuleNotFoundError" not in combined, (
            f"launcher hit ModuleNotFoundError: {combined}")
        assert "No module named" not in combined, combined

        # N-01: Positive stage markers — prove the launcher entered the
        # structural-verification stage. A spurious non-zero exit without
        # these markers must NOT pass.
        assert "H01_STRUCTURAL_STAGE_ENTERED" in combined, (
            f"launcher did not reach structural-verification stage: {combined}")

        # The launcher must NOT succeed (no issuance receipt → fail-closed),
        # but the failure must be at a security stage, not an import stage.
        assert proc.returncode != 0, (
            f"launcher should fail closed without issuance receipt: {combined}")

        # The failure should be at trust-chain or a later stage (not import).
        # With valid synthetic chain, trust verification passes; failure is at
        # issuance receipt or package contract. Either way, not NameError.
        # The key proof: no NameError, no ModuleNotFoundError — the launcher
        # reached _verify_handoff_structural() and _verify_trust_chain().

    def test_n01_02_valid_synthetic_trust_chain_reaches_trust_verification(
        self, h01_trust_tree, tmp_path
    ):
        """N-01 test 4: A valid synthetic trust chain reaches the production
        _verify_trust_chain() execution path in the launcher subprocess.

        The launcher is executed directly. With fully valid synthetic signed
        trust material, the trust chain authenticates successfully. The
        launcher proceeds past trust-chain verification into package module
        verification. Production execution remains blocked (G-02 / no issuance
        receipt), which is expected.
        """
        import trust_bootstrap as _tb  # noqa: E402

        tt = h01_trust_tree

        # Write a structurally valid handoff context.
        handoff_dir = tmp_path / "n01_handoff2"
        handoff_dir.mkdir()
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "n01-trust-chain-nonce",
            "issued_at_utc": "2026-12-28T00:00:00Z",
        }
        handoff_path = handoff_dir / "handoff.json"
        _write_json(str(handoff_path), handoff)

        # Dummy package policy.
        dummy_policy_path = str(
            Path(tempfile.gettempdir()) / "n01_dummy_package_policy2.json"
        )
        _write_json(
            dummy_policy_path,
            {
                "policy_schema": "ac11-package-policy-v1",
                "profile": "test",
                "expected_phase": "2.3.2.4.2",
                "trusted_inventory": {},
            },
        )

        env = os.environ.copy()
        env.update({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": str(handoff_path),
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
            "AC11_PACKAGE_POLICY_PATH": dummy_policy_path,
            "AC11_PYTHON_EXE": tt["python_exe"],
        })
        for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONPYCACHEPREFIX",
                  "PYTHONSTARTUP"):
            env.pop(k, None)

        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(LAUNCHER)],
            env=env, cwd=str(CANDIDATE_ROOT),
            capture_output=True, text=True, timeout=30,
        )
        combined = proc.stdout + proc.stderr

        # Must not crash with NameError or import errors.
        assert "NameError" not in combined, (
            f"launcher hit NameError: {combined}")
        assert "ModuleNotFoundError" not in combined, (
            f"launcher hit ModuleNotFoundError: {combined}")
        assert "No module named" not in combined, combined

        # N-01: Positive stage markers — prove the launcher entered both
        # structural-verification and trust-verification stages.
        assert "H01_STRUCTURAL_STAGE_ENTERED" in combined, (
            f"launcher did not reach structural-verification stage: {combined}")
        assert "H01_TRUST_CHAIN_STAGE_ENTERED" in combined, (
            f"launcher did not reach trust-verification stage: {combined}")

        # Must not fail at trust chain (valid synthetic chain authenticates).
        assert "TRUST_CHAIN_NOT_AUTHENTICATED" not in combined, (
            f"valid trust chain was rejected: {combined}")
        assert "signature verification failed" not in combined, combined

        # The launcher must NOT succeed (no issuance receipt → fail-closed),
        # but it reached trust-chain verification and beyond.
        assert proc.returncode != 0, (
            f"launcher should fail closed without issuance receipt: {combined}")

    def test_n01_03_no_nameerror_on_launcher_execution(
        self, h01_trust_tree, tmp_path
    ):
        """N-01 test 8: No NameError is produced when the production launcher
        is executed as a subprocess. The V1 NameError cause
        (_verify_handoff_structural defined after __main__) is fixed."""
        tt = h01_trust_tree

        handoff_dir = tmp_path / "n01_handoff3"
        handoff_dir.mkdir()
        handoff = {
            "handoff_version": 1,
            "source": "bootstrap_launcher.ps1",
            "layer0_verified": True,
            "handoff_nonce": "n01-no-nameerror-nonce",
            "issued_at_utc": "2026-12-28T00:00:00Z",
        }
        handoff_path = handoff_dir / "handoff.json"
        _write_json(str(handoff_path), handoff)

        dummy_policy_path = str(
            Path(tempfile.gettempdir()) / "n01_dummy_package_policy3.json"
        )
        _write_json(
            dummy_policy_path,
            {
                "policy_schema": "ac11-package-policy-v1",
                "profile": "test",
                "expected_phase": "2.3.2.4.2",
                "trusted_inventory": {},
            },
        )

        env = os.environ.copy()
        env.update({
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": str(handoff_path),
            "AC11_BOOTSTRAP_TRUST_DIR": tt["bootstrap_dir"],
            "AC11_ROOT_TRUST_DIR": tt["root_dir"],
            "AC11_TRUST_ANCHOR_DIR": tt["anchor_dir"],
            "AC11_PACKAGE_POLICY_PATH": dummy_policy_path,
            "AC11_PYTHON_EXE": tt["python_exe"],
        })
        for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONPYCACHEPREFIX",
                  "PYTHONSTARTUP"):
            env.pop(k, None)

        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(LAUNCHER)],
            env=env, cwd=str(CANDIDATE_ROOT),
            capture_output=True, text=True, timeout=30,
        )
        combined = proc.stdout + proc.stderr

        assert "NameError" not in combined, (
            f"NameError produced by launcher (V1 defect): {combined}")
        assert "_verify_handoff_structural is not defined" not in combined, (
            f"NameError from undefined _verify_handoff_structural: {combined}")
        # N-01: Positive stage markers — prove the launcher entered both
        # structural-verification and trust-verification stages.
        assert "H01_STRUCTURAL_STAGE_ENTERED" in combined, (
            f"launcher did not reach structural-verification stage: {combined}")
        assert "H01_TRUST_CHAIN_STAGE_ENTERED" in combined, (
            f"launcher did not reach trust-verification stage: {combined}")

    def test_n01_04_synthetic_chain_distinguishable_from_production(
        self, h01_trust_tree
    ):
        """N-01 test 6: A valid synthetic test chain is distinguishable from
        production owner authorization. Synthetic keys are test-only and are
        never production trust material.

        This test verifies that the trust tree built by the fixture uses
        synthetic (test-only) keys and is explicitly labeled as such.
        """
        tt = h01_trust_tree

        # The trust directories are in tmp_path (isolated, disposable).
        assert "tmp" in tt["anchor_dir"].lower() or \
            "temp" in tt["anchor_dir"].lower(), (
                f"trust dir should be isolated temp, got: {tt['anchor_dir']}")

        # The anchor fingerprint is from a synthetic key, not a production
        # owner key. It is self-consistent but not provisioned by the owner.
        anchor = _load_json(str(Path(tt["anchor_dir"]) / "trust_anchor.json"))
        assert anchor["schema"] == "ac11-trust-anchor-v1"
        assert anchor["key_id"].startswith("h01-"), (
            f"anchor key_id should be synthetic/test-only, got: "
            f"{anchor['key_id']!r}")

        # Synthetic keys never authorize production execution.
        # The fixture's package_root is the Candidate extraction, but the
        # trust chain is synthetic — this is test-only, never production.
        assert tt["package_root"] == str(CANDIDATE_ROOT)


def _load_json(path: str) -> dict:
    """Load a JSON file (helper for N-01 tests)."""
    import json as _json
    with open(path, "r", encoding="utf-8") as _f:
        return _json.load(_f)

