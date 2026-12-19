"""Groups 27-29: checkpoint identity, strict resume, non-overwrite, durability."""
import os
from pathlib import Path

import pytest

from ac11_checkpoint import (
    CheckpointCorrupt, CheckpointError, CheckpointIncompatible,
    checkpoint_identity, load_checkpoint, merge_worker_results,
    save_checkpoint, write_heartbeat,
)
from ac11_common import ProtectedSeedError, atomic_write_json


def _ident(**over):
    base = dict(task_manifest_hash="a" * 64, config_identity="b" * 64,
                seed_identity="c" * 64, source_manifest_hash="d" * 64,
                preregistration_sha256="e" * 64, code_version="stage7",
                execution_mode="dev", disposition_hash="f" * 64)
    base.update(over)
    return checkpoint_identity(**base)


def test_identity_is_partition_independent():
    assert _ident() == _ident()
    changed = _ident(task_manifest_hash="0" * 64)
    assert changed != _ident()


def test_atomic_write_and_load_roundtrip(tmp_path):
    p = tmp_path / "cp.json"
    ident = _ident()
    save_checkpoint(str(p), {"progress": 1, "done": ["a"]}, ident)
    loaded = load_checkpoint(str(p), ident)
    assert loaded["checkpoint_identity"] == ident
    assert loaded["done"] == ["a"]


def test_missing_checkpoint_refuses_fresh_start(tmp_path):
    with pytest.raises(CheckpointError) as e:
        load_checkpoint(str(tmp_path / "absent.json"), _ident())
    assert "fresh-start" in str(e.value)


def test_incompatible_checkpoint_is_never_overwritten(tmp_path):
    p = tmp_path / "cp.json"
    old = _ident(code_version="old")
    save_checkpoint(str(p), {"progress": 99}, old)
    before = p.read_bytes()
    with pytest.raises(CheckpointIncompatible):
        load_checkpoint(str(p), _ident(code_version="new"))
    with pytest.raises(CheckpointIncompatible):
        save_checkpoint(str(p), {"progress": 0}, _ident(code_version="new"))
    assert p.read_bytes() == before


def test_corrupt_checkpoint_preserved(tmp_path):
    p = tmp_path / "cp.json"
    p.write_text("{broken json", encoding="utf-8")
    before = p.read_bytes()
    with pytest.raises(CheckpointCorrupt):
        load_checkpoint(str(p), _ident())
    assert p.read_bytes() == before


def test_protected_seed_in_checkpoint_rejected(tmp_path):
    p = tmp_path / "cp.json"
    ident = _ident()
    atomic_write_json({"checkpoint_identity": ident, "base_seed": 2026112703},
                      str(p))
    with pytest.raises(ProtectedSeedError):
        load_checkpoint(str(p), ident)


def test_heartbeat_written_atomically(tmp_path):
    p = tmp_path / "hb.json"
    ident = _ident()
    write_heartbeat(str(p), {"checkpoint_identity": ident, "done": ["x"]})
    data = load_checkpoint(str(p), ident)
    assert data["heartbeat"]["done"] == ["x"]


def test_merge_detects_duplicates_missing_unknown_and_failures():
    out = merge_worker_results(
        [{"results": {"t1": 1, "t2": 2}},
         {"results": {"t2": 22, "t3": 3}, "worker_failed": "w2", "worker_id": "w2"}],
        ["t1", "t2", "t4"])
    assert out["duplicate_task_ids"] == ["t2"]
    assert out["missing_task_ids"] == ["t4"]
    assert out["unknown_task_ids"] == ["t3"]
    assert out["failed_workers"] == ["w2"]
    assert out["complete"] is False


def test_merge_is_deterministic():
    a = merge_worker_results([{"results": {"b": 2, "a": 1}}], ["a", "b"])
    b = merge_worker_results([{"results": {"a": 1, "b": 2}}], ["b", "a"])
    assert a == b
