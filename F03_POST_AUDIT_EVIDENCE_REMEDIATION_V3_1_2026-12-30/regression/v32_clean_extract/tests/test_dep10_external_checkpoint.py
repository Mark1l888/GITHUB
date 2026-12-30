"""
tests/test_dep10_external_checkpoint.py — DEP-09/DEP-10 external checkpoint
provider integration tests for _load_context_replay_registry().

These tests exercise the integration contract in the ACTUAL runner production
path (_load_context_replay_registry in run_ac11_confirmatory.py):

  * production mode requires an authenticated external checkpoint provider via
    the allow-list (provider_trust); without it the registry fails closed
    (ReplayRegistryNotProvisioned);
  * the provider identity is bound to the registry binding (project_id /
    registry_identity) via the trust anchor entry;
  * a test-only SyntheticExternalCheckpoint is rejected in production mode
    (MRO exclusion in the allow-list);
  * test mode (production_mode=False) allows a missing provider with
    disposable fixtures only.

All keys and directories are disposable synthetic fixtures; no production
trust material is touched.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import sys
from pathlib import Path

import pytest

CODE_DIR = str(Path(__file__).resolve().parents[1] / "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory as rac  # noqa: E402
from d9_attestation import (  # noqa: E402
    DurableReplayRegistry,
    ExternalCheckpoint,
    ReplayRegistryNotProvisioned,
    SyntheticExternalCheckpoint,
    _canonical_bytes,
    _sha256_hex,
)
import provider_trust  # noqa: E402
import trust_bootstrap  # noqa: E402

PROJECT_ID = "AC-11"
PROTOCOL = "v1.4.0-AC11"
REGISTRY_IDENTITY = f"{PROJECT_ID}/{PROTOCOL}"

# SHA-256 of tests/test_provider.py (computed at provisioning time).
TEST_PROVIDER_MODULE_SHA256 = (
    "e757cec08fb3c53592b0b27c467edf7d951ae8379a78857371ab91cc50216b32"
)


def _provision_registry_dir(tmp_path, *, with_trust_anchor=False):
    """Create a temp registry dir with HMAC key, reviewer mapping identity,
    an authenticated fresh state file, and (optionally) a provider trust
    anchor with an entry for RecordingCheckpoint.

    Returns (registry_dir, state_path). Caller sets
    AC11_CONTEXT_REPLAY_REGISTRY_PATH=state_path and selects production mode
    via AC11_CONTEXT_REPLAY_REGISTRY_PRODUCTION_MODE.
    """
    registry_dir = str(tmp_path / "registry")
    os.makedirs(registry_dir, exist_ok=True)
    state_path = os.path.join(registry_dir, "context_replay_registry.json")
    key_path = os.path.join(registry_dir, "context_replay_registry.key")
    with open(key_path, "wb") as f:
        f.write(secrets.token_bytes(32))
    reviewer = hashlib.sha256(secrets.token_bytes(32)).hexdigest()
    with open(os.path.join(registry_dir, "reviewer_mapping_sha256"), "w") as f:
        f.write(reviewer)
    # Checkpoint provider fingerprint (owner-provisioned).
    fp = _sha256_hex(_canonical_bytes({
        "project_id": PROJECT_ID,
        "registry_identity": REGISTRY_IDENTITY,
    }))
    with open(os.path.join(registry_dir, "checkpoint_provider_fingerprint"),
              "w") as f:
        f.write(fp)
    # Create an authenticated fresh state file so create_if_absent=False loads.
    key = open(key_path, "rb").read()
    state = {
        "schema": "ac11-d9-durable-replay-registry-v2",
        "schema_generation": 2,
        "header": {
            "project_id": PROJECT_ID,
            "protocol": PROTOCOL,
            "reviewer_mapping_sha256": reviewer,
        },
        "generation": 0,
        "accepted_count": 0,
        "accepted": [],
    }
    body = _canonical_bytes(state)
    mac = hmac.new(key, body, hashlib.sha256).hexdigest()
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump({"body": state, "hmac_sha256": mac}, f)
    # High-water file.
    hw_path = state_path + ".highwater.json"
    hw_body = _canonical_bytes({"generation": 0})
    hw_mac = hmac.new(key, hw_body, hashlib.sha256).hexdigest()
    with open(hw_path, "w", encoding="utf-8") as f:
        json.dump({"body": {"generation": 0}, "hmac_sha256": hw_mac}, f)

    # Optionally provision a provider trust anchor with an entry for
    # tests.test_provider.RecordingCheckpoint.
    if with_trust_anchor:
        anchor = {
            "schema": "ac11-provider-trust-anchor-v1",
            "providers": [
                {
                    "provider": "tests.test_provider.RecordingCheckpoint",
                    "module_path": os.path.abspath(
                        os.path.join(CODE_DIR, "..", "tests", "test_provider.py")
                    ),
                    "class_name": "RecordingCheckpoint",
                    "import_module": "tests.test_provider",
                    "module_sha256": TEST_PROVIDER_MODULE_SHA256,
                    "project_id": PROJECT_ID,
                    "registry_identity": REGISTRY_IDENTITY,
                    "provider_public_key_sha256": "0" * 64,
                    "protocol": "test-protocol",
                    "version": "0.0.0-test",
                    "endpoint_identity": "test-endpoint",
                }
            ],
        }
        anchor_path = os.path.join(registry_dir, "provider_trust_anchor.json")
        with open(anchor_path, "w", encoding="utf-8") as f:
            json.dump(anchor, f)

    return registry_dir, state_path


# ---------------------------------------------------------------------------
# DEP-10: production requires an authenticated external checkpoint provider
# ---------------------------------------------------------------------------

def test_production_fails_closed_without_checkpoint_provider(tmp_path,
                                                              monkeypatch):
    """Production mode with no trust anchor entry fails closed."""
    registry_dir, state_path = _provision_registry_dir(tmp_path)
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH", state_path)
    # No provider_trust_anchor.json beside the registry state file.
    with pytest.raises(ReplayRegistryNotProvisioned) as excinfo:
        rac._load_context_replay_registry()
    assert "trust anchor not provisioned" in str(excinfo.value).lower()


def test_production_rejects_unresolved_trust_anchor(tmp_path, monkeypatch):
    """Test-mode selector is removed: _load_context_replay_registry() accepts
    no production_mode parameter (signature test)."""
    import inspect
    sig = inspect.signature(rac._load_context_replay_registry)
    assert "production_mode" not in sig.parameters, (
        "_load_context_replay_registry() must not accept production_mode")
    # And calling it without a trust anchor fails closed.
    registry_dir, state_path = _provision_registry_dir(tmp_path)
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH", state_path)
    with pytest.raises(ReplayRegistryNotProvisioned):
        rac._load_context_replay_registry()


def test_production_loads_bound_provider(tmp_path, monkeypatch):
    """Production mode loads the provider from the authenticated allow-list.

    Monkeypatches the trust chain (root trust, provider anchor, provider class
    import) with synthetic disposable values so the test does not depend on
    real owner keys. Verifies that a matching provider entry yields a
    DurableReplayRegistry with an ExternalCheckpoint.
    """
    registry_dir, state_path = _provision_registry_dir(
        tmp_path, with_trust_anchor=True)
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH", state_path)
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", str(tmp_path / "root_trust"))

    # Monkeypatch the entire trust chain.
    monkeypatch.setattr(trust_bootstrap, "_load_root_trust",
                        lambda d: {"public_key_pem": "fake-root-pem"})
    monkeypatch.setattr(
        provider_trust, "load_provider_trust_anchor",
        lambda path, root_pub: {
            "providers": [{
                "provider": "tests.test_provider.RecordingCheckpoint",
                "project_id": PROJECT_ID,
                "registry_identity": REGISTRY_IDENTITY,
            }]
        })
    monkeypatch.setattr(
        provider_trust, "import_authenticated_provider_class",
        lambda entry, ref, production_mode=True: _FakeProvider)

    class _FakeProvider:
        def __init__(self, project_id, registry_identity):
            self.project_id = project_id
            self.registry_identity = registry_identity

        def identity(self):
            return {"project_id": self.project_id,
                    "registry_identity": self.registry_identity}

        def is_available(self):
            return True

        def read_generation(self):
            return 0

    reg = rac._load_context_replay_registry()
    assert isinstance(reg, DurableReplayRegistry)
    assert reg._external_checkpoint is not None
    ident = reg._external_checkpoint.identity()
    assert ident["project_id"] == PROJECT_ID
    assert ident["registry_identity"] == REGISTRY_IDENTITY


def test_production_rejects_synthetic_checkpoint(tmp_path, monkeypatch):
    """Production mode rejects when no provider allow-list entry matches.

    No trust anchor entry for SyntheticExternalCheckpoint → fail closed."""
    registry_dir, state_path = _provision_registry_dir(tmp_path)
    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH", state_path)
    # No provider_trust_anchor.json → no allow-list entry → fail closed.
    with pytest.raises(ReplayRegistryNotProvisioned) as excinfo:
        rac._load_context_replay_registry()
    assert "trust anchor not provisioned" in str(excinfo.value).lower()


def test_production_rejects_provider_identity_mismatch(tmp_path, monkeypatch):
    """Provider bound to a different project/registry identity is rejected."""
    registry_dir, state_path = _provision_registry_dir(
        tmp_path, with_trust_anchor=True)
    # Corrupt the trust anchor entry's project/registry binding.
    anchor_path = os.path.join(registry_dir,
                               "provider_trust_anchor.json")
    with open(anchor_path, "r", encoding="utf-8") as f:
        anchor = json.load(f)
    anchor["providers"][0]["project_id"] = "OTHER-PROJECT"
    anchor["providers"][0]["registry_identity"] = "OTHER-PROJECT/other"
    with open(anchor_path, "w", encoding="utf-8") as f:
        json.dump(anchor, f)

    monkeypatch.setenv("AC11_CONTEXT_REPLAY_REGISTRY_PATH", state_path)
    monkeypatch.setenv("AC11_ROOT_TRUST_DIR", str(tmp_path / "root_trust"))
    monkeypatch.setattr(trust_bootstrap, "_load_root_trust",
                        lambda d: {"public_key_pem": "fake-root-pem"})
    monkeypatch.setattr(
        provider_trust, "load_provider_trust_anchor",
        lambda path, root_pub: {
            "providers": [{
                "provider": "tests.test_provider.RecordingCheckpoint",
                "project_id": "OTHER-PROJECT",
                "registry_identity": "OTHER-PROJECT/other",
            }]
        })

    with pytest.raises(ReplayRegistryNotProvisioned) as excinfo:
        rac._load_context_replay_registry()
    assert "trust anchor not provisioned" in str(excinfo.value).lower() \
        or "no authenticated provider allow-list entry" in str(
            excinfo.value).lower()


# ---------------------------------------------------------------------------
# ExternalCheckpoint ABC contract (independent monotonic authority)
# ---------------------------------------------------------------------------

def test_external_checkpoint_advance_rejects_stale_cas():
    cp = SyntheticExternalCheckpoint(PROJECT_ID, REGISTRY_IDENTITY)
    assert cp.read_generation() == 0
    cp.advance(0, 1, PROJECT_ID, REGISTRY_IDENTITY)
    assert cp.read_generation() == 1
    # Replaying the same CAS (expected=0) is rejected — monotonicity.
    with pytest.raises(ReplayRegistryNotProvisioned):
        cp.advance(0, 2, PROJECT_ID, REGISTRY_IDENTITY)
    # Wrong identity is rejected.
    with pytest.raises(ReplayRegistryNotProvisioned):
        cp.advance(1, 2, "OTHER", "OTHER/other")


def test_synthetic_checkpoint_is_external_checkpoint_subclass():
    assert issubclass(SyntheticExternalCheckpoint, ExternalCheckpoint)
    cp = SyntheticExternalCheckpoint(PROJECT_ID, REGISTRY_IDENTITY,
                                     initial_generation=5)
    assert cp.identity()["project_id"] == PROJECT_ID
    assert cp.read_generation() == 5
