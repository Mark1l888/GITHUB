"""
Regression test for D-5: fail-open resume validation.

The validator must be FAIL-CLOSED: every mandatory checkpoint field must be
present AND match. Missing or placeholder ('unknown') values cause REJECT,
never a silent pass. `"unknown" == "unknown"` is NOT sufficient.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))

from ac11_runner_common import validate_checkpoint_provenance, CheckpointRejected

CFG = {
    "code_version": "v1.3.0-AC11-parallel-r2",
    "n_rep": 10000, "n": 300, "n_bootstrap": 2000,
    "block_len": 11, "subsample_b": 6, "alpha": 0.05,
    "ci_levels": [0.90, 0.95, 0.99], "batch_size": 10,
}

SOURCE_HASH = "abc123sourcehash"
PREREG_HASH = "def456prereghash"


def valid_checkpoint():
    return {
        "code_version": CFG["code_version"],
        "schema_version": CFG["code_version"],
        "base_seed": 2026112701,
        "series": "confirm_A",
        "execution_mode": "confirmatory",
        "series_seed": 2026112701,
        "task_manifest_hash": "manifest-hash-xyz",
        "source_content_hash": SOURCE_HASH,
        "prereg_hash": PREREG_HASH,
        "config": dict(CFG),
    }


def test_1_fully_correct_checkpoint_accepted():
    cp = valid_checkpoint()
    assert validate_checkpoint_provenance(
        cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
        "manifest-hash-xyz", context="ok",
        source_content_hash_manifest=lambda: SOURCE_HASH,
        source_content_hash_preregistration=lambda: PREREG_HASH,
    ) is True


def test_2_checkpoint_without_provenance_rejected():
    cp = valid_checkpoint()
    del cp["source_content_hash"]
    del cp["prereg_hash"]
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="noprovenance",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_3_wrong_seed_rejected():
    cp = valid_checkpoint()
    cp["base_seed"] = 999999
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="wrongseed",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_4_wrong_source_hash_rejected():
    cp = valid_checkpoint()
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="wrongsource",
            source_content_hash_manifest=lambda: "different-hash",
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_5_wrong_prereg_hash_rejected():
    cp = valid_checkpoint()
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="wrongprereg",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: "different-prereg",
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_6_wrong_configuration_rejected():
    cp = valid_checkpoint()
    cp["config"] = dict(CFG, n_rep=999)
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="wrongconfig",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_7_wrong_schema_version_rejected():
    cp = valid_checkpoint()
    cp["schema_version"] = "old-version"
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="wrongschema",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_8_mixed_series_a_b_rejected():
    cp = valid_checkpoint()
    cp["series"] = "confirm_B"
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="mixedseries",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_9_old_checkpoint_keys_rejected():
    # Old checkpoint with former 2-tuple-style keys / missing mandatory fields.
    cp = {
        "code_version": "v1.2.0",
        "base_seed": 2026112701,
        "series": "confirm_A",
        # missing source_hash, prereg_hash, execution_mode, series_seed, ...
        "config": dict(CFG),
    }
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="oldkeys",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_10_dev_checkpoint_instead_of_confirmatory_rejected():
    cp = valid_checkpoint()
    cp["execution_mode"] = "dev"
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="devnotconfirmatory",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected")
    except CheckpointRejected:
        pass


def test_unknown_placeholder_never_passes():
    cp = valid_checkpoint()
    cp["source_content_hash"] = "unknown"
    try:
        validate_checkpoint_provenance(
            cp, CFG, 2026112701, "confirm_A", "confirmatory", 2026112701,
            "manifest-hash-xyz", context="unknown",
            source_content_hash_manifest=lambda: SOURCE_HASH,
            source_content_hash_preregistration=lambda: PREREG_HASH,
        )
        raise AssertionError("expected CheckpointRejected for 'unknown' placeholder")
    except CheckpointRejected:
        pass


if __name__ == "__main__":
    test_1_fully_correct_checkpoint_accepted()
    test_2_checkpoint_without_provenance_rejected()
    test_3_wrong_seed_rejected()
    test_4_wrong_source_hash_rejected()
    test_5_wrong_prereg_hash_rejected()
    test_6_wrong_configuration_rejected()
    test_7_wrong_schema_version_rejected()
    test_8_mixed_series_a_b_rejected()
    test_9_old_checkpoint_keys_rejected()
    test_10_dev_checkpoint_instead_of_confirmatory_rejected()
    test_unknown_placeholder_never_passes()
    print("ALL D-5 TESTS PASSED (11 cases)")
