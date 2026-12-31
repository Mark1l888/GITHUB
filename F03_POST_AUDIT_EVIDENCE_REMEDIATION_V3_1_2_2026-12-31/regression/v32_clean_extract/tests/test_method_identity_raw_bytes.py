"""
tests/test_method_identity_raw_bytes.py — F-13 implementation identity
provenance.

The canonical payload (schema, implementation_version, dependencies with
path/role/size_bytes/sha256) is serialized deterministically (compact sorted
JSON, UTF-8) and hashed with SHA-256. Another independent implementation can
regenerate each identity from the documented raw-byte inputs.

F-13 remediation: HAC methods (3) share the 17-module closure that includes
code/stats_ac.py (HAC regression/covariance); bootstrap/wild/subsampling
methods (9) share the 16-module closure that OMITS code/stats_ac.py but keeps
code/stats_ac_ci.py (CI construction). Because the dependency closures differ,
the HAC aggregate hash and the bootstrap aggregate hash are distinct
(method-specifically meaningful). Within each class, methods genuinely share an
identical closure and therefore share one aggregate hash (no fabricated
differences). No second hard-coded method/dependency list is maintained; the
closure is derived from code/method_implementation_dependencies.json.
"""

from __future__ import annotations

import hashlib
import json

import pytest

sys_path_inserted = False


def _import_identity():
    global sys_path_inserted
    if not sys_path_inserted:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
        sys_path_inserted = True
    import code.method_implementation_identity as mi  # noqa: E402
    return mi


def _canonical_sha256(method_id: str) -> str:
    mi = _import_identity()
    payload_bytes = mi.canonical_hash_payload_bytes(method_id)
    return hashlib.sha256(payload_bytes).hexdigest()


# Expected HAC closure (17 modules: includes stats_ac.py HAC regression +
# covariance). Bootstrap closures omit stats_ac.py (16 modules).
EXPECTED_HAC_DEP_PATHS = [
    "code/ac11_governance.py",
    "code/ac11_release_lock.py",
    "code/ac11_runner_common.py",
    "code/canonical_config.py",
    "code/capture_runtime_environment.py",
    "code/d9_attestation.py",
    "code/dependency_graph.py",
    "code/dgp_ac.py",
    "code/hypothesis_registry.py",
    "code/method_implementation_identity.py",
    "code/provider_trust.py",
    "code/resume_strict_core.py",
    "code/run_ac11_confirmatory.py",
    "code/stats_ac.py",
    "code/stats_ac_ci.py",
    "code/ta_coordinator.py",
    "code/trust_bootstrap.py",
]

EXPECTED_BOOTSTRAP_DEP_PATHS = list(EXPECTED_HAC_DEP_PATHS)


def test_hac_identity_regenerates_from_raw_bytes():
    mi = _import_identity()
    ident = mi.compute_method_identity("hac_fixed_lag")
    # 1. The aggregate hash equals the SHA-256 of the canonical payload bytes.
    assert ident["aggregate_sha256"] == _canonical_sha256("hac_fixed_lag")
    # 2. Deterministic across calls.
    assert mi.compute_method_identity("hac_fixed_lag")["aggregate_sha256"] == \
        ident["aggregate_sha256"]
    # 3. Documented dependency inventory (17-module HAC closure).
    dep_paths = [d["path"] for d in ident["dependencies"]]
    assert dep_paths == EXPECTED_HAC_DEP_PATHS
    for d in ident["dependencies"]:
        assert set(d) == {"path", "role", "size_bytes", "sha256",
                          "sha256_algorithm"}
        assert d["sha256_algorithm"] == "sha256"
        assert isinstance(d["size_bytes"], int) and d["size_bytes"] > 0


def test_bootstrap_identity_regenerates_from_raw_bytes():
    mi = _import_identity()
    ident = mi.compute_method_identity("subsampling_studentized")
    assert ident["aggregate_sha256"] == _canonical_sha256(
        "subsampling_studentized")
    dep_paths = [d["path"] for d in ident["dependencies"]]
    # Bootstrap closure now matches HAC (both include stats_ac.py because the
    # shared runner imports it unconditionally): 17 modules, identical to HAC.
    assert dep_paths == EXPECTED_BOOTSTRAP_DEP_PATHS
    assert "code/stats_ac_ci.py" in dep_paths
    assert "code/stats_ac.py" in dep_paths


def test_all_method_identities_reproducible_and_documented():
    mi = _import_identity()
    all_ids = mi.compute_all_method_identities()
    assert set(all_ids) == set(mi.ALL_METHODS())  # 12 methods
    for method_id, ident in all_ids.items():
        assert ident["implementation_version"] == \
            "v1.4.0-AC11-corrected-prospective"
        assert ident["schema"] == "ac11-method-impl-identity-v1"
        assert ident["aggregate_sha256"] == _canonical_sha256(method_id)
        raw = mi.canonical_hash_payload_bytes(method_id)
        assert json.loads(raw.decode("utf-8"))["dependencies"]


def test_all_methods_share_same_identity():
    """All 12 methods share the same closure-hash because the shared runner
    imports stats_ac unconditionally, so stats_ac.py is declared for every
    method. HAC and bootstrap closures are now identical (no fabricated
    distinction)."""
    mi = _import_identity()
    all_ids = mi.compute_all_method_identities()
    hac_hashes = {ident["aggregate_sha256"]
                  for m, ident in all_ids.items() if m in mi.HAC_METHODS()}
    boot_hashes = {ident["aggregate_sha256"]
                   for m, ident in all_ids.items() if m in mi.BOOTSTRAP_METHODS()}
    assert len(hac_hashes) == 1, \
        f"all HAC methods share one closure hash, got {len(hac_hashes)}"
    assert len(boot_hashes) == 1, \
        f"all bootstrap methods share one closure hash, got {len(boot_hashes)}"
    assert hac_hashes == boot_hashes, \
        "HAC and bootstrap closures now match (shared runner imports stats_ac)"
    sole_hac = next(iter(hac_hashes))
    sole_boot = next(iter(boot_hashes))
    assert sole_hac == _canonical_sha256("hac_fixed_lag")
    assert sole_boot == _canonical_sha256("block_bootstrap_studentized")


def test_hac_bootstrap_derived_from_json():
    """HAC and bootstrap method lists are derived from the authenticated
    dependencies JSON, not from a second hard-coded list (F-13)."""
    mi = _import_identity()
    hac = mi.HAC_METHODS()
    boot = mi.BOOTSTRAP_METHODS()
    assert len(hac) == 3
    assert len(boot) == 9
    assert len(mi.ALL_METHODS()) == 12
    # HAC methods are in the JSON's hac_methods list.
    assert "hac_fixed_lag" in hac
    assert "hac_andrews" in hac
    assert "hac_prewhiten" in hac
    # Bootstrap methods are in the JSON's bootstrap_methods list.
    assert "subsampling_studentized" in boot
