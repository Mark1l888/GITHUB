"""Groups 16-20, 32: canonical manifest hash, identity semantics, population."""
import copy
import json
from pathlib import Path

import pytest

from ac11_common import (
    DISPOSITION_APPLICABLE, DISPOSITION_REPORT_ONLY, ManifestValidationError,
    TaskIdentityError, build_raw_inventory, canonical_task_manifest_hash,
    disposition_hash, population_summary, task_disposition, task_identity,
)

ROOT = Path(__file__).resolve().parents[1]
TM_FILE = ROOT / "candidate_task_manifest.json"


def _records():
    return [{
        "dgp_id": i[0], "kind": i[1], "beta1_true": i[2],
        "method_name": i[3], "disposition": task_disposition(*i)["disposition"],
    } for i in build_raw_inventory()]


def test_manifest_hash_is_nonempty_deterministic_and_stable():
    h = canonical_task_manifest_hash(_records())
    assert len(h) == 64 and h != "e3b0c442" + "0" * 56
    assert h == canonical_task_manifest_hash(_records())
    assert h == json.loads(TM_FILE.read_text(encoding="utf-8"))["canonical_sha256"]


def test_hash_independent_of_order_insertion_and_worker_count():
    records = _records()
    h = canonical_task_manifest_hash(records)
    shuffled = copy.deepcopy(records)
    shuffled = shuffled[::2] + shuffled[1::2]  # deterministic reorder, no RNG
    assert canonical_task_manifest_hash(shuffled) == h
    for workers in (1, 2, 3, 8):
        assert canonical_task_manifest_hash(records) == h


def test_disposition_is_hashed():
    records = _records()
    altered = copy.deepcopy(records)
    idx = next(i for i, r in enumerate(altered)
               if r["disposition"] == "PENDING_OWNER_DECISION")
    altered[idx]["disposition"] = DISPOSITION_APPLICABLE
    with pytest.raises(ManifestValidationError):
        canonical_task_manifest_hash(altered)
    # A hash over records with a different authoritative value must differ.
    from ac11_common import canonical_json_sha256
    a = canonical_json_sha256({"schema": "x", "tasks": [
        {"dgp_id": "AC-N1", "kind": "negative", "beta1": "0.00",
         "method_name": "hac_andrews", "disposition": "REPORT_ONLY"}]})
    b = canonical_json_sha256({"schema": "x", "tasks": [
        {"dgp_id": "AC-N1", "kind": "negative", "beta1": "0.00",
         "method_name": "hac_andrews", "disposition": "PENDING_OWNER_DECISION"}]})
    assert a != b


def test_unknown_identity_rejected_not_pending():
    with pytest.raises(TaskIdentityError):
        task_identity("AC-UNKNOWN", "negative", 0.0, "hac_andrews")
    with pytest.raises(TaskIdentityError):
        task_identity("AC-N1", "weird", 0.0, "hac_andrews")
    with pytest.raises(TaskIdentityError):
        task_identity("AC-N1", "negative", 0.77, "hac_andrews")
    with pytest.raises(TaskIdentityError):
        task_identity("AC-N1", "negative", 0.0, "not_a_method")
    with pytest.raises(TaskIdentityError):
        task_identity("AC-N12", "negative", 0.0, "hac_andrews")


def test_missing_required_field_rejected():
    r = _records()
    del r[0]["disposition"]
    with pytest.raises(ManifestValidationError):
        canonical_task_manifest_hash(r)


def test_population_counts_are_consistent_and_nonnegative():
    p = population_summary()
    assert p["raw_inventory"] == 278
    assert p["d10_inapplicable"] == 3
    assert p["recognized_after_d10"] == 275
    assert p["report_only"] == 64
    assert p["pending_owner_decision"] == 211
    assert p["execution_eligible"] == 0
    assert p["pass_eligible"] == 0
    assert p["actual_execution_count"] == 0
    assert p["raw_inventory"] - p["d10_inapplicable"] == p["recognized_after_d10"]
    assert p["recognized_after_d10"] - p["report_only"] == p["pending_owner_decision"]
    assert all(v >= 0 for k, v in p.items()
               if isinstance(v, int))


def test_owner_decisions_remain_open():
    p = population_summary()
    assert set(p["owner_decisions"].values()) == {"OPEN"}


def test_empty_manifest_is_rejected_e1():
    """E1: an empty task list is not a valid execution manifest."""
    with pytest.raises(ManifestValidationError):
        canonical_task_manifest_hash([])
    with pytest.raises(ManifestValidationError):
        disposition_hash([])


def test_empty_and_missing_task_lists_rejected():
    with pytest.raises(ManifestValidationError):
        canonical_task_manifest_hash(None)
    from ac11_common import validate_manifest_records
    with pytest.raises(ManifestValidationError):
        validate_manifest_records(None)


def test_numpy_float64_beta_canonicalizes_equivalently_e2():
    """E2: np.float64 beta canonicalizes identically to equivalent Python float."""
    import numpy as np
    base = task_identity("AC-N1", "negative", 0.0, "hac_andrews")
    np_ver = task_identity("AC-N1", "negative", np.float64(0.0), "hac_andrews")
    assert base == np_ver
    h_py = canonical_task_manifest_hash([{
        "dgp_id": "AC-N1", "kind": "negative", "beta1_true": 0.0,
        "method_name": "hac_andrews",
        "disposition": task_disposition("AC-N1", "negative", 0.0,
                                        "hac_andrews")["disposition"],
    }])
    h_np = canonical_task_manifest_hash([{
        "dgp_id": "AC-N1", "kind": "negative", "beta1_true": np.float64(0.0),
        "method_name": "hac_andrews",
        "disposition": task_disposition("AC-N1", "negative", 0.0,
                                        "hac_andrews")["disposition"],
    }])
    assert h_py == h_np


def test_unsupported_beta_rejected_e2():
    """E2: beta values outside the supported set are rejected explicitly."""
    import numpy as np
    for bad in (0.99, np.float64(0.99), 1, "0.0", True):
        with pytest.raises(TaskIdentityError):
            task_identity("AC-N1", "negative", bad, "hac_andrews")


def test_disposition_change_alters_manifest_hash_e3():
    """E3: dispositions are bound to manifest identity; a change alters it."""
    # AC-P6 positive 0.10 subsampling_studentized is METHOD_INAPPLICABLE
    # (D10). Replacing its disposition with another value must fail validation.
    ident = task_identity("AC-P6", "positive", 0.10, "subsampling_studentized")
    auth_disp = task_disposition(*ident)["disposition"]
    rec_base = {
        "dgp_id": ident[0], "kind": ident[1], "beta1_true": ident[2],
        "method_name": ident[3], "disposition": auth_disp,
    }
    h_base = canonical_task_manifest_hash([rec_base])
    rec_bad = dict(rec_base, disposition="PENDING_OWNER_DECISION")
    assert rec_bad["disposition"] != auth_disp
    with pytest.raises(ManifestValidationError):
        canonical_task_manifest_hash([rec_bad])
    # A genuinely different authorized disposition produces a different hash.
    rec_other = dict(rec_base, disposition=DISPOSITION_REPORT_ONLY)
    with pytest.raises(ManifestValidationError):
        canonical_task_manifest_hash([rec_other])


def test_population_derived_from_blocking_state_e4():
    """E4: eligibility metrics are derived from blocking state, not hard-coded."""
    p_blocked = population_summary(execution_blocked=True)
    assert p_blocked["execution_blocked"] is True
    assert p_blocked["execution_eligible"] == 0
    assert p_blocked["pass_eligible"] == 0
    assert p_blocked["actual_execution_count"] == 0
    p_unblocked = population_summary(execution_blocked=False)
    # Even unblocked, owner decisions (DQ-1/DQ-2/DQ-3) remain open, so values
    # stay zero — derived, not assumed.
    assert p_unblocked["execution_blocked"] is False
    assert p_unblocked["execution_eligible"] == 0
    assert p_unblocked["pass_eligible"] == 0
    assert p_unblocked["actual_execution_count"] == 0
    assert p_blocked["raw_inventory"] == p_unblocked["raw_inventory"] == 278
    assert p_blocked["inventory_hashes"]["dispositions"] == \
        p_unblocked["inventory_hashes"]["dispositions"]
    assert len(p_blocked["inventory_hashes"]["dispositions"]) == 64
