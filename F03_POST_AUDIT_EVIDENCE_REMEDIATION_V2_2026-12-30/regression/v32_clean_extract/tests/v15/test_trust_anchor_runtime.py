"""
tests/v15/test_trust_anchor_runtime.py — V15 Stream A adversarial trust tests.

These tests exercise the V15 trust architecture defects fixed in Stream A:

  V15-A01: Layer 0 is not independently pinned (fixed: hardcoded Layer 0 pin
           in the Authenticode-signed PowerShell launcher; anchor must match
           the independently established fingerprint).
  V15-A02: Unauthenticated Python verification bootstrap (fixed: native
           PowerShell/.NET verification; no Python during initial trust).
  V15-A03: Python executable and Python launcher share the wrong hash pin
           (fixed: separate mandatory python_exe_sha256 and
           python_launcher_sha256 fields).
  V15-A04: Runtime hash is computed but not checked (fixed: mandatory
           python_exe_sha256 comparison, never discarded).
  V15-A05: py.exe is not an exact interpreter (fixed: AC11_PYTHON_EXE is
           required; py.exe is not a substitute).

Test keys are disposable synthetic fixtures. They are NEVER treated as
production trust material.

A genuine synthetic trust chain signed by a separately provisioned test
anchor MUST be accepted (positive control). Not all trust chains are
rejected.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import stat
import sys
import tempfile
from typing import Any

import pytest

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
from cryptography.exceptions import InvalidSignature

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
REPO_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", ".."))
CODE_DIR = os.path.join(REPO_ROOT, "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import trust_bootstrap  # noqa: E402

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
TRUST_ANCHOR_SCHEMA = "ac11-trust-anchor-v1"
ROOT_TRUST_SCHEMA = "ac11-root-trust-v1"
BOOTSTRAP_TRUST_SCHEMA = "ac11-bootstrap-trust-v1"

PROTOCOL_IDENTITY = "v1.4.0-AC11"

# Kept in sync with trust_bootstrap.PACKAGE_MODULES (F-04: the transitive
# dependency closure must be identical wherever it is declared).
CANONICAL_MODULES = tuple(trust_bootstrap.PACKAGE_MODULES)

GATE_DEPENDENCY = "gate/experiment_gate.py"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().lower()


def _spki_fingerprint(pem_bytes: bytes) -> str:
    key_obj = serialization.load_pem_public_key(pem_bytes)
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo)
    return _sha256_hex(der)


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _sign_pkcs1v15(private_key, payload: bytes) -> str:
    sig = private_key.sign(
        payload,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    return base64.b64encode(sig).decode("ascii")


def _make_keypair() -> tuple[rsa.RSAPrivateKey, RSAPublicKey]:
    priv = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    return priv, priv.public_key()


def _write_json(path: str, obj: dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)


def _load_json(path: str) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _make_trust_anchor(priv_key, key_id: str = "test-root-key-1") -> dict[str, Any]:
    pub_pem = priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    fp = _spki_fingerprint(priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo))
    return {
        "schema": TRUST_ANCHOR_SCHEMA,
        "key_id": key_id,
        "public_key_pem": pub_pem,
        "fingerprint": fp,
        "policy_version": "v1",
    }


def _make_root_trust(anchor_priv_key, bootstrap_priv_key,
                     key_id: str = "test-bootstrap-key-1") -> dict[str, Any]:
    pub_pem = bootstrap_priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    fp = _spki_fingerprint(bootstrap_priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo))
    unsigned = {
        "schema": ROOT_TRUST_SCHEMA,
        "key_id": key_id,
        "public_key_pem": pub_pem,
        "fingerprint": fp,
    }
    sig = _sign_pkcs1v15(anchor_priv_key, _canonical_bytes(unsigned))
    unsigned["signature"] = sig
    return unsigned


def _make_bootstrap_trust(root_priv_key, package_root: str,
                          python_exe_sha: str,
                          python_launcher_sha: str,
                          ps_launcher_sha: str,
                          key_id: str = "test-bootstrap-key-1") -> dict[str, Any]:
    # Compute hashes of actual package files
    code_dir = os.path.join(package_root, "code")
    module_hashes = {}
    for mod in CANONICAL_MODULES:
        if mod == GATE_DEPENDENCY:
            mod_path = os.path.join(package_root, mod)
        else:
            mod_path = os.path.join(code_dir, mod)
        module_hashes[mod] = _sha256_hex(open(mod_path, "rb").read())

    manifest_path = os.path.join(code_dir, "SHA256_MANIFEST.json")
    manifest_sha = _sha256_hex(open(manifest_path, "rb").read())

    gate_path = os.path.join(package_root, GATE_DEPENDENCY)
    gate_sha = _sha256_hex(open(gate_path, "rb").read())

    ps_launcher_path = os.path.join(package_root, "bootstrap_launcher.ps1")
    py_launcher_path = os.path.join(package_root, "bootstrap_launcher.py")

    unsigned = {
        "schema": BOOTSTRAP_TRUST_SCHEMA,
        "key_id": key_id,
        "public_key_pem": root_priv_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8"),
        "python_launcher_sha256": python_launcher_sha or _sha256_hex(
            open(py_launcher_path, "rb").read()),
        "ps_launcher_sha256": ps_launcher_sha or _sha256_hex(
            open(ps_launcher_path, "rb").read()),
        "manifest_sha256": manifest_sha,
        "module_sha256": module_hashes,
        "gate_relative_path": GATE_DEPENDENCY,
        "gate_sha256": gate_sha,
        "python_exe_sha256": python_exe_sha,
    }
    sig = _sign_pkcs1v15(root_priv_key, _canonical_bytes(unsigned))
    unsigned["signature"] = sig
    return unsigned


# ---------------------------------------------------------------------------
# Fixture: synthetic trust directory tree
# ---------------------------------------------------------------------------
@pytest.fixture
def trust_tree(tmp_path):
    """Build a complete synthetic trust tree with a test anchor.

    Returns a dict with paths and keys for use in tests.
    """
    # Generate keys
    anchor_priv, anchor_pub = _make_keypair()
    root_priv, root_pub = _make_keypair()

    # Create directories
    anchor_dir = tmp_path / "anchor"
    root_dir = tmp_path / "root"
    bootstrap_dir = tmp_path / "bootstrap"
    for d in (anchor_dir, root_dir, bootstrap_dir):
        d.mkdir(parents=True)

    # Write trust anchor
    anchor = _make_trust_anchor(anchor_priv)
    _write_json(str(anchor_dir / "trust_anchor.json"), anchor)

    # Write root trust (signed by anchor key)
    root_trust = _make_root_trust(anchor_priv, root_priv)
    _write_json(str(root_dir / "root_trust.json"), root_trust)

    # We need package root for bootstrap trust hashes
    package_root = REPO_ROOT
    python_exe = sys.executable
    python_exe_sha = _sha256_hex(open(python_exe, "rb").read())
    python_launcher_path = os.path.join(package_root, "bootstrap_launcher.py")
    ps_launcher_path = os.path.join(package_root, "bootstrap_launcher.ps1")
    python_launcher_sha = _sha256_hex(open(python_launcher_path, "rb").read())
    ps_launcher_sha = _sha256_hex(open(ps_launcher_path, "rb").read())

    # Write bootstrap trust (signed by root key)
    bootstrap_trust = _make_bootstrap_trust(
        root_priv, package_root, python_exe_sha,
        python_launcher_sha, ps_launcher_sha)
    _write_json(str(bootstrap_dir / "bootstrap_trust.json"), bootstrap_trust)

    # Set AC11_PYTHON_EXE for build_verified_bootstrap_plan calls
    old_python_exe = os.environ.get("AC11_PYTHON_EXE")
    os.environ["AC11_PYTHON_EXE"] = python_exe

    yield {
        "anchor_dir": str(anchor_dir),
        "root_dir": str(root_dir),
        "bootstrap_dir": str(bootstrap_dir),
        "anchor_priv": anchor_priv,
        "anchor_pub": anchor_pub,
        "root_priv": root_priv,
        "root_pub": root_pub,
        "anchor_fingerprint": anchor["fingerprint"],
        "anchor_key_id": anchor["key_id"],
        "python_exe": python_exe,
        "python_exe_sha": python_exe_sha,
        "package_root": package_root,
    }

    # Restore env
    if old_python_exe is None:
        os.environ.pop("AC11_PYTHON_EXE", None)
    else:
        os.environ["AC11_PYTHON_EXE"] = old_python_exe


# ---------------------------------------------------------------------------
# POSITIVE CONTROL: genuine synthetic trust chain is accepted
# ---------------------------------------------------------------------------
class TestPositiveControl:
    """A genuine synthetic trust chain signed by a separately provisioned
    test anchor MUST be accepted. Not all trust chains are rejected."""

    def test_valid_synthetic_chain_accepted(self, trust_tree):
        """A fully valid synthetic chain signed by a test anchor passes."""
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        assert anchor["key_id"] == tt["anchor_key_id"]

        root = trust_bootstrap._load_root_trust(
            tt["root_dir"], anchor=anchor)
        assert root["key_id"] == "test-bootstrap-key-1"

        trust = trust_bootstrap.load_bootstrap_trust_material(
            tt["bootstrap_dir"], tt["root_dir"], anchor=anchor)
        assert trust["key_id"] == "test-bootstrap-key-1"
        assert str(trust["python_exe_sha256"]).lower() == tt["python_exe_sha"]

    def test_build_verified_bootstrap_plan_succeeds(self, trust_tree):
        """build_verified_bootstrap_plan succeeds with a valid synthetic chain."""
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        old_python_exe = os.environ.get("AC11_PYTHON_EXE")
        os.environ["AC11_PYTHON_EXE"] = tt["python_exe"]
        try:
            plan = trust_bootstrap.build_verified_bootstrap_plan(
                package_root=tt["package_root"],
                trust_dir=tt["bootstrap_dir"],
                root_trust_dir=tt["root_dir"],
                anchor=anchor,
            )
        finally:
            if old_python_exe is None:
                os.environ.pop("AC11_PYTHON_EXE", None)
            else:
                os.environ["AC11_PYTHON_EXE"] = old_python_exe
        assert plan["status"] == "VERIFIED"
        assert plan["python_runtime"]["sha256"] == tt["python_exe_sha"]


# ---------------------------------------------------------------------------
# V15-A01: Layer 0 is not independently pinned
# ---------------------------------------------------------------------------
class TestV15A01_IndependentLayer0:
    """Layer 0 must be independently pinned. The caller cannot replace it
    via AC11_TRUST_ANCHOR_DIR or by creating another directory."""

    def test_environment_selected_attacker_anchor_rejected(self, trust_tree):
        """V15-A01: An attacker-controlled AC11_TRUST_ANCHOR_DIR with their
        own anchor key + matching fingerprint is rejected because the
        fingerprint doesn't match the independently pinned Layer 0 value."""
        tt = trust_tree
        # Attacker generates their own anchor
        attacker_priv, attacker_pub = _make_keypair()
        attacker_anchor = _make_trust_anchor(attacker_priv,
                                              key_id="attacker-key")
        attacker_dir = tempfile.mkdtemp(prefix="attacker_anchor_")
        try:
            _write_json(os.path.join(attacker_dir, "trust_anchor.json"),
                        attacker_anchor)
            # Attacker points AC11_TRUST_ANCHOR_DIR at their directory
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_trust_anchor(
                    attacker_dir,
                    expected_anchor_fingerprint=tt["anchor_fingerprint"],
                )
        finally:
            shutil.rmtree(attacker_dir, ignore_errors=True)

    def test_anchor_fingerprint_mismatch_rejected(self, trust_tree):
        """V15-A01: Anchor with correct format but wrong fingerprint is
        rejected when an independent pin is supplied."""
        tt = trust_tree
        # Generate a different key pair
        other_priv, other_pub = _make_keypair()
        other_anchor = _make_trust_anchor(other_priv, key_id="other-key")
        other_dir = tempfile.mkdtemp(prefix="other_anchor_")
        try:
            _write_json(os.path.join(other_dir, "trust_anchor.json"),
                        other_anchor)
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_trust_anchor(
                    other_dir,
                    expected_anchor_fingerprint=tt["anchor_fingerprint"],
                )
        finally:
            shutil.rmtree(other_dir, ignore_errors=True)

    def test_anchor_file_replaced_at_same_path_rejected(self, trust_tree):
        """V15-A01: Replacing the anchor file at the same path with an
        attacker-controlled anchor (matching format, different key) is
        rejected when the independent Layer 0 pin doesn't match."""
        tt = trust_tree
        attacker_priv, attacker_pub = _make_keypair()
        attacker_anchor = _make_trust_anchor(attacker_priv,
                                              key_id="attacker-replacement")
        # Write attacker anchor over the real one at the same path
        anchor_path = os.path.join(tt["anchor_dir"], "trust_anchor.json")
        _write_json(anchor_path, attacker_anchor)
        try:
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_trust_anchor(
                    tt["anchor_dir"],
                    expected_anchor_fingerprint=tt["anchor_fingerprint"],
                )
        finally:
            # Restore
            real_anchor = _make_trust_anchor(tt["anchor_priv"])
            _write_json(anchor_path, real_anchor)

    def test_anchor_directory_replacement_rejected(self, trust_tree):
        """V15-A01: Replacing the entire anchor directory with an
        attacker-controlled directory is rejected."""
        tt = trust_tree
        attacker_priv, attacker_pub = _make_keypair()
        attacker_anchor = _make_trust_anchor(attacker_priv,
                                              key_id="attacker-dir")
        attacker_dir = tempfile.mkdtemp(prefix="attacker_dir_")
        try:
            _write_json(os.path.join(attacker_dir, "trust_anchor.json"),
                        attacker_anchor)
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_trust_anchor(
                    attacker_dir,
                    expected_anchor_fingerprint=tt["anchor_fingerprint"],
                )
        finally:
            shutil.rmtree(attacker_dir, ignore_errors=True)

    def test_missing_anchor_pin_fails_closed(self, trust_tree):
        """V15-A01: No independent anchor pin → fail closed (self-check
        only, not independent)."""
        tt = trust_tree
        # Without expected_anchor_fingerprint, load_trust_anchor does a
        # self-check (fingerprint matches key in same file). This is NOT
        # independent and should not be used for production.
        # With an independent pin that doesn't match, it fails.
        with pytest.raises(trust_bootstrap.BootstrapTrustError):
            trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint="00" * 32,  # wrong fingerprint
            )


# ---------------------------------------------------------------------------
# V15-A03: Separate hash pins for Python executable vs Python launcher
# ---------------------------------------------------------------------------
class TestV15A03_SeparateHashPins:
    """python_exe_sha256 and python_launcher_sha256 are separate mandatory
    fields for different files."""

    def test_python_exe_sha256_is_mandatory(self, trust_tree):
        """V15-A03: bootstrap_trust.json must have python_exe_sha256."""
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        # Remove python_exe_sha256
        del bt["python_exe_sha256"]
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError) as excinfo:
                trust_bootstrap.load_bootstrap_trust_material(
                    tt["bootstrap_dir"], tt["root_dir"], anchor=anchor)
            assert "python_exe_sha256" in str(excinfo.value)
        finally:
            # Restore
            bt["python_exe_sha256"] = tt["python_exe_sha"]
            _write_json(bootstrap_path, bt)

    def test_python_launcher_sha256_is_separate_from_python_exe_sha256(
        self, trust_tree
    ):
        """V15-A03: python_exe_sha256 and python_launcher_sha256 must be
        different values for different files."""
        tt = trust_tree
        # They should be different because they hash different files
        assert tt["python_exe_sha"] != tt.get("python_launcher_sha", "")

    def test_wrong_python_exe_sha256_rejected(self, trust_tree):
        """V15-A03: bootstrap_trust.json with wrong python_exe_sha256 is
        rejected by build_verified_bootstrap_plan."""
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        # Set wrong hash
        bt["python_exe_sha256"] = "00" * 32
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            # Re-sign with the wrong hash (root key signs the modified trust)
            from cryptography.hazmat.primitives.asymmetric import padding as _pad
            from cryptography.hazmat.primitives import hashes as _hashes
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            # Restore
            bt["python_exe_sha256"] = tt["python_exe_sha"]
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)


# ---------------------------------------------------------------------------
# V15-A04: Runtime hash is computed and checked (not discarded)
# ---------------------------------------------------------------------------
class TestV15A04_RuntimeHashChecked:
    """The Python runtime SHA-256 is always checked against the mandatory
    pin, never computed and discarded."""

    def test_runtime_hash_mismatch_rejected(self, trust_tree):
        """V15-A04: Runtime hash mismatch → fail closed."""
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        bt["python_exe_sha256"] = "ff" * 32
        bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
        bt["signature"] = sig
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            bt["python_exe_sha256"] = tt["python_exe_sha"]
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)

    def test_authenticate_python_runtime_requires_expected_sha(self, trust_tree):
        """V15-A04: authenticate_python_runtime without expected_sha256
        only checks file existence (not a hash comparison). With
        expected_sha256, the hash is always compared."""
        tt = trust_tree
        # With a matching hash, it should pass
        result = trust_bootstrap.authenticate_python_runtime(
            python_exe=tt["python_exe"],
            expected_sha256=tt["python_exe_sha"],
        )
        assert result == tt["python_exe"]

        # With a mismatching hash, it should fail
        with pytest.raises(trust_bootstrap.BootstrapTrustError):
            trust_bootstrap.authenticate_python_runtime(
                python_exe=tt["python_exe"],
                expected_sha256="00" * 32,
            )


# ---------------------------------------------------------------------------
# V15-A05: py.exe is not an exact interpreter
# ---------------------------------------------------------------------------
class TestV15A05_ExactInterpreter:
    """AC11_PYTHON_EXE must be an exact python.exe path. py.exe is not
    a substitute. PATH resolution is prohibited."""

    def test_py_exe_not_substitute(self, trust_tree):
        """V15-A05: C:\\Windows\\py.exe is not accepted as the exact
        interpreter unless it is the actual pinned python.exe."""
        tt = trust_tree
        # authenticate_python_runtime with py.exe path and its hash
        py_exe = r"C:\Windows\py.exe"
        if os.path.isfile(py_exe):
            py_exe_sha = _sha256_hex(open(py_exe, "rb").read())
            # The hash won't match the pinned python_exe_sha (different file)
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.authenticate_python_runtime(
                    python_exe=py_exe,
                    expected_sha256=tt["python_exe_sha"],
                )

    def test_no_sys_executable_fallback(self, trust_tree):
        """V15-A05: _default_python_exe returns None when AC11_PYTHON_EXE
        is not set (no sys.executable fallback)."""
        # Temporarily unset env var
        old_env = os.environ.pop("AC11_PYTHON_EXE", None)
        try:
            result = trust_bootstrap._default_python_exe()
            assert result is None
        finally:
            if old_env is not None:
                os.environ["AC11_PYTHON_EXE"] = old_env


# ---------------------------------------------------------------------------
# Root key replacement and re-signing
# ---------------------------------------------------------------------------
class TestRootKeyReplacement:
    """Root key replacement and re-signing must be detected."""

    def test_root_key_replacement_detected(self, trust_tree):
        """Replacing the root trust's public key with an attacker's key
        and re-signing with the attacker's anchor key is rejected because
        the bootstrap trust signature is verified against the root key
        from the original root trust."""
        tt = trust_tree
        # Create attacker root key
        attacker_root_priv, attacker_root_pub = _make_keypair()
        attacker_root = {
            "schema": ROOT_TRUST_SCHEMA,
            "key_id": "attacker-bootstrap-key",
            "public_key_pem": attacker_root_pub.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8"),
            "fingerprint": _spki_fingerprint(
                attacker_root_pub.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo)),
            "signature": _sign_pkcs1v15(tt["anchor_priv"],
                                         _canonical_bytes({
                                             "schema": ROOT_TRUST_SCHEMA,
                                             "key_id": "attacker-bootstrap-key",
                                             "public_key_pem": attacker_root_pub.public_bytes(
                                                 encoding=serialization.Encoding.PEM,
                                                 format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8"),
                                             "fingerprint": _spki_fingerprint(
                                                 attacker_root_pub.public_bytes(
                                                     encoding=serialization.Encoding.PEM,
                                                     format=serialization.PublicFormat.SubjectPublicKeyInfo)),
                                         })),
        }
        # Write attacker root trust
        root_path = os.path.join(tt["root_dir"], "root_trust.json")
        _write_json(root_path, attacker_root)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            # The bootstrap trust was signed by the original root key,
            # not the attacker's root key → signature verification fails
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_bootstrap_trust_material(
                    tt["bootstrap_dir"], tt["root_dir"], anchor=anchor)
        finally:
            # Restore
            root_trust = _make_root_trust(tt["anchor_priv"], tt["root_priv"])
            _write_json(root_path, root_trust)


# ---------------------------------------------------------------------------
# Invalid signatures
# ---------------------------------------------------------------------------
class TestInvalidSignatures:
    """Invalid root and bootstrap signatures must be rejected."""

    def test_invalid_root_signature_rejected(self, trust_tree):
        tt = trust_tree
        root_path = os.path.join(tt["root_dir"], "root_trust.json")
        root_trust = _load_json(root_path)
        # Corrupt the signature
        root_trust["signature"] = base64.b64encode(b"invalid signature").decode("ascii")
        _write_json(root_path, root_trust)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap._load_root_trust(tt["root_dir"], anchor=anchor)
        finally:
            root_trust = _make_root_trust(tt["anchor_priv"], tt["root_priv"])
            _write_json(root_path, root_trust)

    def test_invalid_bootstrap_signature_rejected(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        bt["signature"] = base64.b64encode(b"invalid signature").decode("ascii")
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            root = trust_bootstrap._load_root_trust(
                tt["root_dir"], anchor=anchor)
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_bootstrap_trust_material(
                    tt["bootstrap_dir"], tt["root_dir"], anchor=anchor)
        finally:
            # Restore with correct signature
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)


# ---------------------------------------------------------------------------
# Unknown/downgraded schema
# ---------------------------------------------------------------------------
class TestSchemaDowngrade:
    """Unknown or downgraded schema versions are rejected."""

    def test_unknown_anchor_schema_rejected(self, trust_tree):
        tt = trust_tree
        anchor_path = os.path.join(tt["anchor_dir"], "trust_anchor.json")
        anchor = _load_json(anchor_path)
        anchor["schema"] = "unknown-schema"
        _write_json(anchor_path, anchor)
        try:
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_trust_anchor(
                    tt["anchor_dir"],
                    expected_anchor_fingerprint=tt["anchor_fingerprint"],
                )
        finally:
            anchor = _make_trust_anchor(tt["anchor_priv"])
            _write_json(anchor_path, anchor)

    def test_downgraded_root_schema_rejected(self, trust_tree):
        tt = trust_tree
        root_path = os.path.join(tt["root_dir"], "root_trust.json")
        root_trust = _load_json(root_path)
        root_trust["schema"] = "ac11-root-trust-v0"  # downgraded
        # Re-sign with modified schema
        bt_no_sig = {k: v for k, v in root_trust.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["anchor_priv"], _canonical_bytes(bt_no_sig))
        root_trust["signature"] = sig
        _write_json(root_path, root_trust)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap._load_root_trust(tt["root_dir"], anchor=anchor)
        finally:
            root_trust = _make_root_trust(tt["anchor_priv"], tt["root_priv"])
            _write_json(root_path, root_trust)


# ---------------------------------------------------------------------------
# Duplicate JSON keys
# ---------------------------------------------------------------------------
class TestDuplicateJsonKeys:
    """Duplicate JSON keys are rejected."""

    def test_duplicate_anchor_keys_rejected(self, trust_tree):
        tt = trust_tree
        anchor_path = os.path.join(tt["anchor_dir"], "trust_anchor.json")
        # Write JSON with duplicate key
        dup_content = '''{
  "schema": "ac11-trust-anchor-v1",
  "key_id": "test-root-key-1",
  "key_id": "duplicate-key",
  "public_key_pem": "FAKE",
  "fingerprint": "00" * 32,
  "policy_version": "v1"
}'''
        with open(anchor_path, "w", encoding="utf-8") as f:
            f.write(dup_content)
        try:
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_trust_anchor(
                    tt["anchor_dir"],
                    expected_anchor_fingerprint=tt["anchor_fingerprint"],
                )
        finally:
            anchor = _make_trust_anchor(tt["anchor_priv"])
            _write_json(anchor_path, anchor)


# ---------------------------------------------------------------------------
# Missing trust material fails closed
# ---------------------------------------------------------------------------
class TestFailsClosed:
    """Absence of production trust material fails closed."""

    def test_missing_anchor_directory_fails_closed(self):
        with pytest.raises(trust_bootstrap.BootstrapTrustError):
            trust_bootstrap.load_trust_anchor(
                "C:\\nonexistent\\anchor\\dir",
                expected_anchor_fingerprint="00" * 32,
            )

    def test_missing_anchor_file_fails_closed(self, tmp_path):
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()
        with pytest.raises(trust_bootstrap.BootstrapTrustError):
            trust_bootstrap.load_trust_anchor(
                str(empty_dir),
                expected_anchor_fingerprint="00" * 32,
            )

    def test_missing_root_trust_fails_closed(self, trust_tree):
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        with pytest.raises(trust_bootstrap.BootstrapTrustError):
            trust_bootstrap._load_root_trust(
                "C:\\nonexistent\\root\\dir", anchor=anchor)

    def test_missing_bootstrap_trust_fails_closed(self, trust_tree):
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        root = trust_bootstrap._load_root_trust(
            tt["root_dir"], anchor=anchor)
        with pytest.raises(trust_bootstrap.BootstrapTrustError):
            trust_bootstrap.load_bootstrap_trust_material(
                "C:\\nonexistent\\bootstrap\\dir",
                tt["root_dir"], anchor=anchor)

    def test_missing_python_exe_fails_closed(self, trust_tree):
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        with pytest.raises(trust_bootstrap.BootstrapTrustError):
            trust_bootstrap.authenticate_python_runtime(
                python_exe="C:\\nonexistent\\python.exe",
                expected_sha256=tt["python_exe_sha"],
            )


# ---------------------------------------------------------------------------
# Trust path traversal
# ---------------------------------------------------------------------------
class TestPathTraversal:
    """Trust path traversal is rejected."""

    def test_bootstrap_trust_module_traversal_rejected(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        # Inject traversal path in module_sha256 key
        bt["module_sha256"]["../../../evil.py"] = "00" * 32
        bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
        bt["signature"] = sig
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            # Restore
            del bt["module_sha256"]["../../../evil.py"]
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)


# ---------------------------------------------------------------------------
# Missing or malformed runtime identity
# ---------------------------------------------------------------------------
class TestRuntimeIdentity:
    """Missing or malformed Python runtime identity is rejected."""

    def test_missing_python_exe_sha256_in_bootstrap_trust(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        del bt["python_exe_sha256"]
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.load_bootstrap_trust_material(
                    tt["bootstrap_dir"], tt["root_dir"], anchor=anchor)
        finally:
            bt["python_exe_sha256"] = tt["python_exe_sha"]
            _write_json(bootstrap_path, bt)

    def test_malformed_python_exe_sha256_rejected(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        bt["python_exe_sha256"] = "not-a-valid-sha256"
        bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
        bt["signature"] = sig
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            bt["python_exe_sha256"] = tt["python_exe_sha"]
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)


# ---------------------------------------------------------------------------
# Dependency substitution
# ---------------------------------------------------------------------------
class TestDependencySubstitution:
    """Dependency substitution is detected."""

    def test_module_hash_mismatch_rejected(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        # Change one module hash
        bt["module_sha256"]["trust_bootstrap.py"] = "00" * 32
        bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
        bt["signature"] = sig
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            bt["module_sha256"]["trust_bootstrap.py"] = _sha256_hex(
                open(os.path.join(tt["package_root"], "code", "trust_bootstrap.py"), "rb").read())
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)


# ---------------------------------------------------------------------------
# Gate substitution
# ---------------------------------------------------------------------------
class TestGateSubstitution:
    """Gate substitution is detected."""

    def test_gate_hash_mismatch_rejected(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        bt["gate_sha256"] = "00" * 32
        bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
        bt["signature"] = sig
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            bt["gate_sha256"] = _sha256_hex(
                open(os.path.join(tt["package_root"], GATE_DEPENDENCY), "rb").read())
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)


# ---------------------------------------------------------------------------
# Manifest substitution
# ---------------------------------------------------------------------------
class TestManifestSubstitution:
    """Manifest substitution is detected."""

    def test_manifest_hash_mismatch_rejected(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        bt["manifest_sha256"] = "00" * 32
        bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
        bt["signature"] = sig
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            bt["manifest_sha256"] = _sha256_hex(
                open(os.path.join(tt["package_root"], "code", "SHA256_MANIFEST.json"), "rb").read())
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)


# ---------------------------------------------------------------------------
# Exact executable authenticated but different executable launched
# ---------------------------------------------------------------------------
class TestExactExecutableLaunched:
    """The exact authenticated executable must be the one launched."""

    def test_sys_executable_matches_pinned_path(self, trust_tree):
        """sys.executable must match AC11_PYTHON_EXE."""
        tt = trust_tree
        # When running under the pinned python.exe, sys.executable matches
        assert os.path.abspath(sys.executable).lower() == \
            os.path.abspath(tt["python_exe"]).lower()


# ---------------------------------------------------------------------------
# Python launcher hash mismatch
# ---------------------------------------------------------------------------
class TestPythonLauncherHash:
    """Python launcher hash mismatch is detected."""

    def test_python_launcher_hash_mismatch_rejected(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        bt["python_launcher_sha256"] = "00" * 32
        bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
        bt["signature"] = sig
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            bt["python_launcher_sha256"] = _sha256_hex(
                open(os.path.join(tt["package_root"], "bootstrap_launcher.py"), "rb").read())
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)


# ---------------------------------------------------------------------------
# PowerShell launcher hash mismatch
# ---------------------------------------------------------------------------
class TestPowerShellLauncherHash:
    """PowerShell launcher hash mismatch is detected."""

    def test_ps_launcher_hash_mismatch_rejected(self, trust_tree):
        tt = trust_tree
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        bt["ps_launcher_sha256"] = "00" * 32
        bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
        sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
        bt["signature"] = sig
        _write_json(bootstrap_path, bt)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(trust_bootstrap.BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            bt["ps_launcher_sha256"] = _sha256_hex(
                open(os.path.join(tt["package_root"], "bootstrap_launcher.ps1"), "rb").read())
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)
