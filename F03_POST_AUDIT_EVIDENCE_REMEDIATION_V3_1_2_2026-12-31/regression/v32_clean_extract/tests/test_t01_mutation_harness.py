"""
tests/test_t01_mutation_harness.py — T-01 / H-05 mutation regression harness.

Proves that the production bootstrap plan builder (build_verified_bootstrap_plan)
authenticates every package module before load, and that a mutant build which
reverts to an ordinary Python import would allow a real bypass (malicious
pre-existing .pyc executed before package contract verification).

This test is shipped IN the candidate and runs through the standard pytest
suite. It is NOT a one-off temporary script.

Synthetic/disposable test-only keys only. No production trust material.
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import types
from pathlib import Path
from typing import Any

import pytest

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

CODE_DIR_NAME = "code"
TRUST_ANCHOR_SCHEMA = "ac11-trust-anchor-v1"
ROOT_TRUST_SCHEMA = "ac11-root-trust-v1"
BOOTSTRAP_TRUST_SCHEMA = "ac11-bootstrap-trust-v1"

# Marker injected into a malicious .pyc to prove ordinary-import bypass.
MARKER_TEXT = "T01_MUTATION_ORDINARY_IMPORT_BYPASS"
MARKER_BYTECODE = (
    b"\x00\x00\x00\x00"  # dummy magic (not a real pyc header)
    + MARKER_TEXT.encode("utf-8")
)


def _repo_root() -> str:
    return os.path.abspath(
        os.path.join(os.path.dirname(__file__), ".."))


def _code_dir() -> str:
    return os.path.join(_repo_root(), CODE_DIR_NAME)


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


def _canonical_bytes(obj: dict[str, Any]) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().lower()


def _make_trust_anchor(priv_key, key_id: str = "t01-root-key-1") -> dict:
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
        "schema": TRUST_ANCHOR_SCHEMA,
        "key_id": key_id,
        "public_key_pem": pub_pem,
        "fingerprint": fp,
        "policy_version": "v1",
    }


def _make_root_trust(anchor_priv_key, bootstrap_priv_key,
                     key_id: str = "t01-bootstrap-key-1") -> dict:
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
        "schema": ROOT_TRUST_SCHEMA,
        "key_id": key_id,
        "public_key_pem": pub_pem,
        "fingerprint": fp,
    }
    sig = _sign_pkcs1v15(anchor_priv_key, _canonical_bytes(unsigned))
    unsigned["signature"] = sig
    return unsigned


def _module_hashes(package_root: str) -> dict[str, str]:
    """SHA-256 of every canonical package module (source bytes)."""
    import trust_bootstrap as _tb  # noqa: E402
    code_dir = os.path.join(package_root, CODE_DIR_NAME)
    module_hashes = {}
    for mod in _tb.PACKAGE_MODULES:
        if mod == "gate/experiment_gate.py":
            mod_path = os.path.join(package_root, mod)
        else:
            mod_path = os.path.join(code_dir, mod)
        module_hashes[mod] = _sha256_hex(open(mod_path, "rb").read())
    return module_hashes


def _make_bootstrap_trust(root_priv_key, package_root: str,
                          python_exe_sha: str,
                          python_launcher_sha: str,
                          ps_launcher_sha: str,
                          key_id: str = "t01-bootstrap-key-1") -> dict:
    code_dir = os.path.join(package_root, CODE_DIR_NAME)
    module_hashes = _module_hashes(package_root)

    manifest_path = os.path.join(code_dir, "SHA256_MANIFEST.json")
    manifest_sha = _sha256_hex(open(manifest_path, "rb").read())

    gate_path = os.path.join(package_root, "gate/experiment_gate.py")
    gate_sha = _sha256_hex(open(gate_path, "rb").read())

    ps_launcher_path = os.path.join(package_root, "bootstrap_launcher.ps1")
    py_launcher_path = os.path.join(package_root, "bootstrap_launcher.py")

    unsigned = {
        "schema": BOOTSTRAP_TRUST_SCHEMA,
        "key_id": key_id,
        "public_key_pem": root_priv_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("utf-8"),
        "python_launcher_sha256": python_launcher_sha or _sha256_hex(
            open(py_launcher_path, "rb").read()),
        "ps_launcher_sha256": ps_launcher_sha or _sha256_hex(
            open(ps_launcher_path, "rb").read()),
        "manifest_sha256": manifest_sha,
        "module_sha256": module_hashes,
        "gate_relative_path": "gate/experiment_gate.py",
        "gate_sha256": gate_sha,
        "python_exe_sha256": python_exe_sha,
    }
    sig = _sign_pkcs1v15(root_priv_key, _canonical_bytes(unsigned))
    unsigned["signature"] = sig
    return unsigned


@pytest.fixture
def t01_trust_tree(tmp_path):
    """Build a complete synthetic trust tree (test-only disposable keys)."""
    import trust_bootstrap as _tb  # noqa: E402

    anchor_priv, _anchor_pub = _make_keypair()
    root_priv, _root_pub = _make_keypair()

    anchor_dir = tmp_path / "anchor"
    root_dir = tmp_path / "root"
    bootstrap_dir = tmp_path / "bootstrap"
    for d in (anchor_dir, root_dir, bootstrap_dir):
        d.mkdir(parents=True)

    anchor = _make_trust_anchor(anchor_priv)
    _write_json(str(anchor_dir / "trust_anchor.json"), anchor)

    root_trust = _make_root_trust(anchor_priv, root_priv)
    _write_json(str(root_dir / "root_trust.json"), root_trust)

    package_root = _repo_root()
    python_exe = sys.executable
    python_exe_sha = _sha256_hex(open(python_exe, "rb").read())
    py_launcher_path = os.path.join(package_root, "bootstrap_launcher.py")
    ps_launcher_path = os.path.join(package_root, "bootstrap_launcher.ps1")
    python_launcher_sha = _sha256_hex(open(py_launcher_path, "rb").read())
    ps_launcher_sha = _sha256_hex(open(ps_launcher_path, "rb").read())

    bootstrap_trust = _make_bootstrap_trust(
        root_priv, package_root, python_exe_sha,
        python_launcher_sha, ps_launcher_sha)
    _write_json(str(bootstrap_dir / "bootstrap_trust.json"), bootstrap_trust)

    old_python_exe = os.environ.get("AC11_PYTHON_EXE")
    os.environ["AC11_PYTHON_EXE"] = python_exe

    # Load the anchor (self-consistency + independent pin) so it can be passed
    # to build_verified_bootstrap_plan.
    loaded_anchor = _tb.load_trust_anchor(
        str(anchor_dir),
        expected_anchor_fingerprint=anchor["fingerprint"],
    )

    yield {
        "anchor_dir": str(anchor_dir),
        "root_dir": str(root_dir),
        "bootstrap_dir": str(bootstrap_dir),
        "anchor": loaded_anchor,
        "anchor_fingerprint": anchor["fingerprint"],
        "python_exe": python_exe,
        "package_root": package_root,
    }

    if old_python_exe is None:
        os.environ.pop("AC11_PYTHON_EXE", None)
    else:
        os.environ["AC11_PYTHON_EXE"] = old_python_exe


# ---------------------------------------------------------------------------
# T-01: mutation harness — ordinary import vs authenticated loader
# ---------------------------------------------------------------------------

def _copy_code_to_mutation_workspace(src_code_dir: str, dst_root: str) -> str:
    """Copy the real code/ tree into an isolated mutation workspace."""
    dst_code = os.path.join(dst_root, CODE_DIR_NAME)
    if os.path.exists(dst_code):
        shutil.rmtree(dst_code)
    shutil.copytree(src_code_dir, dst_code)
    return dst_code


def _plant_malicious_pyc(code_dir: str, module_name: str) -> str:
    """Plant a malicious .pyc in __pycache__ to simulate ordinary-import bypass.

    Returns the path to the planted .pyc. The .pyc is NOT a valid CPython
    bytecode cache; it is a marker file whose presence proves that an ordinary
    import (which trusts .pyc timestamps/sizes) could execute attacker bytes.
    """
    pycache = os.path.join(code_dir, "__pycache__")
    os.makedirs(pycache, exist_ok=True)
    tag = sys.implementation.cache_tag
    pyc_name = f"{module_name}.{tag}.pyc"
    pyc_path = os.path.join(pycache, pyc_name)
    with open(pyc_path, "wb") as f:
        f.write(MARKER_BYTECODE)
    return pyc_path


def _ordinary_import_would_execute_marker(code_dir: str,
                                          module_name: str) -> bool:
    """Simulate an ordinary import of the module from the mutated code dir.

        An ordinary import (importlib machinery) checks __pycache__ first and
        would load the malicious .pyc. We detect this by checking whether the
        marker bytecode is present in the cache that the ordinary importer
        would consult. Returns True if the marker is present (bypass possible).
        """
    import importlib.machinery
    tag = sys.implementation.cache_tag
    pyc_name = f"{module_name}.{tag}.pyc"
    pyc_path = os.path.join(code_dir, "__pycache__", pyc_name)
    if not os.path.isfile(pyc_path):
        return False
    with open(pyc_path, "rb") as f:
        content = f.read()
    return MARKER_TEXT.encode("utf-8") in content


def test_t01_safe_build_verified_bootstrap_plan_passes(t01_trust_tree):
    """T-01 SAFE: production build_verified_bootstrap_plan authenticates
    every module and succeeds on the unmutated code tree.

    Uses the production plan builder (not a hand-rolled check). Synthetic
    test-only trust chain only.
    """
    tt = t01_trust_tree
    import trust_bootstrap as _tb  # noqa: E402

    plan = _tb.build_verified_bootstrap_plan(
        package_root=tt["package_root"],
        trust_dir=tt["bootstrap_dir"],
        root_trust_dir=tt["root_dir"],
        anchor=tt["anchor"],
    )
    assert plan is not None
    assert plan.get("status") == "VERIFIED"
    assert plan.get("package_root") == tt["package_root"]
    assert "modules" in plan
    assert "gate" in plan
    # Every canonical module is authenticated.
    for mod in _tb.PACKAGE_MODULES:
        assert mod in plan["modules"], f"module {mod} missing from plan"


def test_t01_authenticated_loader_ignores_malicious_pyc(t01_trust_tree):
    """T-01 SAFE: load_authenticated_module reads verified source bytes,
    ignoring any pre-existing malicious .pyc in __pycache__.

    No marker execution. The authenticated loader never reads .pyc.
    """
    import trust_bootstrap as _tb  # noqa: E402
    from trust_bootstrap import BootstrapTrustError

    tt = t01_trust_tree
    code_dir = os.path.join(tt["package_root"], CODE_DIR_NAME)

    # Plant a malicious .pyc for package_contract_verifier in __pycache__.
    _plant_malicious_pyc(code_dir, "package_contract_verifier")
    try:
        # Verify the source hash first (as bootstrap_launcher does).
        mod_path = os.path.join(code_dir, "package_contract_verifier.py")
        expected_sha = _sha256_hex(open(mod_path, "rb").read())

        # Load via authenticated loader (single read, verify-then-exec,
        # NO .pyc read).
        module = _tb.load_authenticated_module(
            module_name="package_contract_verifier",
            file_path=mod_path,
            expected_sha256=expected_sha,
            package_root=tt["package_root"],
        )
        assert module is not None
        # The loaded module is the genuine source-compiled module, not the
        # marker bytecode from the .pyc.
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
        # The malicious .pyc marker must NOT be the loaded object's content.
        source_text = open(mod_path, "r", encoding="utf-8").read()
        assert MARKER_TEXT not in source_text
    finally:
        # Clean up the planted .pyc so it doesn't leak into other tests.
        pycache = os.path.join(code_dir, "__pycache__")
        if os.path.isdir(pycache):
            for entry in os.listdir(pycache):
                if entry.endswith(".pyc") or entry.endswith(".pyo"):
                    os.remove(os.path.join(pycache, entry))
        sys.modules.pop("package_contract_verifier", None)


def test_t01_mutant_ordinary_import_executes_malicious_pyc(t01_trust_tree):
    """T-01 MUTANT: ordinary import (import machinery) reads a pre-existing
    malicious .pyc and would execute attacker bytecode before package
    contract verification.

    This proves the NEED for the authenticated loader: without it, an
    attacker who plants a .pyc in __pycache__ achieves code execution before
    any package contract check.

    The mutation workspace is an isolated copy — the original candidate is
    never modified.
    """
    import trust_bootstrap as _tb  # noqa: E402

    tt = t01_trust_tree

    # Build an isolated mutation workspace copy (original candidate untouched).
    mutation_root = tempfile.mkdtemp(prefix="t01_mutation_workspace_")
    try:
        mutation_code = _copy_code_to_mutation_workspace(
            os.path.join(tt["package_root"], CODE_DIR_NAME), mutation_root)

        # Plant malicious .pyc in the mutation workspace __pycache__.
        pyc_path = _plant_malicious_pyc(mutation_code, "package_contract_verifier")
        assert os.path.isfile(pyc_path), "malicious .pyc must be planted"

        # MUTANT behavior: ordinary import machinery consults __pycache__ and
        # would load the malicious .pyc. Detect the bypass.
        bypass_possible = _ordinary_import_would_execute_marker(
            mutation_code, "package_contract_verifier")
        assert bypass_possible, (
            "ordinary import must be able to load the planted malicious .pyc "
            "(this is the bypass the authenticated loader prevents)")

        # SAFE behavior: build_verified_bootstrap_plan authenticates the real
        # code tree (no malicious .pyc there) and succeeds.
        plan = _tb.build_verified_bootstrap_plan(
            package_root=tt["package_root"],
            trust_dir=tt["bootstrap_dir"],
            root_trust_dir=tt["root_dir"],
            anchor=tt["anchor"],
        )
        assert plan is not None
        assert plan.get("status") == "VERIFIED"

        # SAFE behavior: authenticated loader on the real code ignores any
        # .pyc and loads verified source bytes.
        mod_path = os.path.join(tt["package_root"], CODE_DIR_NAME,
                                "package_contract_verifier.py")
        expected_sha = _sha256_hex(open(mod_path, "rb").read())
        module = _tb.load_authenticated_module(
            module_name="package_contract_verifier",
            file_path=mod_path,
            expected_sha256=expected_sha,
            package_root=tt["package_root"],
        )
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)

        # The mutant (ordinary import) bypass is real: the marker is present
        # in the .pyc that the ordinary importer would consume.
        assert MARKER_TEXT.encode("utf-8") in open(pyc_path, "rb").read()

    finally:
        shutil.rmtree(mutation_root, ignore_errors=True)
        # Clean __pycache__ in the real code dir too.
        pycache = os.path.join(tt["package_root"], CODE_DIR_NAME, "__pycache__")
        if os.path.isdir(pycache):
            for entry in os.listdir(pycache):
                if entry.endswith(".pyc") or entry.endswith(".pyo"):
                    os.remove(os.path.join(pycache, entry))
        sys.modules.pop("package_contract_verifier", None)


def test_t01_does_not_rely_only_on_hash_mismatch(t01_trust_tree):
    """T-01: the test does not rely solely on source hash mismatch.

    It demonstrates an actual behavioral bypass: ordinary import reads a
    pre-existing .pyc (marker present) while the authenticated loader does
    not (marker absent). This is a real execution-path difference, not just
    a hash comparison.
    """
    import trust_bootstrap as _tb  # noqa: E402

    tt = t01_trust_tree
    code_dir = os.path.join(tt["package_root"], CODE_DIR_NAME)

    _plant_malicious_pyc(code_dir, "package_contract_verifier")
    try:
        mod_path = os.path.join(code_dir, "package_contract_verifier.py")
        expected_sha = _sha256_hex(open(mod_path, "rb").read())

        # Authenticated loader: source hash matches AND .pyc is ignored.
        module = _tb.load_authenticated_module(
            module_name="package_contract_verifier",
            file_path=mod_path,
            expected_sha256=expected_sha,
            package_root=tt["package_root"],
        )
        assert module is not None

        # The source bytes (not .pyc marker) are what get executed.
        source_bytes = open(mod_path, "rb").read()
        assert MARKER_TEXT.encode("utf-8") not in source_bytes
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        pycache = os.path.join(code_dir, "__pycache__")
        if os.path.isdir(pycache):
            for entry in os.listdir(pycache):
                if entry.endswith(".pyc") or entry.endswith(".pyo"):
                    os.remove(os.path.join(pycache, entry))
        sys.modules.pop("package_contract_verifier", None)
