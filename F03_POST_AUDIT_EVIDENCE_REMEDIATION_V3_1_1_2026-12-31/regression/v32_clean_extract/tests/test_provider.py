"""Test provider module for DEP-10 allow-list integration tests.

This module provides a real (non-synthetic) ExternalCheckpoint implementation
used exclusively by test_dep10_external_checkpoint.py to prove the allow-list
loading path works. Not a production service or TPM.
"""

from d9_attestation import ExternalCheckpoint, ReplayRegistryNotProvisioned


class RecordingCheckpoint(ExternalCheckpoint):
    """A real (non-synthetic) ExternalCheckpoint for integration testing."""

    def __init__(self, project_id, registry_identity):
        self._project_id = project_id
        self._registry_identity = registry_identity
        self._generation = 0
        self.calls = []

    def identity(self):
        return {
            "project_id": self._project_id,
            "registry_identity": self._registry_identity,
            "provider_public_key_sha256": "0" * 64,
            "protocol": "test-protocol",
            "version": "0.0.0-test",
            "endpoint_identity": "test-endpoint",
        }

    def read_generation(self):
        return self._generation

    def advance(self, expected_generation, new_generation, project_id,
                registry_identity):
        if project_id != self._project_id \
                or registry_identity != self._registry_identity:
            raise ReplayRegistryNotProvisioned("provider identity mismatch")
        if expected_generation != self._generation:
            raise ReplayRegistryNotProvisioned("stale CAS")
        self.calls.append((expected_generation, new_generation))
        self._generation = new_generation

    def is_available(self):
        return True

    def attest(self, nonce, transaction_id, freshness_seconds):
        import hashlib as _hashlib
        import hmac as _hmac
        from d9_attestation import _canonical_bytes, _utc_now_iso
        payload = {
            "provider_identity": self.identity(),
            "nonce": nonce,
            "transaction_id": transaction_id,
            "generation": self.read_generation(),
            "freshness_seconds": freshness_seconds,
            "issued_at": _utc_now_iso(),
        }
        mac = _hmac.new(
            b"test-attestation-key",
            _canonical_bytes(payload),
            _hashlib.sha256,
        ).hexdigest()
        return {
            "attestation": payload,
            "signature": mac,
            "signature_algorithm": "HMAC-SHA256 (test only)",
        }
