"""
tests/v17/test_trust_bootstrap_mutations.py — V17 behavioural mutation targets
for trust/bootstrap properties P-01 through P-07 and P-11.

Each test in this module is designed as the designated target for one
behavioural mutation. The test passes on the unmutated baseline and must fail
when the intended security property is bypassed.

Synthetic/disposable test-only keys only. No production trust material.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import sys
import tempfile
from typing import Any

import pytest

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey

REPO_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", ".."))
CODE_DIR = os.path.join(REPO_ROOT, "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import trust_bootstrap  # noqa: E402
from trust_bootstrap import (
    TRUST_ANCHOR_SCHEMA,
    ROOT_TRUST_SCHEMA,
    BOOTSTRAP_TRUST_SCHEMA,
    PROTOCOL_IDENTITY,
    BootstrapTrustError,
    _canonical_bytes,
    _sha256_hex,
)

PROJECT_ID = "synthetic-project-p"
# Kept in sync with trust_bootstrap.PACKAGE_MODULES (F-04 transitive closure).
CANONICAL_MODULES = tuple(trust_bootstrap.PACKAGE_MODULES)
GATE_DEPENDENCY = "gate/experiment_gate.py"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _spki_fingerprint(pem_bytes: bytes) -> str:
    key_obj = serialization.load_pem_public_key(pem_bytes)
    der = key_obj.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo)
    return _sha256_hex(der)


def _make_keypair() -> tuple:
    priv = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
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


def _load_json(path: str) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _make_trust_anchor(priv_key, key_id: str = "test-root-key-1") -> dict:
    pub_pem = priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    fp = _spki_fingerprint(
        priv_key.public_key().public_bytes(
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
                     key_id: str = "test-bootstrap-key-1") -> dict:
    pub_pem = bootstrap_priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    fp = _spki_fingerprint(
        bootstrap_priv_key.public_key().public_bytes(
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


def _make_self_signed_root_trust(root_priv_key,
                                 key_id: str = "test-bootstrap-key-1") -> dict:
    """Root trust that signs ITSELF with its own key (not the anchor key)."""
    pub_pem = root_priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo).decode("utf-8")
    fp = _spki_fingerprint(
        root_priv_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo))
    unsigned = {
        "schema": ROOT_TRUST_SCHEMA,
        "key_id": key_id,
        "public_key_pem": pub_pem,
        "fingerprint": fp,
    }
    sig = _sign_pkcs1v15(root_priv_key, _canonical_bytes(unsigned))
    unsigned["signature"] = sig
    return unsigned


def _make_bootstrap_trust(root_priv_key, package_root: str,
                          python_exe_sha: str,
                          python_launcher_sha: str,
                          ps_launcher_sha: str,
                          key_id: str = "test-bootstrap-key-1") -> dict:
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
    """Build a complete synthetic trust tree with a test anchor."""
    anchor_priv, anchor_pub = _make_keypair()
    root_priv, root_pub = _make_keypair()

    anchor_dir = tmp_path / "anchor"
    root_dir = tmp_path / "root"
    bootstrap_dir = tmp_path / "bootstrap"
    for d in (anchor_dir, root_dir, bootstrap_dir):
        d.mkdir(parents=True)

    anchor = _make_trust_anchor(anchor_priv)
    _write_json(str(anchor_dir / "trust_anchor.json"), anchor)

    root_trust = _make_root_trust(anchor_priv, root_priv)
    _write_json(str(root_dir / "root_trust.json"), root_trust)

    package_root = REPO_ROOT
    python_exe = sys.executable
    python_exe_sha = _sha256_hex(open(python_exe, "rb").read())
    python_launcher_path = os.path.join(package_root, "bootstrap_launcher.py")
    ps_launcher_path = os.path.join(package_root, "bootstrap_launcher.ps1")
    python_launcher_sha = _sha256_hex(open(python_launcher_path, "rb").read())
    ps_launcher_sha = _sha256_hex(open(ps_launcher_path, "rb").read())

    bootstrap_trust = _make_bootstrap_trust(
        root_priv, package_root, python_exe_sha,
        python_launcher_sha, ps_launcher_sha)
    _write_json(str(bootstrap_dir / "bootstrap_trust.json"), bootstrap_trust)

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

    if old_python_exe is None:
        os.environ.pop("AC11_PYTHON_EXE", None)
    else:
        os.environ["AC11_PYTHON_EXE"] = old_python_exe


# ---------------------------------------------------------------------------
# P-01: Independently pinned Trust Anchor
# ---------------------------------------------------------------------------

class TestP01_IndependentlyPinnedTrustAnchor:
    """P-01: The trust anchor's public key fingerprint must match the
    independently pinned Layer 0 fingerprint. A caller-controlled anchor
    with a different key must be rejected even when its internal
    fingerprint is self-consistent."""

    def test_anchor_fingerprint_mismatch_rejected(self, trust_tree):
        """Control: an anchor with a different key (but self-consistent
        fingerprint) is rejected when the independent Layer 0 pin does
        not match."""
        tt = trust_tree
        other_priv, _other_pub = _make_keypair()
        other_anchor = _make_trust_anchor(other_priv, key_id="other-key")
        other_dir = tempfile.mkdtemp(prefix="p01_other_anchor_")
        try:
            _write_json(os.path.join(other_dir, "trust_anchor.json"),
                        other_anchor)
            with pytest.raises(BootstrapTrustError):
                trust_bootstrap.load_trust_anchor(
                    other_dir,
                    expected_anchor_fingerprint=tt["anchor_fingerprint"],
                )
        finally:
            shutil.rmtree(other_dir, ignore_errors=True)

    def test_anchor_fingerprint_match_accepted(self, trust_tree):
        """Positive control: the correct anchor with matching pin is accepted."""
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        assert anchor["key_id"] == tt["anchor_key_id"]


# ---------------------------------------------------------------------------
# P-02: Anchor-to-root authentication
# ---------------------------------------------------------------------------

class TestP02_AnchorToRootAuthentication:
    """P-02: The root trust (Layer 1) signature must be verified exclusively
    against the independently pinned Layer 0 anchor key. A root trust signed
    by an unauthorized key must be rejected."""

    def test_invalid_root_signature_rejected(self, trust_tree):
        """Control: corrupting the root trust signature causes rejection."""
        tt = trust_tree
        root_path = os.path.join(tt["root_dir"], "root_trust.json")
        root_trust = _load_json(root_path)
        root_trust["signature"] = base64.b64encode(b"invalid signature").decode("ascii")
        _write_json(root_path, root_trust)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(BootstrapTrustError):
                trust_bootstrap._load_root_trust(tt["root_dir"], anchor=anchor)
        finally:
            from tests.v15.test_trust_anchor_runtime import _make_root_trust as _v15_make_root
            restored = _v15_make_root(tt["anchor_priv"], tt["root_priv"])
            _write_json(root_path, restored)

    def test_valid_root_signature_accepted(self, trust_tree):
        """Positive control: a correctly signed root trust is accepted."""
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        root = trust_bootstrap._load_root_trust(tt["root_dir"], anchor=anchor)
        assert root["key_id"] == "test-bootstrap-key-1"


# ---------------------------------------------------------------------------
# P-03: Reject self-signed or attacker-controlled root trust
# ---------------------------------------------------------------------------

class TestP03_RejectSelfSignedRootTrust:
    """P-03: A self-signed root trust (signed with its own key, not the
    anchor key) must be rejected. This is a distinct rejection scenario
    from P-02: here the root trust's internal fingerprint matches its own
    key, but the signature does not chain to the Layer 0 anchor."""

    def test_self_signed_root_trust_rejected(self, trust_tree):
        """Control: a root trust that signs itself is rejected because
        its signature cannot verify against the anchor key."""
        tt = trust_tree
        root_path = os.path.join(tt["root_dir"], "root_trust.json")
        self_signed = _make_self_signed_root_trust(tt["root_priv"])
        _write_json(root_path, self_signed)
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(BootstrapTrustError):
                trust_bootstrap._load_root_trust(tt["root_dir"], anchor=anchor)
        finally:
            from tests.v15.test_trust_anchor_runtime import _make_root_trust as _v15_make_root
            restored = _v15_make_root(tt["anchor_priv"], tt["root_priv"])
            _write_json(root_path, restored)


# ---------------------------------------------------------------------------
# P-04: Bootstrap Trust signature verification
# ---------------------------------------------------------------------------

class TestP04_BootstrapTrustSignatureVerification:
    """P-04: The bootstrap bundle (Layer 2) signature must be verified
    against the independent Layer 1 root key, never self-authenticating.
    A modified document with an invalid signature must be rejected."""

    def test_invalid_bootstrap_signature_rejected(self, trust_tree):
        """Control: corrupting the bootstrap trust signature causes
        rejection at the signature verification step."""
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        root = trust_bootstrap._load_root_trust(
            tt["root_dir"], anchor=anchor)
        bootstrap_path = os.path.join(tt["bootstrap_dir"], "bootstrap_trust.json")
        bt = _load_json(bootstrap_path)
        bt["signature"] = base64.b64encode(b"invalid signature").decode("ascii")
        _write_json(bootstrap_path, bt)
        try:
            with pytest.raises(BootstrapTrustError):
                trust_bootstrap.load_bootstrap_trust_material(
                    tt["bootstrap_dir"], tt["root_dir"], anchor=anchor)
        finally:
            bt_no_sig = {k: v for k, v in bt.items() if k != "signature"}
            sig = _sign_pkcs1v15(tt["root_priv"], _canonical_bytes(bt_no_sig))
            bt["signature"] = sig
            _write_json(bootstrap_path, bt)

    def test_valid_bootstrap_signature_accepted(self, trust_tree):
        """Positive control: a correctly signed bootstrap bundle is accepted."""
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        trust = trust_bootstrap.load_bootstrap_trust_material(
            tt["bootstrap_dir"], tt["root_dir"], anchor=anchor)
        assert trust["key_id"] == "test-bootstrap-key-1"


# ---------------------------------------------------------------------------
# P-05: Exact Python runtime hash pin
# ---------------------------------------------------------------------------

class TestP05_ExactPythonRuntimeHashPin:
    """P-05: The Python interpreter is authenticated by exact SHA-256 of
    its executable bytes against a mandatory pin. A mismatched hash is
    rejected; a missing pin is rejected."""

    def test_runtime_hash_mismatch_rejected(self, trust_tree):
        """Control: authenticate_python_runtime rejects a mismatched hash."""
        tt = trust_tree
        with pytest.raises(BootstrapTrustError):
            trust_bootstrap.authenticate_python_runtime(
                python_exe=tt["python_exe"],
                expected_sha256="00" * 32,
            )

    def test_runtime_hash_match_accepted(self, trust_tree):
        """Positive control: the exact runtime hash is accepted."""
        tt = trust_tree
        result = trust_bootstrap.authenticate_python_runtime(
            python_exe=tt["python_exe"],
            expected_sha256=tt["python_exe_sha"],
        )
        assert result == tt["python_exe"]

    def test_missing_expected_hash_rejected(self, trust_tree):
        """Control: authenticate_python_runtime requires expected_sha256;
        an empty/invalid hash is rejected."""
        tt = trust_tree
        with pytest.raises(BootstrapTrustError):
            trust_bootstrap.authenticate_python_runtime(
                python_exe=tt["python_exe"],
                expected_sha256="not-a-valid-sha256",
            )


# ---------------------------------------------------------------------------
# P-06: Reject PATH-selected interpreter
# ---------------------------------------------------------------------------

class TestP06_RejectPathSelectedInterpreter:
    """P-06: When AC11_PYTHON_EXE is not set, _default_python_exe returns
    None (no sys.executable fallback, no PATH search). An attacker-controlled
    interpreter earlier in PATH must not substitute itself."""

    def test_no_sys_executable_fallback(self, trust_tree):
        """Control: _default_python_exe returns None when AC11_PYTHON_EXE
        is not set — no fallback to sys.executable."""
        old_env = os.environ.pop("AC11_PYTHON_EXE", None)
        try:
            result = trust_bootstrap._default_python_exe()
            assert result is None
        finally:
            if old_env is not None:
                os.environ["AC11_PYTHON_EXE"] = old_env

    def test_pinned_exe_is_used(self, trust_tree):
        """Positive control: when AC11_PYTHON_EXE is set, the exact path
        is returned."""
        tt = trust_tree
        result = trust_bootstrap._default_python_exe()
        assert result == os.path.abspath(tt["python_exe"])


# ---------------------------------------------------------------------------
# P-07: Launcher hash verification
# ---------------------------------------------------------------------------

class TestP07_LauncherHashVerification:
    """P-07: The Python launcher and PowerShell launcher bytes are verified
    against their pinned SHA-256 digests before use. A tampered launcher is
    rejected."""

    def test_python_launcher_hash_mismatch_rejected(self, trust_tree):
        """Control: build_verified_bootstrap_plan rejects a wrong
        python_launcher_sha256 pin."""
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
            with pytest.raises(BootstrapTrustError):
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

    def test_ps_launcher_hash_mismatch_rejected(self, trust_tree):
        """Control: build_verified_bootstrap_plan rejects a wrong
        ps_launcher_sha256 pin."""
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
            with pytest.raises(BootstrapTrustError):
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


# ---------------------------------------------------------------------------
# P-11: Import shadowing protection
# ---------------------------------------------------------------------------

class TestP11_ImportShadowingProtection:
    """P-11: A same-named module at the package root (or earlier on
    sys.path) must not shadow the verified code bytes. A shadow module
    placed at the package root must cause fail-closed rejection."""

    def test_import_shadowing_detected(self, trust_tree):
        """Control: placing a shadowing trust_bootstrap.py at the package
        root causes build_verified_bootstrap_plan to fail closed."""
        tt = trust_tree
        package_root = tt["package_root"]
        shadow_path = os.path.join(package_root, "trust_bootstrap.py")
        # Write a shadow module that is NOT the verified bytes
        with open(shadow_path, "w", encoding="utf-8") as f:
            f.write("# SHADOW MODULE - not the verified trust_bootstrap.py\n")
        try:
            anchor = trust_bootstrap.load_trust_anchor(
                tt["anchor_dir"],
                expected_anchor_fingerprint=tt["anchor_fingerprint"],
            )
            with pytest.raises(BootstrapTrustError):
                trust_bootstrap.build_verified_bootstrap_plan(
                    package_root=tt["package_root"],
                    trust_dir=tt["bootstrap_dir"],
                    root_trust_dir=tt["root_dir"],
                    anchor=anchor,
                )
        finally:
            if os.path.isfile(shadow_path):
                os.unlink(shadow_path)

    def test_no_import_shadowing_with_clean_root(self, trust_tree):
        """Positive control: with no shadow modules at the package root,
        the verified bootstrap plan succeeds."""
        tt = trust_tree
        anchor = trust_bootstrap.load_trust_anchor(
            tt["anchor_dir"],
            expected_anchor_fingerprint=tt["anchor_fingerprint"],
        )
        plan = trust_bootstrap.build_verified_bootstrap_plan(
            package_root=tt["package_root"],
            trust_dir=tt["bootstrap_dir"],
            root_trust_dir=tt["root_dir"],
            anchor=anchor,
        )
        assert plan["status"] == "VERIFIED"
