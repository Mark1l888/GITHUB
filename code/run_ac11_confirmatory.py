"""
AC-11 CI-only Confirmatory Validation Runner (v1.4.1-rc4).

Computes empirical CI coverage using STUDENTIZED bootstrap-t CI
(per v1.4.0-AC11 preregistration DRAFT) on size-valid DGPs with constant β₁.

Two independent confirmation series:
  Confirmatory A: seed 555774268 (NEW, fresh, per AC11_FINAL_SEED_ALLOCATION.md)
  Confirmatory B: seed 2026112704 (RESERVED, UNUSED)
  Seed 2026112703: CONSUMED, prohibited for reuse.

Uses existing DGP specifications from dgp_ac.py (deterministic data generation
with new independent seeds). Does NOT modify original Validation A/B results.
Saves CI coverage results separately per validation series.

CI construction (v1.1.1-AC11):
  - Bootstrap / wild-bootstrap / block-wild: Studentized bootstrap-t CI
  - Subsampling: Studentized subsampling CI with b = floor(n^(1/3)) = 6
  - HAC: Analytical β̂ ± crit × se_HAC (verification)

Output: ci_coverage_confirmatory_A.json, ci_coverage_confirmatory_B.json
Each: {dgp_id: {method: {conf_level: {covered, valid, coverage, nominal,
    mc_ci_lo, mc_ci_hi, pass_mc_ci, true_beta}}}}
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
import hashlib
from datetime import datetime, timezone

import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(STAGING_ROOT)

# Original 20261125 workspace (source of DGP specs only)
AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"

# sys.path order: STAGING CODE_DIR takes precedence over AC2025_CODE so that
# staging sources are never unexpectedly shadowed by the original workspace
# (ND-P1-4 / D-11). CODE_DIR is FORCED to position 0 even when it is already
# present on sys.path (e.g. when the script is launched from the code dir):
# relying on `if CODE_DIR not in sys.path` left AC2025_CODE at position 0 and
# caused dgp_ac to be imported from the stale 20261125 workspace while the
# provenance manifest pinned the staging copy (RC4 provenance defect).
if AC2025_CODE not in sys.path:
    sys.path.insert(0, AC2025_CODE)
# Remove any existing CODE_DIR entry (by absolute path) then force it FIRST.
sys.path[:] = [p for p in sys.path if os.path.abspath(p) != CODE_DIR]
sys.path.insert(0, CODE_DIR)

import ac11_runner_common  # noqa: E402
from ac11_runner_common import (  # noqa: E402
    task_identity, task_key_str, parse_beta1_from_method_key, make_run_id,
    output_paths_for_series, publish_current_link, atomic_save_json,
    quality_validate_results, canonical_allowed, now_iso, enforce_stop,
    hybrid_root, gate_path, stop_path, _code_dir, _project_root,
    # Governance (fail-closed, read-only): Research Status, STOP, owner
    # authorization, preregistration identity, Experiment Gate / Registry
    # loading, and runtime provenance vs the pinned manifest.
    check_global_research_status, check_owner_authorization,
    verify_governance_state_anchor, verify_preregistration_identity,
    load_real_experiment_gate, load_real_hypothesis_registry,
    get_runtime_provenance, verify_runtime_provenance_against_manifest,
    verify_release_lock, build_full_compute_list,
    # Diagnostic-only seed allocation (fail-closed): load validated
    # allocation, return seed for diagnostic-only execution.
    block_diagnostic_no_allocation, load_diagnostic_allocation,
    diagnostic_allocation_path,
    PREREGISTRATION_FILENAME, RELEASE_LOCK_FILENAME,
)
import dgp_ac  # noqa: E402
import stats_ac_ci  # noqa: E402  (staging CI functions, v1.1.1-AC11 procedures)
import stats_ac  # noqa: E402  (original HAC, unchanged)
from run_ac11_confirmatory_parallel import (  # noqa: E402
    validate_resume_compatibility,
    source_content_hash_manifest,
    source_content_hash_preregistration,
)

# ---------------------------------------------------------------------------
# Experiment Gate integration (DEFECT-007)
# Governance self-enforcement: can_run_confirmatory must be ALLOW before
# any confirmatory computation. No critic signoff / registry / approved
# protocol => BLOCK. Execution halts before any computation starts.
# The gate module is loaded by file path (bypassing the research_platform
# package __init__ which has a broken relative import) with fallback to
# package import.
# ---------------------------------------------------------------------------
import importlib.util

# Canonical Experiment Gate path via unified HYBRID root (same path used by
# ac11_runner_common loaders, provenance and manifest verification — never a
# hardcoded number of ".." transitions).
_GATE_MODULE_PATH = gate_path()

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
    try:
        from research_platform.experiment_engine.experiment_gate import (
            ExperimentGate, ALLOW, BLOCK, GateVerdict,
        )
        _HAS_EXPERIMENT_GATE = True
    except ImportError:
        ExperimentGate = None
        ALLOW = "ALLOW"
        BLOCK = "BLOCK"
        GateVerdict = None
        _HAS_EXPERIMENT_GATE = False

# ---------------------------------------------------------------------------
# Configuration (v1.1.1-AC11 preregistration)
# ---------------------------------------------------------------------------
CONFIG = {
    "phase": "AC-11 CI-only confirmatory validation (v1.4.1-rc3)",
    "n_rep": 10000,
    "n": 300,
    "alpha": 0.05,
    "n_bootstrap": 2000,
    "block_len": 11,          # block/bootstrap & block-wild (per v1.1.0-FIXED §3)
    "subsample_b": 6,         # b=floor(300^(1/3))=6 per v1.4.0-AC11 §2 element 8
    "ci_levels": [0.90, 0.95, 0.99],
    "batch_size": 10,         # Reduced from 25 for memory efficiency (Mammen distribution creates large arrays)
    "seeds": {
        "confirm_A": 555774268,
        "confirm_B": 2026112704,
    },
    # Studentized CI methods (v1.4.0-AC11 §2 element 6)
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
    # HAC methods for verification
    "hac_methods": ["hac_fixed_lag", "hac_andrews", "hac_prewhiten"],
    # Output directory
    "output_dir": os.path.join(STAGING_ROOT, "results"),
    # Execution mode: "confirmatory" (default) or "diagnostic" (Variant A).
    # Diagnostic-only produces per-cell covered/total, exact Clopper–Pearson
    # intervals and MC band screening flags — no PASS, no validity claim.
    "execution_mode": "confirmatory",
    "code_version": "v1.4.1-rc4",
    "schema_version": "v1.4.1-rc4",
    # Preregistration identity (v1.4.0-AC11 frozen governance anchor, SHA F79AFAF6…)
    # The RC4 draft (v1.4.1-RC3-DRAFT) is bound to RC4 code via AC11_RELEASE_LOCK.json,
    # verified fail-closed by ac11_runner_common.verify_release_lock.
    "preregistration_version": "v1.4.0-AC11",
    "preregistration_filename": "AC11_PREREGISTRATION_V1_4_0_AC11.md",
    "preregistration_sha256": "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E",
    # RC4 release-lock / protocol identity (bound via AC11_RELEASE_LOCK.json).
    # The DRAFT is NOT the governance anchor for confirmatory; v1.4.0-AC11 remains
    # the frozen, pinned preregistration. The lock binds the RC4 draft + source
    # manifest + code/protocol versions + task manifest hash + seed allocation.
    "release_lock_filename": "AC11_RELEASE_LOCK.json",
    "release_lock_version": "v1.4.1-rc4",
    "protocol_version": "v1.4.1-RC4-DRAFT",
    "rc4_draft_filename": "AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md",
    # Multiplicity: Holm is NOT automatically applied to CI-coverage family
    # (see AC11_MULTIPLE_TESTING_POLICY.md). "none" = no automatic adjustment.
    # The confirmatory Experiment Gate requires 'holm' or 'bh'; passing "none"
    # therefore BLOCKS confirmatory until a multiplicity policy is approved.
    "multiplicity_method": "none",
    # Diagnostic-only (Variant A) execution mode. Variant B (claim-bearing) is
    # NOT available until δ, family F and family-wise inference are approved.
    "diagnostic_confidence_level": 0.95,
}


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def save_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def mc_ci_coverage(nominal, n_rep, confidence=0.95):
    """Monte Carlo CI around nominal coverage rate.

    Uses the preregistration-fixed n_rep=10,000 as the denominator
    (preregistration v1.3.0-AC11 §2 elements 11-12), NOT the effective
    number of valid replications (DEFECT-005).
    """
    z = 1.96
    se = math.sqrt(nominal * (1.0 - nominal) / max(n_rep, 1))
    return nominal - z * se, nominal + z * se, se


def coverage_pass(coverage, nominal, n_rep):
    """Check if empirical coverage is within MC CI of nominal.

    n_rep is the preregistration-fixed number of replications (10,000),
    not n_valid (DEFECT-005).
    """
    mc_lo, mc_hi, _ = mc_ci_coverage(nominal, n_rep)
    return mc_lo <= coverage <= mc_hi, mc_lo, mc_hi


def derive_dgp_seed(base_seed, tag):
    """Derive per-DGP seed deterministically from base seed (per dgp_ac.py convention)."""
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)


# ---------------------------------------------------------------------------
# DGP registry with tags for seed derivation
# ---------------------------------------------------------------------------
# Tag mapping: AC-N1→1 … AC-N12→12, AC-P1→13 … AC-P10→22
DGP_TAGS = {
    "AC-N1": 1, "AC-N2": 2, "AC-N3": 3, "AC-N4": 4, "AC-N5": 5,
    "AC-N6": 6, "AC-N7": 7, "AC-N8": 8, "AC-N9": 9, "AC-N10": 10,
    "AC-N11": 11, "AC-N12": 12,
    "AC-P1": 13, "AC-P2": 14, "AC-P3": 15, "AC-P4": 16, "AC-P5": 17,
    "AC-P6": 18, "AC-P7": 19, "AC-P8": 20, "AC-P9": 21, "AC-P10": 22,
}

# Method tags for independent per-computation seed derivation.
# Each (series, DGP, method) computation gets its own bootstrap RNG seed
# to avoid seed reuse across methods (methodological weakness in v1.1.1-AC11).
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


def comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0):
    """Derive an independent bootstrap seed per (series, DGP, method, beta1) computation.

    Avoids the v1.1.1-AC11 weakness where all methods shared the same series
    seed, causing correlated bootstrap random numbers across method×DGP cells.
    beta1_true is included so positive-control variants with different effect
    sizes (0.10 / 0.20 / 0.40) get distinct bootstrap streams.

    Formula: (series_seed × 1000003 + dtag × 1000 + mtag + btag) mod (2^31 − 1)
    where btag = int(round(beta1_true × 1000)) (0.0→0, 0.10→100, 0.20→200, 0.40→400).
    """
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    btag = int(round(float(beta1_true) * 1000))
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag + btag) % (2**31 - 1)

# Size-valid CI methods per DGP (from v1.1.0-FIXED Validation A/B per-DGP files,
# D-5 Option B capability matrix). These determine which methods are eligible
# for CI coverage computation on each DGP.
# Same for both validation series (size validity is a DGP×method property).
DGP_SIZE_VALID_CI = {
    # (dgp_id, kind, beta1_true): [list of size-valid CI method names]
    # Negative controls (beta1=0)
    ("AC-N1", "negative", 0.0): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N2", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-N3", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-N4", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N5", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N6", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "hac_prewhiten",
    ],
    ("AC-N7", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-N8", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N9", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N10", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-N11", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews", "hac_prewhiten",
    ],
    # AC-N12 and AC-P10: ALL METHODS SIZE_INVALID per preregistration
    # v1.3.0-AC11 §5.3 and §4. "No CI coverage is computed for AC-N12/AC-P10."
    # These DGPs are documented blockers (Blocker 2) — coverage is NOT computed.
    # Entries intentionally omitted from DGP_SIZE_VALID_CI.
    # Positive controls (inherit size-validity from corresponding null DGP)
    ("AC-P1", "positive", 0.10): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P1", "positive", 0.20): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P1", "positive", 0.40): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P2", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P2", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P2", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P4", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P4", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P4", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    # AC-P6 maps to null DGP AC-N8 (heavy-tailed). AC-N8's size-valid list
    # does NOT include subsampling_studentized, so the positive control AC-P6
    # must NOT inherit it either. Eligible methods == AC-N8 size-valid set.
    ("AC-P6", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P6", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P6", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P8", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P8", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    ("AC-P8", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
        "hac_prewhiten",
    ],
    # AC-P9: regime-switching, descriptive only — NOT in coverage acceptance
    # AC-P10: ALL METHODS SIZE_INVALID per preregistration v1.3.0-AC11 §5.3
    # (maps to AC-N12). Coverage is NOT computed — documented blocker.
}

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
# CI coverage computation for a single DGP × method
# ---------------------------------------------------------------------------

def compute_ci_coverage_for_dgp_method(y, X, beta1_true, method_name, cfg):
    """Compute CI coverage for one DGP × method combination using v1.1.1-AC11 procedures.

    Returns dict with per-conf-level coverage results.
    """
    n_rep = cfg["n_rep"]
    n_boot = cfg["n_bootstrap"]
    block_len = cfg["block_len"]
    subsample_b = cfg["subsample_b"]
    batch_size = cfg["batch_size"]
    ci_levels = cfg["ci_levels"]

    results = {}

    # ---- HAC methods (analytical CI) ----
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

    # ---- Studentized bootstrap / wild-bootstrap / subsampling ----
    elif method_name == "block_bootstrap_studentized":
        out = stats_ac_ci.block_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]), batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len)

    elif method_name == "stationary_bootstrap_studentized":
        p = 1.0 / block_len
        out = stats_ac_ci.stationary_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            p=p, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]), batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, p=p)

    elif method_name == "wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]), distribution="rademacher",
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="rademacher")

    elif method_name == "wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]), distribution="mammen",
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="mammen")

    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]), distribution="rademacher",
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="rademacher",
                                ar_coeff=out.get("ar_coeff"))

    elif method_name == "dependent_wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]), distribution="mammen",
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="mammen",
                                ar_coeff=out.get("ar_coeff"))

    elif method_name == "block_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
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
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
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
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]), batch_size=batch_size)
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


def _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                            method_name, **extra):
    """Fill results dict from bootstrap-t CI output."""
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


# ---------------------------------------------------------------------------
# Data generation for confirmatory validation
# ---------------------------------------------------------------------------

def generate_confirmatory_data(dgp_id, kind, beta1_true, base_seed):
    """Generate (y, X) for confirmatory validation using new independent seed."""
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
            return None, None, None, dgp_seed  # AC-P9: descriptive only, skip
        else:
            kwargs["beta1"] = beta1_true
            y, X = func(n, n_rep, seed=dgp_seed, **kwargs)
            return y, X, float(beta1_true), dgp_seed


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_confirmation(series, size_valid_map, all_methods):
    """Run CI coverage computation for one confirmation series.

    Canonical output is written ONLY when every expected task completed
    successfully AND quality validation passes (D-2, D-10). Tasks that raise
    are recorded as failed and do NOT produce canonical output; partial results
    go to a separate *_PARTIAL_*.json file with an explicit status.

    Returns (all_results, run_status) where run_status is a dict with
    "complete", "failed_keys", "status" ("PASS"/"INCOMPLETE"/"BLOCKED").
    """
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
    compute_list = []

    # Stable resume checkpoint per series (D-3).
    checkpoint_path = paths["resume_checkpoint"]

    # Build compute list from size_valid_map using canonical task identity.
    for (dgp_id, kind, beta1_true), methods in size_valid_map.items():
        # Skip AC-P9 (descriptive only)
        if dgp_id == "AC-P9":
            continue
        for m in methods:
            if m in CONFIG["ci_methods"] or m in CONFIG["hac_methods"]:
                compute_list.append(task_identity(dgp_id, kind, beta1_true, m))

    expected_keys = set(compute_list)

    # ND-P1-2 FIX: provenance envelope fields computed once, fail-closed.
    source_hash = source_content_hash_manifest()
    prereg_hash = source_content_hash_preregistration()
    task_manifest_hash = hashlib.sha256(
        json.dumps(sorted([task_key_str(k) for k in expected_keys]),
                   sort_keys=True).encode("utf-8")).hexdigest()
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

    # --- Resume support: fail-closed validation (D-5) ---
    completed_keys = set()
    if os.path.exists(checkpoint_path):
        try:
            checkpoint_data = load_json(checkpoint_path)
            validate_resume_compatibility(
                checkpoint_data, CONFIG, CONFIG["seeds"][series], series,
                current_exec_mode="confirmatory",
                current_series_seed=base_seed,
                current_task_manifest_hash=task_manifest_hash,
                context=f"confirmatory {series} resume",
                source_content_hash_manifest=source_content_hash_manifest,
                source_content_hash_preregistration=source_content_hash_preregistration,
            )
            # Defect 1 (resume): real comparison of computed preregistration
            # SHA-256 vs the pinned approved value, fail-closed.
            prereg_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                PREREGISTRATION_FILENAME)
            ok, detail = verify_preregistration_identity(prereg_path)
            if not ok:
                raise ValueError(
                    f"confirmatory {series} resume: preregistration identity "
                    f"check failed: {detail} — REJECT (fail-closed).")
            stored_dgps = checkpoint_data.get("dgps", checkpoint_data)
            all_results = stored_dgps
            # Reconstruct completed keys using the FULL task identity. beta1_true
            # is read from each method key ('method::beta1=X'), never from a
            # single DGP-level value (D-4: order-independent metadata).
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
        # Skip already-completed computations (resume)
        if task_key in completed_keys:
            print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
                  f"SKIP (already completed, resume)")
            continue

        t0 = time.time()

        # Generate data
        y, X, beta1_true_final, dgp_seed = generate_confirmatory_data(
            dgp_id, kind, beta1_true, base_seed)

        if y is None:
            print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
                  f"SKIP (AC-P9 descriptive)")
            completed_keys.add(task_key)
            continue

        # Per-computation cfg with independent seed
        cfg_iter = dict(cfg)
        cfg_iter["dgp_id"] = dgp_id
        cfg_iter["method_name"] = method
        cfg_iter["beta1_true"] = beta1_true_final

        # Store DGP-level info once (order-independent: no single beta1_true
        # at DGP level — beta1_true lives per method entry, D-4).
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
                y, X, beta1_true_final, method, cfg_iter)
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

        # ND-01: key methods by (method, beta1_true) so positive-control
        # variants with the same (dgp_id, method) but different beta1_true
        # are all preserved in the canonical output (no silent overwrite).
        d_entry["methods"][f"{method}::beta1={beta1_true}"] = ci_results
        completed_keys.add(task_key)

        status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
        cov_95 = ci_results.get("95%", {}).get("coverage", float("nan"))
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"cov95={cov_95:.4f} ({n_pass}/{n_total} pass) [{elapsed:.1f}s] {status}")

        # ND-P1-2 FIX: write provenance ENVELOPE (not raw all_results) so
        # validate_resume_compatibility can accept this checkpoint on resume.
        # Result payload is stored under "dgps", separate from metadata.
        checkpoint_envelope = {
            "schema_version": schema_version,
            "code_version": CONFIG["code_version"],
            "base_seed": base_seed,
            "series": series,
            "series_seed": base_seed,
            "execution_mode": "confirmatory",
            "source_content_hash": source_hash,
            "prereg_hash": prereg_hash,
            "task_manifest_hash": task_manifest_hash,
            "configuration_hash": configuration_hash,
            "config": cfg,
            "completed_tasks": [list(k) for k in sorted(completed_keys)],
            "dgps": all_results,
        }
        save_json(checkpoint_envelope, checkpoint_path)

        # Free memory
        del y, X, ci_results

    # ---- Quality validation before canonical promotion (D-10) ----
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

    # Canonical output ONLY when complete AND quality PASS (D-2, D-10).
    if canonical_ok:
        canonical_path = paths["canonical"]
        atomic_save_json(all_results, canonical_path)
        link_path = os.path.join(CONFIG["output_dir"],
                                 f"ci_coverage_confirmatory_{series.lower()}_current.json")
        publish_current_link(paths["run_dir"], canonical_path, link_path)
        run_status = {"complete": True, "failed_keys": [], "status": "PASS",
                      "canonical": canonical_path,
                      "quality_status": quality_status}
        print(f"\nConfirmation {series} complete: {len(completed_keys)}/{len(expected_keys)} tasks. "
              f"Canonical results written atomically to {canonical_path}.")
    else:
        partial_status = "INCOMPLETE"
        partial_path = paths["partial"]
        atomic_save_json({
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
        }, partial_path)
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

    # Summary (over computed, non-failed entries)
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


def run_diagnostic(series, size_valid_map, base_seed=None):
    """Run diagnostic-only (Variant A) computation for one series.

    FAIL-CLOSED: the diagnostic base seed is loaded from the owner-approved
    diagnostic seed allocation (05_SEEDS_AND_MANIFESTS/
    AC11_DIAGNOSTIC_SEED_ALLOCATION.json). If the allocation is missing,
    unreadable, invalid or its seed is in the forbidden set, load fails with
    SystemExit BEFORE any data generation. The supplied ``base_seed`` argument
    is deliberately ignored as an authorization source: it must never be a
    confirmatory seed (555774268 / 2026112704), the dev seed (2026112701) or a
    consumed/prohibited seed.

    Produces per-cell covered/total, exact Clopper–Pearson intervals and
    MC band screening flags. There is NO method-level or family-level PASS,
    NO equivalence claim, NO validity claim. Status is
    DIAGNOSTIC_RUN_COMPLETED only when all expected computations complete
    and the diagnostic report is written.

    STATISTICAL_VALIDATION_APPROVED is impossible under Variant A by design.
    """
    allocation = load_diagnostic_allocation()
    diag_seed = int(allocation["seed"])
    print(f"Diagnostic seed allocation: {allocation['allocation_id']} "
          f"(seed={diag_seed}, source={allocation['rng_method']})")
    cfg = dict(CONFIG)
    cfg["execution_mode"] = "diagnostic"

    run_id = make_run_id()
    paths = output_paths_for_series(CONFIG["output_dir"], series, run_id,
                                    dev_mode=False)
    output_dir = paths["run_dir"]
    os.makedirs(output_dir, exist_ok=True)

    compute_list = []
    for (dgp_id, kind, beta1_true), methods in size_valid_map.items():
        # Skip AC-P9 (descriptive only, regime-switching).
        if dgp_id == "AC-P9":
            continue
        for m in methods:
            if m in CONFIG["ci_methods"] or m in CONFIG["hac_methods"]:
                compute_list.append(task_identity(dgp_id, kind, beta1_true, m))

    expected_keys = set(compute_list)
    cp_confidence_level = float(CONFIG["diagnostic_confidence_level"])

    all_results = {}
    completed_keys = set()
    failed_keys = set()

    print(f"\n=== Diagnostic {series} (seed={diag_seed}, Variant A) ===")
    print(f"Diagnostic cells: {len(compute_list)}")
    print(f"Clopper–Pearson confidence level: {cp_confidence_level}")
    print(f"Run ID: {run_id}")
    print(f"Output dir (isolated): {output_dir}")

    start_time = time.time()

    for i, (dgp_id, kind, beta1_true, method) in enumerate(compute_list):
        task_key = (dgp_id, kind, beta1_true, method)

        y, X, beta1_true_final, dgp_seed = generate_confirmatory_data(
            dgp_id, kind, beta1_true, diag_seed)

        if y is None:
            # AC-P9 descriptive — skipped, not a failure.
            completed_keys.add(task_key)
            continue

        cfg_iter = dict(cfg)
        cfg_iter["dgp_id"] = dgp_id
        cfg_iter["method_name"] = method
        cfg_iter["beta1_true"] = beta1_true_final

        try:
            ci_results = compute_ci_coverage_for_dgp_method(
                y, X, beta1_true_final, method, cfg_iter)
        except Exception as e:
            print(f"  ERROR {dgp_id} {method}: {e}")
            failed_keys.add(task_key)
            continue

        # Convert each conf-level cell to Variant A diagnostic schema.
        # Drops pass_mc_ci; adds total, mc_in_band screening flag, exact
        # Clopper–Pearson interval. No PASS, no validity claim.
        diag_cells = {}
        for conf_key, cell in ci_results.items():
            conf_level = float(str(conf_key).strip("%")) / 100.0
            diag_cells[conf_key] = confirmatory_cell_to_diagnostic(
                cell, dgp_id, method, conf_level,
                cp_confidence_level, CONFIG["n_rep"], beta1_true_final)

        if dgp_id not in all_results:
            all_results[dgp_id] = {
                "kind": kind,
                "beta1_true": None,
                "beta1_values": [],
                "n_rep": CONFIG["n_rep"],
                "n": CONFIG["n"],
                "seed": diag_seed,
                "dgp_seeds": {},
                "methods": {},
            }
        d_entry = all_results[dgp_id]
        if beta1_true not in d_entry["beta1_values"]:
            d_entry["beta1_values"].append(beta1_true)
            d_entry["beta1_values"].sort()
        d_entry["dgp_seeds"][str(beta1_true)] = dgp_seed
        d_entry["methods"][f"{method}::beta1={beta1_true}"] = diag_cells
        completed_keys.add(task_key)

        n_cells = len(diag_cells)
        n_in_band = sum(1 for c in diag_cells.values() if c["mc_in_band"])
        cov95 = diag_cells.get("95%", {}).get("coverage", float("nan"))
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"cov95={cov95:.4f} ({n_in_band}/{n_cells} in-band) diagnostic")

    elapsed_total = time.time() - start_time

    # Diagnostic completion: all expected keys computed, no failures.
    complete = (not failed_keys) and expected_keys.issubset(completed_keys)
    status = DIAGNOSTIC_RUN_COMPLETED if complete else "DIAGNOSTIC_INCOMPLETE"

    # Build diagnostic payload (fail-checked: no claim-bearing fields).
    diagnostic_payload = {
        "status": status,
        "series": series,
        "run_id": run_id,
        "execution_mode": "diagnostic",
        "variant": "A",
        "code_version": CONFIG["code_version"],
        "base_seed": diag_seed,
        "seed_allocation_id": allocation["allocation_id"],
        "seed_allocation_sha256": __import__("hashlib").sha256(
            open(diagnostic_allocation_path(), "rb").read()).hexdigest(),
        "cp_confidence_level": cp_confidence_level,
        "n_rep": CONFIG["n_rep"],
        "n": CONFIG["n"],
        "total_tasks_expected": len(expected_keys),
        "total_tasks_completed": len(completed_keys),
        "total_tasks_failed": len(failed_keys),
        "failed_keys": [list(k) for k in sorted(failed_keys)],
        "dgps": all_results,
        "completed_at": now_iso(),
    }

    ok, detail = diagnostic_output_cannot_be_claim_bearing(diagnostic_payload)
    if not ok:
        raise SystemExit(f"DIAGNOSTIC BLOCK: {detail}")

    # Write diagnostic output (canonical name for diagnostic series).
    diagnostic_path = paths["canonical"]
    atomic_save_json(diagnostic_payload, diagnostic_path)
    link_path = os.path.join(CONFIG["output_dir"],
                             f"ci_diagnostic_{series.lower()}_current.json")
    publish_current_link(paths["run_dir"], diagnostic_path, link_path)

    run_status = {
        "complete": complete,
        "failed_keys": sorted(failed_keys),
        "status": status,
        "diagnostic": diagnostic_path,
    }

    print(f"\nDiagnostic {series} finished in {elapsed_total:.1f}s")
    print(f"Diagnostic {series}: {status} — "
          f"{len(completed_keys)}/{len(expected_keys)} tasks.")
    if not complete:
        print(f"  *** Diagnostic {series} INCOMPLETE — failures: {len(failed_keys)} ***")

    return all_results, run_status


def _load_hypothesis_registry():
    """Load the real Hypothesis Registry for Experiment Gate integration.

    Returns a registry object with a get_hypothesis(hypothesis_id) method,
    or None if no real registry is available (gate stays BLOCKED).

    Does NOT create a fake/test registry — returns None when the real
    registry cannot be loaded, preserving fail-closed behavior.
    """
    # Try the research_platform hypothesis registry first.
    registry_paths = [
        os.path.abspath(
            os.path.join(STAGING_ROOT, "..", "..", "..",
                         "research_platform", "hypothesis_registry.py")
        ),
        os.path.abspath(
            os.path.join(STAGING_ROOT, "..", "..", "..",
                         "research_hyp", "registry.py")
        ),
    ]
    for rp in registry_paths:
        if os.path.exists(rp):
            try:
                import importlib.util
                spec = importlib.util.spec_from_file_location(
                    "ac11_hypothesis_registry", rp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "HypothesisRegistry"):
                    return mod.HypothesisRegistry()
            except Exception:
                # Registry present but unloadable — gate stays BLOCKED.
                return None
    return None


def _verify_provenance_against_pinned_manifest():
    """Verify actual source file SHA-256 against the pinned release manifest.

    Compares the real SHA-256 of each actually-imported module against the
    pinned `AC11_SOURCE_MANIFEST_SHA256.json` release manifest. Any mismatch,
    missing file, or missing manifest causes a fail-closed SystemExit.

    Returns the dict of {module_name: actual_sha256} on success.
    """
    manifest_path = os.path.join(STAGING_ROOT,
                                 "AC11_SOURCE_MANIFEST_SHA256.json")
    if not os.path.exists(manifest_path):
        raise SystemExit(
            "PROVENANCE BLOCK: source manifest missing: "
            f"{manifest_path} — refusing to start workers."
        )
    try:
        pinned = load_json(manifest_path)
    except Exception as e:
        raise SystemExit(
            f"PROVENANCE BLOCK: cannot read source manifest: {e}"
        )

    required_modules = [
        "ac11_runner_common",
        "dgp_ac",
        "stats_ac_ci",
        "stats_ac",
        "dev_tasks",
        "run_ac11_confirmatory_parallel",
        "run_ac11_confirmatory",
    ]
    actual = {}
    for mod_name in required_modules:
        mod = sys.modules.get(mod_name)
        if mod is None:
            # Lazily load the module so this entrypoint's provenance check does
            # not depend on a prior external import of a sibling runner
            # (defect 3: no dependence on a pre-imported sibling runner).
            # Fail-closed: if it cannot be loaded, BLOCK.
            try:
                __import__(mod_name)
            except Exception as e:
                raise SystemExit(
                    f"PROVENANCE BLOCK: required module not loadable: {mod_name} ({e})"
                )
            mod = sys.modules.get(mod_name)
            if mod is None:
                raise SystemExit(
                    f"PROVENANCE BLOCK: required module not imported: {mod_name}"
                )
        mod_file = getattr(mod, "__file__", None)
        if mod_file is None or not os.path.exists(mod_file):
            raise SystemExit(
                f"PROVENANCE BLOCK: module {mod_name} has no real file."
            )
        actual_sha = _file_content_hash(mod_file)
        actual[mod_name] = actual_sha
        pinned_key = mod_name
        # Also check against path-based key if present.
        if pinned_key not in pinned:
            # Try path-based key.
            path_key = os.path.abspath(mod_file)
            if path_key in pinned:
                pinned_key = path_key
        if pinned_key in pinned:
            if str(pinned[pinned_key]).lower() != str(actual_sha).lower():
                raise SystemExit(
                    f"PROVENANCE BLOCK: SHA-256 mismatch for {mod_name}: "
                    f"pinned={pinned.get(pinned_key)} actual={actual_sha} "
                    f"— refusing to start workers."
                )
    # Verify the Experiment Gate module too.
    gate_path = _GATE_MODULE_PATH
    if os.path.exists(gate_path):
        gate_sha = _file_content_hash(gate_path)
        gate_key = "experiment_engine/experiment_gate.py"
        if gate_key in pinned:
            if str(pinned[gate_key]).lower() != str(gate_sha).lower():
                raise SystemExit(
                    f"PROVENANCE BLOCK: SHA-256 mismatch for Experiment Gate: "
                    f"pinned={pinned[gate_key]} actual={gate_sha} "
                    f"— refusing to start workers."
                )
        actual[gate_key] = gate_sha
    return actual


def _file_content_hash(fp):
    """SHA-256 of file contents only (path-independent)."""
    h = hashlib.sha256()
    with open(fp, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def main():
    # ------------------------------------------------------------------
    # Governance preflight checks (fail-closed, DEFECT-007 + DEFECT-015)
    # All checks complete BEFORE any confirmatory computation.
    # ------------------------------------------------------------------

    # 1. STOP-file guard (D-12): exact comparison, unreadable -> halt,
    #    never fail-open. Path via unified HYBRID root.
    STOP_FILE = stop_path()
    enforce_stop(STOP_FILE, context="AC-11 serial confirmatory runner")

    # 2. Owner Authorization check (fail-closed)
    #    Mandatory for BOTH diagnostic and confirmatory (read-only; does not
    #    lift PAUSED). Diagnostic is not confirmatory, so it does NOT require
    #    check_global_research_status (kept in the confirmatory branch below).
    ok, detail = check_owner_authorization()
    if not ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: {detail}. Execution blocked (fail-closed)."
        )
    print(f"Owner Authorization: {detail}")

    # 3. Governance state integrity anchor (confirmatory only).
    #    Diagnostic-only does not require the confirmatory state anchor.

    # 5. Preregistration identity check (fail-closed)
    #    Compare actual preregistration SHA-256 against pinned approved SHA.
    #    Path via unified project root (parent of code dir).
    prereg_path = os.path.join(_project_root(), PREREGISTRATION_FILENAME)
    ok, detail = verify_preregistration_identity(prereg_path)
    if not ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: Preregistration identity check failed: {detail}. "
            f"A DRAFT must never be treated as approved or frozen."
        )
    print(f"Preregistration identity: {detail}")

    # 6. Experiment Gate: load authoritative gate and real Hypothesis Registry.
    #    Confirmatory requires can_run_confirmatory=ALLOW (critic APPROVED).
    #    Diagnostic-only (Variant A) requires can_run_diagnostic() ALLOW — no
    #    critic signoff, no claim-bearing permission, no confirmatory power.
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
            "cannot verify hypothesis registration. Refusing to start (fail-closed)."
        )

    gate = ExperimentGate(registry=registry,
                          permitted_data_sources=["synthetic"])

    execution_mode = CONFIG.get("execution_mode", "confirmatory")

    if execution_mode == "diagnostic":
        # Diagnostic-only (Variant A): registered diagnostic protocol, fixed
        # parameters, synthetic source, STOP + Research Status + provenance +
        # release-lock checks already done. No critic signoff, no
        # confirmatory permission. STATISTICAL_VALIDATION_APPROVED impossible.
        diagnostic_params = {
            "n_rep": CONFIG["n_rep"], "n": CONFIG["n"],
            "alpha": CONFIG["alpha"],
            "block_len": CONFIG["block_len"],
            "subsample_b": CONFIG["subsample_b"],
            "ci_methods": list(CONFIG["ci_methods"]),
            "hac_methods": list(CONFIG["hac_methods"]),
            "multiplicity_method": CONFIG["multiplicity_method"],
        }
        d_verdict = gate.can_run_diagnostic(
            hypothesis_id="AC-11-CI-DIAGNOSTIC",
            data_version=CONFIG["preregistration_version"],
            params=diagnostic_params,
            data_source="synthetic",
            protocol=CONFIG["rc4_draft_filename"],
            metrics={"primary_metric": "ci_coverage_diagnostic"},
            n_eff=10000.0,
            mde=0.10,
            expected_power=0.80,
            hypothesis_family_id="AC-11-CI-FAMILY",
            multiplicity_method=CONFIG["multiplicity_method"],
            family_size_m=len(CONFIG["ci_methods"]) + len(CONFIG["hac_methods"]),
        )
        if d_verdict.verdict != ALLOW:
            failed = [n for n, (ok, _) in d_verdict.checks.items() if not ok]
            raise SystemExit(
                f"GOVERNANCE GUARD: Experiment Gate blocked diagnostic run. "
                f"Verdict: {d_verdict.reason}. Failed checks: {failed}. "
                f"Diagnostic-only execution requires can_run_diagnostic=ALLOW."
            )
        print(f"Experiment Gate (diagnostic): {d_verdict.verdict} — {d_verdict.reason}")
    else:
        # Confirmatory: can_run_confirmatory must be ALLOW (critic APPROVED,
        # registered hypothesis, fixed data/params). No weakening of this gate.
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
            # Hypothesis not registered / registry error -> critic stays None
            # and the gate BLOCKs (fail-closed). No fake approval.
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
                f"Confirmatory execution requires can_run_confirmatory=ALLOW "
                f"(critic signoff APPROVED from registry, registered hypothesis, "
                f"fixed data version, fixed params)."
            )
        print(f"Experiment Gate (confirmatory): {verdict.verdict} — {verdict.reason}")

    # 7. Runtime provenance: pin the exact loaded Experiment Gate and Hypothesis Registry
    #    Include them in the source manifest. A required manifest key missing -> BLOCK.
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

    # 8. Provenance: verify actual source SHA-256 against pinned release manifest.
    #    Fail-closed — any mismatch blocks execution before any worker starts.
    verify_runtime_provenance_against_manifest()

    # 9. Release-lock verification (fail-closed).
    #    Executes BEFORE any computation, checkpoint read, worker creation or
    #    output promotion. Binds: preregistration path, source manifest path,
    #    code version, protocol version, task manifest hash and seed allocation.
    #    Uses runtime CONFIG values — no hardcoded expected values that differ
    #    from CONFIG. The frozen v1.4.0-AC11 remains the governance anchor for
    #    confirmatory identity; the RC4 draft + RC3 release lock are verified
    #    here only because the runtime actually verifies them.
    # Project-root paths (parent of code dir) — same relative location for
    # both GITHUB and RC staging layouts.
    lock_path = os.path.join(_project_root(), RELEASE_LOCK_FILENAME)
    rc4_draft_path = os.path.join(_project_root(), CONFIG["rc4_draft_filename"])
    # Source manifest lives in the code dir (0 transitions).
    manifest_path = os.path.join(_code_dir(), "AC11_SOURCE_MANIFEST_SHA256.json")

    # Task manifest hash over the canonical confirmatory compute list (computed
    # here, before run_confirmation, so the lock check precedes all compute).
    size_valid_map = dict(DGP_SIZE_VALID_CI)
    expected_keys_for_lock = set(build_full_compute_list(
        size_valid_map, CONFIG["ci_methods"], CONFIG["hac_methods"]))
    task_manifest_hash_for_lock = hashlib.sha256(
        json.dumps(sorted([task_key_str(k) for k in expected_keys_for_lock]),
                   sort_keys=True).encode("utf-8")).hexdigest()

    # Seed allocation identity from runtime CONFIG (confirmatory seeds only;
    # dev/cal/consumed seeds are part of the recorded allocation for binding).
    seed_allocation_for_lock = {
        "confirm_A": int(CONFIG["seeds"]["confirm_A"]),
        "confirm_B": int(CONFIG["seeds"]["confirm_B"]),
        "consumed_prohibited": [int(x) for x in (2026112703,)],
    }

    lock_ok, lock_detail = verify_release_lock(
        lock_path=lock_path,
        preregistration_path=rc4_draft_path,
        manifest_path=manifest_path,
        code_version=CONFIG["code_version"],
        task_manifest_hash=task_manifest_hash_for_lock,
        seed_allocation=seed_allocation_for_lock,
    )
    if not lock_ok:
        raise SystemExit(
            f"RELEASE-LOCK BLOCK: {lock_detail} — "
            f"refusing to start (fail-closed).")
    print(f"Release lock: {lock_detail}")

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

    # Build size-valid map from DGP_SIZE_VALID_CI
    size_valid_map = dict(DGP_SIZE_VALID_CI)

    execution_mode = CONFIG.get("execution_mode", "confirmatory")

    if execution_mode == "diagnostic":
        # Diagnostic-only (Variant A): load the owner-approved seed allocation
        # (fail-closed if missing/invalid). The allocation seed is used for all
        # diagnostic cells; confirmatory/dev/consumed seeds are never consumed.
        diag_allocation = load_diagnostic_allocation()
        diag_base_seed = int(diag_allocation["seed"])
        print(f"Diagnostic seed allocation: {diag_allocation['allocation_id']} "
              f"(seed={diag_base_seed})")
        # Status: DIAGNOSTIC_RUN_COMPLETED per series when complete.
        # STATISTICAL_VALIDATION_APPROVED is impossible under Variant A.
        overall_ok = True

        results_A, status_A = run_diagnostic("confirm_A", size_valid_map,
                                             diag_base_seed)
        if not status_A["complete"]:
            overall_ok = False
            print(f"\n*** Series A {status_A['status']} — diagnostic report NOT complete ***")

        results_B, status_B = run_diagnostic("confirm_B", size_valid_map,
                                             diag_base_seed)
        if not status_B["complete"]:
            overall_ok = False
            print(f"\n*** Series B {status_B['status']} — diagnostic report NOT complete ***")

        print(f"\n=== AC-11 Diagnostic-Only Validation (Variant A) Finished ===")
        print(f"End: {now_iso()}")
        print(f"Series A: {status_A['status']}, Series B: {status_B['status']}")

        if not overall_ok:
            print("\n*** One or more diagnostic series did NOT complete ***")
            sys.exit(4)
    else:
        # Confirmatory: Global Research Status must be lifted from PAUSED +
        # governance state integrity anchor. These do NOT apply to diagnostic.
        ok, detail = check_global_research_status()
        if not ok:
            raise SystemExit(
                f"GOVERNANCE GUARD: {detail}. Confirmatory execution blocked."
            )
        print(f"Global Research Status: {detail}")

        ok, detail = verify_governance_state_anchor()
        if not ok:
            raise SystemExit(
                f"GOVERNANCE GUARD: State file integrity check failed: {detail}. "
                f"Confirmatory execution blocked (fail-closed)."
            )
        print(f"State file integrity: {detail}")

        # Confirmatory: run_confirmation for both series (unchanged behavior).
        overall_ok = True

        results_A, status_A = run_confirmation("confirm_A", size_valid_map, None)
        if not status_A["complete"]:
            overall_ok = False
            print(f"\n*** Series A {status_A['status'].upper()} — canonical NOT written ***")

        results_B, status_B = run_confirmation("confirm_B", size_valid_map, None)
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
    main()
