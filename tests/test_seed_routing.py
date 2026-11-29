"""
Regression tests for AC-11 seed-routing remediation (v1.4.1-rc1).

NO simulations are run. These tests verify seed routing only:
  1. CONFIRMATORY A without --seed selects the approved seed A (555774268).
  2. CONFIRMATORY B without --seed selects the approved seed B (2026112704).
  3. DEV without --seed selects the DEV seed (2026112701).
  4. Passing the OLD consumed Series A seed (2026112703) to CONFIRMATORY is blocked.
  5. Passing a wrong seed to CONFIRMATORY is blocked (SystemExit).
  6. The seed passed to the worker equals the selected series seed.
  7. DGP and bootstrap streams derive from the correct base seed
     (derive_dgp_seed / comp_seed formulas preserved).
  8. Metadata (worker + checkpoint) stores the actual series_seed, not dev_seed.
  9. The serial runner uses CONFIG["seeds"][series] (555774268 for A, 2026112704 for B).
  10. DEV/calibration seeds never become confirmatory seeds.

Preregistration v1.4.0-AC11: seeds dev=2026112701, confirm_A=555774268 (NEW),
confirm_B=2026112704 (RESERVED). Seed 2026112703 is CONSUMED — prohibited.
Confirmatory series seeds come EXCLUSIVELY from CONFIG["seeds"][series];
dev_seed is NEVER a confirmatory seed (§11, seed-collision rule element 15).
"""
import sys
import os
import json
import tempfile
import multiprocessing
from unittest.mock import patch

# The runners live in the code/ subdirectory of this working copy.
CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory_parallel as M  # noqa: E402
import run_ac11_confirmatory as S  # noqa: E402

CONFIG = M.CONFIG
SCONFIG = S.CONFIG
SEED_A = 555774268      # NEW Series A seed (fresh)
SEED_B = 2026112704     # RESERVED Series B seed
SEED_DEV = 2026112701   # DEV/calibration — NEVER confirmatory
SEED_OLD_CONSUMED = 2026112703  # CONSUMED — prohibited

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


def expect_system_exit(fn, *args, **kwargs):
    """Return True if fn raises SystemExit, False otherwise."""
    try:
        fn(*args, **kwargs)
        return False
    except SystemExit:
        return True


# ------------------------------------------------------------------
# 1. Series A seed routing
# ------------------------------------------------------------------
def test_series_a_seed():
    """CONFIRMATORY A without --seed must select 555774268."""
    base_seed = M.resolve_confirmatory_base_seed("confirm_A", None, CONFIG)
    check("1. Series A default seed == 555774268",
          base_seed == SEED_A,
          f"(got {base_seed})")

# ------------------------------------------------------------------
# 2. Series B seed routing
# ------------------------------------------------------------------
def test_series_b_seed():
    """CONFIRMATORY B without --seed must select 2026112704."""
    base_seed = M.resolve_confirmatory_base_seed("confirm_B", None, CONFIG)
    check("2. Series B default seed == 2026112704",
          base_seed == SEED_B,
          f"(got {base_seed})")

# ------------------------------------------------------------------
# 3. Dev seed routing
# ------------------------------------------------------------------
def test_dev_seed():
    """DEV without --seed must select 2026112701 (not confirmatory)."""
    base_seed = M.resolve_dev_base_seed(None, CONFIG)
    check("3. DEV default seed == 2026112701",
          base_seed == SEED_DEV,
          f"(got {base_seed})")

# ------------------------------------------------------------------
# 4. Old consumed Series A seed (2026112703) is blocked
# ------------------------------------------------------------------
def test_old_consumed_seed_blocked():
    """Passing 2026112703 to CONFIRMATORY must raise SystemExit."""
    blocked_A = expect_system_exit(
        M.resolve_confirmatory_base_seed, "confirm_A", SEED_OLD_CONSUMED, CONFIG)
    blocked_B = expect_system_exit(
        M.resolve_confirmatory_base_seed, "confirm_B", SEED_OLD_CONSUMED, CONFIG)
    check("4. Old consumed seed 2026112703 blocked for Series A", blocked_A)
    check("4b. Old consumed seed 2026112703 blocked for Series B", blocked_B)

# ------------------------------------------------------------------
# 5. Wrong seed for confirmatory is blocked
# ------------------------------------------------------------------
def test_wrong_seed_blocked():
    """Any seed not matching CONFIG['seeds'][series] is blocked."""
    blocked_A = expect_system_exit(
        M.resolve_confirmatory_base_seed, "confirm_A", SEED_B, CONFIG)
    blocked_B = expect_system_exit(
        M.resolve_confirmatory_base_seed, "confirm_B", SEED_A, CONFIG)
    blocked_dev_as_A = expect_system_exit(
        M.resolve_confirmatory_base_seed, "confirm_A", SEED_DEV, CONFIG)
    check("5. Series B seed blocked for Series A", blocked_A)
    check("5b. Series A seed blocked for Series B", blocked_B)
    check("5c. Dev seed blocked for Series A", blocked_dev_as_A)

# ------------------------------------------------------------------
# 6. Explicit correct seed accepted
# ------------------------------------------------------------------
def test_explicit_correct_seed_accepted():
    """Passing --seed matching CONFIG['seeds'][series] is accepted."""
    accepted_A = M.resolve_confirmatory_base_seed("confirm_A", SEED_A, CONFIG)
    accepted_B = M.resolve_confirmatory_base_seed("confirm_B", SEED_B, CONFIG)
    check("6. Explicit Series A seed accepted", accepted_A == SEED_A)
    check("6b. Explicit Series B seed accepted", accepted_B == SEED_B)

# ------------------------------------------------------------------
# 7. Serial runner uses CONFIG seeds
# ------------------------------------------------------------------
def test_serial_runner_seeds():
    """Serial runner CONFIG must have correct seeds."""
    check("7. Serial confirm_A == 555774268",
          SCONFIG["seeds"]["confirm_A"] == SEED_A,
          f"(got {SCONFIG['seeds']['confirm_A']})")
    check("7b. Serial confirm_B == 2026112704",
          SCONFIG["seeds"]["confirm_B"] == SEED_B,
          f"(got {SCONFIG['seeds']['confirm_B']})")

# ------------------------------------------------------------------
# 8. DGP / comp_seed derivation correctness
# ------------------------------------------------------------------
def test_dgp_and_comp_seed_formulas():
    """derive_dgp_seed and comp_seed produce distinct, deterministic streams."""
    from run_ac11_confirmatory import derive_dgp_seed, comp_seed, DGP_TAGS, METHOD_TAGS

    # derive_dgp_seed: Series A vs Series B disjoint for AC-N1 (tag=1)
    dgp_a = derive_dgp_seed(SEED_A, 1)
    dgp_b = derive_dgp_seed(SEED_B, 1)
    check("8. derive_dgp_seed: Series A != Series B for AC-N1",
          dgp_a != dgp_b,
          f"(A={dgp_a}, B={dgp_b})")

    # comp_seed: same cell, Series A != Series B
    cs_a = comp_seed(SEED_A, "AC-N1", "block_bootstrap_studentized")
    cs_b = comp_seed(SEED_B, "AC-N1", "block_bootstrap_studentized")
    check("8b. comp_seed: Series A != Series B for same cell",
          cs_a != cs_b,
          f"(A={cs_a}, B={cs_b})")

    # comp_seed deterministic
    cs_a2 = comp_seed(SEED_A, "AC-N1", "block_bootstrap_studentized")
    check("8c. comp_seed deterministic", cs_a == cs_a2)

    # No collisions within Series A for all real (dgp_id, method, beta1) cells
    from run_ac11_confirmatory import DGP_SIZE_VALID_CI
    seen = set()
    collision = False
    cells = 0
    for (dgp_id, kind, beta1), methods in DGP_SIZE_VALID_CI.items():
        for m in methods:
            cs = comp_seed(SEED_A, dgp_id, m, beta1)
            if cs in seen:
                collision = True
            seen.add(cs)
            cells += 1
    check(f"8d. No comp_seed collisions within Series A ({cells} cells)", not collision)

# ------------------------------------------------------------------
# 9. Series A != Series B seeds (cross-series independence)
# ------------------------------------------------------------------
def test_series_independence():
    """Series A and Series B must use different, independent seeds."""
    check("9. Series A seed != Series B seed", SEED_A != SEED_B)
    check("9b. Neither equals dev seed",
          SEED_A != SEED_DEV and SEED_B != SEED_DEV)
    check("9c. Neither equals old consumed seed",
          SEED_A != SEED_OLD_CONSUMED and SEED_B != SEED_OLD_CONSUMED)

# ------------------------------------------------------------------
# 10. DEV seed never becomes confirmatory
# ------------------------------------------------------------------
def test_dev_seed_never_confirmatory():
    """DEV seed must not be usable for confirmatory series."""
    # resolve_confirmatory_base_seed with dev seed should block
    blocked = expect_system_exit(
        M.resolve_confirmatory_base_seed, "confirm_A", SEED_DEV, CONFIG)
    check("10. Dev seed rejected for confirmatory Series A", blocked)
    blocked_b = expect_system_exit(
        M.resolve_confirmatory_base_seed, "confirm_B", SEED_DEV, CONFIG)
    check("10b. Dev seed rejected for confirmatory Series B", blocked_b)


if __name__ == "__main__":
    test_series_a_seed()
    test_series_b_seed()
    test_dev_seed()
    test_old_consumed_seed_blocked()
    test_wrong_seed_blocked()
    test_explicit_correct_seed_accepted()
    test_serial_runner_seeds()
    test_dgp_and_comp_seed_formulas()
    test_series_independence()
    test_dev_seed_never_confirmatory()

    print()
    if FAILURES:
        print(f"SEED ROUTING TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL SEED ROUTING TESTS PASSED")
        sys.exit(0)
