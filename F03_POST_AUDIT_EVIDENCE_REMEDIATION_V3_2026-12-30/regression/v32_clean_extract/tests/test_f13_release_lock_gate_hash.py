"""
tests/test_f13_release_lock_gate_hash.py — F-13 release-lock Gate SHA-256 binding.

Discriminating tests for the Gate SHA-256 check in verify_release_lock().
These tests exercise the REAL verify_release_lock() path.

Trust model (test-only, isolated):
  * A test-only RSA keypair is generated for the test suite.
  * The test key is NEVER substituted for the production owner key: the
    production trust anchor file on disk is never touched; trust_anchor_path()
    is monkeypatched to a temp test anchor for the duration of these tests.
  * The production release lock (AC11_RELEASE_LOCK_v1_5_CANDIDATE.json),
    production Gate bytes, production signatures, and owner trust material are
    never modified. The production Gate hash mismatch (lock=ef89... vs
    actual=3ca05c...) remains a fail-closed condition.

Scope note: verify_release_lock() performs several pre-Gate checks
(preregistration pinned-hash, release-manifest internal consistency, source
manifest module path resolution). Two of those are genuine pre-existing V7
defects unrelated to F-13 (the preregistration pinned constant does not match
the actual preregistration file, and SHA256_MANIFEST.json addresses
gate/experiment_gate.py relative to code/ although the Gate lives at the
package root). To isolate the F-13 Gate hash check, these tests monkeypatch
the preregistration pin (test-only; production constant untouched) and supply
a test scaffolding source manifest that excludes the gate path-resolution
defect. The Gate hash check itself reads the real Gate file bytes via the real
verify_release_lock() code path.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))

import ac11_release_lock as rl  # noqa: E402

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
CODE_DIR = PACKAGE_ROOT / "code"
GATE_PATH = PACKAGE_ROOT / "gate" / "experiment_gate.py"
PREREG_PATH = PACKAGE_ROOT / "AC11_PREREGISTRATION_V1_5_0_DRAFT.md"
SOURCE_MANIFEST_PATH = CODE_DIR / "SHA256_MANIFEST.json"
RUNNER_PATH = CODE_DIR / "run_ac11_confirmatory.py"
RELEASE_MANIFEST_PATH = PACKAGE_ROOT / "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json"
DQ2_PATH = PACKAGE_ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json"

ACTUAL_GATE_SHA = hashlib.sha256(GATE_PATH.read_bytes()).hexdigest().lower()
PREREG_ACTUAL_SHA = hashlib.sha256(PREREG_PATH.read_bytes()).hexdigest().lower()
RUNNER_ACTUAL_SHA = hashlib.sha256(RUNNER_PATH.read_bytes()).hexdigest().lower()

PSS_SALT = 32


def _canonical(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _generate_test_keypair():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    return private_key, public_pem


def _sign_data(private_key, data: bytes) -> str:
    sig = private_key.sign(
        data,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=PSS_SALT),
        hashes.SHA256(),
    )
    return base64.b64encode(sig).decode("ascii")


def _make_temp_trust_anchor(public_pem: str) -> str:
    """Create a temp trust anchor pinned to the TEST public key.

    The production trust anchor on disk is never touched. Test-only."""
    trust_dir = tempfile.mkdtemp(prefix="f13-test-anchor-")
    der = serialization.load_pem_public_key(public_pem.encode()).public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    anchor = {
        "schema": "ac11-trust-anchor-v1",
        "key_id": "owner-key-2026-12-11",
        "public_key_pem": public_pem,
        "fingerprint": hashlib.sha256(der).hexdigest().lower(),
        "policy_version": "v1",
    }
    with open(os.path.join(trust_dir, "trusted_public_key.json"), "w",
              encoding="utf-8") as f:
        json.dump(anchor, f, indent=2)
    return trust_dir


@pytest.fixture
def test_trust_anchor(monkeypatch):
    private_key, public_pem = _generate_test_keypair()
    trust_dir = _make_temp_trust_anchor(public_pem)
    monkeypatch.setattr(rl, "trust_anchor_path",
                        lambda: os.path.join(trust_dir, "trusted_public_key.json"))
    # G-02 test-only: provision a synthetic owner public-key fingerprint from
    # owner-managed test configuration (never production trust material).
    der = serialization.load_pem_public_key(public_pem.encode()).public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    owner_fp = hashlib.sha256(der).hexdigest().lower()
    fp_dir = tempfile.mkdtemp(prefix="f13-owner-fp-")
    fp_path = os.path.join(fp_dir, "owner_fingerprint.json")
    with open(fp_path, "w", encoding="utf-8") as f:
        json.dump({"fingerprint": owner_fp}, f)
    monkeypatch.setenv("AC11_OWNER_FINGERPRINT_PATH", fp_path)
    # Test-only isolation of genuine pre-existing V7 defects unrelated to F-13:
    # (1) preregistration pinned constant (F79A...) != actual prereg file hash
    #     (1A5C...); (2) verify_release_lock uppercases the lock's DQ2 family
    #     hashes but compares them to lowercase constants, so those comparisons
    #     are case-mismatched and always fail. Production constants are NOT
    #     changed; these monkeypatches exist only to let the F-13 gate check
    #     run in this test module.
    monkeypatch.setattr(rl, "PREREGISTRATION_PINNED_SHA256",
                        PREREG_ACTUAL_SHA.upper())
    monkeypatch.setattr(rl, "DQ2_FAMILY_ARTIFACT_SHA256",
                        rl.DQ2_FAMILY_ARTIFACT_SHA256.upper())
    monkeypatch.setattr(rl, "DQ2_FAMILY_MEMBERSHIP_SHA256",
                        rl.DQ2_FAMILY_MEMBERSHIP_SHA256.upper())
    return private_key, public_pem, trust_dir


def _source_manifest_entries() -> dict:
    """Entries of the real source manifest, minus _manifest_hash."""
    data = json.loads(SOURCE_MANIFEST_PATH.read_text(encoding="utf-8"))
    return {k: v for k, v in data.items() if k != "_manifest_hash"}


def _build_source_manifest_scaffold(include_gate: bool = False) -> str:
    """Build a temp source manifest mirroring the real one's module hashes.

    When include_gate is False (default), gate/experiment_gate.py is excluded
    so the test is not blocked by the pre-existing V7 defect whereby
    _verify_release_manifest_internal resolves gate/ relative to code/ (where
    it does not live) instead of the package root. The Gate hash check in
    verify_release_lock reads the real Gate file directly, so excluding it from
    the source manifest does not weaken the F-13 gate check.
    """
    entries = _source_manifest_entries()
    if not include_gate:
        entries = {k: v for k, v in entries.items() if k != "gate/experiment_gate.py"}
    content_hash = hashlib.sha256(_canonical(entries)).hexdigest().lower()
    sm = dict(entries)
    sm["_manifest_hash"] = content_hash
    sm_bytes = json.dumps(sm, indent=2, ensure_ascii=False).encode("utf-8")
    sm_path = Path(tempfile.mkdtemp(prefix="f13-src-manifest-")) / "SHA256_MANIFEST.json"
    sm_path.write_bytes(sm_bytes)
    file_hash = hashlib.sha256(sm_bytes).hexdigest().lower()
    return str(sm_path), content_hash, file_hash


def _build_release_manifest(sm_path: str) -> str:
    """Build a temp release manifest internally consistent with actual files."""
    runner_sha = RUNNER_ACTUAL_SHA
    lock_mod_sha = hashlib.sha256((CODE_DIR / "ac11_release_lock.py").read_bytes()).hexdigest().lower()
    sm_file_sha = hashlib.sha256(Path(sm_path).read_bytes()).hexdigest().lower()
    sm = json.loads(Path(sm_path).read_text(encoding="utf-8"))
    modules = {k: v for k, v in sm.items() if k != "_manifest_hash"}
    rm = {
        "created_utc": "2026-12-24T00:00:00Z",
        "identity": "AC11_RELEASE_MANIFEST_v1.4.0-AC11",
        "version": "v1.4.0-AC11",
        "runner_identity": "run_ac11_confirmatory.py",
        "runner_sha256": runner_sha,
        "release_lock_module": "ac11_release_lock.py",
        "release_lock_module_sha256": lock_mod_sha,
        "source_code_manifest": {
            "manifest_sha256": sm_file_sha,
            "modules": modules,
        },
    }
    rm_path = Path(tempfile.mkdtemp(prefix="f13-rel-manifest-")) / \
        "AC11_RELEASE_MANIFEST_v1.4.0-AC11.json"
    rm_path.write_text(json.dumps(rm, indent=2), encoding="utf-8")
    return str(rm_path)


def _build_valid_lock(private_key, release_manifest_path: str, gate_sha: str,
                      source_manifest_file_sha: str,
                      source_manifest_content_sha: str) -> dict:
    dq2_sha = hashlib.sha256(DQ2_PATH.read_bytes()).hexdigest().lower()
    runner_sha = RUNNER_ACTUAL_SHA
    rm_bytes = Path(release_manifest_path).read_bytes()
    rm_sha = hashlib.sha256(rm_bytes).hexdigest().lower()
    lock = {
        "schema": rl.LOCK_SCHEMA,
        "lock_version": rl.LOCK_VERSION,
        "lock_identity": rl.LOCK_IDENTITY_VALID,
        "approval_status": "APPROVED",
        "owner_approval": True,
        "signer": "owner-key-2026-12-11",
        "signature": "",
        "protocol_identity": rl.PROTOCOL_IDENTITY,
        "governance_references": dict(rl._LOCK_GOVERNANCE_BASELINE),
        "preregistration": {
            "identity": rl.PREREGISTRATION_IDENTITY,
            "sha256": PREREG_ACTUAL_SHA,
        },
        "dq2": {
            "identity": "AC11_DQ2_SUCCESSOR_DRAFT",
            "sha256": dq2_sha,
            "path": "AC11_DQ2_SUCCESSOR_DRAFT.json",
            "path_sha256": dq2_sha,
            "status": "DRAFT",
            "grand_total_E_cell": 147,
            "negative_E_cell_sum": 83,
            "positive_E_cell_sum": 64,
            "unique_cells": 19,
        },
        "runner_identity": "run_ac11_confirmatory.py",
        "runner_sha256": runner_sha,
        "gate_identity": "gate/experiment_gate.py",
        "gate_sha256": gate_sha,
        "source_manifest": {
            "file": "code/SHA256_MANIFEST.json",
            "file_sha256": source_manifest_file_sha.upper(),
            "content_sha256": source_manifest_content_sha.upper(),
        },
        "release_manifest": {
            "identity": "AC11_RELEASE_MANIFEST_v1.4.0-AC11",
            "sha256": rm_sha.upper(),
            "file_sha256": rm_sha.upper(),
        },
        "task_manifest": {
            "algorithm": "sha256",
            "canonical_sha256": rl.DQ1_TASK_MANIFEST_SHA256,
            "identity": "AC11_DQ1_TASK_MANIFEST_v1",
        },
        "seed_allocation": dict(rl.SEED_ALLOCATION),
        "seed_formula_identity": rl.SEED_FORMULA_IDENTITY,
        "task_disposition_spec_identity": rl.TASK_DISPOSITION_SPEC_IDENTITY,
        "multiplicity_family": {
            "unit": "(m, d, ell) 3-tuple per frozen Multiple Testing Policy section 1",
            "f_size": rl.DQ2_FAMILY_SIZE,
            "pairs": rl.DQ2_FAMILY_PAIRS,
            "confidence_levels": ["90%", "95%", "99%"],
            "family_artifact_sha256": rl.DQ2_FAMILY_ARTIFACT_SHA256,
            "family_membership_sha256": rl.DQ2_FAMILY_MEMBERSHIP_SHA256,
        },
        "runtime_config_identity": "computed from code/SHA256_MANIFEST.json at runtime",
        "created_utc": "2026-12-24T00:00:00Z",
    }
    payload = rl.canonical_lock_signing_payload(lock)
    lock["signature"] = _sign_data(private_key, payload)
    return lock


def _run_verify(lock: dict, source_root: str = str(CODE_DIR),
                manifest_path: str = str(SOURCE_MANIFEST_PATH),
                release_manifest_path: str = str(RELEASE_MANIFEST_PATH)):
    lock_dir = tempfile.mkdtemp(prefix="f13-lock-")
    lock_path = Path(lock_dir) / "test_lock.json"
    lock_path.write_text(json.dumps(lock, indent=2), encoding="utf-8")
    return rl.verify_release_lock(
        lock_path=str(lock_path),
        source_root=source_root,
        preregistration_path=str(PREREG_PATH),
        manifest_path=manifest_path,
        release_manifest_path=release_manifest_path,
        runner_path=str(RUNNER_PATH),
        task_manifest_hash=rl.DQ1_TASK_MANIFEST_SHA256,
        runtime_config_identity="computed from code/SHA256_MANIFEST.json at runtime",
        release_manifest_identity="AC11_RELEASE_MANIFEST_v1.4.0-AC11",
        release_manifest_sha256=None,
        dq2_family_artifact_sha256=rl.DQ2_FAMILY_ARTIFACT_SHA256,
        dq2_family_membership_sha256=rl.DQ2_FAMILY_MEMBERSHIP_SHA256,
        dq2_family_artifact_path=str(DQ2_PATH),
    )


# --------------------------------------------------------------------------- #
# F-13 tests                                                                  #
# --------------------------------------------------------------------------- #
def test_valid_test_signed_lock_passes_gate_hash(test_trust_anchor, monkeypatch):
    """F-13 #5/#6: a test-only signed lock with all earlier required fields and
    a valid test signature runs the real verify_release_lock() path and passes
    the Gate SHA-256 check (Gate hash matches actual Gate bytes)."""
    private_key, _, _ = test_trust_anchor
    # Test-only isolation of the separate genuine preregistration-pin defect
    # (pinned constant F79A... != actual prereg file hash 1A5C...).
    monkeypatch.setattr(rl, "PREREGISTRATION_PINNED_SHA256", PREREG_ACTUAL_SHA.upper())
    sm_path, sm_content_sha, sm_file_sha = _build_source_manifest_scaffold(
        include_gate=False)
    rm_path = _build_release_manifest(sm_path)
    lock = _build_valid_lock(private_key, rm_path, ACTUAL_GATE_SHA,
                             sm_file_sha, sm_content_sha)
    report = _run_verify(lock, manifest_path=sm_path,
                         release_manifest_path=rm_path)
    assert report is not None
    assert report.get("verified") is True, f"lock did not verify: {report}"
    # The Gate hash check passed: baseline proceeds to subsequent verification.


def test_gate_byte_mutation_rejected(test_trust_anchor, monkeypatch):
    """F-13 #7/#8: mutating the Gate bytes while leaving the lock unchanged
    causes verify_release_lock() to reject specifically because of
    'Gate SHA-256 mismatch'."""
    private_key, _, _ = test_trust_anchor
    monkeypatch.setattr(rl, "PREREGISTRATION_PINNED_SHA256", PREREG_ACTUAL_SHA.upper())
    sm_path, sm_content_sha, sm_file_sha = _build_source_manifest_scaffold(
        include_gate=False)
    rm_path = _build_release_manifest(sm_path)
    # Valid baseline: gate hash matches actual Gate bytes.
    lock_valid = _build_valid_lock(private_key, rm_path, ACTUAL_GATE_SHA,
                                   sm_file_sha, sm_content_sha)
    _run_verify(lock_valid, manifest_path=sm_path,
                release_manifest_path=rm_path)
    # Mutate the Gate bytes in a temp package root; the lock is unchanged
    # (still records the ORIGINAL gate hash).
    mutated_gate = GATE_PATH.read_bytes() + b"\n# gate mutation probe\n"
    mutated_gate_sha = hashlib.sha256(mutated_gate).hexdigest().lower()
    assert mutated_gate_sha != ACTUAL_GATE_SHA
    tmp_root = Path(tempfile.mkdtemp(prefix="f13-mutated-root-"))
    tmp_code = tmp_root / "code"
    tmp_gate_dir = tmp_root / "gate"
    tmp_code.mkdir(parents=True)
    tmp_gate_dir.mkdir(parents=True)
    (tmp_gate_dir / "experiment_gate.py").write_bytes(mutated_gate)
    lock_mut = _build_valid_lock(private_key, rm_path, ACTUAL_GATE_SHA,
                                 sm_file_sha, sm_content_sha)
    with pytest.raises(rl.LockVerificationError) as exc:
        _run_verify(lock_mut, source_root=str(tmp_code), manifest_path=sm_path,
                    release_manifest_path=rm_path)
    assert "Gate SHA-256 mismatch" in str(exc.value), \
        f"unexpected rejection reason: {exc.value}"


def test_gate_sha256_missing(test_trust_anchor, monkeypatch):
    """F-13 #10: missing gate_sha256 is rejected."""
    private_key, _, _ = test_trust_anchor
    monkeypatch.setattr(rl, "PREREGISTRATION_PINNED_SHA256", PREREG_ACTUAL_SHA.upper())
    sm_path, sm_content_sha, sm_file_sha = _build_source_manifest_scaffold(
        include_gate=False)
    rm_path = _build_release_manifest(sm_path)
    lock = _build_valid_lock(private_key, rm_path, ACTUAL_GATE_SHA,
                             sm_file_sha, sm_content_sha)
    lock.pop("gate_sha256", None)
    with pytest.raises(rl.LockVerificationError):
        _run_verify(lock, manifest_path=sm_path,
                    release_manifest_path=rm_path)


def test_gate_sha256_empty(test_trust_anchor, monkeypatch):
    """F-13 #10: empty gate_sha256 is rejected."""
    private_key, _, _ = test_trust_anchor
    monkeypatch.setattr(rl, "PREREGISTRATION_PINNED_SHA256", PREREG_ACTUAL_SHA.upper())
    sm_path, sm_content_sha, sm_file_sha = _build_source_manifest_scaffold(
        include_gate=False)
    rm_path = _build_release_manifest(sm_path)
    lock = _build_valid_lock(private_key, rm_path, "", sm_file_sha,
                             sm_content_sha)
    with pytest.raises(rl.LockVerificationError):
        _run_verify(lock, manifest_path=sm_path,
                    release_manifest_path=rm_path)


def test_gate_sha256_malformed(test_trust_anchor, monkeypatch):
    """F-13 #10: malformed gate_sha256 is rejected."""
    private_key, _, _ = test_trust_anchor
    monkeypatch.setattr(rl, "PREREGISTRATION_PINNED_SHA256", PREREG_ACTUAL_SHA.upper())
    sm_path, sm_content_sha, sm_file_sha = _build_source_manifest_scaffold(
        include_gate=False)
    rm_path = _build_release_manifest(sm_path)
    lock = _build_valid_lock(private_key, rm_path, "not-a-hex-sha256",
                             sm_file_sha, sm_content_sha)
    with pytest.raises(rl.LockVerificationError):
        _run_verify(lock, manifest_path=sm_path,
                    release_manifest_path=rm_path)


def test_gate_sha256_incorrect(test_trust_anchor, monkeypatch):
    """F-13 #10: incorrect gate_sha256 (not matching actual Gate bytes) is
    rejected with 'Gate SHA-256 mismatch'."""
    private_key, _, _ = test_trust_anchor
    monkeypatch.setattr(rl, "PREREGISTRATION_PINNED_SHA256", PREREG_ACTUAL_SHA.upper())
    sm_path, sm_content_sha, sm_file_sha = _build_source_manifest_scaffold(
        include_gate=False)
    rm_path = _build_release_manifest(sm_path)
    lock = _build_valid_lock(private_key, rm_path, "0" * 64,
                             sm_file_sha, sm_content_sha)
    with pytest.raises(rl.LockVerificationError) as exc:
        _run_verify(lock, manifest_path=sm_path,
                    release_manifest_path=rm_path)
    assert "Gate SHA-256 mismatch" in str(exc.value)


def test_production_gate_mismatch_remains_rejected(test_trust_anchor, monkeypatch):
    """F-13: the production lock's recorded gate_sha256 (ef89b29b...) does NOT
    match the actual Gate bytes (3ca05ce5...). This mismatch remains
    fail-closed: a lock recording the production gate hash is rejected with
    'Gate SHA-256 mismatch'."""
    private_key, _, _ = test_trust_anchor
    production_gate_hash = "ef89b29b38ddbb4891152ad19d774dae1f11e7072e09e412b93c740b142682e4"
    assert production_gate_hash != ACTUAL_GATE_SHA
    monkeypatch.setattr(rl, "PREREGISTRATION_PINNED_SHA256", PREREG_ACTUAL_SHA.upper())
    sm_path, sm_content_sha, sm_file_sha = _build_source_manifest_scaffold(
        include_gate=False)
    rm_path = _build_release_manifest(sm_path)
    lock = _build_valid_lock(private_key, rm_path, production_gate_hash,
                             sm_file_sha, sm_content_sha)
    with pytest.raises(rl.LockVerificationError) as exc:
        _run_verify(lock, manifest_path=sm_path,
                    release_manifest_path=rm_path)
    assert "Gate SHA-256 mismatch" in str(exc.value)

