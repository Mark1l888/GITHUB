"""
AC-11 CI-only Confirmatory Validation Runner (v1.1.1-AC11).

Computes empirical CI coverage using STUDENTIZED bootstrap-t CI
(per v1.1.1-AC11 preregistration) on size-valid DGPs with constant β₁.

Two independent confirmation series:
  Confirmatory A: seed 2026112703
  Confirmatory B: seed 2026112704

Uses existing DGP specifications from dgp_ac.py (deterministic data generation
with new independent seeds). Does NOT modify original Validation A/B results.
Saves CI coverage results separately per validation series.

CI construction (v1.1.1-AC11):
  - Bootstrap / wild-bootstrap / block-wild: Studentized bootstrap-t CI
  - Subsampling: Studentized subsampling CI with b = floor(n^(1/3)) = 7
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
from datetime import datetime, timezone

import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(STAGING_ROOT)
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# Original 20261125 workspace (source of DGP specs only)
AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"
if AC2025_CODE not in sys.path:
    sys.path.insert(0, AC2025_CODE)

import dgp_ac  # noqa: E402
import stats_ac_ci  # noqa: E402  (staging CI functions, v1.1.1-AC11 procedures)
import stats_ac  # noqa: E402  (original HAC, unchanged)

# ---------------------------------------------------------------------------
# Configuration (v1.1.1-AC11 preregistration)
# ---------------------------------------------------------------------------
CONFIG = {
    "phase": "AC-11 CI-only confirmatory validation (v1.1.1-AC11)",
    "n_rep": 10000,
    "n": 300,
    "alpha": 0.05,
    "n_bootstrap": 2000,
    "block_len": 11,          # block/bootstrap & block-wild (per v1.1.0-FIXED §3)
    "subsample_b": 6,         # b=floor(300^(1/3))=6 per v1.3.0-AC11 §2 element 8 (corrected from v1.2.0-AC11 which incorrectly stated 7)
    "ci_levels": [0.90, 0.95, 0.99],
    "batch_size": 10,         # Reduced from 25 for memory efficiency (Mammen distribution creates large arrays)
    "seeds": {
        "confirm_A": 2026112703,
        "confirm_B": 2026112704,
    },
    # Studentized CI methods (v1.1.1-AC11 §3.5)
    "ci_methods": [
        "block_bootstrap_studentized",
        "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher",
        "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
    ],
    # HAC methods for verification
    "hac_methods": ["hac_fixed_lag", "hac_andrews", "hac_prewhiten"],
    # Output directory
    "output_dir": os.path.join(STAGING_ROOT, "results"),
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
    """Monte Carlo CI around nominal coverage rate."""
    z = 1.96
    se = math.sqrt(nominal * (1.0 - nominal) / n_rep)
    return nominal - z * se, nominal + z * se, se


def coverage_pass(coverage, nominal, n_rep):
    """Check if empirical coverage is within MC CI of nominal."""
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
    "subsampling_studentized_b7": 9,
    "hac_fixed_lag": 20,
    "hac_andrews": 21,
    "hac_prewhiten": 22,
}


def comp_seed(series_seed, dgp_id, method_name):
    """Derive an independent bootstrap seed per (series, DGP, method) computation.

    Avoids the v1.1.1-AC11 weakness where all methods shared the same series
    seed, causing correlated bootstrap random numbers across method×DGP cells.
    """
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag) % (2**31 - 1)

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
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N2", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-N3", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-N4", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N5", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N6", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-N7", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-N8", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N9", "negative", 0.0): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-N10", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-N11", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews", "hac_prewhiten",
    ],
    ("AC-N12", "negative", 0.0): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    # Positive controls (inherit size-validity from corresponding null DGP)
    ("AC-P1", "positive", 0.10): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P1", "positive", 0.20): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P1", "positive", 0.40): [
        "block_bootstrap_studentized", "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P2", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P2", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P2", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P3", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P4", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P4", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P4", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P5", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P6", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P6", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P6", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.10): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.20): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P7", "positive", 0.40): [
        "wild_bootstrap_studentized_rademacher", "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_fixed_lag", "hac_andrews",
    ],
    ("AC-P8", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P8", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P8", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    # AC-P9: regime-switching, descriptive only — NOT in coverage acceptance
    ("AC-P10", "positive", 0.10): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P10", "positive", 0.20): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
    ("AC-P10", "positive", 0.40): [
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",
        "hac_prewhiten",
    ],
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
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len)

    elif method_name == "stationary_bootstrap_studentized":
        p = 1.0 / block_len
        out = stats_ac_ci.stationary_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            p=p, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, p=p)

    elif method_name == "wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), distribution="rademacher",
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="rademacher")

    elif method_name == "wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), distribution="mammen",
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="mammen")

    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), distribution="rademacher",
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
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), distribution="mammen",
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
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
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
            block_len=block_len, seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, block_len=block_len,
                                distribution="mammen")

    elif method_name == "subsampling_studentized_b7":
        out = stats_ac_ci.subsampling_studentized_ci_samples(
            y, X, coef_index=1, block_len=subsample_b,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]), batch_size=batch_size)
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
    """Run CI coverage computation for one confirmation series."""
    base_seed = CONFIG["seeds"][series]
    cfg = dict(CONFIG)
    cfg["dev_seed"] = base_seed  # Use series seed as the bootstrap seed too

    output_dir = CONFIG["output_dir"]
    all_results = {}
    compute_list = []

    # Build compute list from size_valid_map
    for (dgp_id, kind, beta1_true), methods in size_valid_map.items():
        # Skip AC-P9 (descriptive only)
        if dgp_id == "AC-P9":
            continue
        for m in methods:
            if m in CONFIG["ci_methods"] or m in CONFIG["hac_methods"]:
                compute_list.append((dgp_id, kind, beta1_true, m))

    print(f"\n=== Confirmation {series} (seed={base_seed}) ===")
    print(f"CI coverage computations: {len(compute_list)} "
          f"({len([c for c in compute_list if c[3] in CONFIG['ci_methods']])} bootstrap/wild/subsampling, "
          f"{len([c for c in compute_list if c[3] in CONFIG['hac_methods']])} HAC)")

    start_time = time.time()

    # --- Resume support: load existing checkpoint if present ---
    checkpoint_path = os.path.join(output_dir, f"ci_coverage_confirmatory_{series.lower()}_checkpoint.json")
    completed_keys = set()
    if os.path.exists(checkpoint_path):
        try:
            checkpoint_data = load_json(checkpoint_path)
            all_results = checkpoint_data
            # Reconstruct set of completed (dgp_id, method) keys
            for d_id, d_data in all_results.items():
                for m_name in d_data.get("methods", {}):
                    completed_keys.add((d_id, m_name))
            print(f"  Resume: loaded checkpoint with {len(completed_keys)} completed computations")
        except Exception as e:
            print(f"  Warning: could not load checkpoint ({e}); starting fresh")
            all_results = {}

    for i, (dgp_id, kind, beta1_true, method) in enumerate(compute_list):
        # Skip already-completed computations (resume)
        if (dgp_id, method) in completed_keys:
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
            continue

        # Per-computation cfg with independent seed
        cfg_iter = dict(cfg)
        cfg_iter["dgp_id"] = dgp_id
        cfg_iter["method_name"] = method

        # Store DGP-level info once
        if dgp_id not in all_results:
            all_results[dgp_id] = {
                "kind": kind,
                "beta1_true": float(beta1_true_final),
                "n_rep": CONFIG["n_rep"],
                "n": CONFIG["n"],
                "seed": base_seed,
                "dgp_seed": dgp_seed,
                "methods": {},
            }

        try:
            ci_results = compute_ci_coverage_for_dgp_method(
                y, X, beta1_true_final, method, cfg_iter)
        except Exception as e:
            print(f"  ERROR {dgp_id} {method}: {e}")
            continue

        elapsed = time.time() - t0
        n_pass = sum(1 for v in ci_results.values() if v["pass_mc_ci"])
        n_total = len(ci_results)

        all_results[dgp_id]["methods"][method] = ci_results

        # Checkpoint: save after each computation for crash recovery
        checkpoint_path = os.path.join(output_dir, f"ci_coverage_confirmatory_{series.lower()}_checkpoint.json")
        save_json(all_results, checkpoint_path)

        status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
        cov_95 = ci_results.get("95%", {}).get("coverage", float("nan"))
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"cov95={cov_95:.4f} ({n_pass}/{n_total} pass) [{elapsed:.1f}s] {status}")

        # Free memory
        del y, X, ci_results

    # Save results
    output_path = os.path.join(output_dir, f"ci_coverage_confirmatory_{series.lower()}.json")
    save_json(all_results, output_path)

    elapsed_total = time.time() - start_time
    print(f"\nConfirmation {series} complete in {elapsed_total:.1f}s")
    print(f"Results saved to: {output_path}")

    # Summary
    total_combinations = 0
    total_pass = 0
    for dgp_id, d_data in all_results.items():
        for m, m_data in d_data["methods"].items():
            for conf_key, c_data in m_data.items():
                total_combinations += 1
                if c_data["pass_mc_ci"]:
                    total_pass += 1
    print(f"Coverage pass rate: {total_pass}/{total_combinations} "
          f"({100.0 * total_pass / max(1, total_combinations):.1f}%)")

    return all_results


def main():
    os.makedirs(CONFIG["output_dir"], exist_ok=True)

    print(f"=== AC-11 CI-Only Confirmatory Validation (v1.1.1-AC11) ===")
    print(f"Start: {now_iso()}")
    print(f"n_rep={CONFIG['n_rep']}, n={CONFIG['n']}, "
          f"n_bootstrap={CONFIG['n_bootstrap']}, block_len={CONFIG['block_len']}, "
          f"subsample_b={CONFIG['subsample_b']}")
    print(f"CI levels: {CONFIG['ci_levels']}")
    print(f"Confirmatory seeds: A={CONFIG['seeds']['confirm_A']}, "
          f"B={CONFIG['seeds']['confirm_B']}")
    print(f"Methods: {CONFIG['ci_methods']} + {CONFIG['hac_methods']}")

    # Build size-valid map from DGP_SIZE_VALID_CI
    size_valid_map = dict(DGP_SIZE_VALID_CI)

    # Run Confirmatory A
    results_A = run_confirmation("confirm_A", size_valid_map, None)

    # Run Confirmatory B
    results_B = run_confirmation("confirm_B", size_valid_map, None)

    print(f"\n=== AC-11 CI-Only Confirmatory Validation Finished ===")
    print(f"End: {now_iso()}")


if __name__ == "__main__":
    main()
