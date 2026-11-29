"""
Regression tests for AC-11 diagnostic seed allocation (RC4 section 5).

Verifies that diagnostic-only (Variant A) execution:
  - uses the owner-approved diagnostic seed allocation (NOT confirmatory or
    dev seeds),
  - is fail-closed when the allocation is missing, invalid, or its seed is in
    the forbidden set,
  - never repurposes confirmatory seeds (confirm_A=555774268,
    confirm_B=2026112704), the dev seed (2026112701) or the revoked seed
    (8483678777900582303).

No confirmatory Monte Carlo is run. No confirmatory seeds are consumed.
"""
import sys
import os
import json

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import ac11_runner_common as C  # noqa: E402
import run_ac11_confirmatory as SERIAL  # noqa: E402
import run_ac11_confirmatory_parallel as PARALLEL  # noqa: E402

SEED_A = 555774268   # confirmatory Series A
SEED_B = 2026112704  # confirmatory Series B
SEED_DEV = 2026112701  # dev/calibration — NEVER diagnostic
SEED_CONSUMED = 2026112703  # consumed/prohibited
SEED_REVOKED_DIAG = 8483678777900582303  # revoked prior diagnostic seed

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


# ------------------------------------------------------------------
# 1. Valid diagnostic allocation loads and returns a non-forbidden seed
# ------------------------------------------------------------------
def test_valid_allocation_loads():
    if not os.path.exists(C.diagnostic_allocation_path()):
        check("Valid diagnostic allocation exists", False,
              f"(path={C.diagnostic_allocation_path()})")
        return
    allocation = C.load_diagnostic_allocation()
    seed = int(allocation["seed"])
    forbidden = C._collect_forbidden_from_allocation(allocation)
    check("Valid diagnostic allocation exists", True)
    check("Allocation seed is 64-bit", 0 <= seed < 2**64, f"(seed={seed})")
    check("Allocation seed not in forbidden set", seed not in forbidden)
    check("Allocation single_use flag", allocation.get("single_use") is True)
    check("Allocation diagnostic-only no claim bearing",
          allocation.get("diagnostic_only_no_claim_bearing") is True)
    check("Allocation confirmatory use prohibited",
          allocation.get("confirmatory_use_prohibited") is True)


# ------------------------------------------------------------------
# 2. Confirmatory/dev/consumed/revoked seeds are rejected by the loader
# ------------------------------------------------------------------
def test_forbidden_seeds_rejected():
    """Forge allocations with forbidden seeds -> SystemExit (fail-closed)."""
    import tempfile
    orig_path = C.diagnostic_allocation_path
    try:
        with tempfile.TemporaryDirectory() as tmp:
            forged = os.path.join(tmp, "alloc.json")
            for seed, label in [
                (SEED_A, "confirmatory A"),
                (SEED_B, "confirmatory B"),
                (SEED_DEV, "dev"),
                (SEED_CONSUMED, "consumed/prohibited"),
                (SEED_REVOKED_DIAG, "revoked diagnostic"),
            ]:
                payload = {
                    "allocation_id": "FORGED", "seed": seed, "single_use": True,
                    "diagnostic_only_no_claim_bearing": True,
                    "confirmatory_use_prohibited": True,
                    "forbidden_seeds": {"confirm_A": SEED_A, "confirm_B": SEED_B,
                                        "dev": SEED_DEV,
                                        "consumed_prohibited": SEED_CONSUMED,
                                        "revoked_diagnostic": SEED_REVOKED_DIAG},
                }
                with open(forged, "w") as f:
                    json.dump(payload, f)
                C.diagnostic_allocation_path = lambda p=forged: p
                blocked = expect_system_exit(C.load_diagnostic_allocation)
                check(f"Forbidden {label} seed rejected", blocked)
    finally:
        C.diagnostic_allocation_path = orig_path


# ------------------------------------------------------------------
# 3. Missing allocation -> fail-closed
# ------------------------------------------------------------------
def test_missing_allocation_fail_closed():
    import tempfile
    orig_path = C.diagnostic_allocation_path
    try:
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "DOES_NOT_EXIST.json")
            C.diagnostic_allocation_path = lambda p=missing: p
            blocked = expect_system_exit(C.load_diagnostic_allocation)
            check("Missing allocation -> fail-closed", blocked)
    finally:
        C.diagnostic_allocation_path = orig_path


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
# 5. Diagnostic mode does not read CONFIG['seeds'][series]
# ------------------------------------------------------------------
def test_diagnostic_no_confirm_seed_read():
    """Diagnostic source must not read CONFIG['seeds'][series]."""
    import inspect
    src = inspect.getsource(SERIAL.run_diagnostic)
    check("Serial run_diagnostic does not read CONFIG['seeds'][series]",
          'CONFIG["seeds"][series]' not in src)
    check("Serial run_diagnostic loads allocation",
          "load_diagnostic_allocation" in src)
    src_p = inspect.getsource(PARALLEL.run_diagnostic_serial)
    check("Parallel run_diagnostic_serial does not read CONFIG['seeds'][series]",
          'CONFIG["seeds"][series]' not in src_p)
    check("Parallel run_diagnostic_serial loads allocation",
          "load_diagnostic_allocation" in src_p)


if __name__ == "__main__":
    test_valid_allocation_loads()
    test_forbidden_seeds_rejected()
    test_missing_allocation_fail_closed()
    test_confirmatory_seeds_untouched()
    test_diagnostic_no_confirm_seed_read()

    print()
    if FAILURES:
        print(f"DIAGNOSTIC SEED ALLOCATION TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL DIAGNOSTIC SEED ALLOCATION TESTS PASSED")
        sys.exit(0)
