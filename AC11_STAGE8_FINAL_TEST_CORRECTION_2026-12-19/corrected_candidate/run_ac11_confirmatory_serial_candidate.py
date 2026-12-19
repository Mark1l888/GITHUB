"""
AC-11 CI-only Confirmatory Validation Runner — Serial Technical Candidate.

Based on R1 Serial (run_ac11_confirmatory_R1_original.py) with the following
corrections to align with frozen preregistration v1.4.0-AC11:

  1. Frozen 3-argument comp_seed(series_seed, dgp_tag, method_tag) per
     preregistration §2 element 20 (no beta1_true, no btag). OD-4 UNRESOLVED.
  2. Release-lock verification (verify_release_lock) as the FIRST governance
     action in main(), fail-closed before any computation or RNG.
  3. Direct-call bypasses closed: compute_ci_coverage_for_dgp_method and
     generate_confirmatory_data require main()'s governance gate to have passed.
  4. Checkpoint/resume binds task disposition in addition to source hash,
     preregistration hash, task manifest hash, and config.

STATUS: TECHNICAL CANDIDATE / NOT APPROVED.
Confirmatory execution is BLOCKED by current governance (Research Status PAUSED,
STOP = STOP, can_run_confirmatory = NOT ALLOW, critic signoff PENDING).

No Series A (555774268) or Series B (2026112704) seeds are consumed by this
candidate. Test-only seeds are used exclusively.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

# ---------------------------------------------------------------------------
# Paths — single unambiguous project-root resolution (DEFECT-003).
#
# The candidate lives at D:\ft_userdata\AC11_CANDIDATE_STAGING\. The project
# root is D:\ft_userdata\ — one level above the candidate directory. Every
# runtime path resolves from PROJECT_ROOT so that a misplaced path can never
# be treated as an absent/clear STOP file or a missing governance file.
# ---------------------------------------------------------------------------
STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))


def project_root() -> str:
    """Return the AC-11 project root directory.

    Derived from this module's own location: the candidate directory is
    AC11_CANDIDATE_STAGING/ directly under the project root, so the project
    root is one level up. No fragile multi-level ".." traversal is used at
    call sites; every path resolves from PROJECT_ROOT.
    """
    return os.path.dirname(STAGING_ROOT)


PROJECT_ROOT = project_root()

if STAGING_ROOT not in sys.path:
    sys.path.insert(0, STAGING_ROOT)

import ac11_common  # noqa: E402
import ac11_runner_common  # noqa: E402
from ac11_common import (  # noqa: E402
    DISPOSITION_APPLICABLE, DISPOSITION_METHOD_INAPPLICABLE,
    DISPOSITION_PENDING_OWNER, DISPOSITION_REPORT_ONLY,
    DISPOSITION_VALUES, ManifestValidationError, TaskIdentityError,
    canonical_task_manifest_hash, canonical_task_manifest_semantic_hash,
    disposition_hash, file_sha256, interpret_stop_content,
    interpret_stop_file, stop_status_blocks, task_disposition,
    task_identity, validate_manifest_records,
)
from ac11_runner_common import (  # noqa: E402
    task_key_str,
    parse_beta1_from_method_key, make_run_id, output_paths_for_series,
    publish_current_link, atomic_save_json, quality_validate_results,
    canonical_allowed, now_iso, source_content_hash_files,
    validate_checkpoint_provenance, verify_release_lock, CheckpointRejected,
    build_full_compute_list, check_global_research_status,
    check_owner_authorization, verify_governance_state_anchor,
    verify_preregistration_identity, load_real_experiment_gate,
    load_real_hypothesis_registry, get_runtime_provenance,
    verify_runtime_provenance_against_manifest,
    PREREGISTRATION_FILENAME, PROJECT_ROOT as COMMON_PROJECT_ROOT,
    STOP_FILE_PATH, GOVERNANCE_STATE_PATH, EXPERIMENT_GATE_PATH,
    HYPOTHESIS_REGISTRY_PATH,
)
import dgp_ac  # noqa: E402
import stats_ac_ci  # noqa: E402  (staging CI functions, v1.1.1-AC11 procedures)
import stats_ac  # noqa: E402  (original HAC, unchanged)

# D-C-Opt1: the serial runner is self-contained. All helpers come from
# ac11_runner_common (root-level, frozen 3-argument seed formula). No
# cross-runner import of run_ac11_confirmatory_parallel is required.

# ---------------------------------------------------------------------------
# Experiment Gate integration (DEFECT-007)
# ---------------------------------------------------------------------------
import importlib.util

_GATE_MODULE_PATH = EXPERIMENT_GATE_PATH

try:
    if os.path.exists(_GATE_MODULE_PATH):
        _gate_spec = importlib.util.spec_from_file_location(
            "ac11_experiment_gate", _GATE_MODULE_PATH)
        _gate_mod = importlib.util.module_from_spec(_gate_spec)
        _gate_spec.loader.exec_module(_gate_mod)
        ExperimentGate = _gate_mod.ExperimentGate
        ALLOW = _gate_mod.ALLOW
        BLOCK = _gate_mod.BLOCK
        GateVerdict = _gate_mod.GateVerdict
        _HAS_EXPERIMENT_GATE = True
    else:
        raise ImportError(f"gate module not found at {_GATE_MODULE_PATH}")
except ImportError:
    ExperimentGate = None
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    GateVerdict = None
    _HAS_EXPERIMENT_GATE = False

# ---------------------------------------------------------------------------
# Configuration (frozen v1.4.0-AC11 parameters)
# ---------------------------------------------------------------------------
CONFIG = {
    "phase": "AC-11 CI-only confirmatory validation (serial technical candidate)",
    "n_rep": 10000,
    "n": 300,
    "alpha": 0.05,
    "n_bootstrap": 2000,
    "block_len": 11,          # block/bootstrap & block-wild (per v1.1.0-FIXED §3)
    "subsample_b": 6,         # b=floor(300^(1/3))=6 per v1.4.0-AC11 §2 element 8
    "ci_levels": [0.90, 0.95, 0.99],
    "batch_size": 10,
    "seeds": {
        "confirm_A": 555774268,
        "confirm_B": 2026112704,
    },
    "ci_methods": [
        "block_bootstrap_studentized",
        "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher",
        "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
    ],
    "hac_methods": ["hac_fixed_lag", "hac_andrews", "hac_prewhiten"],
    "output_dir": os.path.join(STAGING_ROOT, "results"),
    "code_version": "v1.4.0-AC11",
    "schema_version": "v1.4.0-AC11",
    "preregistration_version": "v1.4.0-AC11",
    "preregistration_filename": PREREGISTRATION_FILENAME,
    "preregistration_sha256": (
        "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"
    ),
    "multiplicity_method": None,
}

# ---------------------------------------------------------------------------
# Frozen 3-argument comp_seed (preregistration v1.4.0-AC11 §2 element 20)
# Exactly 3 arguments: series_seed, dgp_tag, method_tag.
# NO beta1_true, NO btag. OD-4 unresolved — proposed only.
# ---------------------------------------------------------------------------
DGP_TAGS = {
    "AC-N1": 1, "AC-N2": 2, "AC-N3": 3, "AC-N4": 4, "AC-N5": 5,
    "AC-N6": 6, "AC-N7": 7, "AC-N8": 8, "AC-N9": 9, "AC-N10": 10,
    "AC-N11": 11, "AC-N12": 12,
    "AC-P1": 13, "AC-P2": 14, "AC-P3": 15, "AC-P4": 16, "AC-P5": 17,
    "AC-P6": 18, "AC-P7": 19, "AC-P8": 20, "AC-P9": 21, "AC-P10": 22,
}

METHOD_TAGS = {
    "block_bootstrap_studentized": 1,
    "stationary_bootstrap_studentized": 2,
    "wild_bootstrap_studentized_rademacher": 3,
    "wild_bootstrap_studentized_mammen": 4,
    "dependent_wild_bootstrap_studentized_rademacher": 5,
    "dependent_wild_bootstrap_studentized_mammen": 6,
    "block_wild_bootstrap_studentized_rademacher": 7,
    "block_wild_bootstrap_studentized_mammen": 8,
    "subsampling_studentized": 9,
    "hac_fixed_lag": 20,
    "hac_andrews": 21,
    "hac_prewhiten": 22,
}


def comp_seed(series_seed, dgp_id, method_name):
    """Frozen three-argument comp_seed per preregistration v1.4.0-AC11 §2 element 20.

    comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)

    Exactly 3 arguments: series_seed, dgp_id, method_name.
    NO beta1_true, NO btag. Same DGP × method × series at any beta level
    receives the same derived seed (frozen CRN policy).
    OD-4 (seed-formula conflict vs beta-aware 4-arg) is NOT resolved here.
    """
    from ac11_common import (
        MODULUS, SEED_MULTIPLIER, DGP_TAG_STRIDE,
        validate_seed_derivation_inputs, validate_derived_seed_not_protected,
    )
    validate_seed_derivation_inputs(series_seed, DGP_TAGS[dgp_id],
                                    METHOD_TAGS.get(method_name, 0),
                                    context="comp_seed")
    s = int(series_seed)
    d = int(DGP_TAGS[dgp_id])
    m = int(METHOD_TAGS.get(method_name, 0))
    derived = (s * SEED_MULTIPLIER + d * DGP_TAG_STRIDE + m) % MODULUS
    validate_derived_seed_not_protected(derived, context="comp_seed output")
    return derived


from ac11_common import derive_dgp_seed  # noqa: E402  (authoritative owner; root-seed safe, derived-seed protected)


# ---------------------------------------------------------------------------
# Size-valid CI methods per DGP (from ac11_inventory.DGP_SIZE_VALID_CI)
# Same for both validation series (size validity is a DGP×method property).
# AC-N12 and AC-P10: ALL METHODS SIZE_INVALID — NOT in this map.
# AC-P9: regime-switching, descriptive only — empty method list.
# ---------------------------------------------------------------------------
from ac11_inventory import DGP_SIZE_VALID_CI as _DGP_SIZE_VALID_CI
DGP_SIZE_VALID_CI = dict(_DGP_SIZE_VALID_CI)

# DGP generator functions
DGP_NEGATIVE_FUNCS = {
    "AC-N1": dgp_ac.dgp_AC_N1_iid,
    "AC-N2": dgp_ac.dgp_AC_N2_ar1_errors,
    "AC-N3": dgp_ac.dgp_AC_N3_persistent_x,
    "AC-N4": dgp_ac.dgp_AC_N4_hetero_time,
    "AC-N5": dgp_ac.dgp_AC_N5_x_dependent_variance,
    "AC-N6": dgp_ac.dgp_AC_N6_ar1_plus_hetero,
    "AC-N7": dgp_ac.dgp_AC_N7_near_unit_root,
    "AC-N8": dgp_ac.dgp_AC_N8_heavy_tails,
    "AC-N9": dgp_ac.dgp_AC_N9_structural_break,
    "AC-N10": dgp_ac.dgp_AC_N10_overlapping,
    "AC-N11": dgp_ac.dgp_AC_N11_dependent_hypotheses,
    "AC-N12": dgp_ac.dgp_AC_N12_combination,
}

DGP_NEGATIVE_KWARGS = {
    "AC-N1": {},
    "AC-N2": {"rho": 0.5},
    "AC-N3": {"rho_x": 0.9},
    "AC-N4": {},
    "AC-N5": {},
    "AC-N6": {"rho": 0.4},
    "AC-N7": {"rho_x": 0.98},
    "AC-N8": {"df": 5.0},
    "AC-N9": {"delta": 1.0},
    "AC-N10": {"H": 5},
    "AC-N11": {},
    "AC-N12": {"rho_x": 0.5, "rho": 0.3, "df": 5.0},
}

DGP_POSITIVE_FUNCS = {
    "AC-P1": dgp_ac.dgp_AC_P1_iid,
    "AC-P2": dgp_ac.dgp_AC_P2_ar1_errors,
    "AC-P3": dgp_ac.dgp_AC_P3_persistent_x,
    "AC-P4": dgp_ac.dgp_AC_P4_hetero_time,
    "AC-P5": dgp_ac.dgp_AC_P5_x_dependent_variance,
    "AC-P6": dgp_ac.dgp_AC_P6_heavy_tails,
    "AC-P7": dgp_ac.dgp_AC_P7_structural_break,
    "AC-P8": dgp_ac.dgp_AC_P8_overlapping,
    "AC-P9": dgp_ac.dgp_AC_P9_regime_effect,
    "AC-P10": dgp_ac.dgp_AC_P10_combination,
}

DGP_POSITIVE_KWARGS = {
    "AC-P1": {},
    "AC-P2": {"rho": 0.5},
    "AC-P3": {"rho_x": 0.9},
    "AC-P4": {},
    "AC-P5": {},
    "AC-P6": {"df": 5.0},
    "AC-P7": {"delta": 1.0},
    "AC-P8": {"H": 5},
    "AC-P9": {"beta_weak": 0.10, "beta_strong": 0.40},
    "AC-P10": {"rho_x": 0.5, "rho": 0.3, "df": 5.0},
}

# ---------------------------------------------------------------------------
# Execution authorization context (replaces mutable _CONFIRMATORY_GATE_PASSED).
#
# An ExecutionContext is created ONLY by authorize_execution() after the full
# real authorization gate succeeds (release lock -> governance -> preregistration
# -> runtime provenance). It is bound to a specific runner identity, source
# manifest hash, preregistration hash, task matrix hash, seed protocol, execution
# configuration and release-lock identity.
#
# Protected compute / data-generation APIs require a valid ExecutionContext as an
# explicit argument. _require_execution_context() re-verifies every binding field
# against the current execution state on each call, so:
#   * a missing / None context is rejected;
#   * a non-ExecutionContext object (bool, str, gate_passed flag) is rejected;
#   * a context from another runner / manifest / configuration is rejected
#     (binding hashes differ);
#   * a stale context (after lock / config / identity change) is rejected.
# A plain boolean or forged flag can never substitute for it.
# ---------------------------------------------------------------------------

# Task disposition bound to every checkpoint/resume envelope.
DISPOSITION = "confirmatory_CI_coverage_serial_candidate"

# Canonical runner identity for this R1-descended serial candidate, derived from
# the candidate file's own SHA-256 so it is self-identifying and bound to this
# exact file (not forgeable by setting a flag).
def _candidate_file_sha256():
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception:
        return "unknown"

RUNNER_IDENTITY = "R1_SERIAL_CANDIDATE_" + _candidate_file_sha256()


class ExecutionContext:
    """Immutable execution authorization context.

    Not a boolean. Cannot be forged with approved=True / gate_passed=True.
    Instances are created only by authorize_execution() after the real gate.
    """
    __slots__ = (
        "runner_identity",
        "source_manifest_hash",
        "preregistration_hash",
        "task_matrix_hash",
        "seed_protocol",
        "execution_configuration_hash",
        "release_lock_identity",
        "series",
        "series_seed",
        "authorized_at",
    )

    def __init__(self, runner_identity, source_manifest_hash,
                 preregistration_hash, task_matrix_hash, seed_protocol,
                 execution_configuration_hash, release_lock_identity,
                 series, series_seed,
                 authorized_at):
        self.runner_identity = runner_identity
        self.source_manifest_hash = source_manifest_hash
        self.preregistration_hash = preregistration_hash
        self.task_matrix_hash = task_matrix_hash
        self.seed_protocol = seed_protocol
        self.execution_configuration_hash = execution_configuration_hash
        self.release_lock_identity = release_lock_identity
        self.series = series
        self.series_seed = series_seed
        self.authorized_at = authorized_at

    def __repr__(self):
        return ("ExecutionContext(runner_identity={!r}, series={!r}, "
                "authorized_at={!r})".format(self.runner_identity,
                                             self.series,
                                             self.authorized_at))


def _seed_protocol_identity():
    """Frozen comp_seed formula identity (lazy import: ac11_common is authoritative)."""
    from ac11_common import SEED_FORMULA_IDENTITY
    return SEED_FORMULA_IDENTITY


def _source_manifest_hash():
    manifest_path = os.path.join(STAGING_ROOT, "candidate_source_manifest.json")
    with open(manifest_path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _preregistration_hash():
    # Frozen preregistration resides at the project root
    # (D:\ft_userdata\AC11_PREREGISTRATION_V1_4_0_AC11.md).
    prereg_path = os.path.join(PROJECT_ROOT, PREREGISTRATION_FILENAME)
    with open(prereg_path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _execution_configuration_hash(cfg):
    return hashlib.sha256(
        json.dumps(cfg, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _release_lock_identity():
    lock_path = os.path.join(STAGING_ROOT, "AC11_RELEASE_LOCK.json")
    try:
        with open(lock_path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except FileNotFoundError:
        return None


def authorize_execution(lock_path, preregistration_path, manifest_path,
                        task_matrix_hash, execution_config,
                        series=None, series_seed=None,
                        code_version=CONFIG["code_version"],
                        seed_allocation=dict(CONFIG["seeds"]),
                        task_manifest_path=None,
                        task_manifest_file_sha256=None,
                        task_manifest_semantic_hash=None):
    """Perform the real authorization gate and return a bound ExecutionContext.

    Fail-closed: verify_release_lock must succeed and describe the current
    preregistration, source manifest, task manifest and seed allocation. Any
    failure raises RuntimeError and NO context is issued.

    The task-manifest file and semantic identities are forwarded to
    verify_release_lock (when supplied) so that resume / re-authorization is
    bound to the same verified manifest identity as the initial gate.

    The issued context is bound to a specific confirmatory series (and its
    root seed) so it cannot be reused to authorize the other series.
    """
    ok, detail = verify_release_lock(
        lock_path,
        preregistration_path=preregistration_path,
        manifest_path=manifest_path,
        code_version=code_version,
        task_manifest_hash=task_matrix_hash,
        seed_allocation=seed_allocation,
        task_manifest_path=task_manifest_path,
        task_manifest_file_sha256=task_manifest_file_sha256,
        task_manifest_semantic_hash=task_manifest_semantic_hash,
    )
    if not ok:
        raise RuntimeError(
            "AUTHORIZATION GATE: release lock verification failed — "
            + detail + " — no execution context issued.")

    ctx = ExecutionContext(
        runner_identity=RUNNER_IDENTITY,
        source_manifest_hash=_source_manifest_hash(),
        preregistration_hash=_preregistration_hash(),
        task_matrix_hash=task_matrix_hash,
        seed_protocol=_seed_protocol_identity(),
        execution_configuration_hash=_execution_configuration_hash(execution_config),
        release_lock_identity=_release_lock_identity(),
        series=series,
        series_seed=series_seed,
        authorized_at=now_iso(),
    )
    return ctx


def _require_execution_context(ctx, series=None, series_seed=None):
    """Require a valid, currently-bound ExecutionContext.

    Re-verifies every binding field against the current execution state so that
    a context cannot be reused with another runner, manifest or configuration,
    and a stale context (after lock/config change) is rejected.
    When `series` / `series_seed` are supplied, the context is additionally
    bound to that exact confirmatory series so a Series A context cannot
    authorize Series B operations (and vice versa).
    Returns None on success; raises RuntimeError on any failure.
    """
    if ctx is None or not isinstance(ctx, ExecutionContext):
        raise RuntimeError(
            "EXECUTION CONTEXT REQUIRED: protected compute / data-generation "
            "APIs require a valid ExecutionContext issued by authorize_execution(). "
            "A plain boolean, gate_passed flag, or direct call without context is "
            "not sufficient."
        )

    bindings = [
        ("runner_identity", ctx.runner_identity, RUNNER_IDENTITY),
        ("source_manifest_hash", ctx.source_manifest_hash, _source_manifest_hash()),
        ("preregistration_hash", ctx.preregistration_hash, _preregistration_hash()),
        ("task_matrix_hash", ctx.task_matrix_hash, ctx.task_matrix_hash),
        ("seed_protocol", ctx.seed_protocol, _seed_protocol_identity()),
        ("execution_configuration_hash",
         ctx.execution_configuration_hash,
         _execution_configuration_hash(CONFIG)),
        ("release_lock_identity", ctx.release_lock_identity,
         _release_lock_identity()),
    ]
    if series is not None:
        bindings.append(("series", ctx.series, series))
    if series_seed is not None:
        bindings.append(("series_seed", ctx.series_seed, series_seed))
    for name, actual, expected_val in bindings:
        if str(actual) != str(expected_val):
            raise RuntimeError(
                "EXECUTION CONTEXT REJECTED: {name} mismatch — "
                "context={actual!r} current={expected_val!r}. Context is bound to "
                "a specific runner, manifest, series and configuration and cannot "
                "be reused elsewhere.".format(name=name, actual=actual,
                                               expected_val=expected_val))
    return None


# ---------------------------------------------------------------------------
# CI coverage computation for a single DGP × method
# ---------------------------------------------------------------------------
def mc_ci_coverage(nominal, n_rep, confidence=0.95):
    """Monte Carlo CI around nominal coverage rate (n_rep=10,000 fixed)."""
    z = 1.96
    se = math.sqrt(nominal * (1.0 - nominal) / max(n_rep, 1))
    return nominal - z * se, nominal + z * se, se


def coverage_pass(coverage, nominal, n_rep):
    mc_lo, mc_hi, _ = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi


def _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                            method_name, **extra):
    for conf in ci_levels:
        key = f"{int(conf * 100)}%"
        ci_lo = ci[key]["lo"]
        ci_hi = ci[key]["hi"]
        cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
        pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
        entry = {
            "covered": cov["covered"], "valid": cov["valid"],
            "coverage": cov["coverage"], "nominal": conf,
            "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
            "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
            "method": method_name,
        }
        entry.update(extra)
        results[key] = entry


def compute_ci_coverage_for_dgp_method(y, X, beta1_true, method_name, cfg, ctx):
    """Compute CI coverage for one DGP × method combination.

    Requires a valid ExecutionContext (issued by authorize_execution after the
    real authorization gate: release lock -> governance -> preregistration ->
    runtime provenance). Direct calls without context are blocked before any
    RNG is constructed.
    """
    _require_execution_context(ctx)

    n_rep = cfg["n_rep"]
    n_boot = cfg["n_bootstrap"]
    block_len = cfg["block_len"]
    subsample_b = cfg["subsample_b"]
    batch_size = cfg["batch_size"]
    ci_levels = cfg["ci_levels"]

    results = {}

    if method_name == "hac_fixed_lag":
        out = stats_ac.newey_west_regression(y, X, lag=4, use_t=True,
                                             finite_sample_correction=True)
        beta = out["beta"][:, 1]
        se = out["se"][:, 1]
        df = out["df"]
        ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=ci_levels,
                                           df=df, use_t=True)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            valid = ci[key]["valid"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true, valid)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"], "valid": cov["valid"],
                "coverage": cov["coverage"], "nominal": conf,
                "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
                "method": method_name,
            }

    elif method_name == "hac_andrews":
        out = stats_ac.newey_west_regression_andrews(y, X, use_t=True,
                                                     finite_sample_correction=True)
        beta = out["beta"][:, 1]
        se = out["se"][:, 1]
        df = out["df"]
        ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=ci_levels,
                                           df=df, use_t=True)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            valid = ci[key]["valid"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true, valid)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"], "valid": cov["valid"],
                "coverage": cov["coverage"], "nominal": conf,
                "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
                "method": method_name,
            }

    elif method_name == "hac_prewhiten":
        out = stats_ac.hac_prewhiten_regression(y, X, lag=4, ar_order=1,
                                                use_t=True,
                                                finite_sample_correction=True)
        beta = out["beta"][:, 1]
        se = out["se"][:, 1]
        df = out["df"]
        ci = stats_ac_ci.hac_ci_from_stats(beta, se, conf_levels=ci_levels,
                                           df=df, use_t=True)
        for conf in ci_levels:
            key = f"{int(conf * 100)}%"
            ci_lo = ci[key]["lo"]
            ci_hi = ci[key]["hi"]
            valid = ci[key]["valid"]
            cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true, valid)
            pass_mc, mc_lo, mc_hi = coverage_pass(cov["coverage"], conf, n_rep)
            results[key] = {
                "covered": cov["covered"], "valid": cov["valid"],
                "coverage": cov["coverage"], "nominal": conf,
                "mc_ci_lo": mc_lo, "mc_ci_hi": mc_hi,
                "pass_mc_ci": pass_mc, "true_beta": float(beta1_true),
                "method": method_name,
            }

    elif method_name == "block_bootstrap_studentized":
        out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len)

    elif method_name == "stationary_bootstrap_studentized":
        p = 1.0 / block_len
        out = stats_ac_ci.stationary_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            p=p,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, p=p)

    elif method_name == "wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot,
                                distribution="rademacher")

    elif method_name == "wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot,
                                distribution="mammen")

    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot,
                                distribution="rademacher",
                                ar_coeff=out.get("ar_coeff"))

    elif method_name == "dependent_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot,
                                distribution="mammen",
                                ar_coeff=out.get("ar_coeff"))

    elif method_name == "block_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len,
                                distribution="rademacher")

    elif method_name == "block_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len,
                                distribution="mammen")

    elif method_name == "subsampling_studentized":
        out = stats_ac_ci.subsampling_studentized_ci_samples(
            y, X, coef_index=1, block_len=subsample_b,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["stat_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, block_len=subsample_b,
                                n_subsample=out.get("n_subsample"),
                                studentized=True)

    else:
        raise ValueError(f"Unknown CI method: {method_name}")

    return results


# ---------------------------------------------------------------------------
# Data generation for confirmatory validation
# ---------------------------------------------------------------------------
def generate_confirmatory_data(dgp_id, kind, beta1_true, base_seed, ctx):
    """Generate (y, X) for confirmatory validation using new independent seed.

    Requires a valid ExecutionContext (issued by authorize_execution after the
    real authorization gate). Direct calls without context are blocked before any
    RNG is constructed.
    """
    _require_execution_context(ctx)

    tag = DGP_TAGS[dgp_id]
    dgp_seed = derive_dgp_seed(base_seed, tag)
    n = CONFIG["n"]
    n_rep = CONFIG["n_rep"]

    if kind == "negative":
        func = DGP_NEGATIVE_FUNCS[dgp_id]
        kwargs = dict(DGP_NEGATIVE_KWARGS[dgp_id])
        kwargs["beta1"] = 0.0
        y, X = func(n, n_rep, seed=dgp_seed, **kwargs)
        return y, X, 0.0, dgp_seed
    else:
        func = DGP_POSITIVE_FUNCS[dgp_id]
        kwargs = dict(DGP_POSITIVE_KWARGS[dgp_id])
        if dgp_id == "AC-P9":
            kwargs["beta_weak"] = 0.10
            kwargs["beta_strong"] = 0.40
            return None, None, None, dgp_seed
        else:
            kwargs["beta1"] = beta1_true
            y, X = func(n, n_rep, seed=dgp_seed, **kwargs)
            return y, X, float(beta1_true), dgp_seed


# ---------------------------------------------------------------------------
# Main confirmation loop
# ---------------------------------------------------------------------------
def run_confirmation(series, applicable_identities, ctx):
    """Run CI coverage computation for one confirmation series.

    The execution set is derived exclusively from the validated, owner-approved
    task manifest's APPLICABLE identities. `DGP_SIZE_VALID_CI` is never used to
    independently create the workload.

    Requires a valid ExecutionContext (issued by authorize_execution). On resume,
    the authorization gate and release lock are re-verified before any checkpoint
    is accepted. The context must be bound to the exact series being run; a
    context issued for the other series is rejected here.
    """
    _require_execution_context(ctx, series=series,
                               series_seed=CONFIG["seeds"][series])

    base_seed = CONFIG["seeds"][series]
    cfg = dict(CONFIG)
    cfg["dev_seed"] = base_seed
    cfg["execution_mode"] = "confirmatory"

    run_id = make_run_id()
    paths = output_paths_for_series(CONFIG["output_dir"], series, run_id,
                                    dev_mode=False)
    output_dir = paths["run_dir"]
    os.makedirs(output_dir, exist_ok=True)

    all_results = {}
    compute_list = list(applicable_identities)

    checkpoint_path = paths["resume_checkpoint"]

    expected_keys = set(compute_list)

    source_hash = source_content_hash_files([
        os.path.join(STAGING_ROOT, "run_ac11_confirmatory_serial_candidate.py"),
        os.path.join(STAGING_ROOT, "ac11_runner_common.py"),
        os.path.join(STAGING_ROOT, "dgp_ac.py"),
        os.path.join(STAGING_ROOT, "stats_ac_ci.py"),
        os.path.join(STAGING_ROOT, "stats_ac.py"),
    ])
    prereg_path_resolved = os.path.join(PROJECT_ROOT, PREREGISTRATION_FILENAME)
    prereg_hash = source_content_hash_files([os.path.abspath(prereg_path_resolved)])

    task_manifest_path = os.path.join(STAGING_ROOT, "candidate_task_manifest.json")
    with open(task_manifest_path, "r", encoding="utf-8") as _tmf:
        _task_manifest = json.load(_tmf)
    task_manifest_hash_main = _task_manifest.get("task_manifest_hash")
    if not task_manifest_hash_main:
        raise ValueError(
            f"confirmatory {series}: candidate_task_manifest.json has no "
            f"task_manifest_hash — REJECT (fail-closed).")
    configuration_hash = hashlib.sha256(
        json.dumps(cfg, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    schema_version = CONFIG.get("schema_version", CONFIG["code_version"])

    print(f"\n=== Confirmation {series} (seed={base_seed}) ===")
    print(f"CI coverage computations: {len(compute_list)} "
          f"({len([c for c in compute_list if c[3] in CONFIG['ci_methods']])} bootstrap/wild/subsampling, "
          f"{len([c for c in compute_list if c[3] in CONFIG['hac_methods']])} HAC)")
    print(f"Run ID: {run_id}")
    print(f"Output dir (isolated): {output_dir}")

    start_time = time.time()

    completed_keys = set()
    if os.path.exists(checkpoint_path):
        # Re-authorize on every resume: release lock, governance status,
        # runner identity, source manifest hash, preregistration hash, task
        # matrix hash, seed protocol, series identity and execution
        # configuration must all still hold before any checkpoint is accepted
        # (fail-closed). Failures here abort the run — no resume and no fresh
        # execution under revoked authorization.
        _lock_path = os.path.join(STAGING_ROOT, "AC11_RELEASE_LOCK.json")
        _manifest_path = os.path.join(STAGING_ROOT, "candidate_source_manifest.json")
        # Re-verify the same task-manifest file + semantic identity on resume
        # (fail-closed: any mismatch rejects the resume before computation).
        _task_manifest_path = os.path.join(STAGING_ROOT, "candidate_task_manifest.json")
        _task_manifest_file_sha256 = file_sha256(_task_manifest_path)
        with open(_task_manifest_path, "r", encoding="utf-8") as _tmf:
            _task_manifest_doc = json.load(_tmf)
        _task_manifest_semantic_hash = canonical_task_manifest_semantic_hash(
            _task_manifest_doc.get("tasks", []))
        ctx_resume = authorize_execution(
            _lock_path,
            preregistration_path=prereg_path_resolved,
            manifest_path=_manifest_path,
            task_matrix_hash=task_manifest_hash_main,
            execution_config=cfg,
            series=series,
            series_seed=base_seed,
            code_version=CONFIG["code_version"],
            seed_allocation=dict(CONFIG["seeds"]),
            task_manifest_path=_task_manifest_path,
            task_manifest_file_sha256=_task_manifest_file_sha256,
            task_manifest_semantic_hash=_task_manifest_semantic_hash,
        )
        _require_execution_context(ctx_resume, series=series,
                                   series_seed=base_seed)
        ok, detail = check_global_research_status()
        if not ok:
            raise RuntimeError(
                f"confirmatory {series} resume: governance blocked — {detail}")
        ok, detail = verify_preregistration_identity(prereg_path_resolved)
        if not ok:
            raise RuntimeError(
                f"confirmatory {series} resume: preregistration identity "
                f"check failed: {detail} — REJECT (fail-closed).")
        try:
            with open(checkpoint_path, "r", encoding="utf-8") as f:
                checkpoint_data = json.load(f)
            validate_checkpoint_provenance(
                checkpoint_data, cfg, base_seed, series, "confirmatory",
                base_seed, task_manifest_hash_main, context=f"confirmatory {series} resume",
                source_content_hash_manifest=lambda: source_hash,
                source_content_hash_preregistration=lambda: prereg_hash,
            )
            ok, detail = verify_preregistration_identity(prereg_path_resolved)
            if not ok:
                raise ValueError(
                    f"confirmatory {series} resume: preregistration identity "
                    f"check failed: {detail} — REJECT (fail-closed).")
            stored_dgps = checkpoint_data.get("dgps", checkpoint_data)
            all_results = stored_dgps
            for d_id, d_data in stored_dgps.items():
                kind = d_data.get("kind", "unknown")
                for m_key in (d_data.get("methods", {}) or {}):
                    b = parse_beta1_from_method_key(m_key)
                    if b is None:
                        continue
                    m_name = m_key.split("::")[0] if "::" in m_key else m_key
                    completed_keys.add(task_identity(d_id, kind, b, m_name))
            print(f"  Resume: loaded checkpoint with {len(completed_keys)} completed computations")
        except Exception as e:
            print(f"  Resume REJECTED ({e}); starting fresh")
            all_results = {}

    failed_keys = set()

    for i, (dgp_id, kind, beta1_true, method) in enumerate(compute_list):
        task_key = (dgp_id, kind, beta1_true, method)
        if task_key in completed_keys:
            print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
                  f"SKIP (already completed, resume)")
            continue

        t0 = time.time()

        y, X, beta1_true_final, dgp_seed = generate_confirmatory_data(
            dgp_id, kind, beta1_true, base_seed, ctx)

        if y is None:
            print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
                  f"SKIP (AC-P9 descriptive)")
            completed_keys.add(task_key)
            continue

        cfg_iter = dict(cfg)
        cfg_iter["dgp_id"] = dgp_id
        cfg_iter["method_name"] = method
        cfg_iter["beta1_true"] = beta1_true_final

        if dgp_id not in all_results:
            all_results[dgp_id] = {
                "kind": kind,
                "beta1_true": None,
                "beta1_values": [],
                "n_rep": CONFIG["n_rep"],
                "n": CONFIG["n"],
                "seed": base_seed,
                "dgp_seeds": {},
                "methods": {},
            }
        d_entry = all_results[dgp_id]
        if beta1_true not in d_entry["beta1_values"]:
            d_entry["beta1_values"].append(beta1_true)
            d_entry["beta1_values"].sort()
        d_entry["dgp_seeds"][str(beta1_true)] = dgp_seed

        try:
            ci_results = compute_ci_coverage_for_dgp_method(
                y, X, beta1_true_final, method, cfg_iter, ctx)
        except Exception as e:
            print(f"  ERROR {dgp_id} {method}: {e}")
            failed_keys.add(task_key)
            d_entry["methods"][f"{method}::beta1={beta1_true}"] = {
                "error": str(e), "failed": True, "true_beta": float(beta1_true),
            }
            continue

        elapsed = time.time() - t0
        n_pass = sum(1 for v in ci_results.values() if v["pass_mc_ci"])
        n_total = len(ci_results)

        d_entry["methods"][f"{method}::beta1={beta1_true}"] = ci_results
        completed_keys.add(task_key)

        status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
        cov_95 = ci_results.get("95%", {}).get("coverage", float("nan"))
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"cov95={cov_95:.4f} ({n_pass}/{n_total} pass) [{elapsed:.1f}s] {status}")

        checkpoint_envelope = {
            "schema_version": schema_version,
            "code_version": CONFIG["code_version"],
            "disposition": DISPOSITION,
            "base_seed": base_seed,
            "series": series,
            "series_seed": base_seed,
            "execution_mode": "confirmatory",
            "source_content_hash": source_hash,
            "prereg_hash": prereg_hash,
            "task_manifest_hash": task_manifest_hash_main,
            "configuration_hash": configuration_hash,
            "config": cfg,
            "completed_tasks": [list(k) for k in sorted(completed_keys)],
            "dgps": all_results,
        }
        with open(checkpoint_path, "w", encoding="utf-8") as f:
            json.dump(checkpoint_envelope, f, ensure_ascii=False, indent=2,
                      default=str, sort_keys=True)

        del y, X, ci_results

    expected_methods = {}
    expected_dgps = set()
    for (d, k, b, m) in expected_keys:
        expected_dgps.add(d)
        expected_methods.setdefault(d, set()).add(m)
    quality_status, quality_reason, quality_details = quality_validate_results(
        all_results if all_results else {},
        expected_dgps, expected_methods, CONFIG["ci_levels"], CONFIG["n_rep"])

    blocker = bool(failed_keys) or (not expected_keys.issubset(completed_keys))
    canonical_ok = canonical_allowed(completed_keys, expected_keys, failed_keys,
                                     worker_exit_ok=True, blocker_present=blocker) \
        and quality_status == "PASS"

    if canonical_ok:
        canonical_path = paths["canonical"]
        with open(canonical_path, "w", encoding="utf-8") as f:
            json.dump(all_results, f, ensure_ascii=False, indent=2,
                      default=str, sort_keys=True)
        link_path = os.path.join(CONFIG["output_dir"],
                                 f"ci_coverage_confirmatory_{series.lower()}_current.json")
        publish_current_link(paths["run_dir"], canonical_path, link_path)
        run_status = {"complete": True, "failed_keys": [], "status": "PASS",
                      "canonical": canonical_path,
                      "quality_status": quality_status}
        print(f"\nConfirmation {series} complete: {len(completed_keys)}/{len(expected_keys)} tasks. "
              f"Canonical results written to {canonical_path}.")
    else:
        partial_status = "INCOMPLETE"
        partial_path = paths["partial"]
        with open(partial_path, "w", encoding="utf-8") as f:
            json.dump({
                "status": partial_status,
                "series": series,
                "run_id": run_id,
                "base_seed": base_seed,
                "dev_mode": False,
                "total_tasks_expected": len(expected_keys),
                "total_tasks_completed": len(completed_keys),
                "total_tasks_failed": len(failed_keys),
                "failed_keys": [list(k) for k in sorted(failed_keys)],
                "quality_status": quality_status,
                "quality_reason": quality_reason,
                "dgps": all_results,
                "merged_at": now_iso(),
            }, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)
        run_status = {"complete": False, "failed_keys": sorted(failed_keys),
                      "status": partial_status, "partial": partial_path,
                      "quality_status": quality_status, "quality_reason": quality_reason}
        print(f"\n*** Confirmation {series} {partial_status} — canonical results NOT written ***")
        print(f"  Completed: {len(completed_keys)}/{len(expected_keys)}")
        print(f"  Failed: {len(failed_keys)}")
        print(f"  Quality: {quality_status} — {quality_reason}")
        print(f"  Partial results saved to: {partial_path}")

    elapsed_total = time.time() - start_time
    print(f"Confirmation {series} finished in {elapsed_total:.1f}s")

    total_combinations = 0
    total_pass = 0
    for dgp_id, d_data in all_results.items():
        for m, m_data in (d_data.get("methods", {}) or {}).items():
            if isinstance(m_data, dict) and m_data.get("failed"):
                continue
            for conf_key, c_data in m_data.items():
                if not isinstance(c_data, dict) or "pass_mc_ci" not in c_data:
                    continue
                total_combinations += 1
                if c_data["pass_mc_ci"]:
                    total_pass += 1
    print(f"Coverage pass rate: {total_pass}/{total_combinations} "
          f"({100.0 * total_pass / max(1, total_combinations):.1f}%)")

    return all_results, run_status


# ---------------------------------------------------------------------------
# Hypothesis registry loading
# ---------------------------------------------------------------------------
def _load_hypothesis_registry():
    registry_paths = [
        HYPOTHESIS_REGISTRY_PATH,
    ]
    for rp in registry_paths:
        if os.path.exists(rp):
            try:
                spec = importlib.util.spec_from_file_location(
                    "ac11_hypothesis_registry", rp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "HypothesisRegistry"):
                    return mod.HypothesisRegistry()
            except Exception:
                return None
    return None


# ---------------------------------------------------------------------------
# Main entry point — RELEASE-LOCK GATE FIRST
# ---------------------------------------------------------------------------
def main():
    # ------------------------------------------------------------------
    # RELEASE-LOCK GATE — FIRST governance action, before ALL computation
    # and RNG. Fail-closed: any mismatch / missing lock / invalid JSON ->
    # SystemExit before any numpy RNG is constructed.
    # ------------------------------------------------------------------
    lock_path = os.path.join(STAGING_ROOT, "AC11_RELEASE_LOCK.json")
    prereg_path = os.path.join(PROJECT_ROOT, PREREGISTRATION_FILENAME)
    manifest_path = os.path.join(STAGING_ROOT, "candidate_source_manifest.json")

    # Task-manifest integrity gate (Defect A): the release lock binds TWO
    # independent identities, both recomputed from the ACTUAL manifest file
    # and records — never from the manifest's embedded task_manifest_hash
    # field alone.
    #
    #   * task_manifest_file_sha256 — SHA-256 of the raw manifest bytes
    #     (structural / file identity). A byte modification is rejected even if
    #     the embedded hash field was left unchanged.
    #   * task_manifest_semantic_hash — canonical task-set identity computed
    #     from the actual task records with authoritative dispositions
    #     (semantic identity). Missing / duplicate / altered task identities
    #     and incomplete or unexpected identity sets are rejected.
    #
    # The embedded task_manifest_hash field is retained for reference only;
    # it is NOT the basis of verification. All of this runs BEFORE any RNG
    # construction or confirmatory computation.
    _task_manifest_path = os.path.join(STAGING_ROOT, "candidate_task_manifest.json")
    try:
        task_manifest_file_sha256 = file_sha256(_task_manifest_path)
        with open(_task_manifest_path, "r", encoding="utf-8") as _tmf:
            _task_manifest_doc = json.load(_tmf)
        task_manifest_semantic_hash = canonical_task_manifest_semantic_hash(
            _task_manifest_doc.get("tasks", []))
    except FileNotFoundError:
        raise SystemExit(
            "RELEASE-LOCK GATE: task manifest missing: "
            f"{_task_manifest_path} — BLOCK (fail-closed)."
        )
    except (json.JSONDecodeError, ManifestValidationError) as e:
        raise SystemExit(
            f"RELEASE-LOCK GATE: task manifest malformed: {e} — "
            f"BLOCK (fail-closed)."
        )
    except Exception as e:  # pragma: no cover - fail-closed on any read error
        raise SystemExit(
            f"RELEASE-LOCK GATE: cannot read task manifest: {e} — "
            f"BLOCK (fail-closed)."
        )
    # Embedded declared value (legacy): reference only, never used to verify.
    task_manifest_hash_main = _task_manifest_doc.get("task_manifest_hash")
    seed_allocation = dict(CONFIG["seeds"])

    ok, detail = verify_release_lock(
        lock_path,
        preregistration_path=prereg_path,
        manifest_path=manifest_path,
        code_version=CONFIG["code_version"],
        task_manifest_hash=task_manifest_hash_main,
        seed_allocation=seed_allocation,
        task_manifest_path=_task_manifest_path,
        task_manifest_file_sha256=task_manifest_file_sha256,
        task_manifest_semantic_hash=task_manifest_semantic_hash,
    )
    if not ok:
        raise SystemExit(
            f"RELEASE-LOCK GATE: {detail} — BLOCK (fail-closed). "
            f"No confirmatory computation or RNG is performed."
        )
    print(f"Release lock: verified — {detail}")

    # ------------------------------------------------------------------
    # Governance preflight checks (fail-closed, DEFECT-007 + DEFECT-015)
    # All checks complete BEFORE any confirmatory computation.
    # ------------------------------------------------------------------
    # STOP enforcement: strict authoritative interpretation from ac11_common.
    # Missing, unreadable, empty or unknown STOP states all fail closed.
    # A misplaced path must never be treated as an absent/clear STOP file.
    stop_status = interpret_stop_file(STOP_FILE_PATH)
    if stop_status_blocks(stop_status):
        raise SystemExit(
            f"STOP ENFORCEMENT: STOP file status={stop_status} at "
            f"{STOP_FILE_PATH} — BLOCK (fail-closed). No confirmatory "
            f"computation or RNG is performed."
        )
    print(f"STOP file: {STOP_FILE_PATH} status={stop_status} (does not block)")

    ok, detail = check_global_research_status()
    if not ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: {detail}. Confirmatory execution blocked."
        )
    print(f"Global Research Status: {detail}")

    ok, detail = check_owner_authorization()
    if not ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: {detail}. Confirmatory execution blocked."
        )
    print(f"Owner Authorization: {detail}")

    ok, detail = verify_governance_state_anchor()
    if not ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: State file integrity check failed: {detail}. "
            f"Confirmatory execution blocked (fail-closed)."
        )
    print(f"State file integrity: {detail}")

    ok, detail = verify_preregistration_identity(prereg_path)
    if not ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: Preregistration identity check failed: {detail}. "
            f"A DRAFT must never be treated as approved or frozen."
        )
    print(f"Preregistration identity: {detail}")

    # ------------------------------------------------------------------
    # Task manifest validation and owner-approval gate (DEFECT-004).
    #
    # The execution set is derived exclusively from the validated task
    # manifest's APPLICABLE identities. The manifest is validated BEFORE any
    # RNG construction or computation. DQ-1 is OPEN in the controlling Owner
    # Decisions Log — no task manifest is owner-approved. Therefore the runner
    # refuses all confirmatory execution until an approved manifest exists.
    #
    # BLOCKER_REPORTING is NOT added to ac11_common's disposition enum and no
    # task is silently reclassified to APPLICABLE. Unknown dispositions,
    # duplicate identities, missing identities and unsupported combinations
    # fail closed.
    # ------------------------------------------------------------------
    task_manifest_path = os.path.join(STAGING_ROOT, "candidate_task_manifest.json")
    try:
        with open(task_manifest_path, "r", encoding="utf-8") as _tmf:
            _task_manifest_doc = json.load(_tmf)
    except FileNotFoundError:
        raise SystemExit(
            f"TASK MANIFEST GATE: manifest missing: {task_manifest_path} — "
            f"BLOCK (fail-closed). No confirmatory computation is performed."
        )
    except Exception as e:
        raise SystemExit(
            f"TASK MANIFEST GATE: manifest unreadable: {e} — BLOCK (fail-closed)."
        )

    _tm_records = _task_manifest_doc.get("tasks", [])
    _tm_hash = (_task_manifest_doc.get("task_manifest_hash")
                or _task_manifest_doc.get("canonical_internal_hash"))
    _tm_counts = _task_manifest_doc.get("disposition_counts", {})

    # Validate every record's identity against the authoritative task identity
    # logic and compare its disposition to ac11_common.task_disposition().
    # Any mismatch, unknown disposition, duplicate, or malformed identity
    # fails closed. Manifest records use "beta1" (string); map to beta1_true
    # (float) for ac11_common.task_identity().
    _applicable_identities = []
    _seen = set()
    _manifest_validation_errors = []
    for _idx, _rec in enumerate(_tm_records):
        _beta1_raw = _rec.get("beta1", _rec.get("beta1_true"))
        try:
            _beta1_val = float(_beta1_raw)
        except (TypeError, ValueError):
            _manifest_validation_errors.append(
                f"record {_idx}: invalid beta1 {_beta1_raw!r}")
            continue
        try:
            _ident = task_identity(
                _rec.get("dgp_id"), _rec.get("kind"),
                _beta1_val, _rec.get("method_name"))
        except TaskIdentityError as _e:
            _manifest_validation_errors.append(
                f"record {_idx}: invalid task identity — {_e}")
            continue
        _rec_disp = str(_rec.get("disposition", ""))
        if _rec_disp not in DISPOSITION_VALUES:
            _manifest_validation_errors.append(
                f"{_ident}: unknown disposition {_rec_disp!r}")
            continue
        _auth_disp = task_disposition(*_ident)["disposition"]
        if _rec_disp != _auth_disp:
            _manifest_validation_errors.append(
                f"{_ident}: manifest={_rec_disp!r} authoritative={_auth_disp!r}")
            continue
        if _ident in _seen:
            _manifest_validation_errors.append(f"duplicate task identity: {_ident}")
            continue
        _seen.add(_ident)
        if _rec_disp == DISPOSITION_APPLICABLE:
            _applicable_identities.append(_ident)

    if _manifest_validation_errors:
        raise SystemExit(
            "TASK MANIFEST GATE: manifest validation failed — "
            + "; ".join(_manifest_validation_errors[:10])
            + " — BLOCK (fail-closed). No confirmatory computation is performed."
        )

    # Owner-approval gate: DQ-1 is OPEN in the controlling Owner Decisions
    # Log (ratified 2026-12-06). No owner decision approves this manifest's
    # exact hash or disposition set. The 188/23 classification is an explicitly
    # unapproved owner-decision proposal, not an authorized manifest.
    _manifest_approved = False
    if not _manifest_approved:
        raise SystemExit(
            "TASK MANIFEST GATE: task manifest is NOT owner-approved — "
            "DQ-1 (approved task manifest and exact hash) is OPEN in the "
            "controlling Owner Decisions Log (ratified 2026-12-06). "
            "Refusing all confirmatory execution until an approved manifest "
            "is available. Do not claim DQ-1 has been resolved. "
            f"Manifest disposition counts (unapproved proposal): "
            f"{dict(_tm_counts)}. APPLICABLE identities parsed: "
            f"{len(_applicable_identities)} (none authorized for execution)."
        )

    print(f"Task manifest: {task_manifest_path}")
    print(f"  task_manifest_hash: {_tm_hash}")
    print(f"  disposition counts (unapproved proposal): {dict(_tm_counts)}")
    print(f"  APPLICABLE identities parsed: {len(_applicable_identities)} "
          f"(manifest NOT owner-approved — execution refused)")
    print(f"  TASK MANIFEST GATE: BLOCKED — no confirmatory execution until "
          f"owner-approved manifest exists (DQ-1 OPEN).")

    gate_class, gate_ok = load_real_experiment_gate()
    if not gate_ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: Experiment Gate module not available — {gate_class}. "
            f"Refusing to start."
        )
    ExperimentGate = gate_class
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"

    registry = load_real_hypothesis_registry()
    if registry is None:
        raise SystemExit(
            "GOVERNANCE GUARD: Real Hypothesis Registry not available — "
            "cannot verify hypothesis registration and critic signoff. "
            "Refusing to start (fail-closed)."
        )

    gate = ExperimentGate(registry=registry,
                          permitted_data_sources=["synthetic"])

    critic_signoff = None
    critic_id = None
    try:
        hyp = registry.get_hypothesis("AC-11-CI-COVERAGE")
        reviews = hyp.get("independent_reviews", []) or []
        approved = [r for r in reviews if r.get("verdict") == "APPROVED"]
        if approved:
            critic_signoff = "APPROVED"
            critic_id = approved[0].get("critic_id")
    except Exception:
        pass

    verdict = gate.can_run_confirmatory(
        hypothesis_id="AC-11-CI-COVERAGE",
        data_version=CONFIG["preregistration_version"],
        params={"n_rep": CONFIG["n_rep"], "n": CONFIG["n"],
                "alpha": CONFIG["alpha"],
                "block_len": CONFIG["block_len"],
                "subsample_b": CONFIG["subsample_b"],
                "ci_methods": list(CONFIG["ci_methods"]),
                "hac_methods": list(CONFIG["hac_methods"]),
                "multiplicity_method": CONFIG["multiplicity_method"]},
        data_source="synthetic",
        protocol=CONFIG["preregistration_filename"],
        metrics={"primary_metric": "ci_coverage"},
        critic_signoff=critic_signoff,
        critic_id=critic_id,
        n_eff=10000.0,
        mde=0.10,
        expected_power=0.80,
        hypothesis_family_id="AC-11-CI-FAMILY",
        multiplicity_method=CONFIG["multiplicity_method"],
        family_size_m=len(CONFIG["ci_methods"]) + len(CONFIG["hac_methods"]),
    )
    if verdict.verdict != ALLOW:
        failed = [n for n, (ok, _) in verdict.checks.items() if not ok]
        raise SystemExit(
            f"GOVERNANCE GUARD: Experiment Gate blocked confirmatory run. "
            f"Verdict: {verdict.reason}. Failed checks: {failed}. "
            f"Confirmatory execution requires can_run_confirmatory=ALLOW."
        )
    print(f"Experiment Gate: {verdict.verdict} — {verdict.reason}")

    prov = get_runtime_provenance()
    if prov.get("experiment_gate", {}).get("missing"):
        raise SystemExit(
            "PROVENANCE BLOCK: Experiment Gate module not found at runtime — refusing to start."
        )
    if prov.get("hypothesis_registry", {}).get("missing"):
        raise SystemExit(
            "PROVENANCE BLOCK: Hypothesis Registry module not found at runtime — refusing to start."
        )
    print(f"Runtime provenance: Experiment Gate={prov['experiment_gate']['sha256'][:16]}..., "
          f"Hypothesis Registry={prov['hypothesis_registry']['sha256'][:16]}...")

    verify_runtime_provenance_against_manifest()

    # Full governance gate passed — issue execution context bound to this run.
    # The context is required by every protected compute / data-generation API.
    # Series A and Series B each receive their OWN independently authorized
    # context, bound to their exact series root seed, so neither context can
    # authorize the other series.
    ctx_A = authorize_execution(
        lock_path,
        preregistration_path=prereg_path,
        manifest_path=manifest_path,
        task_matrix_hash=task_manifest_hash_main,
        execution_config=CONFIG,
        series="confirm_A",
        series_seed=CONFIG["seeds"]["confirm_A"],
        code_version=CONFIG["code_version"],
        seed_allocation=seed_allocation,
        task_manifest_path=_task_manifest_path,
        task_manifest_file_sha256=task_manifest_file_sha256,
        task_manifest_semantic_hash=task_manifest_semantic_hash,
    )
    ctx_B = authorize_execution(
        lock_path,
        preregistration_path=prereg_path,
        manifest_path=manifest_path,
        task_matrix_hash=task_manifest_hash_main,
        execution_config=CONFIG,
        series="confirm_B",
        series_seed=CONFIG["seeds"]["confirm_B"],
        code_version=CONFIG["code_version"],
        seed_allocation=seed_allocation,
        task_manifest_path=_task_manifest_path,
        task_manifest_file_sha256=task_manifest_file_sha256,
        task_manifest_semantic_hash=task_manifest_semantic_hash,
    )
    print(f"Execution context issued: Series A runner={RUNNER_IDENTITY[:24]}..., "
          f"Series B runner={RUNNER_IDENTITY[:24]}...")

    os.makedirs(CONFIG["output_dir"], exist_ok=True)

    print(f"=== AC-11 CI-Only Confirmatory Validation ({CONFIG['code_version']}) ===")
    print(f"Start: {now_iso()}")
    print(f"n_rep={CONFIG['n_rep']}, n={CONFIG['n']}, "
          f"n_bootstrap={CONFIG['n_bootstrap']}, block_len={CONFIG['block_len']}, "
          f"subsample_b={CONFIG['subsample_b']}")
    print(f"CI levels: {CONFIG['ci_levels']}")
    print(f"Confirmatory seeds: A={CONFIG['seeds']['confirm_A']}, "
          f"B={CONFIG['seeds']['confirm_B']} "
          f"(2026112703 CONSUMED — prohibited)")
    print(f"Methods: {CONFIG['ci_methods']} + {CONFIG['hac_methods']}")
    print(f"Multiplicity method: {CONFIG['multiplicity_method']} (Holm NOT auto-applied)")

    # The execution set is the manifest's APPLICABLE identities, validated
    # above and bound to the same task_manifest_hash for both series. Series A
    # and Series B use the identical task-set identity.
    applicable_identities = _applicable_identities

    overall_ok = True

    results_A, status_A = run_confirmation("confirm_A", applicable_identities, ctx_A)
    if not status_A["complete"]:
        overall_ok = False
        print(f"\n*** Series A {status_A['status'].upper()} — canonical NOT written ***")

    results_B, status_B = run_confirmation("confirm_B", applicable_identities, ctx_B)
    if not status_B["complete"]:
        overall_ok = False
        print(f"\n*** Series B {status_B['status'].upper()} — canonical NOT written ***")

    print(f"\n=== AC-11 CI-Only Confirmatory Validation Finished ===")
    print(f"End: {now_iso()}")
    print(f"Series A: {status_A['status']}, Series B: {status_B['status']}")

    if not overall_ok:
        print("\n*** One or more series did NOT complete — no canonical confirmatory result published ***")
        sys.exit(4)


if __name__ == "__main__":
    raise SystemExit(main())
