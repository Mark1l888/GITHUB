"""
Regression tests for AC-11 confirmatory-seed protection from diagnostic mode
(RC4, section 6).

Verifies that diagnostic-only (Variant A) execution CANNOT consume confirmatory
series seeds (confirm_A=555774268, confirm_B=2026112704) and cannot fall back
to the dev seed (2026112701). No diagnostic-only seed allocation is approved,
so the diagnostic path is fail-closed (SystemExit) BEFORE data generation for
BOTH serial and parallel entrypoints. No new seed allocation is created.

No confirmatory Monte Carlo is run. No confirmatory seeds are consumed.
"""
import sys
import os
import inspect

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory as SERIAL  # noqa: E402
import run_ac11_confirmatory_parallel as PARALLEL  # noqa: E402

SEED_A = 555774268   # confirmatory Series A
SEED_B = 2026112704  # confirmatory Series B
SEED_DEV = 2026112701  # dev/calibration — NEVER confirmatory
SEED_CONSUMED = 2026112703  # consumed/prohibited

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


def expect_system_exit(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
        return False
    except SystemExit:
        return True


ALL_SEEDS = [(SEED_A, "confirmatory A"), (SEED_B, "confirmatory B"),
             (SEED_DEV, "dev"), (SEED_CONSUMED, "consumed/prohibited")]


# ------------------------------------------------------------------
# 1. Serial run_diagnostic is fail-closed for ANY seed
# ------------------------------------------------------------------
def test_serial_diagnostic_fail_closed():
    from run_ac11_confirmatory import run_diagnostic, DGP_SIZE_VALID_CI
    for seed, label in ALL_SEEDS:
        blocked = expect_system_exit(
            run_diagnostic, "confirm_A", DGP_SIZE_VALID_CI, seed)
        check(f"Serial diagnostic blocked for {label} seed ({seed})", blocked)


# ------------------------------------------------------------------
# 2. Parallel run_diagnostic_serial is fail-closed for ANY seed
# ------------------------------------------------------------------
def test_parallel_diagnostic_serial_fail_closed_any_seed():
    from run_ac11_confirmatory_parallel import run_diagnostic_serial, DGP_SIZE_VALID_CI
    for seed, label in ALL_SEEDS:
        blocked = expect_system_exit(
            run_diagnostic_serial, "confirm_A", DGP_SIZE_VALID_CI, seed, None)
        check(f"Parallel diagnostic blocked for {label} seed ({seed})", blocked)


# ------------------------------------------------------------------
# 3. No unauthorized diagnostic seed allocation was created
# ------------------------------------------------------------------
def test_no_diagnostic_seed_allocation():
    """RC4 must NOT invent a diagnostic seed allocation: no resolver/allocation
    path exists, and no allocation JSON is shipped."""
    import ac11_runner_common as C
    check("No resolve_diagnostic_base_seed helper exists",
          not hasattr(C, "resolve_diagnostic_base_seed"))
    check("No diagnostic_allocation_path helper exists",
          not hasattr(C, "diagnostic_allocation_path"))
    alloc = os.path.join(CODE_DIR, "..", "05_SEEDS_AND_MANIFESTS",
                         "AC11_DIAGNOSTIC_SEED_ALLOCATION.json")
    check("No diagnostic seed allocation JSON file exists",
          not os.path.exists(alloc), f"(path={alloc})")


# ------------------------------------------------------------------
# 4. Confirmatory seeds are intact and not repurposed
# ------------------------------------------------------------------
def test_confirmatory_seeds_untouched():
    check("Serial confirm_A == 555774268",
          SERIAL.CONFIG["seeds"]["confirm_A"] == SEED_A)
    check("Serial confirm_B == 2026112704",
          SERIAL.CONFIG["seeds"]["confirm_B"] == SEED_B)
    check("Parallel confirm_A == 555774268",
          PARALLEL.CONFIG["seeds"]["confirm_A"] == SEED_A)
    check("Parallel confirm_B == 2026112704",
          PARALLEL.CONFIG["seeds"]["confirm_B"] == SEED_B)
    check("Dev seed is not a confirmatory seed",
          SEED_DEV not in (SEED_A, SEED_B))


# ------------------------------------------------------------------
# 5. Diagnostic mode is not wired to CONFIG['seeds'][series]
# ------------------------------------------------------------------
def test_diagnostic_no_longer_reads_confirm_seeds():
    """Serial run_diagnostic source must not read CONFIG['seeds'][series] —
    the supplied base_seed is ignored as an authorization source."""
    src = inspect.getsource(SERIAL.run_diagnostic)
    check("Serial run_diagnostic does not read CONFIG['seeds'][series]",
          'CONFIG["seeds"][series]' not in src,
          "(diagnostic path is fail-closed, no seed consumption)")
    check("Serial run_diagnostic calls fail-closed block",
          "block_diagnostic_no_allocation" in src)


if __name__ == "__main__":
    test_serial_diagnostic_fail_closed()
    test_parallel_diagnostic_serial_fail_closed_any_seed()
    test_no_diagnostic_seed_allocation()
    test_confirmatory_seeds_untouched()
    test_diagnostic_no_longer_reads_confirm_seeds()

    print()
    if FAILURES:
        print(f"DIAGNOSTIC SEED BLOCK TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL DIAGNOSTIC SEED BLOCK TESTS PASSED")
        sys.exit(0)
