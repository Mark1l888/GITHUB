"""
ac11_dispatcher.py — genuinely distinct serial / parallel synthetic execution.

This dispatcher is a DEV/TEST mechanism only. It never calls the protected
AC-11 runner, never creates an RNG, never issues or accepts a capability, and
never reads protected seeds. Tasks are tiny pure-arithmetic fixtures.

Parallelism uses the Windows-supported 'spawn' start method. NO secret, issuer
or capability is serialized into child processes. Each child receives only a
list of plain task tuples and returns plain result dicts.
"""

from __future__ import annotations

import multiprocessing as mp
from typing import Any, Iterable

from ac11_checkpoint import merge_worker_results

__all__ = [
    "MAX_WORKERS", "validate_worker_count", "synthetic_task", "run_serial",
    "run_parallel_spawn", "compare_serial_parallel",
]

MAX_WORKERS = 8


def validate_worker_count(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError("worker count must not be bool")
    if isinstance(value, float):
        if not value.is_integer():
            raise ValueError("worker count must be an integer")
        value = int(value)
    if not isinstance(value, int):
        raise ValueError(f"worker count must be int, got {type(value).__name__}")
    if value < 1:
        raise ValueError(f"worker count must be >= 1, got {value}")
    if value > MAX_WORKERS:
        raise ValueError(f"worker count {value} exceeds maximum {MAX_WORKERS}")
    return value


def synthetic_task(task: tuple[str, int]) -> dict[str, Any]:
    """Pure, deterministic, tiny. No randomness, no I/O, no protected seeds."""
    if not isinstance(task, tuple) or len(task) != 2:
        raise ValueError(f"invalid synthetic task: {task!r}")
    task_id, payload = task
    if payload == -999:  # explicit worker-failure fixture
        raise RuntimeError(f"synthetic worker failure for {task_id}")
    return {"task_id": str(task_id), "value": int(payload) ** 2 + 1}


def _spawn_worker(tasks: list[tuple[str, int]], queue: Any) -> None:
    """Top-level picklable target for spawn. Only plain data crosses the line."""
    results = []
    errors = []
    for t in tasks:
        try:
            results.append(synthetic_task(t))
        except Exception as e:
            errors.append({"task_id": str(t[0]), "error": f"{type(e).__name__}: {e}"})
    queue.put({"results": results, "errors": errors})


def run_serial(tasks: Iterable[tuple[str, int]]) -> dict[str, Any]:
    results, errors = [], []
    for t in tasks:
        try:
            results.append(synthetic_task(t))
        except Exception as e:
            errors.append({"task_id": str(t[0]), "error": f"{type(e).__name__}: {e}"})
    return {"results": results, "errors": errors}


def _partition(tasks: list[tuple[str, int]], workers: int) -> list[list[tuple[str, int]]]:
    buckets: list[list[tuple[str, int]]] = [[] for _ in range(workers)]
    for i, t in enumerate(tasks):
        buckets[i % workers].append(t)
    return buckets


def run_parallel_spawn(tasks: Iterable[tuple[str, int]],
                       workers: int = 2) -> dict[str, Any]:
    """Separate mechanism: real spawn processes, real IPC, no shared secret."""
    n = validate_worker_count(workers)
    task_list = list(tasks)
    buckets = _partition(task_list, n)
    ctx = mp.get_context("spawn")
    processes, queues = [], []
    for bucket in buckets:
        q = ctx.Queue()
        p = ctx.Process(target=_spawn_worker, args=(bucket, q))
        p.start()
        processes.append(p)
        queues.append(q)
    merged_results: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    failed_workers: list[str] = []
    for idx, (p, q) in enumerate(zip(processes, queues)):
        try:
            payload = q.get(timeout=30)
            merged_results.extend(payload.get("results", []))
            errors.extend(payload.get("errors", []))
        except Exception as e:
            failed_workers.append(f"worker-{idx}: {type(e).__name__}: {e}")
        p.join(timeout=30)
        if p.exitcode not in (0, None):
            failed_workers.append(f"worker-{idx}: exitcode={p.exitcode}")
    return {
        "results": merged_results,
        "errors": errors,
        "failed_workers": failed_workers,
        "workers": n,
    }


def compare_serial_parallel(tasks: Iterable[tuple[str, int]],
                            workers: int = 2) -> dict[str, Any]:
    """Compare two DIFFERENT mechanisms over identical synthetic tasks."""
    task_list = list(tasks)
    serial = run_serial(task_list)
    parallel = run_parallel_spawn(task_list, workers)
    serial_map = {r["task_id"]: r["value"] for r in serial["results"]}
    parallel_map = {r["task_id"]: r["value"] for r in parallel["results"]}
    expected_ids = [t[0] for t in task_list]
    s_merge = merge_worker_results([{"results": serial_map}], expected_ids)
    p_merge = merge_worker_results([{"results": parallel_map}], expected_ids)
    return {
        "serial": serial,
        "parallel": parallel,
        "serial_complete": s_merge["complete"],
        "parallel_complete": p_merge["complete"],
        "serial_values": serial_map,
        "parallel_values": parallel_map,
        "equal_values": serial_map == parallel_map,
        "different_mechanisms": True,
    }
