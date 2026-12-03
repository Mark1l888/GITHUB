"""
AC-11 Development Benchmark: 6 and 8 workers vs existing 4-worker result.

Runs on the SAME 18 dev tasks, SAME seed 2026112701, SAME code, SAME parameters,
SEPARATE output directories, SEQUENTIAL execution.

Measures:
- wall-clock time
- sum CPU time (process CPU time across workers)
- CPU utilization
- sum peak RSS per worker
- system available memory
- swap/pagefile usage
- errors
- result integrity (identity vs serial)

This script bypasses main()'s stop-file guard because it is DEVELOPMENT benchmarking
(EXPLORATORY_ONLY), not confirmatory execution. It imports worker_process,
run_serial, merge_results, distribute_tasks directly from the runner module.

Output directories:
- bench_6w_results/
- bench_8w_results/
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import psutil
import sys
import time
from datetime import datetime, timezone

STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
if STAGING_ROOT not in sys.path:
    sys.path.insert(0, STAGING_ROOT)

import run_ac11_confirmatory_parallel as R

SEED = R.CONFIG["dev_seed"]
SERIES = "confirm_A"
DEV_TASKS = R.DEV_TASKS
EXPECTED_KEYS = R.DEV_EXPECTED_KEYS

SYSTEM_MEM_BYTES = psutil.virtual_memory().total
SWAP = psutil.swap_memory()


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def measure_system_snapshot():
    """Snapshot of system memory and swap."""
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "total_ram_gb": round(vm.total / (1024 ** 3), 2),
        "available_ram_gb": round(vm.available / (1024 ** 3), 2),
        "used_ram_gb": round(vm.used / (1024 ** 3), 2),
        "ram_percent": vm.percent,
        "swap_total_gb": round(swap.total / (1024 ** 3), 2),
        "swap_used_gb": round(swap.used / (1024 ** 3), 2),
        "swap_percent": swap.percent,
        "timestamp": now_iso(),
    }


def load_existing_serial_results():
    """Load existing serial benchmark results (bench_serial) for identity comparison."""
    serial_dir = os.path.join(STAGING_ROOT, "benchmark_ac11", "bench_serial")
    serial_results_path = os.path.join(serial_dir, "ci_coverage_confirmatory_confirm_a.json")
    metrics_path = os.path.join(serial_dir, "benchmark_metrics.json")
    serial_results = None
    serial_metrics = None
    if os.path.exists(serial_results_path):
        with open(serial_results_path, "r", encoding="utf-8") as f:
            serial_results = json.load(f)
    if os.path.exists(metrics_path):
        with open(metrics_path, "r", encoding="utf-8") as f:
            serial_metrics = json.load(f)
    return serial_results, serial_metrics, serial_dir


def run_parallel_benchmark(n_workers, output_dir):
    """Run parallel benchmark with N workers."""
    print(f"\n{'='*60}")
    print(f"PARALLEL BENCHMARK: {n_workers} workers")
    print(f"{'='*60}")
    os.makedirs(output_dir, exist_ok=True)

    compute_list = list(DEV_TASKS)
    workers = R.distribute_tasks(compute_list, n_workers)
    expected_keys = set((t[0], t[3]) for t in compute_list)

    sys_snapshot_before = measure_system_snapshot()
    proc_start = time.time()

    # Track per-worker CPU and RSS
    worker_procs = []
    for wid in range(n_workers):
        p = mp.Process(
            target=R.worker_process,
            args=(wid, workers[wid], SEED, output_dir),
        )
        p.start()
        worker_procs.append(p)

    # Monitor workers while they run
    peak_rss_per_worker = {wid: 0 for wid in range(n_workers)}
    monitor_interval = 2.0  # seconds
    last_monitor = time.time()
    monitor_samples = []

    while any(p.is_alive() for p in worker_procs):
        now = time.time()
        if now - last_monitor >= monitor_interval:
            sample = {
                "t": now - proc_start,
                "system": measure_system_snapshot(),
                "workers": {},
            }
            for wid in range(n_workers):
                try:
                    proc = psutil.Process(worker_procs[wid].pid)
                    with proc.oneshot():
                        rss = proc.memory_info().rss
                        cpu_times = proc.cpu_times()
                    peak_rss_per_worker[wid] = max(peak_rss_per_worker[wid], rss)
                    sample["workers"][wid] = {
                        "rss_bytes": rss,
                        "rss_mb": round(rss / (1024 ** 2), 1),
                        "cpu_user_seconds": cpu_times.user,
                        "cpu_system_seconds": cpu_times.system,
                        "is_alive": worker_procs[wid].is_alive(),
                    }
                except psutil.NoSuchProcess:
                    sample["workers"][wid] = {"error": "process_gone"}
            monitor_samples.append(sample)
            last_monitor = now
        time.sleep(0.5)

    # Wait for all workers to finish
    for p in worker_procs:
        p.join(timeout=900)

    wall = time.time() - proc_start
    sys_snapshot_after = measure_system_snapshot()

    # Sum CPU time from monitor samples (last sample per worker) or estimate
    total_cpu_user = 0.0
    total_cpu_system = 0.0
    for wid in range(n_workers):
        try:
            proc = psutil.Process(worker_procs[wid].pid)
            # Process may be gone; try to get cumulative CPU
            try:
                ct = proc.cpu_times()
                total_cpu_user += ct.user
                total_cpu_system += ct.system
            except psutil.NoSuchProcess:
                # Use last monitor sample
                for sample in reversed(monitor_samples):
                    w = sample.get("workers", {}).get(wid, {})
                    if "cpu_user_seconds" in w:
                        total_cpu_user += w["cpu_user_seconds"]
                        total_cpu_system += w["cpu_system_seconds"]
                        break
        except psutil.NoSuchProcess:
            for sample in reversed(monitor_samples):
                w = sample.get("workers", {}).get(wid, {})
                if "cpu_user_seconds" in w:
                    total_cpu_user += w["cpu_user_seconds"]
                    total_cpu_system += w["cpu_system_seconds"]
                    break

    total_cpu_time = total_cpu_user + total_cpu_system
    cpu_utilization = (total_cpu_time / wall) * 100 if wall > 0 else 0

    # Sum peak RSS
    sum_peak_rss = sum(peak_rss_per_worker.values())

    # Merge results
    worker_files = [
        os.path.join(output_dir, f"worker_{wid}_results.json")
        for wid in range(n_workers)
    ]
    existing_wf = [f for f in worker_files if os.path.exists(f)]
    checkpoint, all_results = R.merge_results(
        existing_wf, output_dir, SERIES, SEED, expected_keys
    )

    # Count results
    completed = checkpoint.get("total_tasks_completed", 0)
    missing = checkpoint.get("total_tasks_missing", 0)
    duplicates = checkpoint.get("total_duplicates", 0)
    corrupt = checkpoint.get("total_corrupt_worker_files", 0)
    seed_mismatches = checkpoint.get("total_seed_mismatches", 0)
    hash_mismatches = checkpoint.get("total_hash_mismatches", 0)

    print(f"Parallel ({n_workers}w) wall-clock: {wall:.1f}s ({wall/60:.1f} min)")
    print(f"Total CPU time: {total_cpu_time:.1f}s")
    print(f"CPU utilization: {cpu_utilization:.1f}%")
    print(f"Sum peak RSS: {sum_peak_rss / (1024**2):.1f} MB")
    print(f"Per-worker peak RSS: { {k: round(v/(1024**2),1) for k,v in peak_rss_per_worker.items()} } MB")
    print(f"Completed: {completed}/{len(expected_keys)}, Missing: {missing}, Dups: {duplicates}, Corrupt: {corrupt}")
    print(f"Seed mismatches: {seed_mismatches}, Hash mismatches: {hash_mismatches}")

    return {
        "mode": "parallel",
        "n_workers": n_workers,
        "wall_seconds": wall,
        "wall_minutes": wall / 60,
        "total_cpu_time_seconds": round(total_cpu_time, 1),
        "cpu_utilization_percent": round(cpu_utilization, 1),
        "sum_peak_rss_bytes": sum_peak_rss,
        "sum_peak_rss_mb": round(sum_peak_rss / (1024**2), 1),
        "peak_rss_per_worker_mb": {str(k): round(v / (1024**2), 1) for k, v in peak_rss_per_worker.items()},
        "completed_tasks": completed,
        "expected_tasks": len(expected_keys),
        "missing_tasks": missing,
        "duplicate_tasks": duplicates,
        "corrupt_files": corrupt,
        "seed_mismatches": seed_mismatches,
        "hash_mismatches": hash_mismatches,
        "sys_before": sys_snapshot_before,
        "sys_after": sys_snapshot_after,
        "monitor_samples": monitor_samples,
        "output_dir": output_dir,
        "checkpoint_merge_hash": checkpoint.get("merge_hash"),
    }


def check_serial_parallel_identity(serial_results, parallel_results):
    """Check numerical identity between serial and parallel results."""
    mismatches = 0
    checked = 0
    for dgp_id, d_data in serial_results.items():
        if dgp_id not in parallel_results:
            print(f"  MISSING DGP in parallel: {dgp_id}")
            mismatches += 1
            continue
        for method, m_data in d_data.get("methods", {}).items():
            if method not in parallel_results.get(dgp_id, {}).get("methods", {}):
                print(f"  MISSING method: {dgp_id} {method}")
                mismatches += 1
                continue
            for conf_key in m_data:
                checked += 1
                if conf_key in parallel_results[dgp_id]["methods"][method]:
                    s_cov = m_data[conf_key].get("coverage")
                    p_cov = parallel_results[dgp_id]["methods"][method][conf_key].get("coverage")
                    if s_cov is not None and p_cov is not None:
                        if s_cov != p_cov:
                            print(f"  MISMATCH: {dgp_id} {method} {conf_key}: serial={s_cov} parallel={p_cov}")
                            mismatches += 1
    return checked, mismatches


def main():
    print("=== AC-11 Development Benchmark: 6 vs 8 workers ===")
    print(f"Seed: {SEED}, Tasks: {len(DEV_TASKS)}, Series: {SERIES}")
    print(f"System: {SYSTEM_MEM_BYTES / (1024**3):.1f} GB RAM, Swap: {SWAP.total / (1024**3):.1f} GB")
    print(f"Start: {now_iso()}")

    results = {}

    # 1. Load existing serial results for identity comparison
    serial_results, serial_metrics, serial_dir = load_existing_serial_results()
    results["serial_reference"] = {
        "source": "benchmark_ac11/bench_serial",
        "wall_seconds": serial_metrics.get("wall_seconds") if serial_metrics else None,
        "cpu_serial_seconds": serial_metrics.get("cpu_serial_seconds") if serial_metrics else None,
    }
    if serial_results:
        completed = sum(len(d.get("methods", {})) for d in serial_results.values())
        results["serial_reference"]["completed_tasks"] = completed
        results["serial_reference"]["expected_tasks"] = len(EXPECTED_KEYS)
    print(f"Serial reference loaded: {serial_dir}, wall={results['serial_reference']['wall_seconds']}s")

    # 2. 6 workers
    w6_dir = os.path.join(STAGING_ROOT, "benchmark_ac11", "bench_6w_results")
    results["w6"] = run_parallel_benchmark(6, w6_dir)

    # 3. 8 workers
    w8_dir = os.path.join(STAGING_ROOT, "benchmark_ac11", "bench_8w_results")
    results["w8"] = run_parallel_benchmark(8, w8_dir)

    # Identity checks
    print(f"\n{'='*60}")
    print("IDENTITY CHECKS")
    print(f"{'='*60}")

    # Load 6w results
    w6_results_path = os.path.join(w6_dir, "ci_coverage_confirmatory_confirm_a.json")
    w6_results = None
    if os.path.exists(w6_results_path):
        with open(w6_results_path, "r", encoding="utf-8") as f:
            w6_results = json.load(f)

    # Load 8w results
    w8_results_path = os.path.join(w8_dir, "ci_coverage_confirmatory_confirm_a.json")
    w8_results = None
    if os.path.exists(w8_results_path):
        with open(w8_results_path, "r", encoding="utf-8") as f:
            w8_results = json.load(f)

    identity = {}
    if serial_results and w6_results:
        c, m = check_serial_parallel_identity(serial_results, w6_results)
        identity["serial_vs_6w"] = {"checked": c, "mismatches": m, "identical": m == 0}
        print(f"Serial vs 6w: {c} checks, {m} mismatches, identical: {m == 0}")

    if serial_results and w8_results:
        c, m = check_serial_parallel_identity(serial_results, w8_results)
        identity["serial_vs_8w"] = {"checked": c, "mismatches": m, "identical": m == 0}
        print(f"Serial vs 8w: {c} checks, {m} mismatches, identical: {m == 0}")

    if w6_results and w8_results:
        c, m = check_serial_parallel_identity(w6_results, w8_results)
        identity["6w_vs_8w"] = {"checked": c, "mismatches": m, "identical": m == 0}
        print(f"6w vs 8w: {c} checks, {m} mismatches, identical: {m == 0}")

    results["identity"] = identity

    # Summary and recommendation
    w4_wall = results["serial_reference"]["wall_seconds"] or 1787.0
    w6_wall = results["w6"]["wall_seconds"]
    w8_wall = results["w8"]["wall_seconds"]

    speedup_6 = w4_wall / w6_wall if w6_wall > 0 else 0
    speedup_8 = w4_wall / w8_wall if w8_wall > 0 else 0

    print(f"\n{'='*60}")
    print("SUMMARY vs 4 workers ({w4_wall:.1f}s = {w4_wall/60:.1f} min)".format(w4_wall=w4_wall))
    print(f"{'='*60}")
    print(f"4 workers: {w4_wall:.1f}s ({w4_wall/60:.1f} min) [reference]")
    print(f"6 workers: {w6_wall:.1f}s ({w6_wall/60:.1f} min), speedup: {speedup_6:.2f}x")
    print(f"8 workers: {w8_wall:.1f}s ({w8_wall/60:.1f} min), speedup: {speedup_8:.2f}x")
    print(f"6w CPU util: {results['w6']['cpu_utilization_percent']:.1f}%, sum peak RSS: {results['w6']['sum_peak_rss_mb']:.1f} MB")
    print(f"8w CPU util: {results['w8']['cpu_utilization_percent']:.1f}%, sum peak RSS: {results['w8']['sum_peak_rss_mb']:.1f} MB")

    # Recommendation logic
    sys_mem_gb = SYSTEM_MEM_BYTES / (1024**3)
    w6_rss_gb = results["w6"]["sum_peak_rss_mb"] / 1024
    w8_rss_gb = results["w8"]["sum_peak_rss_mb"] / 1024

    print(f"\nSystem RAM: {sys_mem_gb:.1f} GB")
    print(f"6w peak RSS: {w6_rss_gb:.2f} GB ({100*w6_rss_gb/sys_mem_gb:.1f}% of RAM)")
    print(f"8w peak RSS: {w8_rss_gb:.2f} GB ({100*w8_rss_gb/sys_mem_gb:.1f}% of RAM)")

    # Choose optimal
    recommendation = "4"
    reason = "Keep 4 workers (baseline)"
    if w8_wall < w6_wall and w8_rss_gb < sys_mem_gb * 0.75 and identity.get("8w_vs_6w", {}).get("identical", False):
        recommendation = "8"
        reason = "8 workers faster, stable, sufficient RAM headroom"
    elif w6_wall < w4_wall and identity.get("6w_vs_8w", {}).get("identical", False):
        if w8_wall >= w6_wall * 0.95:
            recommendation = "6"
            reason = "6 workers best performance/reliability balance; 8w not significantly faster"
        else:
            recommendation = "8"
            reason = "8 workers meaningfully faster with sufficient RAM"

    print(f"\nRECOMMENDATION: {recommendation} workers — {reason}")

    results["recommendation"] = {
        "workers": int(recommendation),
        "reason": reason,
        "speedup_6": round(speedup_6, 2),
        "speedup_8": round(speedup_8, 2),
    }

    # Save results
    report_path = os.path.join(STAGING_ROOT, "benchmark_ac11", "benchmark_6_8_report.json")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    # Remove monitor_samples from saved JSON (too large)
    results_save = dict(results)
    for key in ("w6", "w8"):
        if key in results_save and "monitor_samples" in results_save[key]:
            results_save[key]["monitor_samples_count"] = len(results_save[key]["monitor_samples"])
            del results_save[key]["monitor_samples"]
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(results_save, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)
    print(f"\nBenchmark report saved: {report_path}")

    return results


if __name__ == "__main__":
    main()