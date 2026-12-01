"""
Focused tests for AC-11 Diagnostic-only mode (Variant A).

Verifies:
- Diagnostic cell schema has covered/total, exact Clopper–Pearson intervals,
  MC band screening flag — NO pass_mc_ci, NO PASS.
- diagnostic_output_cannot_be_claim_bearing rejects claim-bearing fields.
- DIAGNOSTIC_RUN_COMPLETED status; STATISTICAL_VALIDATION_APPROVED impossible.
- No method-level or family-level PASS under Variant A.

No confirmatory Monte Carlo is executed. These are structural/schema tests.
"""
import sys
import os

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import ac11_runner_common
from ac11_runner_common import (
    confirmatory_cell_to_diagnostic,
    diagnostic_output_cannot_be_claim_bearing,
    DIAGNOSTIC_RUN_COMPLETED,
    STATISTICAL_VALIDATION_APPROVED,
)

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------
# Diagnostic cell schema
# ------------------------------------------------------------------

def test_diagnostic_cell_schema_no_pass_mc_ci():
    """Diagnostic cell must NOT contain pass_mc_ci or PASS."""
    confirm_cell = {
        "covered": 9457, "valid": 10000, "coverage": 0.9457, "nominal": 0.95,
        "mc_ci_lo": 0.9457, "mc_ci_hi": 0.9543, "pass_mc_ci": True,
        "true_beta": 0.0, "method": "hac_fixed_lag",
    }
    diag = confirmatory_cell_to_diagnostic(
        confirm_cell, "AC-N1", "hac_fixed_lag", 0.95,
        0.95, 10000, 0.0)

    # Must have diagnostic fields.
    check("Diag cell has covered", "covered" in diag and diag["covered"] == 9457)
    check("Diag cell has total (= n_rep)", "total" in diag and diag["total"] == 10000)
    check("Diag cell has coverage", abs(diag["coverage"] - 0.9457) < 1e-12)
    check("Diag cell has cp_lo/cp_hi", "cp_lo" in diag and "cp_hi" in diag)
    check("Diag cell has cp_confidence_level",
          abs(diag["cp_confidence_level"] - 0.95) < 1e-12)
    check("Diag cell has mc_in_band flag", "mc_in_band" in diag)
    check("Diag cell has mc_ci_lo/mc_ci_hi",
          "mc_ci_lo" in diag and "mc_ci_hi" in diag)
    check("Diag cell status is DIAGNOSTIC_RUN_COMPLETED",
          diag["status"] == DIAGNOSTIC_RUN_COMPLETED)

    # Must NOT have confirmatory PASS fields.
    check("Diag cell has NO pass_mc_ci", "pass_mc_ci" not in diag,
          f"(keys={list(diag.keys())})")
    check("Diag cell has no PASS status", diag["status"] != "PASS")
    check("Diag cell execution_mode is diagnostic",
          diag["execution_mode"] == "diagnostic")
    check("Diag cell variant is A", diag["variant"] == "A")


def test_diagnostic_cell_cp_interval():
    """Diagnostic cell Clopper–Pearson interval is exact."""
    confirm_cell = {
        "covered": 9457, "valid": 10000, "coverage": 0.9457, "nominal": 0.95,
        "mc_ci_lo": 0.9457, "mc_ci_hi": 0.9543, "pass_mc_ci": True,
        "true_beta": 0.0, "method": "hac_fixed_lag",
    }
    diag = confirmatory_cell_to_diagnostic(
        confirm_cell, "AC-N1", "hac_fixed_lag", 0.95,
        0.95, 10000, 0.0)
    # CP interval for x=9457, n=10000 at 95% should contain 0.9457.
    check("Diag CP lo <= coverage <= CP hi",
          diag["cp_lo"] <= diag["coverage"] <= diag["cp_hi"],
          f"(cp_lo={diag['cp_lo']}, coverage={diag['coverage']}, cp_hi={diag['cp_hi']})")


def test_diagnostic_cell_mc_in_band_screening_only():
    """mc_in_band is a screening flag, never a PASS."""
    confirm_cell = {
        "covered": 9000, "valid": 10000, "coverage": 0.90, "nominal": 0.95,
        "mc_ci_lo": 0.9457, "mc_ci_hi": 0.9543, "pass_mc_ci": False,
        "true_beta": 0.0, "method": "subsampling_studentized",
    }
    diag = confirmatory_cell_to_diagnostic(
        confirm_cell, "AC-N1", "subsampling_studentized", 0.95,
        0.95, 10000, 0.0)
    # coverage=0.90 is outside the 95% MC band [0.9457, 0.9543].
    check("Diag mc_in_band is False for out-of-band coverage",
          diag["mc_in_band"] is False, f"(mc_in_band={diag['mc_in_band']})")
    # Still no PASS — it's just a screening flag.
    check("Diag status is DIAGNOSTIC_RUN_COMPLETED (not PASS) even out-of-band",
          diag["status"] == DIAGNOSTIC_RUN_COMPLETED)


# ------------------------------------------------------------------
# Claim-bearing rejection
# ------------------------------------------------------------------

def test_diagnostic_output_rejects_pass_status():
    """diagnostic_output_cannot_be_claim_bearing rejects PASS status."""
    payload = {"status": "PASS", "dgps": {}}
    ok, detail = diagnostic_output_cannot_be_claim_bearing(payload)
    check("Rejects status=PASS", ok is False, f"(detail={detail})")


def test_diagnostic_output_rejects_statistical_validation_approved():
    """diagnostic_output_cannot_be_claim_bearing rejects STATISTICAL_VALIDATION_APPROVED."""
    payload = {"status": STATISTICAL_VALIDATION_APPROVED, "dgps": {}}
    ok, detail = diagnostic_output_cannot_be_claim_bearing(payload)
    check("Rejects STATISTICAL_VALIDATION_APPROVED", ok is False,
          f"(detail={detail})")


def test_diagnostic_output_rejects_family_pass():
    """diagnostic_output_cannot_be_claim_bearing rejects family-level PASS."""
    payload = {"status": DIAGNOSTIC_RUN_COMPLETED, "family_status": "PASS"}
    ok, detail = diagnostic_output_cannot_be_claim_bearing(payload)
    check("Rejects family_status=PASS", ok is False, f"(detail={detail})")


def test_diagnostic_output_rejects_pass_mc_ci_in_cells():
    """diagnostic_output_cannot_be_claim_bearing rejects pass_mc_ci in cells."""
    payload = {
        "status": DIAGNOSTIC_RUN_COMPLETED,
        "dgps": {
            "AC-N1": {
                "methods": {
                    "hac_fixed_lag::beta1=0.0": {
                        "95%": {"pass_mc_ci": True, "coverage": 0.95}
                    }
                }
            }
        }
    }
    ok, detail = diagnostic_output_cannot_be_claim_bearing(payload)
    check("Rejects pass_mc_ci in cells", ok is False, f"(detail={detail})")


def test_diagnostic_output_rejects_equivalence_validity_claims():
    """diagnostic_output_cannot_be_claim_bearing rejects equivalence/validity claims."""
    payload = {
        "status": DIAGNOSTIC_RUN_COMPLETED,
        "equivalence_claim": True,
        "dgps": {}
    }
    ok, detail = diagnostic_output_cannot_be_claim_bearing(payload)
    check("Rejects equivalence_claim", ok is False, f"(detail={detail})")

    payload2 = {
        "status": DIAGNOSTIC_RUN_COMPLETED,
        "validity_claim": "coverage confirmed",
        "dgps": {}
    }
    ok2, detail2 = diagnostic_output_cannot_be_claim_bearing(payload2)
    check("Rejects validity_claim", ok2 is False, f"(detail={detail2})")


def test_diagnostic_output_accepts_clean_payload():
    """diagnostic_output_cannot_be_claim_bearing accepts a clean diagnostic payload."""
    payload = {
        "status": DIAGNOSTIC_RUN_COMPLETED,
        "execution_mode": "diagnostic",
        "variant": "A",
        "dgps": {
            "AC-N1": {
                "kind": "negative",
                "methods": {
                    "hac_fixed_lag::beta1=0.0": {
                        "95%": {
                            "covered": 9457, "total": 10000, "coverage": 0.9457,
                            "mc_in_band": True, "cp_lo": 0.9430, "cp_hi": 0.9484,
                            "cp_confidence_level": 0.95,
                            "status": DIAGNOSTIC_RUN_COMPLETED,
                        }
                    }
                }
            }
        }
    }
    ok, detail = diagnostic_output_cannot_be_claim_bearing(payload)
    check("Accepts clean diagnostic payload", ok is True, f"(detail={detail})")


# ------------------------------------------------------------------
# Run all
# ------------------------------------------------------------------

if __name__ == "__main__":
    test_diagnostic_cell_schema_no_pass_mc_ci()
    test_diagnostic_cell_cp_interval()
    test_diagnostic_cell_mc_in_band_screening_only()
    test_diagnostic_output_rejects_pass_status()
    test_diagnostic_output_rejects_statistical_validation_approved()
    test_diagnostic_output_rejects_family_pass()
    test_diagnostic_output_rejects_pass_mc_ci_in_cells()
    test_diagnostic_output_rejects_equivalence_validity_claims()
    test_diagnostic_output_accepts_clean_payload()

    print()
    if FAILURES:
        print(f"DIAGNOSTIC MODE TESTS FAILED: {len(FAILURES)}")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print("ALL DIAGNOSTIC MODE TESTS PASSED")
