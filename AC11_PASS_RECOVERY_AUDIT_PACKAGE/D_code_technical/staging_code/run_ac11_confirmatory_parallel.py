"""
AC-11 CI-only Confirmatory Validation — PARALLEL Runner (staging, v1.3.0-AC11-parallel-r1).

STAGING-ONLY CODE. Does NOT modify run_ac11_confirmatory.py, stats_ac_ci.py,
stats_ac.py, or dgp_ac.py. All statistical algorithms are imported unchanged.

Architecture: Worker-Coordinator pattern.
- N worker processes compute independent DGP × method tasks.
- Each worker writes results to its own file: worker_{id}_results.json.
- A single coordinator collects, validates, merges deterministically,
  and writes the canonical checkpoint atomically (write temp → os.replace).
- No concurrent writes to shared checkpoint. No shared state between workers.
- Results identical regardless of worker count or execution order.

Usage (development-only, seed 2026112701, NOT confirmatory):
    py run_ac11_confirmatory_parallel.py --workers 4 --seed 2026112701 --series confirm_A

Governance: Confirmatory execution is BLOCKED (can_run_confirmatory = NOT ALLOW).
This file is for development benchmark and architecture validation only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Paths — same as run_ac11_confirmatory.py
# ---------------------------------------------------------------------------
STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(STAGING_ROOT)
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"
if AC2025_CODE not in sys.path:
    sys.path.insert(0, AC2025_CODE)

import dgp_ac  # noqa: E402
import stats_ac_ci  # noqa: E402  (staging CI functions, unchanged)
import stats_ac  # noqa: E402  (original HAC, unchanged)
from dev_tasks import DEV_TASKS, DEV_SEED, DEV_EXPECTED_KEYS  # noqa: E402  (development task subset)

# ---------------------------------------------------------------------------
# Configuration (v1.3.0-AC11, b=6 corrected)
# ---------------------------------------------------------------------------
CONFIG = {
    "phase": "AC-11 CI-only confirmatory validation (parallel, v1.3.0-AC11-parallel-r1)",
    "n_rep": 10000,
    "n": 300,
    "alpha": 0.05,
    "n_bootstrap": 2000,
    "block_len": 11,
    "subsample_b": 6,  # CORRECTED: floor(300^(1/3)) = 6 per v1.3.0-AC11 §2 element 8
    "ci_levels": [0.90, 0.95, 0.99],
    "batch_size": 10,
    # Development seed only — NOT confirmatory seeds 2026112703/2026112704
    "dev_seed": 2026112701,
    "ci_methods": [
        "block_bootstrap_studentized",
        "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher",
        "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized_b7",  # method name kept for compatibility; uses subsample_b from config
    ],
    "hac_methods": ["hac_fixed_lag", "hac_andrews", "hac_prewhiten"],
    "output_dir": os.path.join(STAGING_ROOT, "results"),
    "parallel_workers": 4,
    "code_version": "v1.3.0-AC11-parallel-r1",
}


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def save_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def atomic_save_json(obj, path):
    """Write JSON atomically: temp file then os.replace."""
    tmp_path = path + f".tmp.{uuid.uuid4().hex[:8]}"
    save_json(obj, tmp_path)
    os.replace(tmp_path, path)


def _write_heartbeat(output_dir, worker_id, dgp_id, method_name):
    """Lightweight heartbeat so an external monitor can detect a stuck worker."""
    hb_path = os.path.join(output_dir, f"worker_{worker_id}_heartbeat.json")
    save_json(
        {
            "worker_id": worker_id,
            "last_task": [dgp_id, method_name],
            "last_finished_at": now_iso(),
        },
        hb_path,
    )


def _file_content_hash(fp):
    """SHA-256 of file contents only (path-independent)."""
    h = hashlib.sha256()
    with open(fp, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def source_hash():
    """
    SHA-256 of all source files for provenance tracking.

    COMPATIBILITY: this function remains path-dependent (includes each file's
    full path) so that existing manifests and checkpoints computed with the
    path-dependent hash remain valid.

    For cross-directory code comparison, use source_content_hash() instead,
    which is a content-based hash identifying actual source file contents
    independently of file location.
    """
    files = [
        os.path.join(STAGING_ROOT, "run_ac11_confirmatory_parallel.py"),
        os.path.join(STAGING_ROOT, "stats_ac_ci.py"),
        os.path.join(AC2025_CODE, "stats_ac.py"),
        os.path.join(AC2025_CODE, "dgp_ac.py"),
    ]
    h = hashlib.sha256()
    for fp in sorted(files):
        if os.path.exists(fp):
            h.update(fp.encode("utf-8"))
            h.update(b"\0")
            with open(fp, "rb") as f:
                h.update(f.read())
            h.update(b"\0")
    return h.hexdigest()


def source_content_hash():
    """
    Content-based SHA-256 manifest of all source files.

    Identifies actual source file contents independently of file location.
    Same content copied to a different directory yields the same hash.
    Used for cross-directory code comparison and for an unambiguous
    content-based manifest.
    """
    files = [
        os.path.join(STAGING_ROOT, "run_ac11_confirmatory_parallel.py"),
        os.path.join(STAGING_ROOT, "stats_ac_ci.py"),
        os.path.join(AC2025_CODE, "stats_ac.py"),
        os.path.join(AC2025_CODE, "dgp_ac.py"),
    ]
    manifest = {}
    h = hashlib.sha256()
    for fp in sorted(files):
        if os.path.exists(fp):
            content_hash = _file_content_hash(fp)
            manifest[fp] = content_hash
            h.update(content_hash.encode("utf-8"))
            h.update(b"\0")
    manifest["_manifest_hash"] = h.hexdigest()
    return manifest


# ---------------------------------------------------------------------------
# DGP registry (same as run_ac11_confirmatory.py)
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
    "subsampling_studentized_b7": 9,
    "hac_fixed_lag": 20,
    "hac_andrews": 21,
    "hac_prewhiten": 22,
}


def comp_seed(series_seed, dgp_id, method_name):
    """Independent bootstrap seed per (series, DGP, method) computation."""
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag) % (2**31 - 1)


def derive_dgp_seed(base_seed, tag):
    """Derive per-DGP seed deterministically from base seed."""
    return (int(base_seed) * 1000003 + int(tag)) % (2**31 - 1)


# DGP size-valid CI map (same as run_ac11_confirmatory.py)
DGP_SIZE_VALID_CI = {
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
# CI coverage computation for a single DGP × method (same as serial runner)
# ---------------------------------------------------------------------------
def compute_ci_coverage_for_dgp_method(y, X, beta1_true, method_name, cfg):
    """Compute CI coverage for one DGP × method combination."""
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
            pass_mc, mc_lo, mc_hi = stats_ac_ci._coverage_pass(cov["coverage"], conf, n_rep)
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
            pass_mc, mc_lo, mc_hi = stats_ac_ci._coverage_pass(cov["coverage"], conf, n_rep)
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
            pass_mc, mc_lo, mc_hi = stats_ac_ci._coverage_pass(cov["coverage"], conf, n_rep)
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
                                method_name, n_boot=n_boot, distribution="rademacher")

    elif method_name == "wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="mammen")

    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"]),
            distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="rademacher",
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
                                method_name, n_boot=n_boot, distribution="mammen",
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

    elif method_name == "subsampling_studentized_b7":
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


def _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                            method_name, **extra):
    for conf in ci_levels:
        key = f"{int(conf * 100)}%"
        ci_lo = ci[key]["lo"]
        ci_hi = ci[key]["hi"]
        cov = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, beta1_true)
        pass_mc, mc_lo, mc_hi = stats_ac_ci._coverage_pass(cov["coverage"], conf, n_rep)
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
# Data generation (same as serial runner)
# ---------------------------------------------------------------------------
def generate_confirmatory_data(dgp_id, kind, beta1_true, base_seed):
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
        if dgp_id == "AC-P9":
            return None, None, None, dgp_seed
        func = DGP_POSITIVE_FUNCS[dgp_id]
        kwargs = dict(DGP_POSITIVE_KWARGS[dgp_id])
        kwargs["beta1"] = beta1_true
        y, X = func(n, n_rep, seed=dgp_seed, **kwargs)
        return y, X, float(beta1_true), dgp_seed


# ---------------------------------------------------------------------------
# Worker process function
# ---------------------------------------------------------------------------
def worker_process(worker_id, task_batch, base_seed, output_dir):
    """
    Execute a batch of DGP × method tasks independently.

    Each task: (dgp_id, kind, beta1_true, method_name)
    Writes results to worker_{worker_id}_results.json
    """
    cfg = dict(CONFIG)
    cfg["dev_seed"] = base_seed

    worker_results = {
        "worker_id": worker_id,
        "worker_uuid": str(uuid.uuid4()),
        "base_seed": base_seed,
        "source_hash": source_hash(),
        "prereg_hash": "51F7EA466753B4ECB0468B3FBE4EB6810459A4BC816564112EB151F5E7AF0701",
        "code_version": CONFIG["code_version"],
        "config": CONFIG,
        "tasks_completed": [],
        "tasks_failed": [],
        "started_at": now_iso(),
        "finished_at": None,
    }

    # Resume support: load this worker's previous result file (if any) and
    # skip tasks already completed, so a re-run after a crash does not
    # recompute finished tasks and does not duplicate them.
    worker_path = os.path.join(output_dir, f"worker_{worker_id}_results.json")
    completed_keys = set()
    if os.path.exists(worker_path):
        try:
            prev = load_json(worker_path)
            prev_completed = prev.get("tasks_completed", [])
            worker_results["tasks_completed"] = list(prev_completed)
            for t in prev_completed:
                completed_keys.add((t["dgp_id"], t["method"]))
            print(f"  Worker {worker_id}: resume loaded {len(completed_keys)} completed tasks")
        except Exception as e:
            print(f"  Worker {worker_id}: could not read previous result file ({e}); starting fresh")

    for dgp_id, kind, beta1_true, method_name in task_batch:
        # Resume: skip tasks already completed in this worker's result file.
        if (dgp_id, method_name) in completed_keys:
            continue
        t0 = time.time()
        task_record = {
            "dgp_id": dgp_id,
            "kind": kind,
            "method": method_name,
            "comp_seed": comp_seed(base_seed, dgp_id, method_name),
        }

        try:
            y, X, beta1_true_final, dgp_seed = generate_confirmatory_data(
                dgp_id, kind, beta1_true, base_seed)

            if y is None:
                task_record["skipped"] = True
                task_record["reason"] = "AC-P9 descriptive"
                worker_results["tasks_completed"].append(task_record)
                continue

            task_record["dgp_seed"] = dgp_seed
            task_record["beta1_true"] = beta1_true_final

            cfg_iter = dict(cfg)
            cfg_iter["dgp_id"] = dgp_id
            cfg_iter["method_name"] = method_name

            ci_results = compute_ci_coverage_for_dgp_method(
                y, X, beta1_true_final, method_name, cfg_iter)

            task_record["results"] = ci_results
            task_record["elapsed_seconds"] = time.time() - t0
            task_record["finished_at"] = now_iso()

            worker_results["tasks_completed"].append(task_record)

            # Persist after each task for crash recovery
            worker_path = os.path.join(output_dir,
                                       f"worker_{worker_id}_results.json")
            atomic_save_json(worker_results, worker_path)
            _write_heartbeat(output_dir, worker_id, dgp_id, method_name)

            # Free memory
            del y, X, ci_results

        except Exception as e:
            task_record["error"] = str(e)
            task_record["elapsed_seconds"] = time.time() - t0
            worker_results["tasks_failed"].append(task_record)

            worker_path = os.path.join(output_dir,
                                       f"worker_{worker_id}_results.json")
            atomic_save_json(worker_results, worker_path)
            _write_heartbeat(output_dir, worker_id, dgp_id, method_name)

    worker_results["finished_at"] = now_iso()
    worker_path = os.path.join(output_dir, f"worker_{worker_id}_results.json")
    atomic_save_json(worker_results, worker_path)
    return worker_results


# ---------------------------------------------------------------------------
# Coordinator: build compute list, distribute tasks, collect results
# ---------------------------------------------------------------------------
def build_compute_list(size_valid_map, base_seed, dev_mode=False):
    """Build the ordered list of (dgp_id, kind, beta1_true, method) tasks.

    When dev_mode=True, return the fixed development task subset
    (dev_tasks.DEV_TASKS) instead of the full size-valid map.
    """
    if dev_mode:
        return list(DEV_TASKS)
    compute_list = []
    for (dgp_id, kind, beta1_true), methods in size_valid_map.items():
        if dgp_id == "AC-P9":
            continue
        for m in methods:
            if m in CONFIG["ci_methods"] or m in CONFIG["hac_methods"]:
                compute_list.append((dgp_id, kind, beta1_true, m))
    return compute_list


def distribute_tasks(compute_list, n_workers):
    """
    Distribute tasks evenly across workers using round-robin.
    Each task goes to exactly one worker (no overlaps, no duplicates).
    """
    workers = [[] for _ in range(n_workers)]
    for i, task in enumerate(compute_list):
        workers[i % n_workers].append(task)
    return workers


def merge_results(worker_files, output_dir, series, base_seed, expected_keys):
    """
    Merge all worker results into canonical checkpoint.
    Deterministic: sorted by (dgp_id, method, conf_level).
    Atomic: write temp then os.replace.
    Validates: no missing, no duplicates, no corrupted records,
    comp_seed formula preservation, source hash and preregistration hash.

    CORRUPTION HANDLING (documented design choice): if a single worker file is
    unreadable/corrupt, merge does NOT abort. It records the file in
    checkpoint["corrupt_worker_files"], counts its tasks as missing, and
    continues merging the remaining (valid) worker files. This preserves
    partial progress for exploratory recovery, but for confirmatory mode a
    non-empty corrupt_worker_files list should be treated as a blocker and
    the run should be re-executed after restoring the corrupt file.
    """
    all_results = {}
    completed_keys = set()
    duplicate_keys = []
    missing_keys = set()
    seed_mismatches = []
    hash_mismatches = []
    corrupt_files = []

    expected_keys = set(tuple(k) for k in expected_keys)

    expected_source_hash = source_hash()
    expected_prereg_hash = "51F7EA466753B4ECB0468B3FBE4EB6810459A4BC816564112EB151F5E7AF0701"

    for wf in worker_files:
        try:
            data = load_json(wf)
        except Exception as e:
            print(f"  ERROR: Cannot load worker file {wf}: {e}")
            corrupt_files.append(wf)
            continue

        # Verify provenance hashes recorded by this worker.
        worker_source = data.get("source_hash")
        worker_prereg = data.get("prereg_hash")
        if worker_source != expected_source_hash:
            hash_mismatches.append((wf, "source_hash", worker_source, expected_source_hash))
            print(f"  WARNING: source_hash mismatch in {wf}: {worker_source} != {expected_source_hash}")
        if worker_prereg != expected_prereg_hash:
            hash_mismatches.append((wf, "prereg_hash", worker_prereg, expected_prereg_hash))
            print(f"  WARNING: prereg_hash mismatch in {wf}: {worker_prereg} != {expected_prereg_hash}")

        for task in data.get("tasks_completed", []):
            dgp_id = task["dgp_id"]
            method = task["method"]
            key = (dgp_id, method)

            # Verify comp_seed formula is preserved (staging vs serial must match).
            expected_cs = comp_seed(base_seed, dgp_id, method)
            recorded_cs = task.get("comp_seed")
            if recorded_cs is not None and int(recorded_cs) != int(expected_cs):
                seed_mismatches.append((dgp_id, method, recorded_cs, expected_cs))
                print(f"  WARNING: comp_seed mismatch {dgp_id} {method}: "
                      f"recorded={recorded_cs} expected={expected_cs}")

            if key in completed_keys:
                duplicate_keys.append(key)
                print(f"  WARNING: Duplicate result for {dgp_id} {method}")
                continue

            if dgp_id not in all_results:
                # Extract DGP metadata from the first occurrence.
                all_results[dgp_id] = {
                    "kind": task.get("kind", "unknown"),
                    "beta1_true": float(task.get("beta1_true", 0.0)),
                    "n_rep": CONFIG["n_rep"],
                    "n": CONFIG["n"],
                    "seed": base_seed,
                    "dgp_seed": task.get("dgp_seed"),
                    "methods": {},
                }

            all_results[dgp_id]["methods"][method] = task.get("results", {})
            completed_keys.add(key)

    # Detect missing keys against the actual distributed task set.
    missing_keys = expected_keys - completed_keys
    if missing_keys:
        print(f"  WARNING: {len(missing_keys)} missing computations:")
        for k in sorted(missing_keys):
            print(f"    {k[0]} {k[1]}")

    if duplicate_keys:
        print(f"  WARNING: {len(duplicate_keys)} duplicate results detected")
    if seed_mismatches:
        print(f"  WARNING: {len(seed_mismatches)} comp_seed mismatches detected")
    if hash_mismatches:
        print(f"  WARNING: {len(hash_mismatches)} provenance hash mismatches detected")
    if corrupt_files:
        print(f"  WARNING: {len(corrupt_files)} unreadable worker file(s)")

    # Build canonical checkpoint
    checkpoint = {
        "series": series,
        "base_seed": base_seed,
        "source_hash": expected_source_hash,
        "prereg_hash": expected_prereg_hash,
        "code_version": CONFIG["code_version"],
        "config": CONFIG,
        "total_tasks_expected": len(expected_keys),
        "total_tasks_completed": len(completed_keys),
        "total_tasks_missing": len(missing_keys),
        "total_duplicates": len(duplicate_keys),
        "total_seed_mismatches": len(seed_mismatches),
        "total_hash_mismatches": len(hash_mismatches),
        "total_corrupt_worker_files": len(corrupt_files),
        "missing_keys": [list(k) for k in sorted(missing_keys)],
        "duplicate_keys": [list(k) for k in duplicate_keys],
        "seed_mismatches": [list(k) for k in seed_mismatches],
        "hash_mismatches": [[str(x) for x in k] for k in hash_mismatches],
        "corrupt_worker_files": corrupt_files,
        "dgps": all_results,
        "merge_hash": None,  # filled below
        "merged_at": now_iso(),
        "worker_sources": worker_files,
    }

    # Compute merge hash for integrity
    checkpoint_copy = dict(checkpoint)
    checkpoint_copy["merge_hash"] = None
    checkpoint_serialized = json.dumps(checkpoint_copy, sort_keys=True, default=str)
    checkpoint["merge_hash"] = hashlib.sha256(checkpoint_serialized.encode("utf-8")).hexdigest()

    # Atomic write
    checkpoint_path = os.path.join(output_dir,
                                   f"ci_coverage_confirmatory_{series.lower()}_checkpoint.json")
    atomic_save_json(checkpoint, checkpoint_path)

    # Also write final results
    output_path = os.path.join(output_dir, f"ci_coverage_confirmatory_{series.lower()}.json")
    atomic_save_json(all_results, output_path)

    print(f"\nMerge complete: {len(completed_keys)}/{len(expected_keys)} tasks")
    print(f"Missing: {len(missing_keys)}, Duplicates: {len(duplicate_keys)}")
    print(f"Seed mismatches: {len(seed_mismatches)}, Hash mismatches: {len(hash_mismatches)}")
    print(f"Corrupt worker files: {len(corrupt_files)}")
    print(f"Checkpoint: {checkpoint_path}")
    print(f"Results: {output_path}")
    print(f"Merge hash: {checkpoint['merge_hash']}")

    return checkpoint, all_results


# ---------------------------------------------------------------------------
# Serial baseline (for identity comparison)
# ---------------------------------------------------------------------------
def run_serial(series, size_valid_map, base_seed, output_dir, dev_mode=False):
    """Run all tasks serially (baseline for identity verification)."""
    cfg = dict(CONFIG)
    cfg["dev_seed"] = base_seed

    compute_list = build_compute_list(size_valid_map, base_seed, dev_mode=dev_mode)
    all_results = {}
    completed_keys = set()
    t0 = time.time()

    # Resume support
    checkpoint_path = os.path.join(output_dir,
                                   f"ci_coverage_confirmatory_{series.lower()}_checkpoint.json")
    if os.path.exists(checkpoint_path):
        try:
            checkpoint_data = load_json(checkpoint_path)
            all_results = checkpoint_data
            for d_id, d_data in all_results.items():
                for m_name in d_data.get("methods", {}):
                    completed_keys.add((d_id, m_name))
            print(f"  Resume: loaded {len(completed_keys)} completed computations")
        except Exception as e:
            print(f"  Warning: could not load checkpoint ({e}); starting fresh")
            all_results = {}

    for i, (dgp_id, kind, beta1_true, method) in enumerate(compute_list):
        if (dgp_id, method) in completed_keys:
            continue

        task_t0 = time.time()
        y, X, beta1_true_final, dgp_seed = generate_confirmatory_data(
            dgp_id, kind, beta1_true, base_seed)
        if y is None:
            continue

        cfg_iter = dict(cfg)
        cfg_iter["dgp_id"] = dgp_id
        cfg_iter["method_name"] = method

        try:
            ci_results = compute_ci_coverage_for_dgp_method(
                y, X, beta1_true_final, method, cfg_iter)
        except Exception as e:
            print(f"  ERROR {dgp_id} {method}: {e}")
            continue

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
        all_results[dgp_id]["methods"][method] = ci_results
        completed_keys.add((dgp_id, method))

        elapsed = time.time() - task_t0
        n_pass = sum(1 for v in ci_results.values() if v.get("pass_mc_ci", False))
        n_total = len(ci_results)
        status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"({n_pass}/{n_total} pass) [{elapsed:.1f}s] {status}")

        del y, X, ci_results

    output_path = os.path.join(output_dir, f"ci_coverage_confirmatory_{series.lower()}.json")
    save_json(all_results, output_path)
    return all_results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="AC-11 Parallel CI Coverage Runner (staging)")
    parser.add_argument("--workers", type=int, default=4,
                        help="Number of parallel workers (default: 4)")
    parser.add_argument("--seed", type=int, default=CONFIG["dev_seed"],
                        help="Base seed (development only, default: 2026112701)")
    parser.add_argument("--series", type=str, default="confirm_A",
                        choices=["confirm_A", "confirm_B"],
                        help="Validation series (default: confirm_A)")
    parser.add_argument("--mode", type=str, default="parallel",
                        choices=["parallel", "serial", "benchmark"],
                        help="Execution mode (default: parallel)")
    parser.add_argument("--dev", action="store_true",
                        help="Use the fixed development task subset (benchmark only, seed 2026112701)")
    parser.add_argument("--output-dir", type=str, default=None,
                        help="Output directory (default: <code dir>/results)")
    args = parser.parse_args()

    # Governance runtime guard: refuse to run if autonomous stop file is present.
    STOP_FILE = os.path.abspath(
        os.path.join(STAGING_ROOT, "..", "..", "..", "user_data",
                     "autonomous_stop.txt")
    )
    if os.path.exists(STOP_FILE):
        try:
            with open(STOP_FILE, "r", encoding="utf-8") as f:
                stop_content = f.read().strip()
        except Exception:
            stop_content = "<unreadable>"
        if stop_content == "STOP":
            print(f"GOVERNANCE GUARD: autonomous_stop.txt = {stop_content} at {STOP_FILE}")
            print("Refusing to start execution. Stop enforcement is project-level governance.")
            sys.exit(2)

    output_dir = args.output_dir if args.output_dir else CONFIG["output_dir"]
    os.makedirs(output_dir, exist_ok=True)

    base_seed = args.seed
    series = args.series
    n_workers = args.workers
    dev_mode = args.dev

    print(f"=== AC-11 Parallel CI Coverage Runner ({CONFIG['code_version']}) ===")
    print(f"Mode: {args.mode}, Workers: {n_workers}, Series: {series}, Seed: {base_seed}")
    print(f"Development subset: {dev_mode}, Output dir: {output_dir}")
    print(f"Source hash: {source_hash()[:16]}...")
    print(f"Start: {now_iso()}")
    print()

    size_valid_map = dict(DGP_SIZE_VALID_CI)
    compute_list = build_compute_list(size_valid_map, base_seed, dev_mode=dev_mode)
    expected_keys = set((t[0], t[3]) for t in compute_list)
    total_tasks = len(compute_list)
    print(f"Total tasks: {total_tasks}")

    if args.mode == "serial":
        print("\n--- Serial execution (baseline) ---")
        t0 = time.time()
        results = run_serial(series, size_valid_map, base_seed, output_dir,
                             dev_mode=dev_mode)
        elapsed = time.time() - t0
        print(f"Serial complete in {elapsed:.1f}s ({elapsed/60:.1f} min)")
        return

    elif args.mode == "benchmark":
        print("\n--- Benchmark: serial vs parallel ---")
        # Run serial baseline (same task set, same seed -> reference results)
        print("Running serial baseline...")
        t0 = time.time()
        serial_results = run_serial(series, size_valid_map, base_seed, output_dir,
                                    dev_mode=dev_mode)
        serial_elapsed = time.time() - t0
        print(f"Serial: {serial_elapsed:.1f}s ({serial_elapsed/60:.1f} min)")

        # Keep serial results in a separate file so the parallel merge does
        # not overwrite them (the canonical results file is written by merge).
        serial_output_path = os.path.join(output_dir,
                                          f"ci_coverage_confirmatory_{series.lower()}_serial.json")
        save_json(serial_results, serial_output_path)
        print(f"Serial reference saved to: {serial_output_path}")

        # Run parallel
        print(f"\nRunning parallel with {n_workers} workers...")
        workers = distribute_tasks(compute_list, n_workers)

        import multiprocessing as mp
        t0 = time.time()

        # Note: On Windows, multiprocessing requires __main__ guard.
        # We launch workers as subprocesses instead for safety.
        worker_processes = []
        for wid in range(n_workers):
            p = mp.Process(
                target=worker_process,
                args=(wid, workers[wid], base_seed, output_dir)
            )
            p.start()
            worker_processes.append(p)

        for p in worker_processes:
            p.join()

        parallel_elapsed = time.time() - t0
        print(f"Parallel ({n_workers} workers): {parallel_elapsed:.1f}s ({parallel_elapsed/60:.1f} min)")
        print(f"Speedup: {serial_elapsed / parallel_elapsed:.2f}x")

        # Merge results
        worker_files = [
            os.path.join(output_dir, f"worker_{wid}_results.json")
            for wid in range(n_workers)
        ]
        checkpoint, all_results_parallel = merge_results(
            worker_files, output_dir, series, base_seed, expected_keys)

        # Benchmark merge integrity: report any corruption/mismatches
        if (checkpoint.get("total_corrupt_worker_files", 0) > 0
                or checkpoint.get("total_tasks_missing", 0) > 0
                or checkpoint.get("total_duplicates", 0) > 0
                or checkpoint.get("total_seed_mismatches", 0) > 0
                or checkpoint.get("total_hash_mismatches", 0) > 0):
            print("\n*** BENCHMARK MERGE INTEGRITY WARNING ***")
            print(f"  corrupt_files={checkpoint.get('total_corrupt_worker_files', 0)}")
            print(f"  missing_tasks={checkpoint.get('total_tasks_missing', 0)}")
            print(f"  duplicates={checkpoint.get('total_duplicates', 0)}")
            print(f"  seed_mismatches={checkpoint.get('total_seed_mismatches', 0)}")
            print(f"  hash_mismatches={checkpoint.get('total_hash_mismatches', 0)}")

        # Identity check: compare serial (in-memory reference) vs parallel.
        # Do NOT re-read ci_coverage_confirmatory_{series}.json because the
        # parallel merge already overwrote it with parallel results.
        print("\n--- Identity check: serial vs parallel ---")
        mismatches = 0
        checked = 0
        for dgp_id, d_data in serial_results.items():
            if dgp_id not in all_results_parallel:
                print(f"  MISSING DGP in parallel: {dgp_id}")
                mismatches += 1
                continue
            for method, m_data in d_data.get("methods", {}).items():
                checked += 1
                if method not in all_results_parallel.get(dgp_id, {}).get("methods", {}):
                    print(f"  MISSING method: {dgp_id} {method}")
                    mismatches += 1
                else:
                    # Compare coverage values exactly (mathematical identity).
                    for conf_key in m_data:
                        if conf_key in all_results_parallel[dgp_id]["methods"][method]:
                            s_cov = m_data[conf_key].get("coverage")
                            p_cov = all_results_parallel[dgp_id]["methods"][method][conf_key].get("coverage")
                            if s_cov is not None and p_cov is not None:
                                if s_cov != p_cov:
                                    print(f"  MISMATCH: {dgp_id} {method} {conf_key}: "
                                          f"serial={s_cov} parallel={p_cov}")
                                    mismatches += 1
        if mismatches == 0:
            print(f"  IDENTITY CHECK PASSED: {checked} method×level comparisons match exactly")
        else:
            print(f"  IDENTITY CHECK FAILED: {mismatches} mismatches out of {checked}")
        return

    else:  # parallel mode
        print(f"\n--- Parallel execution with {n_workers} workers ---")
        workers = distribute_tasks(compute_list, n_workers)

        import multiprocessing as mp
        t0 = time.time()

        worker_processes = []
        for wid in range(n_workers):
            p = mp.Process(
                target=worker_process,
                args=(wid, workers[wid], base_seed, output_dir)
            )
            p.start()
            worker_processes.append(p)

        for p in worker_processes:
            p.join()

        elapsed = time.time() - t0
        print(f"Parallel complete in {elapsed:.1f}s ({elapsed/60:.1f} min)")

        # Merge results
        worker_files = [
            os.path.join(output_dir, f"worker_{wid}_results.json")
            for wid in range(n_workers)
        ]
        checkpoint, all_results_parallel = merge_results(
            worker_files, output_dir, series, base_seed, expected_keys
        )

        # GOVERNANCE: For confirmatory execution, any corruption, missing,
        # duplicate, seed mismatch or hash mismatch is a blocker — abort
        # with non-zero exit code. (Development/benchmark mode reports only.)
        merge_blocker = (
            checkpoint.get("total_corrupt_worker_files", 0) > 0
            or checkpoint.get("total_tasks_missing", 0) > 0
            or checkpoint.get("total_duplicates", 0) > 0
            or checkpoint.get("total_seed_mismatches", 0) > 0
            or checkpoint.get("total_hash_mismatches", 0) > 0
        )
        if merge_blocker:
            print("\n*** MERGE BLOCKER DETECTED — confirmatory run aborted ***")
            print(f"  corrupt_files={checkpoint.get('total_corrupt_worker_files', 0)}")
            print(f"  missing_tasks={checkpoint.get('total_tasks_missing', 0)}")
            print(f"  duplicates={checkpoint.get('total_duplicates', 0)}")
            print(f"  seed_mismatches={checkpoint.get('total_seed_mismatches', 0)}")
            print(f"  hash_mismatches={checkpoint.get('total_hash_mismatches', 0)}")
            sys.exit(3)

    print(f"\nEnd: {now_iso()}")


if __name__ == "__main__":
    main()