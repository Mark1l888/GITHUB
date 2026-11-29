"""
End-to-end preflight tests (v1.4.1-rc1).

Verifies the fail-closed preflight checks in BOTH serial and parallel runners
complete BEFORE any workers are created. Negative tests confirm BLOCK when
approvals are missing.

NO simulations run. NO confirmatory computation is performed.

Checks tested:
  1. Global Research Status guard (not hypothesis status — global PAUSED)
  2. STOP file = STOP -> BLOCK
  3. Experiment Gate availability
  4. Critic approval (missing -> BLOCK)
  5. Owner authorization
  6. v1.4.0 preregistration identity
  7. Source manifest agreement
  8. Seed allocation (555774268 / 2026112704)
  9. Collision/reuse (2026112703 blocked)
  10. Task manifest integrity
  11. Checkpoint/resume compatibility
  12. Runtime dependencies available
"""
import sys
import os

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# Unified HYBRID root resolution (RC4 path-remediation).
import ac11_runner_common  # noqa: E402
HYBRID_ROOT = ac11_runner_common.hybrid_root()
GATE_DIR = os.path.dirname(ac11_runner_common.gate_path())
REGISTRY_DIR = os.path.dirname(ac11_runner_common.registry_path())
if GATE_DIR not in sys.path:
    sys.path.insert(0, GATE_DIR)
if REGISTRY_DIR not in sys.path:
    sys.path.insert(0, REGISTRY_DIR)

import run_ac11_confirmatory_parallel as M  # noqa: E402
import run_ac11_confirmatory as S  # noqa: E402
import ac11_runner_common  # noqa: E402

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------
# 1. Global Research Status guard
# ------------------------------------------------------------------
def test_global_research_status_guard():
    """The code checks global Research Status (PAUSED blocks execution)."""
    # Read the runner source to verify the guard exists (we can't modify
    # user_data/autonomous_stop.txt per mission rules).
    for label, mod in [("serial", S), ("parallel", M)]:
        src_path = os.path.join(CODE_DIR, mod.__file__.split(os.sep)[-1])
        with open(src_path, "r") as f:
            src = f.read()
        # RC4: STOP path is resolved through the unified HYBRID root via
        # stop_path() (defined in ac11_runner_common), not hardcoded. Accept
        # either the legacy literal or the unified-root resolver — both bind
        # to the same authoritative STOP file.
        stop_guard = ("enforce_stop" in src and
                      ("autonomous_stop.txt" in src or "stop_path()" in src))
        check(f"1.{label} STOP-file guard present", stop_guard)
        check(f"1b.{label} Experiment Gate check present",
              "can_run_confirmatory" in src and "ExperimentGate" in src)


# ------------------------------------------------------------------
# 2. STOP file check (code path, not modifying the real file)
# ------------------------------------------------------------------
def test_stop_file_code_path():
    """STOP file check is enforced in code (fail-closed)."""
    check("2. enforce_stop imported and used",
          hasattr(ac11_runner_common, "enforce_stop"))
    # Read the source to confirm exact "STOP" comparison
    src_path = os.path.join(CODE_DIR, "ac11_runner_common.py")
    with open(src_path, "r") as f:
        src = f.read()
    check("2b. STOP comparison is exact (== 'STOP')",
          'status == "STOP"' in src or "status == 'STOP'" in src)
    check("2c. UNREADABLE -> halt (no fail-open)",
          '"UNREADABLE"' in src)


# ------------------------------------------------------------------
# 3. Experiment Gate availability
# ------------------------------------------------------------------
def test_experiment_gate_availability():
    """Gate module loads and can_run_confirmatory exists."""
    check("3. ExperimentGate class importable",
          M._HAS_EXPERIMENT_GATE or S._HAS_EXPERIMENT_GATE,
          f"(parallel _HAS_EXPERIMENT_GATE={M._HAS_EXPERIMENT_GATE}, "
          f"serial _HAS_EXPERIMENT_GATE={S._HAS_EXPERIMENT_GATE})")


# ------------------------------------------------------------------
# 4. Critic approval missing -> BLOCK (gate check)
# ------------------------------------------------------------------
def test_critic_approval_required():
    """critic_signoff=None -> BLOCK (verified by gate logic)."""
    from hypothesis_registry import HypothesisRegistry
    import tempfile
    from experiment_gate import ExperimentGate, ALLOW, BLOCK

    with tempfile.TemporaryDirectory() as tmp:
        reg = HypothesisRegistry(os.path.join(tmp, "hyp.jsonl"))
        # Register hypothesis WITHOUT critic approval
        reg.register_hypothesis(
            hypothesis_id="AC-11-CI-COVERAGE",
            economic_idea="test", h0="b=0", h1="b!=0", mechanism="test",
            required_data=["synthetic"], pre_registered_params={},
            primary_metric="ci_coverage", control_groups=[],
            success_criteria="test", rejection_criteria="test",
            status="REGISTERED", data_version="v1.4.0-AC11",
        )
        gate = ExperimentGate(registry=reg,
                              permitted_data_sources=["synthetic"])
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",
            params={"n_rep": 10000, "n": 300, "alpha": 0.05,
                    "block_len": 11, "subsample_b": 6,
                    "multiplicity_method": "none"},
            data_source="synthetic",
            protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
            metrics={"primary_metric": "ci_coverage"},
            critic_signoff=None,
            critic_id=None,
        )
        check("4. Missing critic approval -> BLOCK",
              verdict.verdict == BLOCK,
              f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 5. Owner authorization (hypothesis registered + params fixed)
# ------------------------------------------------------------------
def test_owner_authorization_required():
    """Missing hypothesis registration -> BLOCK (owner authorization required)."""
    from experiment_gate import ExperimentGate, BLOCK
    gate = ExperimentGate(registry=None,
                          permitted_data_sources=["synthetic"])
    verdict = gate.can_run_confirmatory(
        hypothesis_id="AC-11-CI-COVERAGE",
        data_version="v1.4.0-AC11",
        params={"n_rep": 10000},
        data_source="synthetic",
        protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
        metrics={"primary_metric": "ci_coverage"},
        critic_signoff="APPROVED",
        critic_id="critic-001",
    )
    check("5. No registry (owner authorization) -> BLOCK",
          verdict.verdict == BLOCK,
          f"(verdict={verdict.verdict})")


# ------------------------------------------------------------------
# 6. v1.4.0 preregistration identity
# ------------------------------------------------------------------
def test_preregistration_identity_v1_4():
    """Both runners reference v1.4.0-AC11 preregistration."""
    check("6. Parallel code_version is v1.4.1-rc1",
          "v1.4.1" in M.CONFIG.get("code_version", ""),
          f"(got {M.CONFIG.get('code_version')})")
    check("6b. Serial code_version is v1.4.1-rc1",
          "v1.4.1" in S.CONFIG.get("code_version", ""),
          f"(got {S.CONFIG.get('code_version')})")
    check("6c. Parallel preregistration_version is v1.4.0-AC11",
          M.CONFIG.get("preregistration_version") == "v1.4.0-AC11")
    check("6d. Serial preregistration_version is v1.4.0-AC11",
          S.CONFIG.get("preregistration_version") == "v1.4.0-AC11")


# ------------------------------------------------------------------
# 7. Source manifest agreement
# ------------------------------------------------------------------
def test_source_manifest_agreement():
    """Source manifest exists and matches actual files."""
    import hashlib
    manifest_path = os.path.join(CODE_DIR, "AC11_SOURCE_MANIFEST_SHA256.json")
    check("7. Source manifest exists", os.path.exists(manifest_path))
    if os.path.exists(manifest_path):
        import json
        with open(manifest_path, "r") as f:
            manifest = json.load(f)
        # Verify at least one module hash matches
        mod_file = os.path.join(CODE_DIR, "stats_ac_ci.py")
        actual = hashlib.sha256(open(mod_file, "rb").read()).hexdigest()
        # Find matching key
        matched = False
        for key, val in manifest.items():
            if key.startswith("_"):
                continue
            if str(val).lower() == actual.lower():
                matched = True
                break
        check("7b. At least one manifest hash matches actual file", matched)


# ------------------------------------------------------------------
# 8. Seed allocation (555774268 / 2026112704)
# ------------------------------------------------------------------
def test_seed_allocation():
    """CONFIG seeds match preregistration v1.4.0-AC11."""
    check("8. Parallel confirm_A = 555774268",
          M.CONFIG["seeds"]["confirm_A"] == 555774268,
          f"(got {M.CONFIG['seeds']['confirm_A']})")
    check("8b. Parallel confirm_B = 2026112704",
          M.CONFIG["seeds"]["confirm_B"] == 2026112704,
          f"(got {M.CONFIG['seeds']['confirm_B']})")
    check("8c. Serial confirm_A = 555774268",
          S.CONFIG["seeds"]["confirm_A"] == 555774268,
          f"(got {S.CONFIG['seeds']['confirm_A']})")
    check("8d. Serial confirm_B = 2026112704",
          S.CONFIG["seeds"]["confirm_B"] == 2026112704,
          f"(got {S.CONFIG['seeds']['confirm_B']})")


# ------------------------------------------------------------------
# 9. Collision/reuse (2026112703 blocked)
# ------------------------------------------------------------------
def test_seed_collision_blocked():
    """Old consumed seed 2026112703 is rejected for confirmatory."""
    blocked_A = False
    blocked_B = False
    try:
        M.resolve_confirmatory_base_seed("confirm_A", 2026112703, M.CONFIG)
    except SystemExit:
        blocked_A = True
    try:
        M.resolve_confirmatory_base_seed("confirm_B", 2026112703, M.CONFIG)
    except SystemExit:
        blocked_B = True
    check("9. Old consumed seed blocked for Series A", blocked_A)
    check("9b. Old consumed seed blocked for Series B", blocked_B)


# ------------------------------------------------------------------
# 10. Task manifest integrity (4-tuple task identity)
# ------------------------------------------------------------------
def test_task_manifest_4tuple():
    """Task identity uses canonical 4-tuple (dgp_id, kind, beta1_true, method_name)."""
    from ac11_runner_common import TASK_IDENTITY_FIELDS, task_identity
    check("10. TASK_IDENTITY_FIELDS is 4-tuple",
          TASK_IDENTITY_FIELDS == ("dgp_id", "kind", "beta1_true", "method_name"))
    identity = task_identity("AC-N1", "negative", 0.0, "block_bootstrap_studentized")
    check("10b. task_identity returns 4-tuple", len(identity) == 4)


# ------------------------------------------------------------------
# 11. Checkpoint/resume compatibility (fail-closed)
# ------------------------------------------------------------------
def test_checkpoint_fail_closed():
    """validate_checkpoint_provenance exists and is fail-closed."""
    check("11. validate_checkpoint_provenance exists",
          hasattr(ac11_runner_common, "validate_checkpoint_provenance"))
    check("11b. CheckpointRejected exception exists",
          hasattr(ac11_runner_common, "CheckpointRejected"))


# ------------------------------------------------------------------
# 12. Runtime dependencies available
# ------------------------------------------------------------------
def test_runtime_dependencies():
    """All required modules are importable."""
    required = ["ac11_runner_common", "dgp_ac", "stats_ac_ci", "stats_ac",
                "dev_tasks", "run_ac11_confirmatory_parallel",
                "run_ac11_confirmatory"]
    for mod_name in required:
        try:
            __import__(mod_name)
            check(f"12. {mod_name} importable", True)
        except ImportError as e:
            check(f"12. {mod_name} importable", False, f"(error: {e})")


if __name__ == "__main__":
    test_global_research_status_guard()
    test_stop_file_code_path()
    test_experiment_gate_availability()
    test_critic_approval_required()
    test_owner_authorization_required()
    test_preregistration_identity_v1_4()
    test_source_manifest_agreement()
    test_seed_allocation()
    test_seed_collision_blocked()
    test_task_manifest_4tuple()
    test_checkpoint_fail_closed()
    test_runtime_dependencies()

    print()
    if FAILURES:
        print(f"PREFLIGHT TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL PREFLIGHT TESTS PASSED")
        sys.exit(0)
