import subprocess
import sys
import os

tests_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests")
test_files = [
    "test_d1_coverage_pass_contract.py",
    "test_d3_d4_task_identity.py",
    "test_d5_fail_closed_resume.py",
    "test_d6_d9_merge_blocker.py",
    "test_d7_dev_isolation.py",
    "test_d8_d11_d12.py",
    "test_d10_quality_validation.py",
    "test_defect_fixes.py",
    "test_manifest_gate.py",
    "test_seed_routing.py",
]

all_passed = True
for tf in test_files:
    path = os.path.join(tests_dir, tf)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True, cwd=tests_dir)
    print(f"=== {tf} ===")
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr[:500])
    if result.returncode != 0:
        print(f"*** {tf} FAILED (exit code {result.returncode}) ***")
        all_passed = False
    print()

if all_passed:
    print("ALL TEST SUITES PASSED")
else:
    print("SOME TEST SUITES FAILED")
    sys.exit(1)
