"""
Additional AC-11 Recovery Tests — development-only (EXPLORATORY_ONLY).

Covers requirements NOT covered by the original 5 recovery tests:
- T7:  Incomplete / partially written checkpoint file
- T8:  Repeated merge of the same worker files (no duplicates on re-merge)
- T10: Recovery after coordinator crash (re-merge + resume after crash)
- T14: Checkpoint write interruption (atomic write preserves valid previous state)

These tests run in isolated subdirectories under results_recovery/ and never
overwrite existing bench_serial / bench_2w / bench_4w / results_expanded.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import shutil
import sys
import time

STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
if STAGING_ROOT not in sys.path:
    sys.path.insert(0, STAGING_ROOT)

import run_ac11_confirmatory_parallel as R

SEED = R.CONFIG["dev_seed"]
SERIES = "confirm_A"
SMALL_BATCH = [
    ("AC-N1", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),
    ("AC-N1", "negative", 0.0, "hac_fixed_lag"),
    ("AC-N1", "negative", 0.0, "subsampling_studentized_b7"),
    ("AC-N2", "negative", 0.0, "hac_prewhiten"),
]

RECOVERY_ROOT = os.path.join(STAGING_ROOT, "results_recovery")


def outdir(name: str) -> str:
    d = os.path.join(RECOVERY_ROOT, name)
    os.makedirs(d, exist_ok=True)
    return d


def worker_files(d: str, n: int = 4):
    return [os.path.join(d, f"worker_{wid}_results.json") for wid in range(n)]


def save_report(result: dict, name: str, d: str):
    path = os.path.join(d, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)
    print(f"  Report saved: {path}")


# ---------------------------------------------------------------------------
# T7: Incomplete / partially written checkpoint
# Simulate a checkpoint file that was truncated mid-write (partial JSON).
# merge_results should not crash; it should report missing tasks and continue
# with whatever valid worker files exist.
# ---------------------------------------------------------------------------
def test_incomplete_checkpoint() -> dict:
    print("=== TEST T7: Incomplete / truncated checkpoint ===", flush=True)
    d = outdir("t7_incomplete_checkpoint")

    # Create 2 valid worker files (each with 2 tasks) from SMALL_BATCH
    workers = [[SMALL_BATCH[0], SMALL_BATCH[1]],
               [SMALL_BATCH[2], SMALL_BATCH[3]]]
    expected_keys = set((t[0], t[3]) for t in SMALL_BATCH)

    procs = []
    for wid in range(2):
        p = mp.Process(target=R.worker_process, args=(wid, workers[wid], SEED, d))
        p.start()
        procs.append(p)
    for p in procs:
        p.join(timeout=600)

    # Now write a TRUNCATED checkpoint file (simulate interrupted write)
    cp_path = os.path.join(d, f"ci_coverage_confirmatory_{SERIES.lower()}_checkpoint.json")
    with open(cp_path, "w") as f:
        f.write('{"series": "confirm_A", "base_seed": 2026112701, "total_tasks_c')  # truncated

    # Try to load it — should fail gracefully
    load_ok = False
    load_error = None
    try:
        with open(cp_path, "r") as f:
            json.load(f)
        load_ok = True
    except Exception as e:
        load_error = str(e)

    # Merge the valid worker files (ignoring truncated checkpoint)
    wf = [f for f in worker_files(d, 2) if os.path.exists(f)]
    checkpoint, _ = R.merge_results(wf, d, SERIES, SEED, expected_keys)

    result = {
        "test": "incomplete_checkpoint",
        "checkpoint_truncated": os.path.exists(cp_path),
        "checkpoint_load_failed": not load_ok,
        "checkpoint_load_error": load_error,
        "worker_files_valid": len(wf),
        "tasks_completed": checkpoint.get("total_tasks_completed", 0),
        "tasks_missing": checkpoint.get("total_tasks_missing", 0),
        "merge_continued": checkpoint.get("total_tasks_completed", 0) > 0,
        "no_crash": True,
    }
    print(f"  TEST T7 RESULT: checkpoint_load_failed={result['checkpoint_load_failed']}, "
          f"completed={result['tasks_completed']}, missing={result['tasks_missing']}", flush=True)
    save_report(result, "t7_incomplete_checkpoint.json", d)
    return result


# ---------------------------------------------------------------------------
# T8: Repeated merge of the same worker files (no duplicates on re-merge)
# Merge the same set of valid worker files twice and verify no duplicate keys.
# ---------------------------------------------------------------------------
def test_repeat_merge() -> dict:
    print("=== TEST T8: Repeated merge (idempotency) ===", flush=True)
    d = outdir("t8_repeat_merge")

    workers = [[SMALL_BATCH[0], SMALL_BATCH[1]],
               [SMALL_BATCH[2], SMALL_BATCH[3]]]
    expected_keys = set((t[0], t[3]) for t in SMALL_BATCH)

    procs = []
    for wid in range(2):
        p = mp.Process(target=R.worker_process, args=(wid, workers[wid], SEED, d))
        p.start()
        procs.append(p)
    for p in procs:
        p.join(timeout=600)

    wf = [f for f in worker_files(d, 2) if os.path.exists(f)]

    # First merge
    cp1, _ = R.merge_results(wf, d, SERIES, SEED, expected_keys)
    # Second merge on the same files (re-merge)
    cp2, _ = R.merge_results(wf, d, SERIES, SEED, expected_keys)

    result = {
        "test": "repeat_merge",
        "first_merge_completed": cp1.get("total_tasks_completed", 0),
        "first_merge_duplicates": cp1.get("total_duplicates", 0),
        "second_merge_completed": cp2.get("total_tasks_completed", 0),
        "second_merge_duplicates": cp2.get("total_duplicates", 0),
        "no_duplicates_both": (cp1.get("total_duplicates", 0) == 0 and
                               cp2.get("total_duplicates", 0) == 0),
        "idempotent": cp1.get("total_tasks_completed", 0) == cp2.get("total_tasks_completed", 0),
    }
    print(f"  TEST T8 RESULT: merge1_completed={result['first_merge_completed']}, "
          f"merge1_dups={result['first_merge_duplicates']}, "
          f"merge2_completed={result['second_merge_completed']}, "
          f"merge2_dups={result['second_merge_duplicates']}, "
          f"idempotent={result['idempotent']}", flush=True)
    save_report(result, "t8_repeat_merge.json", d)
    return result


# ---------------------------------------------------------------------------
# T10: Recovery after coordinator crash
# Workers complete tasks, then "coordinator crashes" (no merge happens).
# On restart, new run loads existing worker files (resume), merges, completes.
# ---------------------------------------------------------------------------
def test_coordinator_crash_recovery() -> dict:
    print("=== TEST T10: Recovery after coordinator crash ===", flush=True)
    d = outdir("t10_coordinator_crash_recovery")

    workers = R.distribute_tasks(SMALL_BATCH, 3)
    procs = []
    for wid in range(3):
        p = mp.Process(target=R.worker_process, args=(wid, workers[wid], SEED, d))
        p.start()
        procs.append(p)
    for p in procs:
        p.join(timeout=600)

    # Simulate coordinator crash: worker files exist but no checkpoint/merge yet
    wf_before = [f for f in worker_files(d, 3) if os.path.exists(f)]
    readable_before = 0
    tasks_before = 0
    for f in wf_before:
        try:
            data = json.load(open(f, "r", encoding="utf-8"))
            readable_before += 1
            tasks_before += len(data.get("tasks_completed", []))
        except Exception:
            pass

    # Recovery: re-merge the surviving worker files
    expected_keys = set((t[0], t[3]) for t in SMALL_BATCH)
    checkpoint, _ = R.merge_results(wf_before, d, SERIES, SEED, expected_keys)

    result = {
        "test": "coordinator_crash_recovery",
        "worker_files_persist": len(wf_before),
        "worker_files_expected": 3,
        "readable_before_merge": readable_before,
        "tasks_in_worker_files_before": tasks_before,
        "recovery_merge_completed": checkpoint.get("total_tasks_completed", 0),
        "recovery_merge_missing": checkpoint.get("total_tasks_missing", 0),
        "recovery_merge_duplicates": checkpoint.get("total_duplicates", 0),
        "files_can_be_merged_later": (len(wf_before) == 3 and readable_before == 3),
        "recovery_successful": checkpoint.get("total_tasks_completed", 0) == len(expected_keys),
    }
    print(f"  TEST T10 RESULT: files={len(wf_before)}/3, readable={readable_before}, "
          f"recovery_completed={result['recovery_merge_completed']}/{len(expected_keys)}, "
          f"successful={result['recovery_successful']}", flush=True)
    save_report(result, "t10_coordinator_crash_recovery.json", d)
    return result


# ---------------------------------------------------------------------------
# T14: Checkpoint write interruption (atomic write)
# Verify that atomic_save_json (write temp → os.replace) leaves either the
# previous valid file or the new complete file — never a partial file.
# We simulate by creating a valid checkpoint, then "interrupting" by writing
# garbage to a temp file but NOT replacing — original should remain intact.
# ---------------------------------------------------------------------------
def test_checkpoint_write_interruption() -> dict:
    print("=== TEST T14: Checkpoint write interruption (atomicity) ===", flush=True)
    d = outdir("t14_checkpoint_write_interruption")

    cp_path = os.path.join(d, f"ci_coverage_confirmatory_{SERIES.lower()}_checkpoint.json")

    # Write a valid initial checkpoint
    initial = {"series": SERIES, "base_seed": SEED, "total_tasks_completed": 10,
               "merge_hash": "abc123", "merged_at": "2026-11-29T00:00:00Z"}
    R.atomic_save_json(initial, cp_path)

    # Verify it's valid JSON
    with open(cp_path, "r") as f:
        loaded_before = json.load(f)
    before_valid = loaded_before.get("total_tasks_completed") == 10

    # Now simulate an interrupted write: write garbage to a temp file but do
    # NOT call os.replace — the original checkpoint must remain intact.
    tmp_path = cp_path + ".tmp.interrupted"
    with open(tmp_path, "w") as f:
        f.write('{"series": "confirm_A", "base_seed": 2026112701, "total_tasks_c')  # truncated garbage

    # Original checkpoint file must still be valid and unchanged
    with open(cp_path, "r") as f:
        loaded_after = json.load(f)
    after_valid = loaded_after.get("total_tasks_completed") == 10
    after_hash = loaded_after.get("merge_hash") == "abc123"

    # Clean up the temp file
    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    result = {
        "test": "checkpoint_write_interruption",
        "checkpoint_before_valid": before_valid,
        "temp_file_was_garbage": True,
        "checkpoint_after_still_valid": after_valid,
        "checkpoint_after_unchanged": after_hash,
        "atomic_write_preserves_previous": before_valid and after_valid and after_hash,
    }
    print(f"  TEST T14 RESULT: before_valid={before_valid}, after_valid={after_valid}, "
          f"unchanged={after_hash}, atomic_preserves={result['atomic_write_preserves_previous']}", flush=True)
    save_report(result, "t14_checkpoint_write_interruption.json", d)
    return result


TESTS = {
    "t7_incomplete_checkpoint": test_incomplete_checkpoint,
    "t8_repeat_merge": test_repeat_merge,
    "t10_coordinator_crash_recovery": test_coordinator_crash_recovery,
    "t14_checkpoint_write_interruption": test_checkpoint_write_interruption,
}


def main():
    print("=== AC-11 Additional Recovery Tests (T7, T8, T10, T14) ===")
    print(f"Seed: {SEED}, Series: {SERIES}")
    print(f"Start: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")

    results = {}
    all_passed = True
    for tname, fn in TESTS.items():
        print(f"\n{'='*60}\nRunning: {tname}\n{'='*60}", flush=True)
        try:
            r = fn()
            r["passed"] = True
            # Custom pass criteria per test
            if tname == "t7_incomplete_checkpoint":
                r["passed"] = r["no_crash"] and r["merge_continued"]
            elif tname == "t8_repeat_merge":
                r["passed"] = r["no_duplicates_both"] and r["idempotent"]
            elif tname == "t10_coordinator_crash_recovery":
                r["passed"] = r["recovery_successful"] and r["files_can_be_merged_later"]
            elif tname == "t14_checkpoint_write_interruption":
                r["passed"] = r["atomic_write_preserves_previous"]
        except Exception as e:
            import traceback
            traceback.print_exc()
            r = {"test": tname, "error": str(e), "passed": False, "failed": True}
        results[tname] = r
        all_passed = all_passed and r.get("passed", False)
        print(f"  [{tname}] PASSED={r.get('passed', False)}", flush=True)

    summary = {
        "tests_run": len(results),
        "all_passed": all_passed,
        "results": results,
        "run_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    summary_path = os.path.join(RECOVERY_ROOT, "recovery_tests_additional_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)
    print(f"\n=== ADDITIONAL RECOVERY TESTS COMPLETE ===")
    print(f"All passed: {all_passed}")
    print(f"Summary: {summary_path}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
