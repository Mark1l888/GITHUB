"""
Regression tests for AC-11 AC-P6 / AC-N8 subsampling eligibility fix (RC4).

Verifies:
  1. AC-P6 delegates to null DGP AC-N8 (NOT N6) in dgp_ac.py.
  2. The set of size-valid CI methods for AC-P6 (0.10 / 0.20 / 0.40) is
     IDENTICAL to the set for AC-N8 (heavy tails, no subsampling).
  3. subsampling_studentized is absent from all three AC-P6 entries.
  4. Serial and parallel DGP_SIZE_VALID_CI agree for P6/N8.
  5. AC-P9 (regime-switching) and AC-N12/AC-P10 remain excluded from
     size-valid coverage.

No simulations are run. Static/structural tests only.
"""
import sys
import os
import inspect

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import dgp_ac  # noqa: E402
import run_ac11_confirmatory as SERIAL  # noqa: E402
import run_ac11_confirmatory_parallel as PARALLEL  # noqa: E402

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


def _methods(mod, dgp_id, kind, beta1):
    return set(mod.DGP_SIZE_VALID_CI.get((dgp_id, kind, beta1), []))


# ------------------------------------------------------------------
# 1. P6 -> N8 delegation in dgp_ac.py
# ------------------------------------------------------------------
def test_p6_delegates_to_n8():
    src = inspect.getsource(dgp_ac.dgp_AC_P6_heavy_tails)
    check("AC-P6: calls dgp_AC_N8_heavy_tails (NOT N6)",
          "dgp_AC_N8_heavy_tails" in src and "dgp_AC_N6" not in src,
          "(source calls heavy-tail null DGP)")


# ------------------------------------------------------------------
# 2. P6 eligible methods == N8 eligible methods (no subsampling)
# ------------------------------------------------------------------
def test_p6_methods_equal_n8_all_effects():
    n8 = _methods(SERIAL, "AC-N8", "negative", 0.0)
    for beta1 in (0.10, 0.20, 0.40):
        p6 = _methods(SERIAL, "AC-P6", "positive", beta1)
        check(f"AC-P6 beta1={beta1}: methods == AC-N8 methods",
              p6 == n8,
              f"(P6={sorted(p6)}, N8={sorted(n8)})")
        check(f"AC-P6 beta1={beta1}: NO subsampling_studentized",
              "subsampling_studentized" not in p6,
              f"(P6 methods={sorted(p6)})")


# ------------------------------------------------------------------
# 3. Serial == parallel agreement for P6 and N8
# ------------------------------------------------------------------
def test_serial_parallel_agree_p6_n8():
    for dgp, kind, beta1 in [
        ("AC-N8", "negative", 0.0),
        ("AC-P6", "positive", 0.10),
        ("AC-P6", "positive", 0.20),
        ("AC-P6", "positive", 0.40),
    ]:
        s = _methods(SERIAL, dgp, kind, beta1)
        p = _methods(PARALLEL, dgp, kind, beta1)
        check(f"Serial==Parallel: {dgp} beta1={beta1}",
              s == p,
              f"(serial={sorted(s)}, parallel={sorted(p)})")


# ------------------------------------------------------------------
# 4. P9 / N12 / P10 excluded from size-valid coverage
# ------------------------------------------------------------------
def test_p9_n12_p10_excluded():
    for mod_name, mod in [("serial", SERIAL), ("parallel", PARALLEL)]:
        p9 = [k for k in mod.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-P9"]
        n12 = [k for k in mod.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-N12"]
        p10 = [k for k in mod.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-P10"]
        check(f"{mod_name}: AC-P9 not in size-valid map (no inheritance)",
              len(p9) == 0, f"(keys={p9})")
        check(f"{mod_name}: AC-N12 not in size-valid map (SIZE_INVALID)",
              len(n12) == 0, f"(keys={n12})")
        check(f"{mod_name}: AC-P10 not in size-valid map (SIZE_INVALID)",
              len(p10) == 0, f"(keys={p10})")


# ------------------------------------------------------------------
# 5. P1-P8 and P6 inherit size-validity from null counterparts
# ------------------------------------------------------------------
def test_p1_p8_in_size_valid_map():
    # Map positive DGP -> corresponding null DGP for method-set comparison.
    null_of = {"AC-P1": "AC-N1", "AC-P2": "AC-N2", "AC-P3": "AC-N3",
               "AC-P4": "AC-N4", "AC-P5": "AC-N5", "AC-P6": "AC-N8",
               "AC-P7": "AC-N9", "AC-P8": "AC-N10"}
    for beta1 in (0.10, 0.20, 0.40):
        for p, n in null_of.items():
            pset = _methods(SERIAL, p, "positive", beta1)
            nset = _methods(SERIAL, n, "negative", 0.0)
            check(f"Serial: {p} beta1={beta1} methods == {n} methods",
                  pset == nset,
                  f"({p}={sorted(pset)}, {n}={sorted(nset)})")


if __name__ == "__main__":
    test_p6_delegates_to_n8()
    test_p6_methods_equal_n8_all_effects()
    test_serial_parallel_agree_p6_n8()
    test_p9_n12_p10_excluded()
    test_p1_p8_in_size_valid_map()

    print()
    if FAILURES:
        print(f"P6/N8 ELIGIBILITY TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL P6/N8 ELIGIBILITY TESTS PASSED")
        sys.exit(0)
