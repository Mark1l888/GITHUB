"""
AC-11 Parallel Runner — Recovery Tests orchestrator (staging, EXPLORATORY_ONLY).

Runs each of the 5 recovery tests (§7.2 of AC11_PARALLEL_RUNTIME_FINAL_ASSESSMENT.md)
in its own isolated Python process to avoid Windows multiprocessing.spawn state
accumulation:
  1. Kill worker mid-computation
  2. Corrupt worker file
  3. Resume from checkpoint
  4. Coordinator crash
  5. Stop file check

Output goes to isolated sub-directories under results_recovery/ — never overwrites
existing bench_serial / bench_2w / bench_4w / results_expanded.

Governance: autonomous_stop.txt = STOP is preserved and never modified.
Confirmatory execution is NOT performed (dev seed only).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time

STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
if STAGING_ROOT not in sys.path:
    sys.path.insert(0, STAGING_ROOT)

RECOVERY_ROOT = os.path.join(STAGING_ROOT, "results_recovery")
IMPL = os.path.join(STAGING_ROOT, "recovery_test_impl.py")

TEST_ORDER = ["kill_worker", "corrupt_file", "resume", "coordinator_crash", "stop_file"]

# Impl script creates these dir names via outdir(...). Must match recovery_test_impl.py.
TEST_DIRS = {
    "kill_worker": "t1_kill_worker",
    "corrupt_file": "t2_corrupt_file",
    "resume": "t3_resume",
    "coordinator_crash": "t4_coordinator_crash",
    "stop_file": "t5_stop_file",
}


def save_report(result: dict, name: str):
    path = os.path.join(RECOVERY_ROOT, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)
    print(f"  Report saved: {path}")


def run_single_test(test_name: str) -> dict:
    print(f"\n{'=' * 60}\nRunning recovery test: {test_name}\n{'=' * 60}", flush=True)
    t0 = time.time()
    proc = subprocess.run(
        [sys.executable, "-u", IMPL, test_name],
        capture_output=True, text=True, timeout=900,
    )
    elapsed = time.time() - t0
    print(proc.stdout, end="")
    if proc.stderr:
        print("STDERR:", proc.stderr, end="")
    print(f"  [{test_name}] exit code: {proc.returncode}, elapsed: {elapsed:.1f}s", flush=True)

    # Load the per-test report written by the impl script.
    d = os.path.join(RECOVERY_ROOT, TEST_DIRS[test_name])
    report_path = None
    for fname in ("t1_kill_worker.json", "t2_corrupt_worker_file.json",
                  "t3_resume.json", "t4_coordinator_crash.json", "t5_stop_file.json",
                  f"{test_name}_error.json"):
        cand = os.path.join(d, fname)
        if os.path.exists(cand):
            report_path = cand
            break
    if report_path is None:
        # Try any json in the dir
        for fname in os.listdir(d):
            if fname.endswith(".json"):
                report_path = os.path.join(d, fname)
                break

    if report_path:
        with open(report_path, "r", encoding="utf-8") as f:
            report = json.load(f)
    else:
        report = {"test": test_name, "error": "no report file found",
                  "exit_code": proc.returncode, "elapsed_s": elapsed}

    report["exit_code"] = proc.returncode
    report["elapsed_s"] = round(elapsed, 1)
    report["passed"] = (proc.returncode == 0) and not report.get("failed", False)
    return report


def main():
    os.makedirs(RECOVERY_ROOT, exist_ok=True)
    print("=== AC-11 Parallel Runner Recovery Tests (orchestrator) ===", flush=True)
    print(f"Staging root: {STAGING_ROOT}")
    print(f"Recovery root: {RECOVERY_ROOT}")
    print(f"Tests: {TEST_ORDER}", flush=True)

    results = []
    for tname in TEST_ORDER:
        results.append(run_single_test(tname))

    all_passed = all(r.get("passed", False) for r in results)

    summary = {
        "tests_run": len(results),
        "all_passed": all_passed,
        "results": results,
        "run_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "orchestrator": "recovery_tests.py (isolated subprocess per test)",
    }
    save_report(summary, "recovery_tests_summary.json")
    print("\n=== RECOVERY TESTS COMPLETE ===", flush=True)
    print(f"All passed: {all_passed}", flush=True)
    print(f"Summary: {os.path.join(RECOVERY_ROOT, 'recovery_tests_summary.json')}", flush=True)
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
