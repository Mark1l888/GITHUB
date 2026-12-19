"""Group 2: real CLI parsing/behavior (not source-string greps)."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[0]
SCRIPT = ROOT / "run_ac11_confirmatory_candidate.py"


def _run(*args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(ROOT),
                          env=env, capture_output=True, text=True, timeout=90)


def test_help_succeeds():
    r = _run("--help")
    assert r.returncode == 0
    assert "--resume" in r.stdout and "--workers" in r.stdout


def test_invalid_mode_rejected():
    r = _run("--mode", "bogus")
    assert r.returncode != 0
    assert "invalid choice" in r.stderr


def test_invalid_worker_counts_rejected():
    for value in ("0", "-1", "9", "1.5"):
        r = _run("--workers", value, "--dev")
        assert r.returncode != 0, value
        assert "REFUSED" in r.stderr or "invalid int value" in r.stderr


def test_protected_seed_refused_before_gate():
    for seed in ("2026112703", "555774268", "2026112704"):
        r = _run("--base-seed", seed, "--dev")
        assert r.returncode == 1
        assert "PROTECTED SEED" in r.stderr


def test_all_confirmatory_modes_block():
    for mode in ("serial", "parallel", "dev"):
        args = ["--mode", mode]
        if mode == "dev":
            args.append("--dev")
        r = _run(*args)
        # --dev is synthetic-only and succeeds; confirmatory modes block.
        if mode == "dev":
            assert r.returncode == 0
            assert "DEV SYNTHETIC ONLY" in r.stdout
        else:
            assert r.returncode == 2
            assert "BLOCKED" in r.stderr


def test_serial_and_parallel_dev_are_real_distinct_mechanisms():
    s = _run("--mode", "serial", "--dev")
    p = _run("--mode", "parallel", "--dev", "--workers", "2")
    assert s.returncode == 0 and p.returncode == 0
    sd = json.loads(s.stdout.splitlines()[0])
    pd = json.loads(p.stdout.splitlines()[0])
    assert "dev_serial" in sd and "dev_parallel" in pd
    assert sorted(x["task_id"] for x in sd["dev_serial"]["results"]) == \
           sorted(x["task_id"] for x in pd["dev_parallel"]["results"])
    assert pd["dev_parallel"]["workers"] == 2


def test_resume_parser_and_strict_refusal(tmp_path):
    missing = tmp_path / "no-checkpoint.json"
    r = _run("--resume", str(missing))
    assert r.returncode == 3
    assert "RESUME REFUSED" in r.stderr
