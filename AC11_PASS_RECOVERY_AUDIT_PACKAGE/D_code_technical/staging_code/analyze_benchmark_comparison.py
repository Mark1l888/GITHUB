"""
AC-11: Compare expanded 18-task development benchmark vs previous 13-task benchmark.
Reads worker result files only (no recomputation). Outputs a JSON report + prints summary.
"""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict

STAGING = os.path.dirname(os.path.abspath(__file__))          # ...\code
STAGING_ROOT = os.path.dirname(STAGING)                       # ...\AC11_CI_COVERAGE_STAGING


def load_worker_times(results_dir):
    """Return {(dgp_id, method): elapsed_seconds} from all worker_*_results.json in dir."""
    times = {}
    if not os.path.isdir(results_dir):
        return times
    for fn in os.listdir(results_dir):
        if fn.startswith("worker_") and fn.endswith("_results.json"):
            path = os.path.join(results_dir, fn)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as e:
                print(f"  WARN: cannot read {path}: {e}")
                continue
            for t in data.get("tasks_completed", []):
                key = (t.get("dgp_id"), t.get("method"))
                times[key] = t.get("elapsed_seconds")
    return times


def load_merged(results_dir):
    path = os.path.join(results_dir, "ci_coverage_confirmatory_confirm_a.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def numerical_identity(new_merged, old_merged):
    """Compare coverage/covered/valid/pass_mc_ci for common (dgp, method, level)."""
    diffs = []
    checked = 0
    if not new_merged or not old_merged:
        return checked, diffs
    for dgp, ddata in new_merged.items():
        if dgp not in old_merged:
            continue
        for method, mdata in ddata.get("methods", {}).items():
            if method not in old_merged[dgp].get("methods", {}):
                continue
            for level, nd in mdata.items():
                if level not in old_merged[dgp]["methods"][method]:
                    continue
                checked += 1
                od = old_merged[dgp]["methods"][method][level]
                for field in ("coverage", "covered", "valid", "pass_mc_ci", "mc_ci_lo", "mc_ci_hi"):
                    if nd.get(field) != od.get(field):
                        diffs.append((dgp, method, level, field, nd.get(field), od.get(field)))
                if "ar_coeff" in nd or "ar_coeff" in od:
                    if nd.get("ar_coeff") != od.get("ar_coeff"):
                        diffs.append((dgp, method, level, "ar_coeff", nd.get("ar_coeff"), od.get("ar_coeff")))
    return checked, diffs


def main():
    expanded_dir = os.path.join(STAGING, "results_expanded")
    bench4w_dir = os.path.join(STAGING_ROOT, "benchmark_ac11", "bench_4w", "results")
    bench2w_dir = os.path.join(STAGING_ROOT, "benchmark_ac11", "bench_2w", "results")
    bench_serial_dir = os.path.join(STAGING_ROOT, "benchmark_ac11", "bench_serial", "results")

    new_times = load_worker_times(expanded_dir)
    old_times_4w = load_worker_times(bench4w_dir)
    old_times_2w = load_worker_times(bench2w_dir)
    old_times_serial = load_worker_times(bench_serial_dir)

    new_merged = load_merged(expanded_dir)
    old_merged_4w = load_merged(bench4w_dir)

    print(f"DEBUG new_tasks={len(new_times)} old4w_tasks={len(old_times_4w)} old2w_tasks={len(old_times_2w)} old_serial_tasks={len(old_times_serial)}")
    print(f"DEBUG new_merged={'OK' if new_merged else None} old_merged_4w={'OK' if old_merged_4w else None}")
    print("=== Per-task runtime comparison (old 13-task vs new 18-task, seconds) ===")
    print(f"{'DGP':<8} {'Method':<45} {'Old 4w':>9} {'New 4w':>9} {'Delta':>9} {'Status':<8}")
    rows = []
    all_keys = sorted(set(new_times) | set(old_times_4w))
    for dgp, method in all_keys:
        old_t = old_times_4w.get((dgp, method))
        new_t = new_times.get((dgp, method))
        status = "common" if (old_t is not None and new_t is not None) else ("new_only" if new_t is not None else "old_only")
        delta = None if (old_t is None or new_t is None) else round(new_t - old_t, 1)
        rows.append((dgp, method, old_t, new_t, delta, status))
        print(f"{dgp:<8} {method:<45} {str(old_t):>9} {str(new_t):>9} {str(delta):>9} {status:<8}")

    # Serial-equivalent totals
    new_serial_sum = sum(v for v in new_times.values() if isinstance(v, (int, float)))
    old_serial_sum = sum(v for v in old_times_4w.values() if isinstance(v, (int, float)))

    # New 4w wall-clock: max worker finish - min worker start from heartbeats/started_at
    print("\n=== Wall-clock & speedup ===")
    print(f"New 18-task serial-equivalent (sum of task times): {new_serial_sum:.1f} s = {new_serial_sum/60:.1f} min")
    print(f"Old 13-task serial-equivalent (sum of task times): {old_serial_sum:.1f} s = {old_serial_sum/60:.1f} min")
    print(f"Old 13-task measured serial wall (comparison_table): 2357.0 s")
    print(f"Old 13-task measured 4w wall (comparison_table): 1120.0 s, speedup 2.10x")
    new_wall = 1787.0  # 21:40:24Z -> 22:10:11Z
    print(f"New 18-task measured 4w wall: ~{new_wall:.0f} s = {new_wall/60:.1f} min")
    print(f"New 18-task speedup vs serial-equivalent: {new_serial_sum/new_wall:.2f}x")

    # Numerical identity
    print("\n=== Numerical identity (new 18-task vs old 13-task bench_4w results) ===")
    checked, diffs = numerical_identity(new_merged, old_merged_4w)
    print(f"Comparisons checked: {checked}")
    print(f"Mismatches: {len(diffs)}")
    for d in diffs[:20]:
        print("  ", d)

    # Distribution
    print("\n=== New 18-task distribution by DGP and method family ===")
    dgp_count = defaultdict(int)
    family_count = defaultdict(int)
    for (dgp, method), t in new_times.items():
        dgp_count[dgp] += 1
        if "hac" in method:
            fam = "HAC"
        elif "subsampling" in method:
            fam = "Subsampling"
        elif "block_wild" in method:
            fam = "Block Wild"
        elif "dependent_wild" in method:
            fam = "DWB"
        elif "wild" in method:
            fam = "Wild"
        elif "block" in method:
            fam = "Block"
        else:
            fam = "Other"
        family_count[fam] += 1
    print("By DGP:", dict(sorted(dgp_count.items())))
    print("By family:", dict(sorted(family_count.items())))

    # Save JSON report
    report = {
        "new_serial_sum_seconds": new_serial_sum,
        "old_serial_sum_seconds": old_serial_sum,
        "old_measured_serial_wall": 2357.0,
        "old_measured_4w_wall": 1120.0,
        "old_speedup_4w": 2.1044642857142857,
        "new_measured_4w_wall_seconds": new_wall,
        "new_speedup_4w_vs_serial": new_serial_sum / new_wall,
        "numerical_checks": checked,
        "numerical_mismatches": len(diffs),
        "numerical_diffs": diffs,
        "per_task_rows": [
            {"dgp": r[0], "method": r[1], "old_4w_s": r[2], "new_4w_s": r[3], "delta_s": r[4], "status": r[5]}
            for r in rows
        ],
        "dgp_distribution": dict(sorted(dgp_count.items())),
        "family_distribution": dict(sorted(family_count.items())),
    }
    out = os.path.join(STAGING, "benchmark_comparison_report.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\nReport saved: {out}")


if __name__ == "__main__":
    main()
