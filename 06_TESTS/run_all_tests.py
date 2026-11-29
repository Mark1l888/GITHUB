"""
AC-11 regression test runner — reproducible handoff (06_TESTS copy).

This copy does NOT re-implement test discovery. It explicitly delegates to the
canonical root runner (run_all_tests.py in the workspace root), which discovers
every test_*.py file in the real tests/ directory. There is no separate
06_TESTS/tests/ directory — test files live directly under 06_TESTS/ and are
mirrored (byte-identical) under the root tests/ directory.

Delegation keeps a single source of truth for the test suite and avoids
maintaining two different runner versions.
"""
import os
import subprocess
import sys


def main():
    workspace_root = os.path.dirname(os.path.abspath(__file__))
    # Canonical root runner, one level up from 06_TESTS.
    root = os.path.dirname(workspace_root)
    root_runner = os.path.join(root, "run_all_tests.py")
    if not os.path.exists(root_runner):
        print(f"ERROR: canonical root runner not found: {root_runner}")
        sys.exit(2)
    # Run the root runner from the workspace root so its TESTS_DIR resolution
    # (root/tests/) is applied consistently.
    result = subprocess.run([sys.executable, root_runner], cwd=root)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
