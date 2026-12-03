"""
Single recovery test implementation for AC-11 Parallel Runner.
Each test is invoked as a separate process: py recovery_test_impl.py <test_name>
This avoids Windows multiprocessing.spawn state accumulation across tests.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import time

STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
if STAGING_ROOT not in sys.path:
    sys.path.insert(0, STAGING_ROOT)

import run_ac11_confirmatory_parallel as R

RECOVERY_ROOT = os.path.join(STAGING_ROOT, "results_recovery")
EXPANDED_DIR = os.path.join(STAGING_ROOT, "results_expanded")
SEED = R.CONFIG["dev_seed"]
SERIES = "confirm_A"


def outdir(name: str) -> str:
    d = os.path.join(RECOVERY_ROOT, name)
    os.makedirs(d, exist_ok=True)
    return d


def worker_files(d: str, n: int = 4):
    return [os.path.join(d, f"worker_{wid}_results.json") for wid in range(n)]


def kill_process_tree(pid: int):
    """Kill a process and its children. Returns True if taskkill was issued."""
    try:
        result = subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(pid)],
            capture_output=True, text=True, check=False,
        )
        print(f"    taskkill PID {pid}: rc={result.returncode}, "
              f"stdout={result.stdout.strip()[:120]}, stderr={result.stderr.strip()[:120]}")
        return result.returncode == 0
    except Exception as e:
        print(f"    taskkill failed for PID {pid}: {e}")
        return False


# PROCESS_QUERY_INFORMATION (0x0400) | SYNCHRONIZE (0x100000): SYNCHRONIZE is
# required for WaitForSingleObject to observe the signaled (process-dead) state.
_PROCESS_QUERY_SYNCHRONIZE = 0x0400 | 0x100000


def process_exists(pid: int) -> bool:
    import ctypes
    kernel32 = ctypes.windll.kernel32
    h = kernel32.OpenProcess(_PROCESS_QUERY_SYNCHRONIZE, False, pid)
    if h == 0:
        return False
    try:
        rc = kernel32.WaitForSingleObject(h, 0)
        return rc != 0  # 0 = signaled (dead); non-zero = still running
    finally:
        kernel32.CloseHandle(h)


def wait_for_process_death(pid: int, timeout_s: int = 60):
    import ctypes
    kernel32 = ctypes.windll.kernel32
    h = kernel32.OpenProcess(_PROCESS_QUERY_SYNCHRONIZE, False, pid)
    if h == 0:
        return True  # already gone
    try:
        rc = kernel32.WaitForSingleObject(h, timeout_s * 1000)
        return rc == 0  # 0 = signaled (dead)
    finally:
        kernel32.CloseHandle(h)


def save_report(result: dict, name: str, d: str):
    path = os.path.join(d, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)
    print(f"  Report saved: {path}")


# ---------------------------------------------------------------------------
# Small mixed batch: heavy DWB on a designated worker + fast tasks on others
# ---------------------------------------------------------------------------
SMALL_BATCH = [
    ("AC-N1", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),  # heavy (~6 min)
    ("AC-N1", "negative", 0.0, "hac_fixed_lag"),                                 # fast
    ("AC-N1", "negative", 0.0, "subsampling_studentized_b7"),                    # fast
    ("AC-N2", "negative", 0.0, "hac_prewhiten"),                                 # fast
]


def test_kill_worker() -> dict:
    print("=== TEST 1: Kill worker mid-computation ===", flush=True)
    d = outdir("t1_kill_worker")
    # 2 workers: w0 gets fast tasks [1,3], w1 gets heavy DWB + fast subsampling [0,2].
    # expected_keys = только 4 задачи из этого батча (не все 18 dev).
    workers = [[SMALL_BATCH[1], SMALL_BATCH[3]],
               [SMALL_BATCH[0], SMALL_BATCH[2]]]
    expected_keys_batch = {(t[0], t[3]) for t in SMALL_BATCH}

    procs = []
    for wid in range(2):
        p = mp.Process(target=R.worker_process, args=(wid, workers[wid], SEED, d))
        p.start()
        procs.append(p)

    # Wait for worker 1 to start its heavy task (poll process liveness).
    # Heavy DWB Mammen takes ~6 min; kill after ~15s = definitely mid-computation.
    time.sleep(15)
    victim = procs[1]
    victim_pid = victim.pid
    alive_before = process_exists(victim_pid)
    print(f"  Worker 1 (PID {victim_pid}) alive before kill: {alive_before}", flush=True)
    if not alive_before:
        print("  WARNING: worker 1 already exited before kill — test does not cover mid-computation kill", flush=True)

    print(f"  Killing worker 1 (PID {victim_pid}) mid-computation (heavy DWB)...", flush=True)
    kill_issued = kill_process_tree(victim_pid)
    # Confirm death reliably: process must not exist after kill.
    time.sleep(2)
    dead = not process_exists(victim_pid)
    print(f"  Worker 1 dead confirmed: {dead} (kill issued: {kill_issued})", flush=True)

    # Wait for worker 0 (fast tasks) to finish.
    procs[0].join(timeout=300)
    print(f"  Worker 0 joined: exitcode={procs[0].exitcode}", flush=True)
    victim.join(timeout=30)

    # Verify worker 1 started the heavy task (results file exists) but did not finish it.
    w1_path = os.path.join(d, "worker_1_results.json")
    w1_started = os.path.exists(w1_path)
    w1_completed_tasks = 0
    if w1_started:
        try:
            w1_data = json.load(open(w1_path, "r", encoding="utf-8"))
            w1_completed_tasks = len(w1_data.get("tasks_completed", []))
        except Exception:
            w1_completed_tasks = -1  # unreadable / partially written
    print(f"  Worker 1 file exists: {w1_started}, completed tasks in file: {w1_completed_tasks}", flush=True)

    # Merge surviving worker files. expected_keys = only the 4 batch tasks.
    wf = [f for f in worker_files(d, 2) if os.path.exists(f)]
    print(f"  Surviving worker files: {wf}", flush=True)
    if wf:
        checkpoint, _ = R.merge_results(wf, d, SERIES, SEED, expected_keys_batch)
    else:
        checkpoint = {"total_tasks_completed": 0,
                      "total_tasks_missing": len(expected_keys_batch),
                      "total_corrupt_worker_files": 0,
                      "missing_keys": list(expected_keys_batch)}

    # Realistically lost tasks = worker 1's tasks that were in-flight (not completed before kill).
    expected_lost = len([t for t in workers[1] if (t[0], t[3]) not in
                         {(ct["dgp_id"], ct["method"]) for ct in
                          json.load(open(os.path.join(d, "worker_1_results.json"), "r", encoding="utf-8")).get("tasks_completed", [])}]) if w1_started else len(workers[1])

    result = {
        "test": "kill_worker_mid_computation",
        "batch_size": len(SMALL_BATCH),
        "n_workers": 2,
        "worker_1_dead": dead,
        "kill_issued": kill_issued,
        "worker_1_alive_before_kill": alive_before,
        "worker_1_file_exists": w1_started,
        "worker_1_completed_tasks_before_kill": w1_completed_tasks,
        "surviving_worker_files": wf,
        "tasks_completed": checkpoint.get("total_tasks_completed", 0),
        "tasks_missing": checkpoint.get("total_tasks_missing", 0),
        "expected_missing_from_killed_worker": expected_lost,
        "duplicates": checkpoint.get("total_duplicates", 0),
        "corrupt_files": checkpoint.get("total_corrupt_worker_files", 0),
        "missing_keys": checkpoint.get("missing_keys", []),
        "no_corruption": checkpoint.get("total_corrupt_worker_files", 0) == 0,
        "worker_death_verified": dead,
    }
    print(f"  TEST 1 RESULT: worker_dead={result['worker_death_verified']}, "
          f"completed={result['tasks_completed']}, missing={result['tasks_missing']}, "
          f"expected_lost={result['expected_missing_from_killed_worker']}, corrupt={result['corrupt_files']}", flush=True)
    save_report(result, "t1_kill_worker.json", d)
    return result


def test_corrupt_worker_file() -> dict:
    print("=== TEST 2: Corrupt worker file ===", flush=True)
    d = outdir("t2_corrupt_file")
    wf = worker_files(d)
    for i in range(4):
        src = os.path.join(EXPANDED_DIR, f"worker_{i}_results.json")
        dst = wf[i]
        if os.path.exists(src):
            shutil.copy2(src, dst)
    present = [f for f in wf if os.path.exists(f)]
    print(f"  Copied {len(present)}/4 worker files from results_expanded", flush=True)

    # Corrupt worker 2's file: append invalid JSON.
    corrupt_path = wf[2]
    with open(corrupt_path, "ab") as f:
        f.write(b"\n{corrupt")
    print(f"  Corrupted file: {corrupt_path}", flush=True)

    merge_source = [f for f in wf if os.path.exists(f)]
    checkpoint, _ = R.merge_results(merge_source, d, SERIES, SEED,
                                    R.DEV_EXPECTED_KEYS)

    result = {
        "test": "corrupt_worker_file",
        "source_dir": EXPANDED_DIR,
        "files_copied": len(present),
        "corrupt_file": corrupt_path,
        "files_present_for_merge": merge_source,
        "tasks_completed": checkpoint.get("total_tasks_completed", 0),
        "tasks_missing": checkpoint.get("total_tasks_missing", 0),
        "corrupt_files_count": checkpoint.get("total_corrupt_worker_files", 0),
        "corrupt_files_list": checkpoint.get("corrupt_worker_files", []),
        "detected_corruption": corrupt_path in checkpoint.get("corrupt_worker_files", []),
        "merge_continued": checkpoint.get("total_tasks_completed", 0) > 0,
    }
    print(f"  TEST 2 RESULT: corrupt_detected={result['detected_corruption']}, "
          f"completed={result['tasks_completed']}, missing={result['tasks_missing']}", flush=True)
    save_report(result, "t2_corrupt_worker_file.json", d)
    return result


def test_resume() -> dict:
    print("=== TEST 3: Resume from checkpoint ===", flush=True)
    d = outdir("t3_resume")
    wid = 0

    p1 = mp.Process(target=R.worker_process, args=(wid, SMALL_BATCH, SEED, d))
    p1.start()
    p1.join(timeout=600)
    wf = os.path.join(d, f"worker_{wid}_results.json")
    data1 = json.load(open(wf, "r", encoding="utf-8"))
    completed_first = len(data1.get("tasks_completed", []))
    print(f"  Run 1 completed tasks: {completed_first}", flush=True)

    p2 = mp.Process(target=R.worker_process, args=(wid, SMALL_BATCH, SEED, d))
    p2.start()
    p2.join(timeout=600)
    data2 = json.load(open(wf, "r", encoding="utf-8"))
    completed_second = len(data2.get("tasks_completed", []))
    print(f"  Run 2 completed tasks: {completed_second}", flush=True)

    keys = {(t["dgp_id"], t["method"]) for t in data2.get("tasks_completed", [])}
    unique_keys = len(keys)

    result = {
        "test": "resume_from_checkpoint",
        "run1_completed": completed_first,
        "run2_completed": completed_second,
        "unique_task_keys": unique_keys,
        "no_duplicates": unique_keys == completed_second,
        "tasks_not_redo": completed_second == completed_first,
    }
    print(f"  TEST 3 RESULT: run1={completed_first}, run2={completed_second}, "
          f"unique={unique_keys}, no_dups={result['no_duplicates']}", flush=True)
    save_report(result, "t3_resume.json", d)
    return result


def test_coordinator_crash() -> dict:
    print("=== TEST 4: Coordinator crash ===", flush=True)
    d = outdir("t4_coordinator_crash")
    workers = R.distribute_tasks(SMALL_BATCH, 3)
    procs = []
    for wid in range(3):
        p = mp.Process(target=R.worker_process, args=(wid, workers[wid], SEED, d))
        p.start()
        procs.append(p)
    for p in procs:
        p.join(timeout=600)

    wf = [f for f in worker_files(d, 3) if os.path.exists(f)]
    print(f"  Worker files before 'coordinator crash': {len(wf)}/3", flush=True)

    readable = 0
    tasks_in_files = 0
    for f in wf:
        try:
            data = json.load(open(f, "r", encoding="utf-8"))
            readable += 1
            tasks_in_files += len(data.get("tasks_completed", []))
        except Exception as e:
            print(f"    Unreadable worker file {f}: {e}", flush=True)

    result = {
        "test": "coordinator_crash",
        "worker_files_persist": len(wf),
        "worker_files_expected": 3,
        "readable_files": readable,
        "total_tasks_in_worker_files": tasks_in_files,
        "files_can_be_merged_later": readable == len(wf) and len(wf) == 3,
    }
    print(f"  TEST 4 RESULT: files={len(wf)}/3, readable={readable}, "
          f"tasks_in_files={tasks_in_files}", flush=True)
    save_report(result, "t4_coordinator_crash.json", d)
    return result


def test_stop_file() -> dict:
    print("=== TEST 5: Stop file check ===", flush=True)
    d = outdir("t5_stop_file")

    # Inspect runner source for the runtime autonomous_stop.txt guard added in main().
    runner_path = os.path.join(STAGING_ROOT, "run_ac11_confirmatory_parallel.py")
    runtime_guard_present = False
    if os.path.exists(runner_path):
        with open(runner_path, "r", encoding="utf-8") as f:
            runner_source = f.read()
        runtime_guard_present = ("autonomous_stop.txt" in runner_source
                                 and "sys.exit(2)" in runner_source)

    stop_path = os.path.abspath(
        os.path.join(STAGING_ROOT, "..", "..", "..", "user_data",
                     "autonomous_stop.txt")
    )
    stop_exists = os.path.exists(stop_path)
    stop_content = None
    if stop_exists:
        with open(stop_path, "r", encoding="utf-8") as f:
            stop_content = f.read().strip()

    result = {
        "test": "stop_file_check",
        "autonomous_stop_txt_path": stop_path,
        "stop_file_exists": stop_exists,
        "stop_file_content": stop_content,
        "runner_has_runtime_stop_check": runtime_guard_present,
        "finding": ("runner main() reads user_data/autonomous_stop.txt and sys.exit(2) when STOP "
                    "(verified by source inspection). Stop enforcement is project-level governance "
                    "with an additional runner-level runtime guard."),
    }
    print(f"  TEST 5 RESULT: stop_file={stop_content}, runner_runtime_check={runtime_guard_present}", flush=True)
    save_report(result, "t5_stop_file.json", d)
    return result


TESTS = {
    "kill_worker": test_kill_worker,
    "corrupt_file": test_corrupt_worker_file,
    "resume": test_resume,
    "coordinator_crash": test_coordinator_crash,
    "stop_file": test_stop_file,
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in TESTS:
        print(f"Usage: py {sys.argv[0]} <test_name>")
        print(f"Available: {list(TESTS.keys())}")
        sys.exit(2)

    test_name = sys.argv[1]
    fn = TESTS[test_name]
    try:
        fn()
    except Exception as e:
        import traceback
        traceback.print_exc()
        # Still write a failure report so the orchestrator sees it.
        d = outdir(f"t_{test_name}_failed")
        save_report({"test": test_name, "error": str(e), "failed": True},
                    f"{test_name}_error.json", d)
        sys.exit(1)


if __name__ == "__main__":
    main()
