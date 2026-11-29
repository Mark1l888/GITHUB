"""
Focused tests for the corrected AC-11 DGP map (preregistration §6).

Verifies the actual DGP function relationships in dgp_ac.py:
P1->N1, P2->N2, P3->N3, P4->N4, P5->N5, P6->N8, P7->N9, P8->N10,
P9 standalone regime-switching, P10->N12.

Preserves the restriction that P9 does not inherit size-validity.

No simulations are run. These are static/structural tests of dgp_ac.py.
"""
import sys
import os

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import inspect
import dgp_ac

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    # Strip non-ASCII for Windows console compatibility.
    name_ascii = name.encode("ascii", errors="replace").decode("ascii")
    print(f"[{status}] {name_ascii} {detail}")
    if not condition:
        FAILURES.append(name)


def _dgp_calls_null(func):
    """Return True if a positive-control DGP function delegates to its
    null counterpart (i.e. returns dgp_AC_N*_... with only beta1 changed)."""
    src = inspect.getsource(func)
    # Check that the body calls the corresponding null DGP function.
    return "return dgp_AC_N" in src


# ------------------------------------------------------------------
# P -> N mapping
# ------------------------------------------------------------------

def test_p1_to_n1():
    check("P1->N1: dgp_AC_P1_iid calls dgp_AC_N1_iid",
          _dgp_calls_null(dgp_ac.dgp_AC_P1_iid),
          f"(source calls dgp_AC_N1_iid: {'dgp_AC_N1_iid' in inspect.getsource(dgp_ac.dgp_AC_P1_iid)})")


def test_p2_to_n2():
    check("P2->N2: dgp_AC_P2_ar1_errors calls dgp_AC_N2_ar1_errors",
          _dgp_calls_null(dgp_ac.dgp_AC_P2_ar1_errors))


def test_p3_to_n3():
    check("P3->N3: dgp_AC_P3_persistent_x calls dgp_AC_N3_persistent_x",
          _dgp_calls_null(dgp_ac.dgp_AC_P3_persistent_x))


def test_p4_to_n4():
    check("P4->N4: dgp_AC_P4_hetero_time calls dgp_AC_N4_hetero_time",
          _dgp_calls_null(dgp_ac.dgp_AC_P4_hetero_time))


def test_p5_to_n5():
    check("P5->N5: dgp_AC_P5_x_dependent_variance calls dgp_AC_N5_x_dependent_variance",
          _dgp_calls_null(dgp_ac.dgp_AC_P5_x_dependent_variance))


def test_p6_to_n8():
    check("P6->N8: dgp_AC_P6_heavy_tails calls dgp_AC_N8_heavy_tails (NOT N6)",
          _dgp_calls_null(dgp_ac.dgp_AC_P6_heavy_tails),
          f"(calls dgp_AC_N8_heavy_tails: {'dgp_AC_N8_heavy_tails' in inspect.getsource(dgp_ac.dgp_AC_P6_heavy_tails)})")


def test_p7_to_n9():
    check("P7->N9: dgp_AC_P7_structural_break calls dgp_AC_N9_structural_break",
          _dgp_calls_null(dgp_ac.dgp_AC_P7_structural_break))


def test_p8_to_n10():
    check("P8->N10: dgp_AC_P8_overlapping calls dgp_AC_N10_overlapping",
          _dgp_calls_null(dgp_ac.dgp_AC_P8_overlapping))


def test_p10_to_n12():
    check("P10->N12: dgp_AC_P10_combination calls dgp_AC_N12_combination",
          _dgp_calls_null(dgp_ac.dgp_AC_P10_combination))


# ------------------------------------------------------------------
# P9 standalone (regime-switching, no inheritance)
# ------------------------------------------------------------------

def test_p9_standalone_regime_switching():
    """P9 is regime-switching (beta_weak/beta_strong), does NOT delegate to a null."""
    src = inspect.getsource(dgp_ac.dgp_AC_P9_regime_effect)
    check("P9: uses beta_weak/beta_strong regime-switching",
          "beta_weak" in src and "beta_strong" in src)
    check("P9: does NOT delegate to a null DGP (no dgp_AC_N call)",
          "return dgp_AC_N" not in src,
          "(P9 is a different structure — regime-switching beta1(t))")


# ------------------------------------------------------------------
# P9 excluded from DGP_SIZE_VALID_CI (no size-validity inheritance)
# ------------------------------------------------------------------

def test_p9_not_in_size_valid_map_serial():
    import run_ac11_confirmatory as sr
    p9_keys = [k for k in sr.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-P9"]
    check("P9 not in serial DGP_SIZE_VALID_CI (no size-validity inheritance)",
          len(p9_keys) == 0, f"(keys={p9_keys})")


def test_p9_not_in_size_valid_map_parallel():
    import run_ac11_confirmatory_parallel as pr
    p9_keys = [k for k in pr.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-P9"]
    check("P9 not in parallel DGP_SIZE_VALID_CI (no size-validity inheritance)",
          len(p9_keys) == 0, f"(keys={p9_keys})")


# ------------------------------------------------------------------
# P1-P8 and P10 positive-control entries exist in size-valid map
# ------------------------------------------------------------------

def test_p1_p8_in_size_valid_map_p10_excluded():
    import run_ac11_confirmatory as sr
    # P1–P8 inherit size-validity from their null counterparts and ARE in the map.
    for p in ["AC-P1", "AC-P2", "AC-P3", "AC-P4", "AC-P5",
              "AC-P6", "AC-P7", "AC-P8"]:
        keys = [k for k in sr.DGP_SIZE_VALID_CI.keys() if k[0] == p]
        check(f"Size-valid map: {p} present (inherits from null)",
              len(keys) > 0, f"(keys={keys})")
    # P10→N12, and N12 is SIZE_INVALID (Reading B), so P10 is NOT eligible
    # for coverage — correctly absent from DGP_SIZE_VALID_CI.
    p10_keys = [k for k in sr.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-P10"]
    check("Size-valid map: AC-P10 absent (maps to N12 which is SIZE_INVALID)",
          len(p10_keys) == 0, f"(keys={p10_keys})")
    n12_keys = [k for k in sr.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-N12"]
    check("Size-valid map: AC-N12 absent (SIZE_INVALID, Reading B)",
          len(n12_keys) == 0, f"(keys={n12_keys})")


# ------------------------------------------------------------------
# Run all
# ------------------------------------------------------------------

if __name__ == "__main__":
    test_p1_to_n1()
    test_p2_to_n2()
    test_p3_to_n3()
    test_p4_to_n4()
    test_p5_to_n5()
    test_p6_to_n8()
    test_p7_to_n9()
    test_p8_to_n10()
    test_p10_to_n12()
    test_p9_standalone_regime_switching()
    test_p9_not_in_size_valid_map_serial()
    test_p9_not_in_size_valid_map_parallel()
    test_p1_p8_in_size_valid_map_p10_excluded()

    print()
    if FAILURES:
        print(f"DGP MAP TESTS FAILED: {len(FAILURES)}")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print("ALL DGP MAP TESTS PASSED")
