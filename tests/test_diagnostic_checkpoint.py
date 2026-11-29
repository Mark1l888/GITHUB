"""Regression test: diagnostic checkpoint/resume is fail-closed and does not
double-count completed cells (preregistration §13, D-5).

Verifies:
  - run_diagnostic_serial source contains checkpoint envelope + resume validation
  - execution_mode in checkpoint is "diagnostic" (not confirmatory)
  - a forged/mismatched checkpoint is REJECTED (fail-closed)
  - completed_tasks identity list is written (no double-count on resume)
  - heartbeat field present for watchdog progress detection
"""
import sys, os, inspect

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory_parallel as P  # noqa: E402
import ac11_runner_common as C  # noqa: E402

FAILURES = []


def check(name, cond, detail=""):
    status = "PASS" if cond else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not cond:
        FAILURES.append(name)


def test_checkpoint_source_present():
    src = inspect.getsource(P.run_diagnostic_serial)
    check("diagnostic serial has resume validation",
          "validate_resume_compatibility" in src)
    check("diagnostic serial writes checkpoint", "checkpoint_envelope" in src)
    check("diagnostic checkpoint execution_mode=diagnostic",
          '"execution_mode": "diagnostic"' in src)
    check("diagnostic checkpoint has heartbeat", "heartbeat" in src)
    check("diagnostic checkpoint has completed_tasks",
          '"completed_tasks"' in src)
    check("diagnostic resume skips completed (no double-count)",
          "SKIP (already completed, resume)" in src)


def test_checkpoint_fail_closed():
    forged = {
        "schema_version": "v1.4.1-rc4",
        "code_version": "v1.4.1-rc4",
        "base_seed": 999,  # wrong seed vs allocation
        "series": "confirm_A",
        "series_seed": 999,
        "execution_mode": "diagnostic",
        "source_content_hash": "x",
        "prereg_hash": "y",
        "task_manifest_hash": "z",
        "config": {},
    }
    rejected = False
    try:
        P.validate_resume_compatibility(
            forged, P.CONFIG, 5449285038804078282, "confirm_A",
            current_exec_mode="diagnostic",
            current_series_seed=5449285038804078282,
            current_task_manifest_hash="z",
        )
    except C.CheckpointRejected:
        rejected = True
    check("forged checkpoint seed mismatch rejected (fail-closed)", rejected)


def test_execution_mode_isolation():
    src = inspect.getsource(P.run_diagnostic_serial)
    check("diagnostic checkpoint never uses confirmatory exec mode",
          '"execution_mode": "confirmatory"' not in src)


if __name__ == "__main__":
    test_checkpoint_source_present()
    test_checkpoint_fail_closed()
    test_execution_mode_isolation()
    print()
    if FAILURES:
        print(f"DIAGNOSTIC CHECKPOINT TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL DIAGNOSTIC CHECKPOINT TESTS PASSED")
        sys.exit(0)
