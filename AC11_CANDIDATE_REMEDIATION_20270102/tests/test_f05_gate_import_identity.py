"""Isolated import-resolution tests for F-05: Experiment Gate import identity.

No Experiment Gate is invoked and no authorization flags are modified. These
tests only inspect that load_real_experiment_gate resolves the gate module by
file path (CWD-independent, fail-closed) and report whether the authoritative
gate source is present at the computed import target.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "02_SOURCE_CODE"))

import ac11_runner_common  # noqa: E402


def test_load_real_experiment_gate_uses_file_path_not_cwd():
    source = inspect_source(ac11_runner_common.load_real_experiment_gate)
    # Path must be built from __file__ (authoritative location), not os.getcwd(),
    # so import resolution is independent of the current working directory.
    assert "__file__" in source
    assert "os.path.abspath" in source
    assert "os.path.dirname" in source


def test_load_real_experiment_gate_path_contains_gate_segments():
    source = inspect_source(ac11_runner_common.load_real_experiment_gate)
    assert "research_platform" in source
    assert "experiment_engine" in source
    assert "experiment_gate.py" in source


def test_load_real_experiment_gate_is_deterministic_and_fail_closed():
    gate_class, ok = ac11_runner_common.load_real_experiment_gate()
    # In this research-staging clone the authoritative gate module path does not
    # exist, so the loader must report failure (gate_class None, ok not True)
    # — fail-closed, never a silently substituted module.
    assert gate_class is None
    assert ok is not True
    # Deterministic across calls.
    gate_class2, ok2 = ac11_runner_common.load_real_experiment_gate()
    assert gate_class2 is None
    assert ok2 is not True


def inspect_source(func):
    import inspect
    return inspect.getsource(func)
