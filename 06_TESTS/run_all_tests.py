"""
AC-11 regression test runner — reproducible handoff.

Discovers and runs every test_*.py file in the tests/ directory (sorted).
No phantom tests: every listed file exists and is executed. Explicit test count
and full stdout/stderr per suite are reported. A complete log is written to
tests_run_log.txt in the workspace root.

Dependencies (documented):
  - Python 3.12 (tested with 3.12.10)
  - numpy (bundled with the HYBRID environment)
  - scipy 1.18.1 (for Clopper–Pearson exact intervals in stats_ac_ci.py)

No Confirmatory A/B and no large Monte Carlo validation are executed here.
These are narrow, focused regression/unit tests only.

Exit code: 0 if all suites pass, 1 if any suite fails.
"""
import subprocess
import sys
import os
import glob
import datetime

WORKSPACE_ROOT = os.path.dirname(os.path.abspath(__file__))
TESTS_DIR = os.path.join(WORKSPACE_ROOT, "tests")

# Auto-discover all test files (sorted for deterministic order).
# No hand-maintained list — no phantom or missing test files.
test_files = sorted(
    os.path.basename(p) for p in glob.glob(os.path.join(TESTS_DIR, "test_*.py"))
)

if not test_files:
    print(f"ERROR: No test_*.py files found in {TESTS_DIR}")
    sys.exit(2)

print(f"AC-11 Regression Test Runner — {len(test_files)} test suite(s)")
print(f"Workspace: {WORKSPACE_ROOT}")
print(f"Tests dir: {TESTS_DIR}")
print(f"Python: {sys.version}")
print(f"Started: {datetime.datetime.now().isoformat()}")
print()

# Dependencies check.
try:
    import numpy  # noqa: F401
    print(f"Dependency: numpy {numpy.__version__} OK")
except ImportError:
    print("Dependency: numpy MISSING")
try:
    import scipy  # noqa: F401
    print(f"Dependency: scipy {scipy.__version__} OK")
except ImportError:
    print("Dependency: scipy MISSING")
print()

all_passed = True
results = []

for tf in test_files:
    path = os.path.join(TESTS_DIR, tf)
    result = subprocess.run(
        [sys.executable, path],
        capture_output=True, text=True, cwd=TESTS_DIR,
    )
    results.append((tf, result))
    print(f"=== {tf} ===")
    print(result.stdout)
    if result.stderr:
        print("STDERR:")
        print(result.stderr)
    if result.returncode != 0:
        print(f"*** {tf} FAILED (exit code {result.returncode}) ***")
        all_passed = False
    print()

# Write complete log.
log_path = os.path.join(WORKSPACE_ROOT, "tests_run_log.txt")
with open(log_path, "w", encoding="utf-8") as logf:
    logf.write(f"AC-11 Regression Test Run\n")
    logf.write(f"Workspace: {WORKSPACE_ROOT}\n")
    logf.write(f"Python: {sys.version}\n")
    logf.write(f"Started: {datetime.datetime.now().isoformat()}\n")
    logf.write(f"Test suites: {len(test_files)}\n")
    logf.write(f"Test files: {', '.join(test_files)}\n")
    logf.write("=" * 60 + "\n\n")
    for tf, result in results:
        logf.write(f"=== {tf} (exit code {result.returncode}) ===\n")
        logf.write(result.stdout)
        if result.stderr:
            logf.write("--- STDERR ---\n")
            logf.write(result.stderr)
        logf.write("\n" + "=" * 60 + "\n\n")
    logf.write(f"Finished: {datetime.datetime.now().isoformat()}\n")
    logf.write(f"Overall: {'ALL PASSED' if all_passed else 'SOME FAILED'}\n")

print(f"Full log written to: {log_path}")
print()
if all_passed:
    print(f"ALL {len(test_files)} TEST SUITES PASSED")
else:
    failed = [tf for tf, r in results if r.returncode != 0]
    print(f"SOME TEST SUITES FAILED: {failed}")
    sys.exit(1)
