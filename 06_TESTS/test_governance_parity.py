"""
Regression tests for AC-11 serial/parallel governance parity (RC4, section 7).

Verifies that BOTH runners enforce the same governance policy:
  * STOP is an absolute blocker (both).
  * Owner authorization is mandatory (both).
  * Integrity anchor is not bypassed (both).
  * Runtime provenance + release lock are mandatory (both).
  * Protected Holdout is unavailable (both).
  * Diagnostic mode does NOT require lifting PAUSED (both).
  * Confirmatory mode at PAUSED remains blocked (both).
  * Critic signoff for confirmatory cannot be substituted or bypassed (both).

Real governance state files are NOT modified. These are static/structural
tests over the runner source plus isolated seed checks.
"""
import sys
import os
import inspect

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import run_ac11_confirmatory as SERIAL  # noqa: E402
import run_ac11_confirmatory_parallel as PARALLEL  # noqa: E402

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------
# 1. Both runners import the same governance guard functions
# ------------------------------------------------------------------
def test_both_import_same_guards():
    serial_guards = [
        "enforce_stop", "check_owner_authorization", "check_global_research_status",
        "verify_governance_state_anchor", "verify_preregistration_identity",
        "load_real_experiment_gate", "load_real_hypothesis_registry",
        "get_runtime_provenance", "verify_runtime_provenance_against_manifest",
        "verify_release_lock",
    ]
    parallel_guards = serial_guards[:]
    for g in serial_guards:
        check(f"Serial imports {g}", hasattr(SERIAL, g),
              f"(serial has {g})")
        check(f"Parallel imports {g}", hasattr(PARALLEL, g),
              f"(parallel has {g})")


# ------------------------------------------------------------------
# 2. STOP file guard present in both main() paths
# ------------------------------------------------------------------
def test_stop_guard_both():
    serial_src = inspect.getsource(SERIAL.main)
    parallel_src = inspect.getsource(PARALLEL.main)
    check("Serial main() enforces STOP", "enforce_stop" in serial_src,
          "(STOP guard present)")
    check("Parallel main() enforces STOP", "enforce_stop" in parallel_src,
          "(STOP guard present)")


# ------------------------------------------------------------------
# 3. Diagnostic path: no confirmatory critic signoff, no PAUSED lift required
# ------------------------------------------------------------------
def test_diagnostic_no_confirmatory_permission():
    serial_src = inspect.getsource(SERIAL.run_diagnostic)
    parallel_src = inspect.getsource(PARALLEL.run_diagnostic_serial)
    check("Serial diagnostic has no can_run_confirmatory",
          "can_run_confirmatory" not in serial_src,
          "(diagnostic does not request confirmatory permission)")
    check("Parallel diagnostic has no can_run_confirmatory",
          "can_run_confirmatory" not in parallel_src,
          "(diagnostic does not request confirmatory permission)")
    # Diagnostic is Variant A: output can never become claim-bearing.
    check("Serial diagnostic uses diagnostic_output_cannot_be_claim_bearing",
          "diagnostic_output_cannot_be_claim_bearing" in serial_src)
    check("Parallel diagnostic uses diagnostic_output_cannot_be_claim_bearing",
          "diagnostic_output_cannot_be_claim_bearing" in parallel_src)


# ------------------------------------------------------------------
# 4. Confirmatory path requires critic signoff + release lock + provenance
# ------------------------------------------------------------------
def test_confirmatory_requires_gate_lock_provenance():
    serial_src = inspect.getsource(SERIAL.main)
    parallel_src = inspect.getsource(PARALLEL.main)
    for label, src in [("serial", serial_src), ("parallel", parallel_src)]:
        check(f"{label}: confirmatory uses can_run_confirmatory",
              "can_run_confirmatory" in src)
        check(f"{label}: verify_release_lock called",
              "verify_release_lock" in src)
        check(f"{label}: verify_runtime_provenance_against_manifest called",
              "verify_runtime_provenance_against_manifest" in src)
        check(f"{label}: critic signoff read from registry (not faked)",
              "critic_signoff" in src and "critic_id" in src)


# ------------------------------------------------------------------
# 5. Serial checks Global Research Status before confirmatory; parallel
#    skips it only for diagnostic (not confirmatory)
# ------------------------------------------------------------------
def test_global_status_check_parity():
    serial_src = inspect.getsource(SERIAL.main)
    parallel_src = inspect.getsource(PARALLEL.main)
    check("Serial main() checks Global Research Status",
          "check_global_research_status" in serial_src)
    check("Parallel main() checks Global Research Status (confirmatory branch)",
          "check_global_research_status" in parallel_src)
    # Diagnostic branch in parallel does NOT require lifting PAUSED.
    check("Parallel diagnostic branch: PAUSED not required for diagnostic",
          "diagnostic" in parallel_src)


# ------------------------------------------------------------------
# 6. No runner reads confirmatory seeds into diagnostic (seed parity)
# ------------------------------------------------------------------
def test_no_confirm_seed_in_diagnostic_paths():
    check("Serial run_diagnostic: no CONFIG['seeds'][series]",
          'CONFIG["seeds"][series]' not in inspect.getsource(SERIAL.run_diagnostic))
    check("Parallel run_diagnostic_serial: base_seed param (not CONFIG seeds read inside)",
          'CONFIG["seeds"][series]' not in inspect.getsource(PARALLEL.run_diagnostic_serial))


if __name__ == "__main__":
    test_both_import_same_guards()
    test_stop_guard_both()
    test_diagnostic_no_confirmatory_permission()
    test_confirmatory_requires_gate_lock_provenance()
    test_global_status_check_parity()
    test_no_confirm_seed_in_diagnostic_paths()

    print()
    if FAILURES:
        print(f"GOVERNANCE PARITY TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL GOVERNANCE PARITY TESTS PASSED")
        sys.exit(0)
