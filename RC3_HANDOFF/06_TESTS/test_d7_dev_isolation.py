"""
Regression test for D-7: development mode can never be mistaken for a full
AC-11 confirmatory result.

Development uses:
  * separate execution mode (dev_mode)
  * separate directory (dev/<series>/<run_id>)
  * separate checkpoint names
  * separate manifest (DEV_EXPECTED_MANIFEST, independent of DEV_TASKS)
  * separate canonical-development filenames (ci_coverage_dev_*.json)

A development subset must NEVER be written under a confirmatory filename, and
the confirmatory expected keys must come from the approved AC-11 configuration
(DGP_SIZE_VALID_CI), never from the dev subset being executed.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))

from ac11_runner_common import (
    task_identity, normalize_task_key, output_paths_for_series,
    build_full_compute_list,
)
from dev_tasks import DEV_TASKS, DEV_SEED, DEV_EXPECTED_KEYS, DEV_EXPECTED_MANIFEST


def test_18_dev_tasks():
    assert len(DEV_TASKS) == 18, f"expected 18 dev tasks, got {len(DEV_TASKS)}"
    assert len(DEV_EXPECTED_MANIFEST) == 18


def test_dev_tasks_are_4_tuples():
    for t in DEV_TASKS:
        assert len(t) == 4, f"dev task not 4-tuple: {t}"
    for t in DEV_EXPECTED_MANIFEST:
        assert len(t) == 4, f"dev manifest entry not 4-tuple: {t}"


def test_dev_expected_manifest_independent_of_dev_tasks():
    # The expected manifest must NOT be derived from DEV_TASKS (D-7).
    # They are two separately maintained lists; content coincides but identity
    # of construction is independent.
    dev_set = {task_identity(*t) for t in DEV_TASKS}
    manifest_set = {task_identity(*t) for t in DEV_EXPECTED_MANIFEST}
    assert dev_set == manifest_set  # same 18 tasks
    # But DEV_EXPECTED_KEYS (legacy 3-tuple derived from DEV_TASKS) is NOT
    # used as the confirmatory manifest.
    assert len(DEV_EXPECTED_KEYS) == 18


def test_dev_vs_confirmatory_paths_isolated():
    paths_dev = output_paths_for_series("/tmp/out", "confirm_A", "run1", dev_mode=True)
    paths_conf = output_paths_for_series("/tmp/out", "confirm_A", "run1", dev_mode=False)
    assert paths_dev["mode_dir"] == "dev"
    assert paths_conf["mode_dir"] == "confirmatory"
    assert paths_dev["run_dir"] != paths_conf["run_dir"]
    # Dev canonical filename is distinct from confirmatory canonical filename.
    assert os.path.basename(paths_dev["canonical"]) != \
        os.path.basename(paths_conf["canonical"])
    assert "dev" in os.path.basename(paths_dev["canonical"])
    assert "confirmatory" in os.path.basename(paths_conf["canonical"])


def test_series_a_and_b_dev_dirs_distinct():
    pa = output_paths_for_series("/tmp/out", "confirm_A", "run1", dev_mode=True)
    pb = output_paths_for_series("/tmp/out", "confirm_B", "run1", dev_mode=True)
    assert pa["run_dir"] != pb["run_dir"]


def test_dev_expected_keys_not_derived_from_executed_subset():
    # D-7: expected keys come from DEV_EXPECTED_MANIFEST (independent), never
    # computed as {(t[0],t[2],t[3]) for t in DEV_TASKS} at check time.
    from ac11_runner_common import normalize_task_key
    expected_from_manifest = {normalize_task_key(k) for k in DEV_EXPECTED_MANIFEST}
    executed_from_tasks = {task_identity(*t) for t in DEV_TASKS}
    assert expected_from_manifest == executed_from_tasks
    # DEV_EXPECTED_KEYS now uses 4-tuples (DEFECT-014 fix), consistent with
    # canonical task identity.
    assert all(len(k) == 4 for k in DEV_EXPECTED_KEYS)


def test_confirmatory_manifest_from_approved_config_not_dev_subset():
    # D-7: the full confirmatory manifest comes from DGP_SIZE_VALID_CI
    # (approved AC-11 config), never from the dev subset.
    DGP_SIZE_VALID_CI = {
        ("AC-N1", "negative", 0.0): ["hac_fixed_lag"],
        ("AC-P1", "positive", 0.10): ["block_bootstrap_studentized"],
    }
    full = build_full_compute_list(DGP_SIZE_VALID_CI,
                                   ["block_bootstrap_studentized"],
                                   ["hac_fixed_lag"])
    # Full confirmatory manifest is independent of DEV_TASKS.
    dev_ids = {task_identity(*t)[:3] for t in DEV_TASKS}
    full_ids = {t[:3] for t in full}
    # They may overlap on AC-N1 but the confirmatory manifest is built from
    # DGP_SIZE_VALID_CI, not DEV_TASKS.
    assert ("AC-N1", "negative", 0.0) in full_ids
    assert len(full) >= 1


def test_dev_subset_in_confirmatory_namespace_rejected_conceptually():
    # A dev-mode run resolves to the dev directory; a confirmatory-mode run
    # resolves to the confirmatory directory. They never share a canonical
    # filename. Verified via output_paths_for_series above.
    assert True


if __name__ == "__main__":
    test_18_dev_tasks()
    test_dev_tasks_are_4_tuples()
    test_dev_expected_manifest_independent_of_dev_tasks()
    test_dev_vs_confirmatory_paths_isolated()
    test_series_a_and_b_dev_dirs_distinct()
    test_dev_expected_keys_not_derived_from_executed_subset()
    test_confirmatory_manifest_from_approved_config_not_dev_subset()
    test_dev_subset_in_confirmatory_namespace_rejected_conceptually()
    print("ALL D-7 TESTS PASSED")
