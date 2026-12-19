"""Workstream H: static RNG audit regression tests.

Verifies the AST-based static RNG audit (static_analysis.py) reports every RNG
constructor site, classifies wrapped vs unwrapped sites, and FAILS when a
deliberately unwrapped RNG site is introduced. No protected seed reaches an
RNG; the bad site uses a non-protected seed.
"""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import static_analysis  # noqa: E402


def _make_temp_root(tmp_path, extra_files: dict[str, str]) -> Path:
    """Build a temp root containing ac11_common (needed for imports) plus extras."""
    root = tmp_path / "audit_root"
    root.mkdir()
    shutil.copy(ROOT / "ac11_common.py", root / "ac11_common.py")
    for name, content in extra_files.items():
        (root / name).write_text(content, encoding="utf-8")
    return root


def test_audit_passes_on_clean_candidate():
    report = static_analysis.audit(ROOT)
    assert report["status"] == "PASS"
    assert report["unwrapped_rng_sites"] == []
    # The three known wrapped constructors are all detected.
    sites = {(s["file"], s["line"]) for s in report["rng_sites"]}
    assert ("dgp_ac.py", 67) in sites
    assert ("stats_ac.py", 97) in sites
    assert ("stats_ac_ci.py", 62) in sites
    # Every detected site is wrapped/validated.
    assert all(s["wrapped_validated"] for s in report["rng_sites"])


def test_audit_fails_when_unwrapped_rng_site_introduced(tmp_path):
    """Regression: an unwrapped RNG constructor must make the audit fail."""
    bad = tmp_path / "bad_module.py"
    bad.write_text(
        "import numpy as np\n"
        "def unwrapped(seed):\n"
        "    # No protected-seed validation before construction.\n"
        "    return np.random.default_rng(int(seed))\n",
        encoding="utf-8",
    )
    report = static_analysis.audit(_make_temp_root(tmp_path, {"bad_module.py": bad.read_text()}))
    assert report["status"] == "FAIL"
    assert any(s["file"] == "bad_module.py" and not s["wrapped_validated"]
               for s in report["rng_sites"])
    assert any("UNWRAPPED RNG SITE" in f for f in report["findings"])


def test_audit_detects_python_random_constructor(tmp_path):
    """The audit also flags Python ``random`` constructors (not just numpy)."""
    mod = tmp_path / "rand_mod.py"
    mod.write_text(
        "import random\n"
        "def make(seed):\n"
        "    return random.Random(seed)\n",
        encoding="utf-8",
    )
    report = static_analysis.audit(
        _make_temp_root(tmp_path, {"rand_mod.py": mod.read_text()}))
    assert report["status"] == "FAIL"
    assert any(s["constructor"] == "Random"
               and not s["wrapped_validated"]
               for s in report["rng_sites"])
