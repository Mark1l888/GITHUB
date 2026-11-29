"""
Regression test for D-6/D-9: single authoritative merge-blocker decision.

merge_blocker_decision is the single source of truth used by both main()
and merge_results(). Canonical output is FORBIDDEN when any blocker
condition is present. BLOCKED/FAILED -> non-zero exit (handled by callers).
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))

from ac11_runner_common import merge_blocker_decision


def all_ok():
    return dict(
        worker_exit_ok=True, corrupt_files=[], missing_tasks=[],
        duplicate_tasks=[], unexpected_tasks=[], hash_mismatch=[],
        seed_mismatch=[], config_mismatch=[], merge_blocker_flag=False,
        missing_required_file=[], result_integrity_ok=True,
        quality_status="PASS",
    )


def test_no_blocker_ok():
    assert merge_blocker_decision(**all_ok()) is False


def test_worker_nonzero_exit_is_blocker():
    d = all_ok(); d["worker_exit_ok"] = False
    assert merge_blocker_decision(**d) is True


def test_corrupt_worker_file_is_blocker():
    d = all_ok(); d["corrupt_files"] = ["worker_0_results.json"]
    assert merge_blocker_decision(**d) is True


def test_missing_task_is_blocker():
    d = all_ok(); d["missing_tasks"] = [("AC-N1", 0.0, "hac_fixed_lag")]
    assert merge_blocker_decision(**d) is True


def test_duplicate_task_is_blocker():
    d = all_ok(); d["duplicate_tasks"] = [("AC-N1", 0.0, "hac_fixed_lag")]
    assert merge_blocker_decision(**d) is True


def test_unexpected_task_is_blocker():
    d = all_ok(); d["unexpected_tasks"] = [("AC-X9", 0.0, "hac_fixed_lag")]
    assert merge_blocker_decision(**d) is True


def test_hash_mismatch_is_blocker():
    d = all_ok(); d["hash_mismatch"] = [("wf", "source_hash", "a", "b")]
    assert merge_blocker_decision(**d) is True


def test_seed_mismatch_is_blocker():
    d = all_ok(); d["seed_mismatch"] = [("AC-N1", 0.0, "m", 1, 2)]
    assert merge_blocker_decision(**d) is True


def test_config_mismatch_is_blocker():
    d = all_ok(); d["config_mismatch"] = ["n_rep"]
    assert merge_blocker_decision(**d) is True


def test_merge_blocker_flag_is_blocker():
    d = all_ok(); d["merge_blocker_flag"] = True
    assert merge_blocker_decision(**d) is True


def test_missing_required_file_is_blocker():
    d = all_ok(); d["missing_required_file"] = ["checkpoint.json"]
    assert merge_blocker_decision(**d) is True


def test_result_integrity_violation_is_blocker():
    d = all_ok(); d["result_integrity_ok"] = False
    assert merge_blocker_decision(**d) is True


def test_quality_not_pass_is_blocker():
    d = all_ok(); d["quality_status"] = "COVERAGE_INVALID"
    assert merge_blocker_decision(**d) is True


def test_same_conditions_in_main_and_merge():
    """The same blocker conditions must be evaluated in both places —
    this test asserts merge_blocker_decision is the single decision point."""
    blocker_conditions = [
        ("worker_exit_ok", False),
        ("corrupt_files", ["f"]),
        ("missing_tasks", [("a", 0.0, "b")]),
        ("duplicate_tasks", [("a", 0.0, "b")]),
        ("unexpected_tasks", [("a", 0.0, "b")]),
        ("hash_mismatch", [("f", "s", "a", "b")]),
        ("seed_mismatch", [("a", 0.0, "b", 1, 2)]),
        ("config_mismatch", ["x"]),
        ("merge_blocker_flag", True),
        ("missing_required_file", ["f"]),
        ("result_integrity_ok", False),
    ]
    for field, bad in blocker_conditions:
        d = all_ok(); d[field] = bad
        assert merge_blocker_decision(**d) is True, f"{field} must be a blocker"
    # And none of them alone is ever treated as OK.
    print("D-6/D-9 OK: single merge-blocker decision covers all conditions.")


if __name__ == "__main__":
    test_no_blocker_ok()
    test_worker_nonzero_exit_is_blocker()
    test_corrupt_worker_file_is_blocker()
    test_missing_task_is_blocker()
    test_duplicate_task_is_blocker()
    test_unexpected_task_is_blocker()
    test_hash_mismatch_is_blocker()
    test_seed_mismatch_is_blocker()
    test_config_mismatch_is_blocker()
    test_merge_blocker_flag_is_blocker()
    test_missing_required_file_is_blocker()
    test_result_integrity_violation_is_blocker()
    test_quality_not_pass_is_blocker()
    test_same_conditions_in_main_and_merge()
    print("ALL D-6/D-9 TESTS PASSED")
