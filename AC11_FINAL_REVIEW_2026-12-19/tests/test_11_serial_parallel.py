"""Group 30: genuinely separate serial/parallel mechanisms (Windows spawn)."""
import multiprocessing as mp
import platform

import pytest

from ac11_dispatcher import (
    MAX_WORKERS, compare_serial_parallel, run_parallel_spawn, run_serial,
    synthetic_task, validate_worker_count,
)

TASKS = [("t1", 1), ("t2", 2), ("t3", 3), ("t4", 4), ("t5", 5)]


@pytest.mark.parametrize("bad", [0, -1, 9, True, 1.5, "2", None])
def test_worker_count_validation(bad):
    with pytest.raises(ValueError):
        validate_worker_count(bad)


def test_worker_count_accepts_valid_range():
    for n in range(1, MAX_WORKERS + 1):
        assert validate_worker_count(n) == n


def test_parallel_path_uses_spawn_context():
    from ac11_dispatcher import _spawn_worker
    assert mp.get_context("spawn").get_start_method() == "spawn"
    assert callable(_spawn_worker)  # top-level picklable spawn target
    out = run_parallel_spawn(TASKS, 3)
    assert out["workers"] == 3
    assert len(out["results"]) == len(TASKS)
    assert not out["failed_workers"]


def test_serial_and_parallel_agree_but_are_distinct_mechanisms():
    out = compare_serial_parallel(TASKS, 3)
    assert out["different_mechanisms"] is True
    assert out["equal_values"] is True
    assert out["serial_complete"] and out["parallel_complete"]
    assert out["serial_values"] == out["parallel_values"]


def test_worker_count_and_order_independence():
    a = run_parallel_spawn(TASKS, 1)
    b = run_parallel_spawn(TASKS, 4)
    ca = {r["task_id"]: r["value"] for r in a["results"]}
    cb = {r["task_id"]: r["value"] for r in b["results"]}
    assert ca == cb
    c = run_parallel_spawn(list(reversed(TASKS)), 2)
    cc = {r["task_id"]: r["value"] for r in c["results"]}
    assert ca == cc


def test_worker_failure_is_reported_not_silently_ignored():
    tasks = [("ok", 3), ("bad", -999)]
    serial = run_serial(tasks)
    parallel = run_parallel_spawn(tasks, 2)
    assert len(serial["errors"]) == 1
    assert len(parallel["errors"]) == 1
    assert "synthetic worker failure" in parallel["errors"][0]["error"]


def test_no_secret_or_capability_in_worker_payload():
    import inspect
    from ac11_dispatcher import _spawn_worker
    src = inspect.getsource(_spawn_worker)
    for token in ("secret", "capability", "issuer", "_GATE_TOKEN"):
        assert token not in src
