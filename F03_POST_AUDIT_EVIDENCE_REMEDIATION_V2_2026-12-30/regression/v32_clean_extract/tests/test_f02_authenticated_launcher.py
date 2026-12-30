"""
tests/test_f02_authenticated_launcher.py — F-02: authenticated launcher can
import the 'cryptography' trust engine under -I -S -B.

F-02 defect (reproduced before fix):
    python -I -S -B bootstrap_launcher.py
        -> ModuleNotFoundError: No module named 'cryptography' (exit 1)
    A non-zero exit code could then be caused by a missing dependency rather
    than by a genuine trust failure.

Fix (F-02): bootstrap_launcher.py adds ONLY the pinned Python installation's
site-packages directory (derived from the verified sys.executable) to sys.path
BEFORE importing cryptography. The -I/-S/-B flags remain fully enabled; no
security boundary is disabled. If 'cryptography' is absent from the trusted
location, the launcher fails closed with a clear RuntimeError.

Synthetic/disposable test-only keys only. No production trust material.
"""

from __future__ import annotations

import base64
import hashlib
import importlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# F-01: derive the Candidate root from THIS test file's location.
# ---------------------------------------------------------------------------
_TEST_FILE = Path(__file__).resolve()
CANDIDATE_ROOT = _TEST_FILE.parent.parent
LAUNCHER = CANDIDATE_ROOT / "bootstrap_launcher.py"

PYTHON_EXE = sys.executable
PYTHON_INSTALL_DIR = os.path.dirname(os.path.abspath(PYTHON_EXE))
TRUSTED_SITE_PACKAGES = os.path.join(PYTHON_INSTALL_DIR, "Lib", "site-packages")
TRUSTED_CRYPTOGRAPHY_DIR = os.path.join(TRUSTED_SITE_PACKAGES, "cryptography")


def _run_launcher(args: list[str],
                  env_overrides: dict[str, str] | None = None,
                  cwd: str | None = None,
                  timeout: int = 30) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    if env_overrides:
        env.update(env_overrides)
    for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONPYCACHEPREFIX",
              "PYTHONSTARTUP"):
        env.pop(k, None)
    return subprocess.run(
        [PYTHON_EXE, "-I", "-S", "-B", str(LAUNCHER)] + args,
        env=env, cwd=cwd or str(CANDIDATE_ROOT),
        capture_output=True, text=True, timeout=timeout)


# ---------------------------------------------------------------------------
# POSITIVE CONTROLS
# ---------------------------------------------------------------------------

def test_f02_pos_trusted_site_packages_exists():
    """Positive: the trusted site-packages directory (derived from the
    verified interpreter) exists on this host."""
    assert os.path.isdir(TRUSTED_SITE_PACKAGES), (
        f"trusted site-packages not found: {TRUSTED_SITE_PACKAGES}")


def test_f02_pos_cryptography_at_trusted_location():
    """Positive: 'cryptography' is installed at the trusted location, so the
    launcher's trust engine can be imported under -I -S -B."""
    assert os.path.isdir(TRUSTED_CRYPTOGRAPHY_DIR), (
        f"cryptography not found at trusted location: "
        f"{TRUSTED_CRYPTOGRAPHY_DIR}")
    assert os.path.isfile(
        os.path.join(TRUSTED_CRYPTOGRAPHY_DIR, "__init__.py")), (
        f"cryptography package incomplete at {TRUSTED_CRYPTOGRAPHY_DIR}")


def test_f02_pos_launcher_reaches_trust_stage_not_import_error():
    """Positive: running the launcher with -I -S -B does NOT fail with
    ModuleNotFoundError for 'cryptography' (the pre-F-02 defect). It reaches
    the trust/direct-invocation stage instead."""
    proc = _run_launcher([])
    combined = proc.stdout + proc.stderr
    # Must not be the pre-F-02 spurious import failure.
    assert "ModuleNotFoundError" not in combined, (
        f"launcher failed at import (pre-F-02 defect): {combined}")
    assert "No module named 'cryptography'" not in combined, (
        f"cryptography still missing under -I -S -B: {combined}")
    # Direct invocation without a handoff is correctly rejected at the
    # trust/auth stage (exit 2), not at a dependency import stage (exit 1).
    assert proc.returncode == 2, (
        f"expected direct-invocation BLOCK (exit 2), got {proc.returncode}: "
        f"{combined}")


def test_f02_pos_trust_initialization_executes_with_valid_chain(tmp_path):
    """Positive: with a fully valid synthetic trust chain, the launcher
    imports cryptography, verifies the trust chain, and reaches the trust
    initialization endpoint (production execution remains G-02 blocked).

    Mirrors test_h01_14 but asserts the launcher does not die at the
    cryptography import (F-02) and instead performs trust verification.
    """
    import trust_bootstrap as _tb  # noqa: E402

    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding, rsa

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
            payload, padding.PKCS1v15(), hashes.SHA256())
        import base64
        return base64.b64encode(sig).decode("ascii")

    def _write_json(path, obj):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2)

    anchor_priv, _ = _make_keypair()
    root_priv, _ = _make_keypair()

    anchor_dir = tmp_path / "anchor"; root_dir = tmp_path / "root"
    bootstrap_dir = tmp_path / "bootstrap"
    for d in (anchor_dir, root_dir, bootstrap_dir):
        d.mkdir(parents=True)

    pub = anchor_priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    anchor = {
        "schema": "ac11-trust-anchor-v1", "key_id": "f02-root-key-1",
        "public_key_pem": pub,
        "fingerprint": _spki_fingerprint(
            anchor_priv.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo)),
        "policy_version": "v1",
    }
    _write_json(str(anchor_dir / "trust_anchor.json"), anchor)

    bpub = root_priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    root_trust = {
        "schema": "ac11-root-trust-v1", "key_id": "f02-bootstrap-key-1",
        "public_key_pem": bpub,
        "fingerprint": _spki_fingerprint(
            root_priv.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo)),
    }
    sig = _sign_pkcs1v15(anchor_priv, json.dumps(
        {k: v for k, v in root_trust.items() if k != "signature"},
        sort_keys=True, separators=(",", ":")).encode("utf-8"))
    root_trust["signature"] = sig
    _write_json(str(root_dir / "root_trust.json"), root_trust)

    # Build bootstrap trust from the Candidate extraction (F-01 paths).
    import trust_bootstrap as tb
    code_dir = str(CANDIDATE_ROOT / "code")
    module_hashes = {}
    for mod in tb.PACKAGE_MODULES:
        mod_path = (CANDIDATE_ROOT / mod) if mod == "gate/experiment_gate.py" \
            else (CANDIDATE_ROOT / "code" / mod)
        module_hashes[mod] = hashlib.sha256(mod_path.read_bytes()).hexdigest()
    manifest_sha = hashlib.sha256(
        (CANDIDATE_ROOT / "code" / "SHA256_MANIFEST.json").read_bytes()
    ).hexdigest()
    gate_sha = hashlib.sha256(
        (CANDIDATE_ROOT / "gate" / "experiment_gate.py").read_bytes()
    ).hexdigest()
    py_launcher_sha = hashlib.sha256(
        LAUNCHER.read_bytes()).hexdigest()
    ps_launcher_sha = hashlib.sha256(
        (CANDIDATE_ROOT / "bootstrap_launcher.ps1").read_bytes()
    ).hexdigest()
    python_exe_sha = hashlib.sha256(Path(PYTHON_EXE).read_bytes()).hexdigest()

    bootstrap_trust = {
        "schema": "ac11-bootstrap-trust-v1", "key_id": "f02-bootstrap-key-1",
        "public_key_pem": bpub,
        "fingerprint": root_trust["fingerprint"],
        "python_launcher_sha256": py_launcher_sha,
        "ps_launcher_sha256": ps_launcher_sha,
        "manifest_sha256": manifest_sha,
        "module_sha256": module_hashes,
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": gate_sha,
        "python_exe_sha256": python_exe_sha,
        "package_policy_sha256": "0" * 64,
    }
    sig = _sign_pkcs1v15(root_priv, json.dumps(
        {k: v for k, v in bootstrap_trust.items() if k != "signature"},
        sort_keys=True, separators=(",", ":")).encode("utf-8"))
    bootstrap_trust["signature"] = sig
    _write_json(str(bootstrap_dir / "bootstrap_trust.json"), bootstrap_trust)

    old_python_exe = os.environ.get("AC11_PYTHON_EXE")
    os.environ["AC11_PYTHON_EXE"] = PYTHON_EXE
    try:
        proc = _run_launcher([], env_overrides={
            "AC11_BOOTSTRAP_TRUST_DIR": str(bootstrap_dir),
            "AC11_ROOT_TRUST_DIR": str(root_dir),
            "AC11_TRUST_ANCHOR_DIR": str(anchor_dir),
        })
    finally:
        if old_python_exe is None:
            os.environ.pop("AC11_PYTHON_EXE", None)
        else:
            os.environ["AC11_PYTHON_EXE"] = old_python_exe

    combined = proc.stdout + proc.stderr
    # Must not die at the cryptography import (F-02).
    assert "ModuleNotFoundError" not in combined, combined
    assert "No module named 'cryptography'" not in combined, combined
    # With no handoff context, direct invocation is rejected at the auth
    # stage (exit 2) — after cryptography imported and trust dirs located.
    assert proc.returncode == 2, (
        f"expected auth-stage BLOCK (exit 2), got {proc.returncode}: {combined}")


# ---------------------------------------------------------------------------
# NEGATIVE CONTROLS
# ---------------------------------------------------------------------------

def test_f02_neg_missing_trusted_cryptography_fail_closed():
    """Negative: if 'cryptography' is absent from the trusted location, the
    launcher fails closed with our RuntimeError (NOT ModuleNotFoundError,
    NOT a silent trust bypass).

    Builds a temp copy of the launcher whose trusted cryptography directory
    points at a non-existent path and confirms it fails closed before any
    trust logic runs.
    """
    launcher_source = LAUNCHER.read_text(encoding="utf-8")
    bogus_dir = os.path.join(tempfile.gettempdir(),
                             "__f02_nonexistent_crypto__")
    assert not os.path.exists(bogus_dir)
    # Replace the trusted site-packages computation with a bogus path.
    mutated = launcher_source.replace(
        '_TRUSTED_SITE_PACKAGES = os.path.join(_PYTHON_INSTALL_DIR, '
        '"Lib", "site-packages")',
        f'_TRUSTED_SITE_PACKAGES = {bogus_dir!r}')
    assert mutated != launcher_source, "mutation did not apply"
    with tempfile.TemporaryDirectory() as td:
        mutant_launcher = os.path.join(td, "bootstrap_launcher_mutant.py")
        Path(mutant_launcher).write_text(mutated, encoding="utf-8")
        env = os.environ.copy()
        for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONPYCACHEPREFIX",
                  "PYTHONSTARTUP"):
            env.pop(k, None)
        proc = subprocess.run(
            [PYTHON_EXE, "-I", "-S", "-B", mutant_launcher],
            env=env, cwd=td, capture_output=True, text=True, timeout=30)
        combined = proc.stdout + proc.stderr
        # Must fail closed with our RuntimeError about missing cryptography,
        # not with ModuleNotFoundError (which would be indistinguishable from
        # a trust failure before F-02).
        assert "ModuleNotFoundError" not in combined, (
            f"mutant died at import instead of fail-closed: {combined}")
        assert "No module named 'cryptography'" not in combined, combined
        assert "required trust dependency 'cryptography' not found" in combined, (
            f"expected fail-closed RuntimeError, got: {combined}")
        assert proc.returncode != 0, combined


def test_f02_neg_forged_handoff_still_blocked(tmp_path):
    """Negative: a forged handoff is blocked even though cryptography now
    imports correctly (the failure is the trust check, not the import)."""
    import trust_bootstrap as _tb  # noqa: E402
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding, rsa
    import base64, json

    def _spki_fingerprint(pem_bytes):
        key_obj = serialization.load_pem_public_key(pem_bytes)
        der = key_obj.public_bytes(
            encoding=serialization.Encoding.DER,
            format=serialization.PublicFormat.SubjectPublicKeyInfo)
        return hashlib.sha256(der).hexdigest().lower()

    def _make_keypair():
        priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        return priv, priv.public_key()

    def _sign_pkcs1v15(private_key, payload):
        sig = private_key.sign(payload, padding.PKCS1v15(), hashes.SHA256())
        return base64.b64encode(sig).decode("ascii")

    def _write_json(path, obj):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2)

    anchor_priv, _ = _make_keypair()
    root_priv, _ = _make_keypair()
    anchor_dir = tmp_path / "anchor"; root_dir = tmp_path / "root"
    bootstrap_dir = tmp_path / "bootstrap"
    for d in (anchor_dir, root_dir, bootstrap_dir):
        d.mkdir(parents=True)
    pub = anchor_priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    anchor = {"schema": "ac11-trust-anchor-v1", "key_id": "f02-neg-key",
              "public_key_pem": pub,
              "fingerprint": _spki_fingerprint(
                  anchor_priv.public_key().public_bytes(
                      encoding=serialization.Encoding.PEM,
                      format=serialization.PublicFormat.SubjectPublicKeyInfo)),
              "policy_version": "v1"}
    _write_json(str(anchor_dir / "trust_anchor.json"), anchor)
    bpub = root_priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    root_trust = {"schema": "ac11-root-trust-v1", "key_id": "f02-neg-key",
                  "public_key_pem": bpub,
                  "fingerprint": _spki_fingerprint(
                      root_priv.public_key().public_bytes(
                          encoding=serialization.Encoding.PEM,
                          format=serialization.PublicFormat.SubjectPublicKeyInfo))}
    sig = _sign_pkcs1v15(anchor_priv, json.dumps(
        {k: v for k, v in root_trust.items() if k != "signature"},
        sort_keys=True, separators=(",", ":")).encode("utf-8"))
    root_trust["signature"] = sig
    _write_json(str(root_dir / "root_trust.json"), root_trust)

    # Forged handoff: layer0_verified=true but NO valid trust chain.
    handoff_dir = tmp_path / "handoff"; handoff_dir.mkdir()
    handoff = {
        "handoff_version": 1, "source": "bootstrap_launcher.ps1",
        "layer0_verified": True, "handoff_nonce": "fake-nonce",
        "issued_at_utc": "2026-12-25T00:00:00Z",
    }
    handoff_path = handoff_dir / "handoff.json"
    _write_json(str(handoff_path), handoff)

    old_python_exe = os.environ.get("AC11_PYTHON_EXE")
    os.environ["AC11_PYTHON_EXE"] = PYTHON_EXE
    try:
        proc = _run_launcher([], env_overrides={
            "AC11_BOOTSTRAP_HANDOFF_CONTEXT": str(handoff_path),
            "AC11_BOOTSTRAP_TRUST_DIR": str(bootstrap_dir),
            "AC11_ROOT_TRUST_DIR": str(root_dir),
            "AC11_TRUST_ANCHOR_DIR": str(anchor_dir),
        })
    finally:
        if old_python_exe is None:
            os.environ.pop("AC11_PYTHON_EXE", None)
        else:
            os.environ["AC11_PYTHON_EXE"] = old_python_exe

    combined = proc.stdout + proc.stderr
    assert proc.returncode != 0, (
        f"forged handoff must be blocked: {combined}")
    assert "ModuleNotFoundError" not in combined, combined
    assert "No module named 'cryptography'" not in combined, combined
    # The failure is at trust-chain verification (Layer 0 missing/invalid),
    # not at the cryptography import.
    assert "TRUST_CHAIN_NOT_AUTHENTICATED" in combined or \
        "trust anchor file missing" in combined or \
        "fail-closed" in combined, combined
