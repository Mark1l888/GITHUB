"""
AC-11 CI-only Confirmatory Validation — PARALLEL Runner (staging, v1.4.1-rc4).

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

Governance: Confirmatory execution is BLOCKED until independent critic
signoff = APPROVED, Research Status lifted from PAUSED, and
can_run_confirmatory = ALLOW. Confirmatory seeds: A=555774268 (NEW),
B=2026112704 (RESERVED). Seed 2026112703 is CONSUMED — prohibited.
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
# Shared orchestration helpers (execution integrity, non-statistical)
# ---------------------------------------------------------------------------
import ac11_runner_common  # noqa: E402
from ac11_runner_common import (  # noqa: E402
    task_identity, task_key_str, normalize_task_key,
    parse_beta1_from_method_key,
    build_full_compute_list, merge_blocker_decision, canonical_allowed,
    atomic_save_json, save_json, quality_validate_results,
    output_paths_for_series, publish_current_link, make_run_id,
    enforce_stop, import_provenance_manifest, source_content_hash_files,
    CheckpointRejected, now_iso,
    hybrid_root, gate_path, stop_path, _code_dir, _project_root,
    # Diagnostic-only (Variant A) schema / status helpers.
    confirmatory_cell_to_diagnostic, DIAGNOSTIC_RUN_COMPLETED,
    diagnostic_output_cannot_be_claim_bearing,
    # Diagnostic-only seed allocation (fail-closed).
    load_diagnostic_allocation, diagnostic_allocation_path,
    # Governance (fail-closed, read-only): Research Status, STOP, owner
    # authorization, preregistration identity, Experiment Gate / Registry
    # loading, and runtime provenance vs the pinned manifest.
    check_global_research_status, check_owner_authorization,
    verify_governance_state_anchor, verify_preregistration_identity,
    load_real_experiment_gate, load_real_hypothesis_registry,
    get_runtime_provenance, verify_runtime_provenance_against_manifest,
    verify_release_lock, build_full_compute_list,
    PREREGISTRATION_FILENAME, RELEASE_LOCK_FILENAME,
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
# Paths — same as run_ac11_confirmatory.py
# ---------------------------------------------------------------------------
STAGING_ROOT = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(STAGING_ROOT)

# Staging workspace root (parent of code dir) — for preregistration file location.
STAGING_WORKSPACE = os.path.dirname(STAGING_ROOT)

# Original 20261125 workspace (source of DGP / HAC specs only).
AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"

# sys.path order: STAGING CODE_DIR takes precedence over AC2025_CODE so that
# staging sources are never unexpectedly shadowed by the original workspace
# (D-11 / ND-P1-4). CODE_DIR is FORCED to position 0 even when it is already
# present on sys.path (e.g. when the script is launched from the code dir):
# relying on `if CODE_DIR not in sys.path` left AC2025_CODE at position 0 and
# caused dgp_ac to be imported from the stale 20261125 workspace while the
# provenance manifest pinned the staging copy (RC4 provenance defect).
if AC2025_CODE not in sys.path:
    sys.path.insert(0, AC2025_CODE)
# Remove any existing CODE_DIR entry (by absolute path) then force it FIRST.
sys.path[:] = [p for p in sys.path if os.path.abspath(p) != CODE_DIR]
sys.path.insert(0, CODE_DIR)

import dgp_ac  # noqa: E402  (staging DGP specs; takes precedence over AC2025 copy)
import stats_ac_ci  # noqa: E402  (staging CI functions, unchanged)
import stats_ac  # noqa: E402  (original HAC, lives in AC2025_CODE)
from dev_tasks import DEV_TASKS, DEV_SEED, DEV_EXPECTED_KEYS  # noqa: E402  (development task subset)

# ---------------------------------------------------------------------------
# Configuration (v1.3.0-AC11, b=6 corrected)
# ---------------------------------------------------------------------------
CONFIG = {
    "phase": "AC-11 CI-only confirmatory validation (parallel, v1.4.1-rc3)",
    "n_rep": 10000,
    "n": 300,
    "alpha": 0.05,
    "n_bootstrap": 2000,
    "block_len": 11,
    "subsample_b": 6,  # CORRECTED: floor(300^(1/3)) = 6 per v1.4.0-AC11 §2 element 8
    "ci_levels": [0.90, 0.95, 0.99],
    "batch_size": 10,
    # Development seed only — NOT confirmatory seeds 555774268/2026112704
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
        "subsampling_studentized",  # method name kept for compatibility; uses subsample_b from config
    ],
    "hac_methods": ["hac_fixed_lag", "hac_andrews", "hac_prewhiten"],
    "output_dir": os.path.join(STAGING_ROOT, "results"),
    "parallel_workers": 4,
    "code_version": "v1.4.1-rc4-parallel",
    "schema_version": "v1.4.1-rc4-parallel",
    # Confirmatory series seeds (preregistration v1.4.0-AC11).
    # dev_seed (2026112701) is NEVER a confirmatory seed.
    # confirm_A = 555774268 (NEW, fresh), confirm_B = 2026112704 (RESERVED, UNUSED).
    # Seed 2026112703 is CONSUMED — prohibited for reuse.
    "seeds": {
        "confirm_A": 555774268,
        "confirm_B": 2026112704,
    },
    # Execution scope. "confirmatory" = full AC-11 matrix; "dev" = 18-task
    # development benchmark subset, isolated from the confirmatory namespace.
    "execution_mode": "confirmatory",
    "run_scope": "confirmatory",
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


def validate_resume_compatibility(stored, current_cfg, current_base_seed,
                                  current_series, context="resume",
                                  current_exec_mode="confirmatory",
                                  current_series_seed=None,
                                  current_task_manifest_hash=None,
                                  source_content_hash_manifest=None,
                                  source_content_hash_preregistration=None):
    """
    P-02 / D-5: Fail-closed resume validation.

    Validate that a stored checkpoint/worker file is compatible with the
    current execution before allowing resume. EVERY mandatory field must be
    present and match — missing or placeholder ('unknown') values cause
    REJECT, never a silent pass. A checkpoint may ONLY be loaded if ALL
    checks pass — never based on mere file existence.

    Checks: schema/code_version, base_seed, series, execution_mode,
    series_seed, task_manifest_hash, source_content_hash,
    preregistration hash, method parameters, configuration.

    Raises CheckpointRejected (ValueError subclass) on any incompatibility.
    Returns True only when ALL checks pass.
    """
    return ac11_runner_common.validate_checkpoint_provenance(
        stored,
        current_cfg=current_cfg,
        current_base_seed=current_base_seed,
        current_series=current_series,
        current_exec_mode=current_exec_mode,
        current_series_seed=current_series_seed,
        current_task_manifest_hash=current_task_manifest_hash,
        context=context,
        source_content_hash_manifest=source_content_hash_manifest,
        source_content_hash_preregistration=source_content_hash_preregistration,
    )


def source_hash():
    """
    SHA-256 of all source files for provenance tracking.

    DEPRECATED: this function is path-dependent (includes each file's full
    path). Use source_content_hash_manifest() for content-based hashing which
    is independent of file location and supports fail-closed verification.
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


def source_content_hash_manifest():
    """
    Content-based SHA-256 of all source files (single string hash).

    Identifies actual source file contents independently of file location.
    Uses the real import sources (module.__file__) rather than hardcoded
    paths (ND-P1-4), so the hash always reflects the code that is actually
    executed. FAIL-CLOSED: if any required source file is missing or
    unreadable, raises FileNotFoundError instead of silently skipping it
    (HYD-03/HYD-04).

    Includes ac11_runner_common (shared orchestration, imported by both
    runners) and run_ac11_confirmatory (serial runner, when imported) so
    that changes to any executed module are detected by checkpoint/resume
    provenance validation. Previously only 5 modules were hashed; run_ac11_confirmatory.py
    and ac11_runner_common.py were excluded, creating a provenance gap.
    """
    required_module_names = [
        "ac11_runner_common",
        "dgp_ac",
        "stats_ac_ci",
        "stats_ac",
        "dev_tasks",
        "run_ac11_confirmatory_parallel",  # self
    ]
    # run_ac11_confirmatory is the serial runner; it is imported in the serial
    # runner context (which imports this function from here) but not in a
    # parallel-only context. Include it when available so the serial runner's
    # own code is covered by the provenance hash.
    if "run_ac11_confirmatory" in sys.modules:
        required_module_names.append("run_ac11_confirmatory")
    h = hashlib.sha256()
    for mod_name in sorted(required_module_names):
        mod = sys.modules.get(mod_name)
        if mod is None:
            raise FileNotFoundError(
                f"source_content_hash_manifest: required module not imported: {mod_name}"
            )
        mod_file = getattr(mod, "__file__", None)
        if mod_file is None or not os.path.exists(mod_file):
            raise FileNotFoundError(
                f"source_content_hash_manifest: module {mod_name} has no real file: {mod_file!r}"
            )
        with open(mod_file, "rb") as f:
            content_hash = hashlib.sha256(f.read()).hexdigest()
        h.update(content_hash.encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()


def source_content_hash_preregistration():
    """
    Content-based SHA-256 of the preregistration document (single string hash).

    Computed dynamically from the preregistration file — NOT hardcoded
    (HYD-03). FAIL-CLOSED: raises FileNotFoundError if the file is missing.
    Uses v1.4.0-AC11 (AC11_PREREGISTRATION_V1_4_0_AC11.md).
    """
    # Locate preregistration v1.4.0-AC11 in the staging workspace.
    prereg_path = os.path.join(STAGING_WORKSPACE, "AC11_PREREGISTRATION_V1_4_0_AC11.md")
    if not os.path.exists(prereg_path):
        raise FileNotFoundError(
            f"source_content_hash_preregistration: preregistration file missing: {prereg_path}"
        )
    return _file_content_hash(prereg_path)


def source_content_hash_full():
    """
    Full content-based SHA-256 manifest of all source files (dict).

    Returns {file_path: content_hash, ..., "_manifest_hash": overall_hash}.
    FAIL-CLOSED: missing files raise FileNotFoundError (HYD-04).
    Includes all real dependencies (HYD-05). Uses actual import sources
    (module.__file__) rather than hardcoded paths (ND-P1-4).

    Includes ac11_runner_common (shared orchestration, imported by both
    runners) and run_ac11_confirmatory (serial runner, when imported) so
    that changes to any executed module are detected by checkpoint/resume
    provenance validation.
    """
    required_module_names = [
        "ac11_runner_common",
        "dgp_ac",
        "stats_ac_ci",
        "stats_ac",
        "dev_tasks",
        "run_ac11_confirmatory_parallel",  # self
    ]
    # run_ac11_confirmatory is the serial runner; include it when imported.
    if "run_ac11_confirmatory" in sys.modules:
        required_module_names.append("run_ac11_confirmatory")
    manifest = {}
    h = hashlib.sha256()
    for mod_name in sorted(required_module_names):
        mod = sys.modules.get(mod_name)
        if mod is None:
            raise FileNotFoundError(
                f"source_content_hash_full: required module not imported: {mod_name}"
            )
        mod_file = getattr(mod, "__file__", None)
        if mod_file is None or not os.path.exists(mod_file):
            raise FileNotFoundError(
                f"source_content_hash_full: module {mod_name} has no real file: {mod_file!r}"
            )
        with open(mod_file, "rb") as f:
            content_hash = hashlib.sha256(f.read()).hexdigest()
        manifest[os.path.abspath(mod_file)] = content_hash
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
    "subsampling_studentized": 9,
    "hac_fixed_lag": 20,
    "hac_andrews": 21,
    "hac_prewhiten": 22,
}


def comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0):
    """Independent bootstrap seed per (series, DGP, method, beta1) computation.

    beta1_true is included so positive-control variants with different effect
    sizes (0.10 / 0.20 / 0.40) get distinct bootstrap streams.

    Formula: (series_seed × 1000003 + dtag × 1000 + mtag + btag) mod (2^31 − 1)
    where btag = int(round(beta1_true × 1000)) (0.0→0, 0.10→100, 0.20→200, 0.40→400).
    """
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    btag = int(round(float(beta1_true) * 1000))
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag + btag) % (2**31 - 1)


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
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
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
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
            batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, p=p)

    elif method_name == "wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
            distribution="rademacher", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="rademacher")

    elif method_name == "wild_bootstrap_studentized_mammen":
        out = stats_ac_ci.wild_bootstrap_studentized_ci_samples(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
            distribution="mammen", batch_size=batch_size)
        ci = stats_ac_ci.bootstrap_t_ci_from_t_samples(
            out["t_boot"], out["beta_obs"], out["se_obs"],
            conf_levels=ci_levels)
        _fill_bootstrap_results(results, ci, beta1_true, ci_levels, n_rep,
                                method_name, n_boot=n_boot, distribution="mammen")

    elif method_name == "dependent_wild_bootstrap_studentized_rademacher":
        out = stats_ac_ci.dependent_wild_bootstrap_studentized_ci_samples_v2(
            y, X, coef_index=1, n_bootstrap=n_boot,
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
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
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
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
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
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
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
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
            seed=comp_seed(cfg["dev_seed"], cfg["dgp_id"], cfg["method_name"], cfg["beta1_true"]),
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
def worker_process(worker_id, task_batch, base_seed, output_dir, series="confirm_A"):
    """
    Execute a batch of DGP × method tasks independently.

    Each task: (dgp_id, kind, beta1_true, method_name)
    Writes results to worker_{worker_id}_results.json
    """
    cfg = dict(CONFIG)
    cfg["dev_seed"] = base_seed

    # Provenance envelope fields for the worker checkpoint (ND-P1-2.3).
    worker_source_hash = source_content_hash_manifest()
    worker_prereg_hash = source_content_hash_preregistration()
    worker_schema_version = CONFIG.get("schema_version", CONFIG["code_version"])
    worker_exec_mode = cfg.get("execution_mode", "confirmatory")

    # Task manifest hash over this worker's assigned task batch (ND-P1-2.3).
    worker_task_manifest_hash = hashlib.sha256(
        json.dumps(sorted([task_key_str(task_identity(
            t[0], t[1], t[2], t[3])) for t in task_batch]),
            sort_keys=True).encode("utf-8")).hexdigest() if task_batch else None

    worker_results = {
        "worker_id": worker_id,
        "worker_uuid": str(uuid.uuid4()),
        "base_seed": base_seed,
        "series": series,
        "execution_mode": worker_exec_mode,
        "series_seed": base_seed,
        "task_manifest_hash": worker_task_manifest_hash,
        "schema_version": worker_schema_version,
        "code_version": CONFIG["code_version"],
        "source_content_hash": worker_source_hash,
        "prereg_hash": worker_prereg_hash,
        "config": CONFIG,
        "tasks_completed": [],
        "tasks_failed": [],
        "started_at": now_iso(),
        "finished_at": None,
    }

    # Resume support: load this worker's previous result file (if any) and
    # skip tasks already completed, so a re-run after a crash does not
    # recompute finished tasks and does not duplicate them.
    # P-02: NEVER load a checkpoint based on mere file existence — validate
    # compatibility first (seeds, hashes, config, schema).
    worker_path = os.path.join(output_dir, f"worker_{worker_id}_results.json")
    completed_keys = set()
    if os.path.exists(worker_path):
        try:
            prev = load_json(worker_path)
            # Fail-closed resume validation: series is required for a valid
            # worker checkpoint; never accept 'unknown' (D-5).
            prev_series = prev.get("series")
            if prev_series is None or str(prev_series).strip().lower() in ("unknown", "none", ""):
                raise CheckpointRejected(
                    f"worker {worker_id} resume: mandatory 'series' missing — REJECT.")
            validate_resume_compatibility(
                prev, cfg, base_seed, prev_series,
                current_exec_mode=cfg.get("execution_mode", "confirmatory"),
                current_series_seed=cfg.get("dev_seed"),
                current_task_manifest_hash=worker_results.get("task_manifest_hash"),
                context=f"worker {worker_id} resume",
                source_content_hash_manifest=source_content_hash_manifest,
                source_content_hash_preregistration=source_content_hash_preregistration,
            )
            # Defect 1 (resume): real comparison of computed preregistration
            # SHA-256 vs the pinned approved value, fail-closed.
            prereg_path = os.path.join(STAGING_WORKSPACE, PREREGISTRATION_FILENAME)
            ok, detail = verify_preregistration_identity(prereg_path)
            if not ok:
                raise CheckpointRejected(
                    f"worker {worker_id} resume: preregistration identity check "
                    f"failed: {detail} — REJECT (fail-closed).")
            prev_completed = prev.get("tasks_completed", [])
            worker_results["tasks_completed"] = list(prev_completed)
            for t in prev_completed:
                # Full task identity (4-tuple) — positive controls with different
                # beta1_true never collide (D-3 / D-4).
                completed_keys.add(normalize_task_key({
                    "dgp_id": t.get("dgp_id"),
                    "kind": t.get("kind", "unknown"),
                    "beta1_true": t.get("beta1_true", 0.0),
                    "method_name": t.get("method"),
                }))
            print(f"  Worker {worker_id}: resume loaded {len(completed_keys)} completed tasks")
        except Exception as e:
            print(f"  Worker {worker_id}: resume REJECTED ({e}); starting fresh")
            worker_results = {
                "worker_id": worker_id,
                "worker_uuid": str(uuid.uuid4()),
                "base_seed": base_seed,
                "series": series,
                "execution_mode": worker_exec_mode,
                "series_seed": base_seed,
                "task_manifest_hash": worker_task_manifest_hash,
                "schema_version": worker_schema_version,
                "code_version": CONFIG["code_version"],
                "source_content_hash": worker_source_hash,
                "prereg_hash": worker_prereg_hash,
                "config": CONFIG,
                "tasks_completed": [],
                "tasks_failed": [],
                "started_at": now_iso(),
                "finished_at": None,
            }

    for dgp_id, kind, beta1_true, method_name in task_batch:
        # Full task identity (4-tuple): (dgp_id, kind, beta1_true, method_name)
        # so positive controls with different effect sizes never collide (D-3 / D-4).
        task_key = task_identity(dgp_id, kind, beta1_true, method_name)
        # Resume: skip tasks already completed in this worker's result file.
        if task_key in completed_keys:
            continue
        t0 = time.time()
        task_record = {
            "dgp_id": dgp_id,
            "kind": kind,
            "beta1_true": beta1_true,
            "method": method_name,
            "task_key": [dgp_id, kind, beta1_true, method_name],
            "comp_seed": comp_seed(base_seed, dgp_id, method_name, beta1_true),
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
            cfg_iter["beta1_true"] = beta1_true_final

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
    """Build the ordered list of canonical task identities.

    Each task is a 4-tuple (dgp_id, kind, beta1_true, method_name) — the
    single canonical task identity used by task generation, worker, checkpoint,
    resume, merge, serial execution and manifests (D-3 / D-4).

    When dev_mode=True, return the fixed development task subset
    (dev_tasks.DEV_TASKS). The dev subset is NEVER used to derive the
    confirmatory expected keys (D-7).
    """
    if dev_mode:
        return [task_identity(*t) for t in DEV_TASKS]
    compute_list = []
    for (dgp_id, kind, beta1_true), methods in size_valid_map.items():
        if dgp_id == "AC-P9":
            # Descriptive only — not in coverage acceptance.
            continue
        for m in methods:
            if m in CONFIG["ci_methods"] or m in CONFIG["hac_methods"]:
                compute_list.append(task_identity(dgp_id, kind, beta1_true, m))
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


def merge_results(worker_files, output_dir, series, base_seed, expected_keys,
                  ci_levels=CONFIG["ci_levels"], n_rep=CONFIG["n_rep"],
                  worker_exit_ok=True):
    """
    Merge all worker results into canonical checkpoint.

    SAFE MERGE ARCHITECTURE (P-01 / D-6 / D-9):
      1. All worker files are read first.
      2. All task identifiers and configurations are validated.
      3. Missing tasks are checked.
      4. Duplicate tasks are checked.
      5. Unexpected tasks are checked.
      6. Hashes and seeds are checked.
      7. Worker exit codes are checked.
      8. Result integrity / quality is validated (D-10).
      9. The single merge-blocker decision is evaluated (same conditions in
         main() and merge_results() — no check exists in only one place).
      10. Only after successful validation is the canonical final JSON created.

    If any blocker condition is present, the canonical final results are NOT
    written. Partial results are saved separately with explicit status
    INCOMPLETE / BLOCKED. Atomic promotion (temp + os.replace) is used after
    successful validation.

    Task identity is the canonical 4-tuple
    (dgp_id, kind, beta1_true, method_name) so positive controls with
    different effect sizes never collide (D-3 / D-4).

    Returns (checkpoint, all_results_or_None). all_results is None when the
    merge is blocked (caller must not treat partial results as canonical).
    """
    all_results = {}
    completed_keys = set()
    duplicate_keys = []
    unexpected_keys = []
    missing_keys = set()
    seed_mismatches = []
    hash_mismatches = []
    corrupt_files = []
    task_integrity_issues = []
    results_integrity_ok = True

    # Canonical expected keys as full 4-tuples (never derived from a subset).
    expected_keys = [normalize_task_key(k) for k in expected_keys]
    norm_expected = set(expected_keys)

    # Task manifest hash — computed independently from the expected keys, never
    # from the executed subset (D-7).
    manifest_payload = json.dumps(sorted([task_key_str(k) for k in norm_expected]),
                                  sort_keys=True)
    task_manifest_hash = hashlib.sha256(manifest_payload.encode("utf-8")).hexdigest()

    expected_source_hash = source_content_hash_manifest()
    expected_prereg_hash = source_content_hash_preregistration()

    # ---- Phase 1: read all worker files ----
    worker_data = []
    for wf in worker_files:
        try:
            data = load_json(wf)
        except Exception as e:
            print(f"  ERROR: Cannot load worker file {wf}: {e}")
            corrupt_files.append(wf)
            continue
        worker_data.append((wf, data))

    # ---- Phase 2: validate provenance hashes (fail-closed) ----
    for wf, data in worker_data:
        worker_source = data.get("source_content_hash", data.get("source_hash"))
        worker_prereg = data.get("prereg_hash")
        if worker_source != expected_source_hash:
            hash_mismatches.append((wf, "source_hash", worker_source, expected_source_hash))
            print(f"  WARNING: source_hash mismatch in {wf}: {worker_source} != {expected_source_hash}")
        if worker_prereg != expected_prereg_hash:
            hash_mismatches.append((wf, "prereg_hash", worker_prereg, expected_prereg_hash))
            print(f"  WARNING: prereg_hash mismatch in {wf}: {worker_prereg} != {expected_prereg_hash}")

    # ---- Phase 3-7: validate tasks, seeds, duplicates, integrity ----
    for wf, data in worker_data:
        for task in data.get("tasks_completed", []):
            try:
                key = normalize_task_key({
                    "dgp_id": task.get("dgp_id"),
                    "kind": task.get("kind", "unknown"),
                    "beta1_true": task.get("beta1_true", 0.0),
                    "method_name": task.get("method"),
                })
            except Exception as e:
                task_integrity_issues.append(("unknown", "unknown", "unknown", f"bad_key:{e}"))
                results_integrity_ok = False
                print(f"  WARNING: Task with unparseable identity in {wf}: {e}")
                continue

            dgp_id, kind, beta1_true, method = key

            # Verify comp_seed formula is preserved (seed identity).
            expected_cs = comp_seed(base_seed, dgp_id, method, beta1_true)
            recorded_cs = task.get("comp_seed")
            if recorded_cs is not None and int(recorded_cs) != int(expected_cs):
                seed_mismatches.append((dgp_id, beta1_true, method, recorded_cs, expected_cs))
                print(f"  WARNING: comp_seed mismatch {dgp_id} beta1={beta1_true} {method}: "
                      f"recorded={recorded_cs} expected={expected_cs}")

            # Validate task identity against expected set (unexpected task).
            if key not in norm_expected:
                unexpected_keys.append(key)
                task_integrity_issues.append((dgp_id, beta1_true, method, "unexpected_task"))
                print(f"  WARNING: Unexpected task {dgp_id} beta1={beta1_true} {method}")

            if key in completed_keys:
                duplicate_keys.append(key)
                print(f"  WARNING: Duplicate result for {dgp_id} beta1={beta1_true} {method}")
                continue

            # Validate numerical results integrity (non-empty results).
            results = task.get("results")
            if results is None or not isinstance(results, dict) or len(results) == 0:
                task_integrity_issues.append((dgp_id, beta1_true, method, "empty_results"))
                results_integrity_ok = False
                print(f"  WARNING: Empty/missing results for {dgp_id} beta1={beta1_true} {method}")
                continue

            # Store results in an ORDER-INDEPENDENT structure. DGP-level
            # metadata never holds a single beta1_true (which would depend on
            # task processing order — D-4). beta1_true lives per method entry.
            if dgp_id not in all_results:
                all_results[dgp_id] = {
                    "kind": kind,
                    "beta1_true": None,            # per-method; see methods[*].true_beta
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
            d_entry["dgp_seeds"][str(beta1_true)] = task.get("dgp_seed")

            # ND-01: key methods by (method, beta1_true) so positive-control
            # variants with the same (dgp_id, method) but different beta1_true
            # are all preserved in the canonical output (no silent overwrite).
            method_key = f"{method}::beta1={beta1_true}"
            d_entry["methods"][method_key] = results
            completed_keys.add(key)

    # Detect missing and unexpected keys against the expected task set.
    missing_keys = norm_expected - completed_keys
    if missing_keys:
        print(f"  WARNING: {len(missing_keys)} missing computations:")
        for k in sorted(missing_keys):
            print(f"    {task_key_str(k)}")

    # ---- Phase 8: result integrity / quality validation (D-10) ----
    # Build expected methods per DGP from the full expected set.
    expected_methods = {}
    expected_dgps = set()
    for (d, k, b, m) in norm_expected:
        expected_dgps.add(d)
        expected_methods.setdefault(d, set()).add(m)
    quality_status, quality_reason, quality_details = quality_validate_results(
        all_results if all_results else {},
        expected_dgps, expected_methods, ci_levels, n_rep)

    # ---- Phase 9: single merge-blocker decision (D-6 / D-9) ----
    merge_blocker = merge_blocker_decision(
        worker_exit_ok=worker_exit_ok,
        corrupt_files=corrupt_files,
        missing_tasks=list(missing_keys),
        duplicate_tasks=duplicate_keys,
        unexpected_tasks=unexpected_keys,
        hash_mismatch=hash_mismatches,
        seed_mismatch=seed_mismatches,
        config_mismatch=[],  # config validated per-worker at provenance stage
        merge_blocker_flag=False,
        missing_required_file=[],
        result_integrity_ok=results_integrity_ok,
        quality_status=quality_status,
    )
    # Any quality failure other than PASS is also a blocker for canonical.
    if quality_status not in ("PASS",):
        merge_blocker = True

    status = "BLOCKED" if merge_blocker else "OK"

    # Compute merge hash for integrity (over validation metadata, not results).
    checkpoint = {
        "series": series,
        "base_seed": base_seed,
        "execution_mode": CONFIG.get("execution_mode"),
        "series_seed": base_seed,
        "task_manifest_hash": task_manifest_hash,
        "source_hash": expected_source_hash,
        "prereg_hash": expected_prereg_hash,
        "schema_version": CONFIG.get("schema_version", CONFIG.get("code_version")),
        "code_version": CONFIG["code_version"],
        "config": CONFIG,
        "total_tasks_expected": len(norm_expected),
        "total_tasks_completed": len(completed_keys),
        "total_tasks_missing": len(missing_keys),
        "total_duplicates": len(duplicate_keys),
        "total_unexpected": len(unexpected_keys),
        "total_seed_mismatches": len(seed_mismatches),
        "total_hash_mismatches": len(hash_mismatches),
        "total_corrupt_worker_files": len(corrupt_files),
        "total_task_integrity_issues": len(task_integrity_issues),
        "merge_blocker": merge_blocker,
        "status": status,
        "quality_status": quality_status,
        "quality_reason": quality_reason,
        "missing_keys": [list(k) for k in sorted(missing_keys)],
        "duplicate_keys": [list(k) for k in duplicate_keys],
        "unexpected_keys": [list(k) for k in unexpected_keys],
        "seed_mismatches": [[str(x) for x in k] for k in seed_mismatches],
        "hash_mismatches": [[str(x) for x in k] for k in hash_mismatches],
        "task_integrity_issues": [[str(x) for x in k] for k in task_integrity_issues],
        "corrupt_worker_files": corrupt_files,
        "dgps": all_results if not merge_blocker else {},
        "partial_results": all_results if merge_blocker else None,
        "merge_hash": None,
        "merged_at": now_iso(),
        "worker_sources": worker_files,
    }

    checkpoint_copy = dict(checkpoint)
    checkpoint_copy["merge_hash"] = None
    checkpoint_serialized = json.dumps(checkpoint_copy, sort_keys=True, default=str)
    checkpoint["merge_hash"] = hashlib.sha256(checkpoint_serialized.encode("utf-8")).hexdigest()

    # Deterministic output paths isolated per series + run (D-7 / D-8).
    run_id = make_run_id()
    paths = output_paths_for_series(output_dir, series, run_id, dev_mode=False)
    checkpoint_path = paths["checkpoint"]

    # Always write the checkpoint (audit trail), but ONLY write canonical
    # final results after successful validation (atomic promotion, D-2).
    atomic_save_json(checkpoint, checkpoint_path)

    canonical_allowed_now = canonical_allowed(
        completed_keys, norm_expected, set(), worker_exit_ok, merge_blocker)

    if (not merge_blocker) and quality_status == "PASS" and canonical_allowed_now:
        # Phase 10: atomic promotion — write canonical final results.
        canonical_path = paths["canonical"]
        atomic_save_json(all_results, canonical_path)
        # Publish the current link only after successful validation (D-8).
        link_path = os.path.join(output_dir, f"ci_coverage_confirmatory_{series.lower()}_current.json")
        publish_current_link(paths["run_dir"], canonical_path, link_path)
        print(f"\nMerge OK: {len(completed_keys)}/{len(norm_expected)} tasks. "
              f"Canonical results written atomically to {canonical_path}.")
        all_results_out = all_results
    else:
        # Blocked / incomplete: save partial results separately with explicit
        # status. Canonimal results NOT written (D-2).
        partial_status = "BLOCKED" if merge_blocker else "INCOMPLETE"
        partial_path = paths["partial"]
        partial_payload = {
            "status": partial_status,
            "series": series,
            "base_seed": base_seed,
            "run_id": run_id,
            "merge_blocker": bool(merge_blocker),
            "quality_status": quality_status,
            "quality_reason": quality_reason,
            "total_tasks_expected": len(norm_expected),
            "total_tasks_completed": len(completed_keys),
            "total_tasks_missing": len(missing_keys),
            "total_duplicates": len(duplicate_keys),
            "total_unexpected": len(unexpected_keys),
            "corrupt_worker_files": corrupt_files,
            "dgps": all_results,
            "merged_at": now_iso(),
        }
        atomic_save_json(partial_payload, partial_path)
        print(f"\n*** MERGE {partial_status} — canonical results NOT written ***")
        print(f"  Missing: {len(missing_keys)}, Duplicates: {len(duplicate_keys)}")
        print(f"  Unexpected: {len(unexpected_keys)}")
        print(f"  Seed mismatches: {len(seed_mismatches)}, Hash mismatches: {len(hash_mismatches)}")
        print(f"  Corrupt worker files: {len(corrupt_files)}")
        print(f"  Task integrity issues: {len(task_integrity_issues)}")
        print(f"  Quality: {quality_status} — {quality_reason}")
        print(f"  Partial results saved to: {partial_path} (status={partial_status})")
        print(f"  Checkpoint: {checkpoint_path}")
        all_results_out = None  # caller must not treat partial as canonical

    print(f"Checkpoint: {checkpoint_path}")
    print(f"Merge hash: {checkpoint['merge_hash']}")

    return checkpoint, all_results_out


# ---------------------------------------------------------------------------
# Serial baseline (for identity comparison)
# ---------------------------------------------------------------------------
def run_serial(series, size_valid_map, base_seed, output_dir_root, dev_mode=False):
    """Run all tasks serially (baseline for identity verification).

    Canonical output is written ONLY when every expected task completed
    successfully AND quality validation passes (D-2, D-10, ND-P1-5).
    Tasks that raise are recorded as failed and do NOT produce canonical
    output; partial results go to a separate *_PARTIAL_*.json file with an
    explicit status.

    The checkpoint is a provenance envelope (ND-P1-2), not raw all_results,
    so a repeat run can accept its own compatible checkpoint via
    validate_resume_compatibility.

    Parameters
    ----------
    output_dir_root : str
        Root output directory (e.g. CONFIG["output_dir"]). The per-run
        run_dir and the stable resume_checkpoint are derived here by a
        SINGLE call to output_paths_for_series — no double nesting
        (ND-P1-2.4).

    Returns (all_results, run_status) where run_status is a dict with
    "complete", "failed_keys", "status" ("PASS"/"INCOMPLETE"/"BLOCKED").
    """
    cfg = dict(CONFIG)
    cfg["dev_seed"] = base_seed
    cfg["execution_mode"] = "dev" if dev_mode else "confirmatory"

    # Fail-closed: series seed must exist in the approved configuration (D-3).
    if series not in CONFIG.get("seeds", {}):
        raise KeyError(f"run_serial: no approved seed for series '{series}' in CONFIG['seeds']")

    compute_list = build_compute_list(size_valid_map, base_seed, dev_mode=dev_mode)
    expected_keys = set(compute_list)
    all_results = {}
    completed_keys = set()
    failed_keys = set()
    t0 = time.time()

    # Provenance envelope fields (computed once, fail-closed).
    source_hash = source_content_hash_manifest()
    prereg_hash = source_content_hash_preregistration()
    task_manifest_hash = hashlib.sha256(
        json.dumps(sorted([task_key_str(k) for k in expected_keys]),
                   sort_keys=True).encode("utf-8")).hexdigest()
    configuration_hash = hashlib.sha256(
        json.dumps(cfg, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    schema_version = CONFIG.get("schema_version", CONFIG["code_version"])

    # Resume support — fail-closed validation (D-5, ND-P1-2).
    # SINGLE call to output_paths_for_series: run_dir is per-run,
    # resume_checkpoint is stable per series (no double nesting).
    run_id = make_run_id()
    paths = output_paths_for_series(output_dir_root, series, run_id,
                                    dev_mode=dev_mode)
    # Stable resume checkpoint per series (D-3): re-runs after a crash resume
    # from this location regardless of run_id. Resume validation (D-5) still
    # rejects checkpoints with different seeds/hashes/config.
    checkpoint_path = paths["resume_checkpoint"]
    os.makedirs(paths["resume_dir"], exist_ok=True)

    if os.path.exists(checkpoint_path):
        try:
            checkpoint_data = load_json(checkpoint_path)
            validate_resume_compatibility(
                checkpoint_data, CONFIG, CONFIG["seeds"][series], series,
                current_exec_mode=cfg["execution_mode"],
                current_series_seed=base_seed,
                current_task_manifest_hash=task_manifest_hash,
                context=f"serial {series} resume (run_serial)",
                source_content_hash_manifest=source_content_hash_manifest,
                source_content_hash_preregistration=source_content_hash_preregistration,
            )
            stored_dgps = checkpoint_data.get("dgps", checkpoint_data)
            all_results = stored_dgps
            # Reconstruct completed keys using the FULL task identity.
            for d_id, d_data in all_results.items():
                kind = d_data.get("kind", "unknown")
                for m_key in (d_data.get("methods", {}) or {}):
                    b = parse_beta1_from_method_key(m_key)
                    if b is None:
                        continue
                    m_name = m_key.split("::")[0] if "::" in m_key else m_key
                    completed_keys.add(task_identity(d_id, kind, b, m_name))
            print(f"  Resume: loaded {len(completed_keys)} completed computations "
                  f"from stable checkpoint {checkpoint_path}")
        except Exception as e:
            print(f"  Resume REJECTED ({e}); starting fresh")
            all_results = {}
            completed_keys = set()

    for i, (dgp_id, kind, beta1_true, method) in enumerate(compute_list):
        task_key = task_identity(dgp_id, kind, beta1_true, method)
        if task_key in completed_keys:
            print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
                  f"SKIP (already completed, resume)")
            continue

        task_t0 = time.time()
        y, X, beta1_true_final, dgp_seed = generate_confirmatory_data(
            dgp_id, kind, beta1_true, base_seed)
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
            print(f"  ERROR {dgp_id} beta1={beta1_true} {method}: {e}")
            failed_keys.add(task_key)
            # Record the failed task for the partial-output audit trail.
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
            all_results[dgp_id]["methods"][f"{method}::beta1={beta1_true}"] = {
                "error": str(e), "failed": True, "true_beta": float(beta1_true),
            }
            continue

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
        d_entry["methods"][f"{method}::beta1={beta1_true}"] = ci_results
        completed_keys.add(task_key)

        # Checkpoint after each task for crash recovery.
        # ND-P1-2 FIX: write a provenance ENVELOPE (not raw all_results) so
        # that validate_resume_compatibility can accept this checkpoint on
        # resume. Result payload is stored under "dgps".
        checkpoint_envelope = {
            "schema_version": schema_version,
            "code_version": CONFIG["code_version"],
            "base_seed": base_seed,
            "series": series,
            "series_seed": base_seed,
            "execution_mode": cfg["execution_mode"],
            "source_content_hash": source_hash,
            "prereg_hash": prereg_hash,
            "task_manifest_hash": task_manifest_hash,
            "configuration_hash": configuration_hash,
            "config": cfg,
            "completed_tasks": [list(k) for k in sorted(completed_keys)],
            "dgps": all_results,  # result payload (separate from metadata)
        }
        save_json(checkpoint_envelope, checkpoint_path)

        elapsed = time.time() - task_t0
        n_pass = sum(1 for v in ci_results.values() if v.get("pass_mc_ci", False))
        n_total = len(ci_results)
        status = "PASS" if n_pass == n_total else ("PARTIAL" if n_pass > 0 else "FAIL")
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"({n_pass}/{n_total} pass) [{elapsed:.1f}s] {status}")

        del y, X, ci_results

    # ---- Quality validation before canonical promotion (ND-P1-5) ----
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

    # Canonical output ONLY when complete AND quality PASS (D-2, D-10, ND-P1-5).
    if canonical_ok:
        canonical_path = paths["canonical"]
        atomic_save_json(all_results, canonical_path)
        link_name = (f"ci_coverage_dev_{series.lower()}_current.json" if dev_mode
                     else f"ci_coverage_confirmatory_{series.lower()}_current.json")
        link_path = os.path.join(paths["run_dir"], link_name)
        publish_current_link(paths["run_dir"], canonical_path, link_path)
        run_status = {"complete": True, "failed_keys": [], "status": "PASS",
                      "canonical": canonical_path,
                      "quality_status": quality_status,
                      "quality_reason": quality_reason}
        print(f"\nSerial {series} complete: {len(completed_keys)}/{len(expected_keys)} tasks. "
              f"Canonical results written atomically to {canonical_path}.")
        print(f"  Quality: {quality_status} — {quality_reason}")
    else:
        partial_status = "INCOMPLETE" if failed_keys or not expected_keys.issubset(completed_keys) else "OK"
        partial_path = paths["partial"]
        atomic_save_json({
            "status": partial_status,
            "series": series,
            "run_id": run_id,
            "base_seed": base_seed,
            "dev_mode": dev_mode,
            "schema_version": schema_version,
            "code_version": CONFIG["code_version"],
            "source_content_hash": source_hash,
            "prereg_hash": prereg_hash,
            "task_manifest_hash": task_manifest_hash,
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
        print(f"\n*** Serial {series} {partial_status} — canonical results NOT written ***")
        print(f"  Completed: {len(completed_keys)}/{len(expected_keys)}")
        print(f"  Failed: {len(failed_keys)}")
        print(f"  Quality: {quality_status} — {quality_reason}")
        print(f"  Partial results saved to: {partial_path}")

    return all_results, run_status


def run_diagnostic_serial(series, size_valid_map, base_seed=None, output_dir_root=None):
    """Run diagnostic-only (Variant A) serial computation for one series.

    FAIL-CLOSED: the diagnostic base seed is loaded from the owner-approved
    diagnostic seed allocation. If missing/invalid/forbidden, load fails with
    SystemExit before any data generation. The supplied ``base_seed`` argument
    is deliberately ignored as an authorization source: diagnostic execution
    MUST NOT consume confirmatory series seeds (CONFIG["seeds"][confirm_A|
    confirm_B]) or the dev seed.

    Produces per-cell covered/total, exact Clopper–Pearson intervals and
    MC band screening flags. No method-level / family-level PASS. Status is
    DIAGNOSTIC_RUN_COMPLETED only when all expected cells complete and the
    diagnostic report is written.

    STATISTICAL_VALIDATION_APPROVED is impossible under Variant A by design.
    """
    allocation = load_diagnostic_allocation()
    diag_seed = int(allocation["seed"])
    print(f"Diagnostic seed allocation: {allocation['allocation_id']} "
          f"(seed={diag_seed}, source={allocation['rng_method']})")
    if output_dir_root is None:
        output_dir_root = CONFIG["output_dir"]
    cfg = dict(CONFIG)
    cfg["execution_mode"] = "diagnostic"

    cp_confidence_level = float(CONFIG["diagnostic_confidence_level"])

    run_id = make_run_id()
    paths = output_paths_for_series(output_dir_root, series, run_id,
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
    all_results = {}
    completed_keys = set()
    failed_keys = set()

    # --- Fail-closed provenance envelope (computed ONCE) ---
    source_hash = source_content_hash_manifest()
    prereg_hash = source_content_hash_preregistration()
    task_manifest_hash = hashlib.sha256(
        json.dumps(sorted([task_key_str(k) for k in expected_keys]),
                   sort_keys=True).encode("utf-8")).hexdigest()
    configuration_hash = hashlib.sha256(
        json.dumps(cfg, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    schema_version = CONFIG.get("schema_version", CONFIG["code_version"])

    print(f"\n=== Diagnostic {series} (seed={diag_seed}, Variant A, serial) ===")
    print(f"Diagnostic cells: {len(compute_list)}")
    print(f"Clopper–Pearson confidence level: {cp_confidence_level}")
    print(f"Run ID: {run_id}")
    print(f"Output dir (isolated): {output_dir}")
    print(f"Checkpoint: {paths['resume_checkpoint']}")

    start_time = time.time()

    # --- Resume support: fail-closed validation (D-5, prereg §13) ---
    checkpoint_path = paths["resume_checkpoint"]
    if os.path.exists(checkpoint_path):
        try:
            checkpoint_data = load_json(checkpoint_path)
            validate_resume_compatibility(
                checkpoint_data, cfg, diag_seed, series,
                current_exec_mode="diagnostic",
                current_series_seed=diag_seed,
                current_task_manifest_hash=task_manifest_hash,
                context=f"diagnostic {series} resume",
                source_content_hash_manifest=source_content_hash_manifest,
                source_content_hash_preregistration=source_content_hash_preregistration,
            )
            stored_dgps = checkpoint_data.get("dgps", checkpoint_data)
            all_results = stored_dgps
            for d_id, d_data in stored_dgps.items():
                kind_s = d_data.get("kind", "unknown")
                for m_key in (d_data.get("methods", {}) or {}):
                    b = parse_beta1_from_method_key(m_key)
                    if b is None:
                        continue
                    m_name = m_key.split("::")[0] if "::" in m_key else m_key
                    completed_keys.add(task_identity(d_id, kind_s, b, m_name))
            print(f"  Resume: loaded checkpoint with {len(completed_keys)} "
                  f"completed computations")
        except Exception as e:
            print(f"  Resume REJECTED ({e}); starting fresh")
            all_results = {}
            completed_keys = set()

    for i, (dgp_id, kind, beta1_true, method) in enumerate(compute_list):
        task_key = task_identity(dgp_id, kind, beta1_true, method)
        if task_key in completed_keys:
            print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
                  f"SKIP (already completed, resume)")
            continue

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
            print(f"  ERROR {dgp_id} beta1={beta1_true} {method}: {e}")
            failed_keys.add(task_key)
            continue

        # Convert each conf-level cell to Variant A diagnostic schema.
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

        # --- Checkpoint after each computation (prereg §13, no double-count) ---
        checkpoint_envelope = {
            "schema_version": schema_version,
            "code_version": CONFIG["code_version"],
            "base_seed": diag_seed,
            "series": series,
            "series_seed": diag_seed,
            "execution_mode": "diagnostic",
            "source_content_hash": source_hash,
            "prereg_hash": prereg_hash,
            "task_manifest_hash": task_manifest_hash,
            "configuration_hash": configuration_hash,
            "config": cfg,
            "completed_tasks": [list(k) for k in sorted(completed_keys)],
            "dgps": all_results,
            "heartbeat": now_iso(),
            "completed_count": len(completed_keys),
            "expected_count": len(expected_keys),
        }
        save_json(checkpoint_envelope, checkpoint_path)

        n_cells = len(diag_cells)
        n_in_band = sum(1 for c in diag_cells.values() if c["mc_in_band"])
        cov95 = diag_cells.get("95%", {}).get("coverage", float("nan"))
        elapsed = time.time() - start_time
        print(f"  [{i+1:3d}/{len(compute_list)}] {dgp_id:10s} {method:45s} "
              f"cov95={cov95:.4f} ({n_in_band}/{n_cells} in-band) "
              f"diagnostic [{elapsed:.0f}s elapsed]")

    elapsed_total = time.time() - start_time

    # Diagnostic completion: all expected keys computed, no failures.
    complete = (not failed_keys) and expected_keys.issubset(completed_keys)
    status = DIAGNOSTIC_RUN_COMPLETED if complete else "DIAGNOSTIC_INCOMPLETE"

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

    diagnostic_path = paths["canonical"]
    atomic_save_json(diagnostic_payload, diagnostic_path)
    link_path = os.path.join(output_dir,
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


# ---------------------------------------------------------------------------
# Seed routing (AC-11 remediation: confirmatory seeds come exclusively from
# CONFIG["seeds"][series]; dev_seed is NEVER a confirmatory seed).
# ---------------------------------------------------------------------------
def resolve_dev_base_seed(args_seed, config):
    """
    Resolve the base seed for a DEVELOPMENT run.

    DEV uses CONFIG["dev_seed"] by default (preregistration v1.3.0-AC11 §6,
    element 13). An explicit --seed is allowed for development (exploratory
    only) and overrides the default.
    """
    if args_seed is not None:
        return int(args_seed)
    if "dev_seed" not in config:
        raise SystemExit(
            "DEV: CONFIG['dev_seed'] is missing — refusing to start workers.")
    return int(config["dev_seed"])


def resolve_confirmatory_base_seed(series, args_seed, config):
    """
    Resolve the base seed for a CONFIRMATORY run.

    Per preregistration v1.4.0-AC11 §11, confirmatory series seeds come
    EXCLUSIVELY from CONFIG["seeds"][series]:
      confirm_A = 555774268 (NEW, fresh), confirm_B = 2026112704 (RESERVED).
    Seed 2026112703 is CONSUMED — prohibited for reuse.
    dev_seed (2026112701) is NEVER a confirmatory seed.

    - If --seed is omitted, the approved series seed is used automatically.
    - If --seed is provided, it must exactly match CONFIG["seeds"][series];
      otherwise execution is blocked before any worker starts
      (seed-collision rule, element 15).
    - If the series has no approved key in CONFIG["seeds"], execution is
      blocked with an explicit error.

    Returns the resolved base_seed, or raises SystemExit on any mismatch /
    missing configuration.
    """
    seeds = config.get("seeds", {})
    if not isinstance(seeds, dict) or series not in seeds:
        raise SystemExit(
            f"CONFIRMATORY: no approved seed for series '{series}' in "
            f"CONFIG['seeds'] — refusing to start workers. "
            f"Available series seeds: "
            f"{list(seeds.keys()) if isinstance(seeds, dict) else 'none'}."
        )
    approved_seed = int(seeds[series])
    if args_seed is not None:
        if int(args_seed) != approved_seed:
            raise SystemExit(
                f"CONFIRMATORY seed collision: --seed {args_seed} does not "
                f"match the approved seed for series '{series}' "
                f"({approved_seed}). A confirmatory run may only use the "
                f"preregistered series seed. Run without --seed, or pass "
                f"--seed {approved_seed}."
            )
    return approved_seed


def _load_hypothesis_registry():
    """Load the real Hypothesis Registry for Experiment Gate integration.

    Returns a registry object with a get_hypothesis(hypothesis_id) method,
    or None if no real registry is available (gate stays BLOCKED).

    Does NOT create a fake/test registry — returns None when the real
    registry cannot be loaded, preserving fail-closed behavior.
    """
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
            # (defect 3: no dependence on a pre-imported serial runner).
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
        if pinned_key not in pinned:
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


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="AC-11 Parallel CI Coverage Runner (staging)")
    parser.add_argument("--workers", type=int, default=4,
                        help="Number of parallel workers (default: 4)")
    parser.add_argument("--seed", type=int, default=None,
                        help="Base seed. DEV: defaults to CONFIG['dev_seed'] "
                             "(2026112701). CONFIRMATORY: if provided, must "
                             "exactly match CONFIG['seeds'][series]; if "
                             "omitted, the approved series seed is used "
                             "automatically. dev_seed is NEVER a confirmatory "
                             "seed.")
    parser.add_argument("--series", type=str, default="confirm_A",
                        choices=["confirm_A", "confirm_B"],
                        help="Validation series (default: confirm_A)")
    parser.add_argument("--mode", type=str, default="parallel",
                        choices=["parallel", "serial", "benchmark"],
                        help="Execution mode (default: parallel)")
    parser.add_argument("--dev", action="store_true",
                        help="Use the fixed development task subset (benchmark only, seed 2026112701)")
    parser.add_argument("--diagnostic", action="store_true",
                        help="Run diagnostic-only (Variant A) instead of confirmatory: "
                             "per-cell covered/total, exact Clopper–Pearson intervals, "
                             "MC band screening flags only — no PASS, no validity claim.")
    parser.add_argument("--output-dir", type=str, default=None,
                        help="Output directory (default: <code dir>/results)")
    args = parser.parse_args()

    # ------------------------------------------------------------------
    # STOP-file guard (D-12): exact comparison, unreadable -> halt,
    # never fail-open. Tested only on isolated copies; the real
    # user_data/autonomous_stop.txt is never modified. Path via unified
    # HYBRID root (same for GITHUB and RC staging layouts).
    # ------------------------------------------------------------------
    STOP_FILE = stop_path()
    enforce_stop(STOP_FILE, context="AC-11 parallel runner")

    # Owner authorization applies to any experimental execution (dev included).
    ok, detail = check_owner_authorization()
    if not ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: {detail}. Execution blocked (fail-closed)."
        )
    print(f"Owner Authorization: {detail}")

    # Preregistration identity: real SHA-256 vs pinned approved value.
    # Checked at new launch, at resume, and before any worker starts.
    prereg_path = os.path.join(STAGING_WORKSPACE, PREREGISTRATION_FILENAME)
    ok, detail = verify_preregistration_identity(prereg_path)
    if not ok:
        raise SystemExit(
            f"GOVERNANCE GUARD: Preregistration identity check failed: {detail}. "
            f"A DRAFT must never be treated as approved or frozen."
        )
    print(f"Preregistration identity: {detail}")

    # 2. Experiment Gate and execution mode.
    #    Confirmatory requires can_run_confirmatory=ALLOW (critic APPROVED,
    #    Research Status lifted). Diagnostic-only (Variant A, --diagnostic)
    #    requires can_run_diagnostic() ALLOW — no critic signoff, no
    #    confirmatory permission, Research Status = PAUSED is acceptable
    #    because diagnostic is not confirmatory.
    #    DEV mode is exploratory-only and does not require any gate.
    if not args.dev:
        execution_mode = "diagnostic" if args.diagnostic else "confirmatory"

        if execution_mode == "diagnostic":
            # Diagnostic-only: STOP + owner + state anchor + preregistration
            # + release-lock checks already done. Research Status check is
            # NOT required to lift PAUSED (diagnostic is not confirmatory).
            # No critic signoff, no claim-bearing permission.
            registry = load_real_hypothesis_registry()
            if registry is None:
                raise SystemExit(
                    "GOVERNANCE GUARD: Real Hypothesis Registry not available — "
                    "cannot verify hypothesis registration for diagnostic mode. "
                    "Refusing to start (fail-closed)."
                )
            gate = ExperimentGate(registry=registry,
                                  permitted_data_sources=["synthetic"])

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
            # Confirmatory: Global Research Status must be lifted from PAUSED.
            ok, detail = check_global_research_status()
            if not ok:
                raise SystemExit(
                    f"GOVERNANCE GUARD: {detail}. Confirmatory execution blocked."
                )
            print(f"Global Research Status: {detail}")

            # Governance state integrity anchor (confirmatory only).
            ok, detail = verify_governance_state_anchor()
            if not ok:
                raise SystemExit(
                    f"GOVERNANCE GUARD: State file integrity check failed: {detail}. "
                    f"Confirmatory execution blocked (fail-closed)."
                )
            print(f"State file integrity: {detail}")
            # Load the authoritative Experiment Gate and the real Hypothesis
            # Registry (never a test fixture, never inline-constructed).
            registry = load_real_hypothesis_registry()
            if registry is None:
                raise SystemExit(
                    "GOVERNANCE GUARD: Real Hypothesis Registry not available — "
                    "cannot verify hypothesis registration and critic signoff. "
                    "Refusing to start (fail-closed)."
                )
            gate = ExperimentGate(registry=registry,
                                  permitted_data_sources=["synthetic"])

            # Read REAL critic approval records from the authoritative registry.
            # critic_signoff / critic_id are never faked and never taken from CLI.
            # If no APPROVED review exists, both stay None and the gate BLOCKs.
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
                    f"(critic signoff APPROVED, registered hypothesis, fixed data/params)."
                )
            print(f"Experiment Gate (confirmatory): {verdict.verdict} — {verdict.reason}")

    # Runtime provenance: pin the exact loaded Experiment Gate and Hypothesis
    # Registry (actually loaded modules of this entrypoint). A missing module
    # -> BLOCK, never skip.
    prov = get_runtime_provenance()
    if prov.get("experiment_gate", {}).get("missing"):
        raise SystemExit(
            "PROVENANCE BLOCK: Experiment Gate module not found at runtime — "
            "refusing to start."
        )
    if prov.get("hypothesis_registry", {}).get("missing"):
        raise SystemExit(
            "PROVENANCE BLOCK: Hypothesis Registry module not found at runtime — "
            "refusing to start."
        )
    print(f"Runtime provenance: Experiment Gate={prov['experiment_gate']['sha256'][:16]}..., "
          f"Hypothesis Registry={prov['hypothesis_registry']['sha256'][:16]}...")

    # Provenance: verify actual source SHA-256 against pinned release manifest
    # via the SHARED fail-closed check (identical function to the serial
    # runner — one code path, one gate path, one manifest). run_ac11_confirmatory
    # is imported lazily here; by the time main() runs the circular import
    # between the two entrypoints is already resolved.
    try:
        __import__("run_ac11_confirmatory")
    except Exception:
        pass
    verify_runtime_provenance_against_manifest()

    # 9. Release-lock verification (fail-closed).
    #    Executes BEFORE any computation, checkpoint read, worker creation or
    #    output promotion. Binds: preregistration path, source manifest path,
    #    code version, protocol version, task manifest hash and seed allocation.
    #    Uses runtime CONFIG values — no hardcoded expected values that differ
    #    from CONFIG. The frozen v1.4.0-AC11 remains the governance anchor for
    #    confirmatory identity; the RC4 draft + RC3 release lock are verified
    #    here only because the runtime actually verifies them.
    if not args.dev:
        lock_path = os.path.join(STAGING_WORKSPACE, RELEASE_LOCK_FILENAME)
        rc4_draft_path = os.path.join(STAGING_WORKSPACE, CONFIG["rc4_draft_filename"])
        manifest_path = os.path.join(STAGING_ROOT, "AC11_SOURCE_MANIFEST_SHA256.json")

        # Task manifest hash over the canonical confirmatory compute list (computed
        # here, before any worker starts, so the lock check precedes all compute).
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

    # ------------------------------------------------------------------
    # Output directory: series-isolated + run-isolated (D-8, D-12).
    # Series A and Series B never share a directory, so one Series can
    # never overwrite the other Series' data.
    # ------------------------------------------------------------------
    output_dir_root = args.output_dir if args.output_dir else CONFIG["output_dir"]
    os.makedirs(output_dir_root, exist_ok=True)

    series = args.series
    n_workers = args.workers
    dev_mode = args.dev
    size_valid_map = dict(DGP_SIZE_VALID_CI)

    # Seed routing:
    #   - dev: CONFIG['dev_seed'] only.
    #   - diagnostic (Variant A): NEVER read CONFIG['seeds'][series] or dev_seed;
    #     the validated diagnostic allocation supplies the base seed inside
    #     run_diagnostic_serial. base_seed is intentionally left None here.
    #   - confirmatory: CONFIG['seeds'][series] only; --seed must match exactly.
    if dev_mode:
        base_seed = resolve_dev_base_seed(args.seed, CONFIG)
    elif execution_mode == "diagnostic":
        base_seed = None  # diagnostic seed comes exclusively from the allocation
    else:
        base_seed = resolve_confirmatory_base_seed(series, args.seed, CONFIG)

    run_id = make_run_id()
    paths = output_paths_for_series(output_dir_root, series, run_id,
                                    dev_mode=dev_mode)
    output_dir = paths["run_dir"]
    os.makedirs(output_dir, exist_ok=True)

    # ND-P1-1 FIX: compute_list must be defined for BOTH dev and confirmatory
    # branches before either branch uses it. Build it once here with the
    # appropriate dev_mode flag; expected_keys is then derived per-branch
    # (dev -> DEV_EXPECTED_MANIFEST, confirmatory -> full compute_list).
    compute_list = build_compute_list(size_valid_map, base_seed, dev_mode=dev_mode)

    # D-7: development mode can NEVER write to the confirmatory namespace.
    # Dev uses separate directory, checkpoint names, manifest and
    # canonical-development filenames. A dev run writing a confirmatory
    # filename is rejected before any computation or write.
    if dev_mode:
        if paths["mode_dir"] != "dev":
            raise SystemExit(
                "D-7 violation: --dev resolved to a non-dev output directory. "
                "Development runs are confined to the dev namespace.")
        # Independent dev expected manifest (NOT derived from DEV_TASKS subset
        # being executed — D-7).
        try:
            from dev_tasks import DEV_EXPECTED_MANIFEST  # noqa: E402
        except ImportError as e:
            raise SystemExit(f"D-7: dev expected manifest unavailable: {e}")
        dev_expected = {normalize_task_key(k) for k in DEV_EXPECTED_MANIFEST}
        expected_keys = dev_expected
        print(f"=== AC-11 Parallel CI Coverage Runner ({CONFIG['code_version']}) ===")
        print(f"MODE: DEVELOPMENT (isolated dev namespace — NOT confirmatory)")
        print(f"Mode: {args.mode}, Workers: {n_workers}, Series: {series}, Seed: {base_seed}")
        print(f"Dev tasks: {len(compute_list)}, Dev expected keys: {len(dev_expected)}")
        print(f"Output dir (dev, isolated): {output_dir}")
    else:
        expected_keys = set(compute_list)
        execution_mode = "diagnostic" if args.diagnostic else "confirmatory"
        print(f"=== AC-11 Parallel CI Coverage Runner ({CONFIG['code_version']}) ===")
        if execution_mode == "diagnostic":
            print(f"MODE: DIAGNOSTIC-ONLY (Variant A — no PASS, no validity claim)")
        else:
            print(f"MODE: CONFIRMATORY (full AC-11 matrix)")
        print(f"Mode: {args.mode}, Workers: {n_workers}, Series: {series}, Seed: {base_seed}")
        if execution_mode == "diagnostic":
            print(f"Diagnostic tasks: {len(compute_list)}")
        else:
            print(f"Confirmatory tasks: {len(compute_list)}")
        print(f"Output dir ({execution_mode}, isolated): {output_dir}")

    print(f"Run ID: {run_id}")
    print(f"Source hash: {source_hash()[:16]}...")
    print(f"Start: {now_iso()}")
    print()

    # Diagnostic-only execution takes precedence over the parallel/serial/
    # benchmark mode selection. Diagnostic is serial by construction (no
    # claim-bearing parallel output).
    if args.diagnostic:
        print("\n--- Diagnostic-only serial execution (Variant A) ---")
        t0 = time.time()
        results, run_status = run_diagnostic_serial(series, size_valid_map,
                                                     base_seed, output_dir_root)
        elapsed = time.time() - t0
        print(f"Diagnostic serial complete in {elapsed:.1f}s ({elapsed/60:.1f} min)")
        if not run_status["complete"]:
            print(f"\n*** DIAGNOSTIC {run_status['status']} — report NOT complete ***")
            sys.exit(4)
        return

    if args.mode == "serial":
        print("\n--- Serial execution (baseline) ---")
        t0 = time.time()
        # ND-P1-2.4 FIX: pass output_dir_root (not per-run output_dir) so
        # run_serial calls output_paths_for_series exactly once — no double
        # nesting, stable resume_checkpoint per series.
        results, run_status = run_serial(series, size_valid_map, base_seed,
                                         output_dir_root, dev_mode=dev_mode)
        elapsed = time.time() - t0
        print(f"Serial complete in {elapsed:.1f}s ({elapsed/60:.1f} min)")
        if not run_status["complete"]:
            print(f"\n*** SERIAL {run_status['status'].upper()} — canonical NOT written ***")
            sys.exit(4)
        return

    elif args.mode == "benchmark":
        print("\n--- Benchmark: serial vs parallel ---")
        # Run serial baseline (same task set, same seed -> reference results)
        print("Running serial baseline...")
        t0 = time.time()
        # ND-P1-2.4 FIX: pass output_dir_root (not per-run output_dir).
        serial_results, serial_status = run_serial(series, size_valid_map,
                                                   base_seed, output_dir_root,
                                                   dev_mode=dev_mode)
        serial_elapsed = time.time() - t0
        print(f"Serial: {serial_elapsed:.1f}s ({serial_elapsed/60:.1f} min)")
        if not serial_status["complete"]:
            print(f"\n*** BENCHMARK SERIAL {serial_status['status'].upper()} — aborted ***")
            sys.exit(4)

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
                args=(wid, workers[wid], base_seed, output_dir, series)
            )
            p.start()
            worker_processes.append(p)

        for p in worker_processes:
            p.join()

        # P-03: Check exit codes of all workers in benchmark mode too.
        benchmark_worker_exit_ok = True
        for p in worker_processes:
            if p.exitcode is not None and p.exitcode != 0:
                benchmark_worker_exit_ok = False
                print(f"  ERROR: Benchmark worker {p.name} (pid={p.pid}) exited with code {p.exitcode}")
            if p.exitcode is None:
                benchmark_worker_exit_ok = False
                print(f"  ERROR: Benchmark worker {p.name} (pid={p.pid}) did not terminate (exitcode=None)")
        if not benchmark_worker_exit_ok:
            print("\n*** BENCHMARK WORKER EXIT CODE BLOCKER ***")
            print("  Benchmark aborted: worker(s) exited with non-zero or missing code.")
            sys.exit(4)
        else:
            print(f"  All {n_workers} benchmark workers exited with code 0.")

        parallel_elapsed = time.time() - t0
        print(f"Parallel ({n_workers} workers): {parallel_elapsed:.1f}s ({parallel_elapsed/60:.1f} min)")
        print(f"Speedup: {serial_elapsed / parallel_elapsed:.2f}x")

        # Merge results (single merge-blocker decision, D-6/D-9).
        worker_files = [
            os.path.join(output_dir, f"worker_{wid}_results.json")
            for wid in range(n_workers)
        ]
        checkpoint, all_results_parallel = merge_results(
            worker_files, output_dir, series, base_seed, expected_keys,
            worker_exit_ok=benchmark_worker_exit_ok)

        if checkpoint.get("merge_blocker") or checkpoint.get("status") != "OK":
            print("\n*** BENCHMARK MERGE BLOCKER — benchmark results NOT valid ***")
            print(f"  status={checkpoint.get('status')} quality={checkpoint.get('quality_status')}")
            print(f"  corrupt_files={checkpoint.get('total_corrupt_worker_files', 0)}")
            print(f"  missing_tasks={checkpoint.get('total_tasks_missing', 0)}")
            print(f"  duplicates={checkpoint.get('total_duplicates', 0)}")
            print(f"  unexpected={checkpoint.get('total_unexpected', 0)}")
            print(f"  seed_mismatches={checkpoint.get('total_seed_mismatches', 0)}")
            print(f"  hash_mismatches={checkpoint.get('total_hash_mismatches', 0)}")
            print(f"  task_integrity_issues={checkpoint.get('total_task_integrity_issues', 0)}")
            print("  Benchmark aborted: partial results saved as *_PARTIAL_BLOCKED.json")
            sys.exit(4)

        # P-05: Full benchmark equivalence — compare serial vs parallel on ALL
        # registered metrics, not only coverage. Failed equivalence -> non-zero exit.
        print("\n--- Full equivalence check: serial vs parallel ---")
        mismatches = 0
        checked = 0
        all_metrics = ["covered", "valid", "coverage", "nominal", "mc_ci_lo",
                       "mc_ci_hi", "pass_mc_ci", "true_beta"]
        for dgp_id, d_data in serial_results.items():
            if dgp_id not in all_results_parallel:
                print(f"  MISSING DGP in parallel: {dgp_id}")
                mismatches += 1
                continue
            for method, m_data in d_data.get("methods", {}).items():
                if method not in all_results_parallel.get(dgp_id, {}).get("methods", {}):
                    print(f"  MISSING method: {dgp_id} {method}")
                    mismatches += 1
                    continue
                for conf_key in m_data:
                    s_entry = m_data[conf_key]
                    p_entry = all_results_parallel[dgp_id]["methods"][method].get(conf_key)
                    if p_entry is None:
                        print(f"  MISSING conf level: {dgp_id} {method} {conf_key}")
                        mismatches += 1
                        continue
                    checked += 1
                    for metric in all_metrics:
                        s_val = s_entry.get(metric)
                        p_val = p_entry.get(metric)
                        if s_val is None and p_val is None:
                            continue
                        if s_val is None or p_val is None:
                            print(f"  MISMATCH (None vs value): {dgp_id} {method} {conf_key} {metric}: "
                                  f"serial={s_val} parallel={p_val}")
                            mismatches += 1
                        elif isinstance(s_val, float) and isinstance(p_val, float):
                            if not np.isclose(s_val, p_val, rtol=1e-12, atol=1e-15):
                                print(f"  MISMATCH: {dgp_id} {method} {conf_key} {metric}: "
                                      f"serial={s_val} parallel={p_val}")
                                mismatches += 1
                        elif s_val != p_val:
                            print(f"  MISMATCH: {dgp_id} {method} {conf_key} {metric}: "
                                  f"serial={s_val} parallel={p_val}")
                            mismatches += 1
        if mismatches == 0:
            print(f"  EQUIVALENCE CHECK PASSED: {checked} method×level×metric comparisons match exactly")
        else:
            print(f"  EQUIVALENCE CHECK FAILED: {mismatches} mismatches out of {checked}")
            sys.exit(5)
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
                args=(wid, workers[wid], base_seed, output_dir, series)
            )
            p.start()
            worker_processes.append(p)

        for p in worker_processes:
            p.join()

        # P-03: Check exit codes of all workers after join.
        worker_exit_ok = True
        for p in worker_processes:
            if p.exitcode is not None and p.exitcode != 0:
                worker_exit_ok = False
                print(f"  ERROR: Worker {p.name} (pid={p.pid}) exited with code {p.exitcode}")
            if p.exitcode is None:
                worker_exit_ok = False
                print(f"  ERROR: Worker {p.name} (pid={p.pid}) did not terminate (exitcode=None)")
        if not worker_exit_ok:
            print("\n*** WORKER EXIT CODE BLOCKER — non-zero or missing exit code ***")
            print("  Merge will be blocked by checkpoint merge_blocker.")
        else:
            print(f"  All {n_workers} workers exited with code 0.")

        elapsed = time.time() - t0
        print(f"Parallel complete in {elapsed:.1f}s ({elapsed/60:.1f} min)")

        # Merge results (single merge-blocker decision, D-6/D-9).
        worker_files = [
            os.path.join(output_dir, f"worker_{wid}_results.json")
            for wid in range(n_workers)
        ]
        checkpoint, all_results_parallel = merge_results(
            worker_files, output_dir, series, base_seed, expected_keys,
            worker_exit_ok=worker_exit_ok)

        # Single authoritative blocker decision (same conditions in main and
        # merge_results — D-6/D-9). BLOCKED/FAILED -> non-zero exit in ALL modes.
        if checkpoint.get("merge_blocker") or checkpoint.get("status") != "OK":
            print("\n*** MERGE BLOCKER DETECTED — run aborted ***")
            print(f"  status={checkpoint.get('status')} quality={checkpoint.get('quality_status')}")
            print(f"  corrupt_files={checkpoint.get('total_corrupt_worker_files', 0)}")
            print(f"  missing_tasks={checkpoint.get('total_tasks_missing', 0)}")
            print(f"  duplicates={checkpoint.get('total_duplicates', 0)}")
            print(f"  unexpected={checkpoint.get('total_unexpected', 0)}")
            print(f"  seed_mismatches={checkpoint.get('total_seed_mismatches', 0)}")
            print(f"  hash_mismatches={checkpoint.get('total_hash_mismatches', 0)}")
            print(f"  task_integrity_issues={checkpoint.get('total_task_integrity_issues', 0)}")
            print("  Canonical results NOT written.")
            sys.exit(3)

    print(f"\nEnd: {now_iso()}")


if __name__ == "__main__":
    main()