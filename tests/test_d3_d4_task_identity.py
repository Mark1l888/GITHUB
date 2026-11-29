"""
Regression test for D-3/D-4: single canonical task identity and order-independent
DGP-level metadata.

Task identity = (dgp_id, kind, beta1_true, method_name) — a 4-tuple that
distinguishes Series, DGP, beta1_true/effect_id, method and all additional
parameters that determine a separate task. Never the simplified (dgp_id, method)
or incompatible 2-tuple/3-tuple.

Positive controls AC-P1/P2/P3 (and others) have multiple beta1_true
(0.10/0.20/0.40); each (dgp_id, method, beta1_true) is a distinct task.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))

from ac11_runner_common import (
    task_identity, normalize_task_key, task_key_str, build_full_compute_list,
    parse_beta1_from_method_key,
)


def test_task_identity_is_4_tuple():
    tid = task_identity("AC-P1", "positive", 0.20, "block_bootstrap_studentized")
    assert tid == ("AC-P1", "positive", 0.2, "block_bootstrap_studentized")
    assert len(tid) == 4


def test_positive_controls_multiple_beta1_distinct():
    # Same (dgp_id, method), different beta1_true -> distinct identities.
    ids = [task_identity("AC-P1", "positive", b, "block_bootstrap_studentized")
           for b in (0.10, 0.20, 0.40)]
    assert len(set(ids)) == 3, f"expected 3 distinct identities, got {ids}"
    for tid in ids:
        assert len(tid) == 4


def test_no_simplified_2_or_3_tuple_identity():
    # The canonical identity is always 4-tuple; callers must not reduce to
    # (dgp_id, method).
    tid = task_identity("AC-P1", "positive", 0.20, "m")
    assert tid[0] == "AC-P1" and tid[2] == 0.2 and tid[3] == "m"
    assert tid[1] == "positive"  # kind retained


def test_normalize_accepts_2_3_4_tuple_and_dict():
    assert normalize_task_key(("AC-N1", 0.0, "hac_fixed_lag")) == \
        ("AC-N1", "unknown", 0.0, "hac_fixed_lag")
    assert normalize_task_key(("AC-N1", "hac_fixed_lag")) == \
        ("AC-N1", "unknown", 0.0, "hac_fixed_lag")
    assert normalize_task_key(("AC-P1", "positive", 0.20, "m")) == \
        ("AC-P1", "positive", 0.2, "m")
    assert normalize_task_key({"dgp_id": "AC-P2", "kind": "positive",
                               "beta1_true": 0.40, "method_name": "m"}) == \
        ("AC-P2", "positive", 0.4, "m")


def test_build_full_compute_list_independent_of_dev_subset():
    DGP_SIZE_VALID_CI = {
        ("AC-N1", "negative", 0.0): ["hac_fixed_lag", "block_bootstrap_studentized"],
        ("AC-P1", "positive", 0.10): ["block_bootstrap_studentized"],
        ("AC-P1", "positive", 0.20): ["block_bootstrap_studentized"],
    }
    ci_methods = ["block_bootstrap_studentized"]
    hac_methods = ["hac_fixed_lag"]
    lst = build_full_compute_list(DGP_SIZE_VALID_CI, ci_methods, hac_methods)
    # All entries are 4-tuples, none are 2/3-tuples.
    assert all(len(t) == 4 for t in lst)
    # AC-P1 with two betas -> two distinct tasks for the same method.
    p1_tasks = [t for t in lst if t[0] == "AC-P1"]
    assert len(p1_tasks) == 2, f"expected 2 AC-P1 tasks, got {p1_tasks}"
    betas = sorted(t[2] for t in p1_tasks)
    assert betas == [0.1, 0.2]


def test_task_key_str_readable():
    s = task_key_str(("AC-P1", "positive", 0.20, "block_bootstrap_studentized"))
    assert "AC-P1" in s and "positive" in s and "beta1=0.2" in s


def test_parse_beta1_from_method_key():
    assert parse_beta1_from_method_key("block_bootstrap_studentized::beta1=0.20") == 0.2
    assert parse_beta1_from_method_key("hac_fixed_lag::beta1=0.0") == 0.0
    assert parse_beta1_from_method_key("plain_method") is None


def test_dgp_metadata_order_independent():
    # Simulate the all_results structure: beta1_true lives PER METHOD entry,
    # never as a single DGP-level value. Processing order must not change the
    # reconstructed completed-keys set.
    dgp_a = {"kind": "positive", "beta1_true": None, "beta1_values": [0.1, 0.2],
             "methods": {
                 "block_bootstrap_studentized::beta1=0.10": {},
                 "block_bootstrap_studentized::beta1=0.20": {},
             }}
    dgp_b = {"kind": "negative", "beta1_true": None, "beta1_values": [0.0],
             "methods": {"hac_fixed_lag::beta1=0.0": {}}}

    def reconstruct(dgps):
        keys = set()
        for d_id, d_data in dgps.items():
            kind = d_data.get("kind", "unknown")
            for m_key in (d_data.get("methods", {}) or {}):
                b = parse_beta1_from_method_key(m_key)
                if b is None:
                    continue
                m = m_key.split("::")[0] if "::" in m_key else m_key
                keys.add(task_identity(d_id, kind, b, m))
        return keys

    order1 = reconstruct({"AC-P1": dgp_a, "AC-N1": dgp_b})
    order2 = reconstruct({"AC-N1": dgp_b, "AC-P1": dgp_a})
    assert order1 == order2, "resume key set must be order-independent"
    assert ("AC-P1", "positive", 0.1, "block_bootstrap_studentized") in order1
    assert ("AC-P1", "positive", 0.2, "block_bootstrap_studentized") in order1
    assert ("AC-N1", "negative", 0.0, "hac_fixed_lag") in order1


if __name__ == "__main__":
    test_task_identity_is_4_tuple()
    test_positive_controls_multiple_beta1_distinct()
    test_no_simplified_2_or_3_tuple_identity()
    test_normalize_accepts_2_3_4_tuple_and_dict()
    test_build_full_compute_list_independent_of_dev_subset()
    test_task_key_str_readable()
    test_parse_beta1_from_method_key()
    test_dgp_metadata_order_independent()
    print("ALL D-3/D-4 TESTS PASSED")
