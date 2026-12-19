"""Group 1: import smoke, no import-time side effects."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[0]
MODULES = [
    "ac11_common", "ac11_inventory", "ac11_capability", "ac11_broker",
    "ac11_broker_client", "ac11_governance", "ac11_experiment_gate_adapter",
    "ac11_release_lock", "ac11_checkpoint", "ac11_dispatcher",
    "ac11_execution_gate", "ac11_protected_entry", "dgp_ac", "stats_ac",
    "stats_ac_ci", "run_ac11_confirmatory_candidate",
]


def test_every_module_imports_in_fresh_process():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for mod in MODULES:
        r = subprocess.run(
            [sys.executable, "-c", f"import {mod}; print('OK')"],
            cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, f"{mod}: {r.stderr}"
        assert "OK" in r.stdout


def test_import_creates_no_output_directories_or_rng():
    code = (
        "import sys, os, numpy as np\n"
        "before=set(os.listdir('.'))\n"
        "def boom(*a,**k): raise AssertionError('RNG_AT_IMPORT')\n"
        "np.random.default_rng=boom\n"
        + "".join(f"import {m}\n" for m in MODULES)
        + "after=set(os.listdir('.'))\n"
        "assert before==after, (before, after)\nprint('CLEAN')\n")
    r = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT),
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert "CLEAN" in r.stdout


def test_derive_dgp_seed_has_single_owner():
    import ac11_common as c
    import dgp_ac as d
    assert c.derive_dgp_seed.__module__ == "ac11_common"
    assert d.derive_dgp_seed is c.derive_dgp_seed
    assert callable(c.derive_dgp_seed)
