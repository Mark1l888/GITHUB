"""
ac11_runner_common.py — shared orchestration helpers for AC-11 runners.

STAGING-ONLY. Non-statistical code. Contains no formulas, no RNG, no DGP
definitions and no acceptance criteria. It only enforces execution integrity:

  * single canonical task identity (D-3 / D-4)
  * fail-closed checkpoint / provenance validation (D-5)
  * single merge-blocker decision used by serial + parallel (D-6 / D-9)
  * canonical-output-only-when-complete policy (D-2)
  * quality validation before canonical promotion (D-10)
  * development / confirmatory namespace isolation (D-7)
  * run-id + stale-canonical protection (D-8)
  * STOP-file guard (D-12)
  * import / source provenance manifest (D-11)

All functions are deterministic and side-effect free unless explicitly noted
(write helpers use atomic temp-file + os.replace).

Series isolation: Series A and Series B use separate output directories and
separate canonical filenames, so a run for one Series can never overwrite the
other Series' data.

No confirmatory AC-11 seeds are generated here; seeds come from the caller's
configuration.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Unified HYBRID root resolution (RC4 path-remediation).
#
# Two directory layouts must be supported with ONE resolved absolute path:
#   * GITHUB:          <root>/GITHUB/code/ac11_runner_common.py
#   * RC staging:      <root>/research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rcX/code/ac11_runner_common.py
# In both cases research_platform, user_data and other shared HYBRID resources
# live directly under <root> (here <root> == D:\ft_userdata).
#
# Resolution order:
#   1. Explicit HYBRID_ROOT environment variable (validated against markers).
#   2. Walk up from this module's code directory; the first ancestor that
#      contains research_platform/experiment_engine/experiment_gate.py is the
#      root. Must be unambiguous; otherwise fail-closed.
# The resolved root is used for Experiment Gate, Hypothesis Registry, STOP
# file and governance state — never a hardcoded number of ".." transitions.
# ---------------------------------------------------------------------------

def _code_dir():
    return os.path.dirname(os.path.abspath(__file__))


def _project_root():
    """Project root (parent of the code dir): preregistration, release lock
    and source manifest live here. One level up from code for BOTH layouts."""
    return os.path.dirname(_code_dir())


def _is_ancestor(ancestor, child):
    ancestor = os.path.abspath(ancestor)
    child = os.path.abspath(child)
    return child == ancestor or child.startswith(ancestor + os.sep)


def resolve_hybrid_root():
    """Resolve the HYBRID root directory.

    Fail-closed: explicit HYBRID_ROOT must contain the gate marker; auto
    discovery requires exactly one unambiguous ancestor containing
    research_platform/experiment_engine/experiment_gate.py; the root must be
    an ancestor of the code directory.
    """
    env_root = os.environ.get("HYBRID_ROOT")

    if env_root:
        root = os.path.abspath(env_root)
        gate_marker = os.path.join(root, "research_platform", "experiment_engine", "experiment_gate.py")
        if not os.path.exists(gate_marker):
            raise SystemExit(
                "HYBRID_ROOT path resolution fail-closed: "
                f"HYBRID_ROOT={env_root!r} resolved to {root}, but the required "
                f"gate marker is missing: {gate_marker}"
            )
        code_dir = _code_dir()
        if not _is_ancestor(root, code_dir):
            raise SystemExit(
                "HYBRID_ROOT path resolution fail-closed: "
                f"HYBRID_ROOT={root!r} is not an ancestor of the code dir "
                f"{code_dir!r}"
            )
        return root

    # Auto-discovery: walk up from the code directory collecting ancestors.
    candidates = []
    d = _code_dir()
    seen = set()
    while True:
        if d not in seen:
            candidates.append(d)
            seen.add(d)
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent

    matches = []
    for root in candidates:
        gate_marker = os.path.join(root, "research_platform", "experiment_engine", "experiment_gate.py")
        if os.path.exists(gate_marker):
            matches.append(root)

    if len(matches) == 0:
        raise SystemExit(
            "HYBRID root path resolution fail-closed: no ancestor of the code "
            f"directory {_code_dir()!r} contains the required gate marker "
            "research_platform/experiment_engine/experiment_gate.py"
        )
    if len(matches) > 1:
        raise SystemExit(
            "HYBRID root path resolution fail-closed: ambiguous root — "
            f"multiple candidates contain the gate marker: {matches}"
        )

    root = matches[0]
    if not _is_ancestor(root, _code_dir()):
        raise SystemExit(
            "HYBRID root path resolution fail-closed: resolved root "
            f"{root!r} is not an ancestor of the code dir {_code_dir()!r}"
        )
    return root


_HYBRID_ROOT_CACHE = None


def hybrid_root():
    """Cached resolved HYBRID root (fail-closed at first resolution)."""
    global _HYBRID_ROOT_CACHE
    if _HYBRID_ROOT_CACHE is None:
        _HYBRID_ROOT_CACHE = resolve_hybrid_root()
    return _HYBRID_ROOT_CACHE


def reset_hybrid_root_cache():
    """For tests only: clear the cached root so re-resolution is forced."""
    global _HYBRID_ROOT_CACHE
    _HYBRID_ROOT_CACHE = None


def gate_path():
    """Absolute path to the authoritative Experiment Gate module."""
    return os.path.join(hybrid_root(), "research_platform", "experiment_engine", "experiment_gate.py")


def registry_path():
    """Absolute path to the authoritative Hypothesis Registry module."""
    return os.path.join(hybrid_root(), "research_platform", "experiment_engine", "hypothesis_registry.py")


def stop_path():
    """Absolute path to the autonomous STOP file."""
    return os.path.join(hybrid_root(), "user_data", "autonomous_stop.txt")


def governance_state_path():
    """Absolute path to the exploratory_only state file."""
    return os.path.join(hybrid_root(), "user_data", "exploratory_only_state.json")


# ---------------------------------------------------------------------------
# Preregistration identity (pinned, frozen v1.4.0-AC11).
#
# The frozen, approved preregistration is v1.4.0-AC11
# (AC11_PREREGISTRATION_V1_4_0_AC11.md). Its SHA-256 was fixed before any
# confirmatory calculation and is recorded in AC11_PREREGISTRATION_SHA256.txt.
# The v1.4.1-RC1-DRAFT document is a DRAFT only: it is NOT approved, NOT
# frozen, and must never be treated as the authoritative preregistration.
# Code, registry, metadata and preregistration all refer to this ONE exact
# version (v1.4.0-AC11).
# ---------------------------------------------------------------------------
PREREGISTRATION_VERSION = "v1.4.0-AC11"
PREREGISTRATION_FILENAME = "AC11_PREREGISTRATION_V1_4_0_AC11.md"
PREREGISTRATION_PINNED_SHA256 = (
    "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"
)

# ---------------------------------------------------------------------------
# Release lock — acyclic integrity anchor (AC-11 v1.4.1-RC3).
#
# The release lock is a SEPARATE file (AC11_RELEASE_LOCK.json) that binds
# together: preregistration SHA-256, full source manifest hash, code version,
# protocol version, task manifest hash, and seed allocation identity.
#
# Acyclicity rule: the lock file is NOT part of the hashable source-module
# set (it is absent from AC11_SOURCE_MANIFEST_SHA256.json). Its content
# references the hashes of those modules, but no module or manifest references
# the lock, so there is no self-referential / cyclic SHA dependency:
#
#   prereg doc -> its own SHA (recorded in sidecar, not inside the doc)
#   lock file  -> its own SHA (recorded in sidecar, not inside the lock)
#   lock       -> {prereg SHA, source manifest hash, code version, ...}
#   source manifest -> {source module hashes}  (lock NOT included)
#
# The lock is verified by the pinned code version (this module) via
# verify_release_lock() below — fail-closed: any mismatch BLOCKS.
# ---------------------------------------------------------------------------
RELEASE_LOCK_FILENAME = "AC11_RELEASE_LOCK.json"
RELEASE_LOCK_VERSION = "v1.4.1-rc4"
RELEASE_LOCK_PROTOCOL = "v1.4.1-RC4-DRAFT"

# ---------------------------------------------------------------------------
# Authoritative governance state (read-only, fail-closed).
#
# Research Status and Owner Authorization are read from the authoritative
# state file (user_data/exploratory_only_state.json) and its sidecar
# SHA-256 anchor. These are checks only — they never modify governance.
# Fail-closed: if the state file is absent, unreadable, invalid JSON, or
# contradictory, execution is BLOCKED.
# ---------------------------------------------------------------------------
GOVERNANCE_STATE_PATH = governance_state_path()
GOVERNANCE_STATE_ANCHOR_PATH = GOVERNANCE_STATE_PATH + ".sha256"

# ---------------------------------------------------------------------------
# Canonical task identity
# ---------------------------------------------------------------------------

# A task is fully determined by: DGP, kind (negative/positive — derivable from
# DGP but stored explicitly for clarity), beta1_true / effect_id, and method.
# Every additional parameter that determines a separate computation must be
# part of the identity. We deliberately do NOT use the simplified
# (dgp_id, method) or any 2-tuple / incompatible 3-tuple.
TASK_IDENTITY_FIELDS = ("dgp_id", "kind", "beta1_true", "method_name")


def task_identity(dgp_id, kind, beta1_true, method_name):
    """Return the canonical 4-tuple task identity.

    (dgp_id, kind, beta1_true, method_name)

    Positive controls with the same (dgp_id, method) but different beta1_true
    (e.g. AC-P1 × block_bootstrap_studentized × {0.10, 0.20, 0.40}) get
    distinct identities, so they can never collide or overwrite each other.
    """
    return (
        str(dgp_id),
        str(kind),
        float(beta1_true),
        str(method_name),
    )


def task_key_str(identity):
    """Human-readable key for manifests / logs."""
    dgp_id, kind, beta1_true, method_name = identity
    return f"{dgp_id}|{kind}|beta1={beta1_true}|{method_name}"


def parse_beta1_from_method_key(method_key):
    """Extract beta1 from a legacy method key 'method::beta1=X'."""
    if not isinstance(method_key, str):
        return None
    marker = "::beta1="
    idx = method_key.find(marker)
    if idx < 0:
        return None
    try:
        return float(method_key[idx + len(marker):])
    except ValueError:
        return None


def normalize_task_key(key):
    """Normalize any task key representation to the canonical 4-tuple.

    Accepts:
      * 4-tuple (dgp_id, kind, beta1_true, method_name)
      * 3-tuple (dgp_id, beta1_true, method_name)  -> kind inferred "unknown"
      * 2-tuple (dgp_id, method_name)              -> beta1=0.0, kind "unknown"
      * dict with keys dgp_id/kind/beta1_true/method_name
    """
    if isinstance(key, dict):
        return task_identity(
            key.get("dgp_id"), key.get("kind", "unknown"),
            key.get("beta1_true", 0.0), key.get("method_name", key.get("method")),
        )
    if len(key) == 4:
        return task_identity(*key)
    if len(key) == 3:
        dgp_id, beta1_true, method_name = key
        return task_identity(dgp_id, "unknown", beta1_true, method_name)
    if len(key) == 2:
        dgp_id, method_name = key
        return task_identity(dgp_id, "unknown", 0.0, method_name)
    raise ValueError(f"Cannot normalize task key: {key!r}")


# ---------------------------------------------------------------------------
# Full (confirmatory) task manifest — independent of the dev subset
# ---------------------------------------------------------------------------

def build_full_compute_list(DGP_SIZE_VALID_CI, ci_methods, hac_methods):
    """Build the complete confirmatory compute list from the approved map.

    Independent of dev_tasks.DEV_TASKS — the dev subset is NEVER used to
    derive the expected confirmatory keys (D-7).
    """
    compute_list = []
    for (dgp_id, kind, beta1_true), methods in DGP_SIZE_VALID_CI.items():
        if dgp_id == "AC-P9":
            # Descriptive only — not in coverage acceptance.
            continue
        for m in methods:
            if m in ci_methods or m in hac_methods:
                compute_list.append(task_identity(dgp_id, kind, beta1_true, m))
    return compute_list


# ---------------------------------------------------------------------------
# Fail-closed checkpoint / provenance validation (D-5)
# ---------------------------------------------------------------------------

MANDATORY_CHECKPOINT_FIELDS = (
    "base_seed",
    "series",
    "source_content_hash",
    "prereg_hash",
    "code_version",
    "config",
    "execution_mode",
    "series_seed",
    "task_manifest_hash",
)


class CheckpointRejected(ValueError):
    """Raised when a checkpoint fails fail-closed provenance validation."""


def _require_present(stored, field, context):
    if field not in stored or stored[field] is None:
        raise CheckpointRejected(
            f"{context}: mandatory checkpoint field '{field}' is missing "
            f"or None — REJECT (fail-closed)."
        )
    value = stored[field]
    if isinstance(value, str) and value.strip().lower() in ("unknown", "none", ""):
        raise CheckpointRejected(
            f"{context}: mandatory checkpoint field '{field}' is placeholder "
            f"'{value}' — REJECT (fail-closed, no 'unknown' == 'unknown' pass)."
        )
    return value


def _require_match(stored, field, current, context):
    stored_val = _require_present(stored, field, context)
    if str(stored_val) != str(current):
        raise CheckpointRejected(
            f"{context}: checkpoint '{field}' mismatch: "
            f"stored={stored_val!r} current={current!r} — REJECT."
        )


def validate_checkpoint_provenance(stored, current_cfg, current_base_seed,
                                   current_series, current_exec_mode,
                                   current_series_seed, current_task_manifest_hash,
                                   context="resume", require_fields=None,
                                   source_content_hash_manifest=None,
                                   source_content_hash_preregistration=None):
    """Fail-closed validation of checkpoint provenance.

    Every mandatory field must be present AND match the current execution.
    Missing or placeholder ('unknown') values cause REJECT — never a silent
    pass. Returns True only when ALL checks pass.
    """
    if not isinstance(stored, dict):
        raise CheckpointRejected(f"{context}: stored checkpoint is not a dict — REJECT.")

    required = list(require_fields) if require_fields else list(MANDATORY_CHECKPOINT_FIELDS)

    # Schema / code version — ND-P1-3 FIX: schema_version is checked against
    # the configuration's schema_version (not code_version). code_version and
    # schema_version are validated independently; a matching code_version can
    # never compensate for a mismatched schema_version.
    _require_match(stored, "code_version", current_cfg.get("code_version"), context)
    stored_schema = stored.get("schema_version", stored.get("code_version"))
    current_schema = current_cfg.get("schema_version", current_cfg.get("code_version"))
    if str(stored_schema) != str(current_schema):
        raise CheckpointRejected(
            f"{context}: schema_version mismatch: "
            f"stored={stored_schema!r} current={current_schema!r} — REJECT."
        )

    # Seeds / series / execution scope.
    _require_match(stored, "base_seed", current_base_seed, context)
    _require_match(stored, "series", current_series, context)
    _require_match(stored, "execution_mode", current_exec_mode, context)
    _require_match(stored, "series_seed", current_series_seed, context)
    _require_match(stored, "task_manifest_hash", current_task_manifest_hash, context)

    # Any additionally required fields.
    for field in required:
        _require_present(stored, field, context)

    # Source / preregistration provenance (recomputed, never trusted from
    # the checkpoint itself — fail-closed).
    if source_content_hash_manifest is not None:
        try:
            current_source_hash = source_content_hash_manifest()
        except FileNotFoundError as e:
            raise CheckpointRejected(
                f"{context}: cannot compute current source hash: {e} — REJECT."
            )
        _require_match(stored, "source_content_hash", current_source_hash, context)

    if source_content_hash_preregistration is not None:
        try:
            current_prereg_hash = source_content_hash_preregistration()
        except FileNotFoundError as e:
            raise CheckpointRejected(
                f"{context}: cannot compute current preregistration hash: {e} — REJECT."
            )
        _require_match(stored, "prereg_hash", current_prereg_hash, context)

    # Configuration / method parameters.
    stored_cfg = _require_present(stored, "config", context)
    for key in ("n_rep", "n", "n_bootstrap", "block_len", "subsample_b", "alpha",
                "ci_levels", "batch_size"):
        if key in stored_cfg and key in current_cfg:
            if stored_cfg[key] != current_cfg[key]:
                raise CheckpointRejected(
                    f"{context}: config mismatch for {key}: "
                    f"stored={stored_cfg[key]!r} current={current_cfg[key]!r} — REJECT."
                )
    # configuration_hash: integrity of the entire configuration snapshot.
    if "configuration_hash" in stored:
        current_config_hash = hashlib.sha256(
            json.dumps(current_cfg, sort_keys=True, default=str).encode("utf-8")).hexdigest()
        _require_match(stored, "configuration_hash", current_config_hash, context)

    # Any additionally required fields.
    for field in required:
        _require_present(stored, field, context)

    return True


def reject_if_incompatible(stored, *args, **kwargs):
    """Convenience: validate and return True, or raise CheckpointRejected."""
    return validate_checkpoint_provenance(stored, *args, **kwargs)


# ---------------------------------------------------------------------------
# Single merge-blocker decision (D-6 / D-9)
# ---------------------------------------------------------------------------

def merge_blocker_decision(*, worker_exit_ok, corrupt_files, missing_tasks,
                           duplicate_tasks, unexpected_tasks, hash_mismatch,
                           seed_mismatch, config_mismatch, merge_blocker_flag,
                           missing_required_file, result_integrity_ok,
                           quality_status):
    """Single, authoritative merge admissibility decision.

    Returns True if a merge blocker is present (canonical output FORBIDDEN).
    The same conditions apply in main() and merge_results() — no check exists
    in only one place.

    Blocker conditions:
      * worker with non-zero exit code
      * failed tasks / corrupt worker files
      * missing tasks
      * duplicate tasks
      * unexpected tasks
      * hash mismatch (source / preregistration)
      * seed mismatch
      * configuration mismatch
      * merge_blocker flag
      * missing required file
      * result integrity violation (NaN/Inf, invalid counts, ...)
      * quality status not PASS
    """
    blocker = (
        (not bool(worker_exit_ok))
        or len(corrupt_files) > 0
        or len(missing_tasks) > 0
        or len(duplicate_tasks) > 0
        or len(unexpected_tasks) > 0
        or len(hash_mismatch) > 0
        or len(seed_mismatch) > 0
        or len(config_mismatch) > 0
        or bool(merge_blocker_flag)
        or bool(missing_required_file)
        or not bool(result_integrity_ok)
        or quality_status != "PASS"
    )
    return bool(blocker)


# ---------------------------------------------------------------------------
# Canonical output policy: write canonical ONLY when complete (D-2)
# ---------------------------------------------------------------------------

def canonical_allowed(completed_keys, expected_keys, failed_keys,
                      worker_exit_ok, blocker_present):
    """True only if every expected task completed successfully and no blocker.

    Partial / empty / incomplete results must never be published under the
    canonical name.
    """
    if blocker_present:
        return False
    if not bool(worker_exit_ok):
        return False
    if failed_keys:
        return False
    expected_set = set(expected_keys)
    completed_set = set(completed_keys)
    if not expected_set.issubset(completed_set):
        return False
    return True


# ---------------------------------------------------------------------------
# Atomic write helpers
# ---------------------------------------------------------------------------

def atomic_save_json(obj, path):
    """Write JSON atomically: temp file then os.replace (immutable output)."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp_path = path + f".tmp.{uuid.uuid4().hex[:8]}"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)
    os.replace(tmp_path, path)
    return path


def save_json(obj, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str, sort_keys=True)
    return path


# ---------------------------------------------------------------------------
# Quality validation before canonical promotion (D-10)
# ---------------------------------------------------------------------------

QUALIFICATION_STATUSES = ("PASS", "FAIL", "COMPUTATION_INVALID", "COVERAGE_INVALID", "SIZE_INVALID", "BLOCKED")


def quality_validate_results(all_results, expected_dgps, expected_methods,
                             ci_levels, n_rep, stop_invalid_fraction_max=None):
    """Validate result quality before canonical promotion.

    Does NOT invent statistical acceptance criteria — it checks structural
    integrity and consistency only.

    Returns (status, reason, details) where status is one of
    QUALIFICATION_STATUSES.
    """
    details = {"checked_dgps": [], "missing_dgps": [], "missing_methods": [],
               "missing_ci_levels": [], "non_finite_fields": [],
               "invalid_counts": [], "coverage_bounds_issues": []}

    if not isinstance(all_results, dict) or len(all_results) == 0:
        return "COMPUTATION_INVALID", "no results present", details

    # All required DGPs present.
    expected_dgp_set = set(expected_dgps)
    present_dgp_set = set(all_results.keys())
    details["missing_dgps"] = sorted(expected_dgp_set - present_dgp_set)
    if details["missing_dgps"]:
        return "SIZE_INVALID", f"missing DGPs: {details['missing_dgps']}", details

    for dgp_id, d_data in all_results.items():
        if not isinstance(d_data, dict):
            return "COMPUTATION_INVALID", f"DGP {dgp_id} entry is not a dict", details
        details["checked_dgps"].append(dgp_id)
        methods = d_data.get("methods", {}) or {}
        # Method keys are stored as 'method::beta1=X'; match against bare
        # expected method names by stripping the beta1 suffix.
        def _bare_method(mk):
            return str(mk).split("::")[0] if "::" in str(mk) else str(mk)
        present_methods = {_bare_method(mk) for mk in methods.keys()}
        expected_dgp_methods = set(expected_methods.get(dgp_id, set()))
        details["missing_methods"].append({
            "dgp": dgp_id, "missing": sorted(expected_dgp_methods - present_methods)
        })
        if expected_dgp_methods and not expected_dgp_methods.issubset(present_methods):
            return "SIZE_INVALID", f"DGP {dgp_id} missing methods", details

        for m_key, m_data in methods.items():
            if not isinstance(m_data, dict):
                return "COMPUTATION_INVALID", f"method {m_key} for {dgp_id} not a dict", details
            present_levels = set(m_data.keys())
            expected_levels = {f"{int(conf * 100)}%" for conf in ci_levels}
            missing_levels = expected_levels - present_levels
            if missing_levels:
                details["missing_ci_levels"].append(
                    f"{dgp_id}/{m_key}: {sorted(missing_levels)}")
                return "SIZE_INVALID", f"missing CI levels {sorted(missing_levels)}", details

            for conf in ci_levels:
                key = f"{int(conf * 100)}%"
                c = m_data.get(key)
                if not isinstance(c, dict):
                    return "COMPUTATION_INVALID", f"{dgp_id}/{m_key}/{key} not a dict", details
                # Mandatory fields present and finite where required.
                for field in ("covered", "valid", "coverage", "nominal",
                              "mc_ci_lo", "mc_ci_hi", "pass_mc_ci", "true_beta"):
                    if field not in c:
                        return "COMPUTATION_INVALID", f"{dgp_id}/{m_key}/{key} missing field {field}", details
                # Numeric fields finite.
                for field in ("coverage", "mc_ci_lo", "mc_ci_hi", "true_beta"):
                    v = c.get(field)
                    if v is not None and not (isinstance(v, (int, float)) and np.isfinite(v)):
                        details["non_finite_fields"].append(f"{dgp_id}/{m_key}/{key}/{field}={v!r}")
                        return "COMPUTATION_INVALID", f"non-finite {field} in {dgp_id}/{m_key}/{key}", details
                # valid count sanity.
                valid = c.get("valid")
                covered = c.get("covered")
                if isinstance(valid, (int, float)) and isinstance(covered, (int, float)):
                    if valid < 0 or covered < 0 or covered > valid:
                        details["invalid_counts"].append(f"{dgp_id}/{m_key}/{key}: valid={valid} covered={covered}")
                        return "COMPUTATION_INVALID", f"invalid covered/valid counts in {dgp_id}/{m_key}/{key}", details
                    if n_rep is not None and valid > n_rep:
                        details["invalid_counts"].append(f"{dgp_id}/{m_key}/{key}: valid={valid} > n_rep={n_rep}")
                        return "SIZE_INVALID", f"valid count {valid} exceeds n_rep {n_rep} in {dgp_id}/{m_key}/{key}", details
                # Coverage within [0, 1] when valid.
                coverage = c.get("coverage")
                if coverage is not None and np.isfinite(coverage) and valid:
                    if not (0.0 <= coverage <= 1.0):
                        details["coverage_bounds_issues"].append(
                            f"{dgp_id}/{m_key}/{key}: coverage={coverage}")
                        return "COVERAGE_INVALID", f"coverage {coverage} out of [0,1] in {dgp_id}/{m_key}/{key}", details
                # MC CI bounds finite and lo <= hi.
                lo = c.get("mc_ci_lo"); hi = c.get("mc_ci_hi")
                if lo is not None and hi is not None:
                    if np.isfinite(lo) and np.isfinite(hi) and lo > hi:
                        return "COVERAGE_INVALID", f"mc_ci_lo > mc_ci_hi in {dgp_id}/{m_key}/{key}", details

    if details["missing_dgps"] or details["missing_ci_levels"]:
        return "SIZE_INVALID", "structural gaps in results", details
    if details["non_finite_fields"] or details["invalid_counts"]:
        return "COMPUTATION_INVALID", "non-finite or invalid counts", details
    if details["coverage_bounds_issues"]:
        return "COVERAGE_INVALID", "coverage bounds invalid", details

    return "PASS", "all structural quality checks passed", details


# ---------------------------------------------------------------------------
# Run id + output paths (D-8: unique run id, D-7: dev vs confirmatory ns)
# ---------------------------------------------------------------------------

def make_run_id(prefix="ac11"):
    """Unique run identifier: timestamp + random component."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{prefix}_{ts}_{uuid.uuid4().hex[:8]}"


def output_paths_for_series(output_dir_root, series, run_id, dev_mode=False,
                            canonical_name=None):
    """Output paths isolated per series, run, and mode.

    Returns dict with: run_dir, checkpoint, canonical, partial, dev_canonical,
    historical_link. Series A and B never share a directory.
    """
    series_clean = str(series).replace(os.sep, "_")
    if dev_mode:
        mode_dir = "dev"
        canon_file = canonical_name or f"ci_coverage_dev_{series_clean}.json"
    else:
        mode_dir = "confirmatory"
        canon_file = canonical_name or f"ci_coverage_confirmatory_{series_clean}.json"

    run_dir = os.path.join(output_dir_root, mode_dir, series_clean, run_id)
    # Run-isolated outputs (canonical / partial / this-run checkpoint) live in
    # the run directory (D-8: different runs stored separately).
    checkpoint = os.path.join(run_dir, f"ci_coverage_{series_clean}_checkpoint.json")
    canonical = os.path.join(run_dir, canon_file)
    partial = os.path.join(run_dir, f"ci_coverage_{series_clean}_PARTIAL_BLOCKED.json")
    # STABLE resume checkpoint per series (D-3): re-runs after a crash resume
    # from this location regardless of run_id. Resume validation (D-5) still
    # rejects checkpoints with different seeds/hashes/config.
    resume_dir = os.path.join(output_dir_root, mode_dir, series_clean)
    resume_checkpoint = os.path.join(
        resume_dir, f"ci_coverage_{series_clean}_resume_checkpoint.json")
    return {
        "run_id": run_id,
        "run_dir": run_dir,
        "mode_dir": mode_dir,
        "series": series_clean,
        "checkpoint": checkpoint,
        "resume_checkpoint": resume_checkpoint,
        "resume_dir": resume_dir,
        "canonical": canonical,
        "partial": partial,
        "dev_canonical": os.path.join(run_dir, f"ci_coverage_dev_{series_clean}.json") if dev_mode else None,
    }


def publish_current_link(run_dir, canonical_path, link_path):
    """Publish the 'current' symlink/copy only after successful validation.

    Old results are left in place and treated as historical (never deleted).
    """
    os.makedirs(os.path.dirname(os.path.abspath(link_path)), exist_ok=True)
    # Atomic replacement of the link pointer.
    tmp_link = link_path + f".tmp.{uuid.uuid4().hex[:8]}"
    # Store a small pointer file rather than a filesystem symlink (Windows-safe).
    pointer = {"current_run_canonical": os.path.abspath(canonical_path),
               "run_dir": os.path.abspath(run_dir),
               "published_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    save_json(pointer, tmp_link)
    os.replace(tmp_link, link_path)
    return link_path


# ---------------------------------------------------------------------------
# STOP-file guard (D-12)
# ---------------------------------------------------------------------------

class StopEnforced(SystemExit):
    """Raised when the STOP file enforces a halt."""


def read_stop_status(stop_path):
    """Read STOP file status.

    Returns one of: "STOP", "ABSENT", "UNREADABLE".
    Never treats an unreadable file as "clear" (no fail-open).
    """
    if not os.path.exists(stop_path):
        return "ABSENT"
    try:
        with open(stop_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
    except Exception:
        return "UNREADABLE"
    return content


def enforce_stop(stop_path, context="execution"):
    """Enforce the STOP file.

    Exact comparison: only the literal string "STOP" halts execution.
    Missing file -> ABSENT (allowed, not a blocker).
    Unreadable file -> UNREADABLE (halt, no fail-open).
    Any other content -> allowed (not STOP).
    """
    status = read_stop_status(stop_path)
    if status == "STOP":
        raise StopEnforced(
            f"GOVERNANCE GUARD: autonomous_stop.txt = {status} — "
            f"refusing to start {context}. Stop enforcement is project-level governance."
        )
    if status == "UNREADABLE":
        raise StopEnforced(
            f"GOVERNANCE GUARD: STOP file at {stop_path} is unreadable — "
            f"halting {context} (no fail-open on unreadable STOP file)."
        )
    # ABSENT or other content: allowed to proceed.
    return status


# ---------------------------------------------------------------------------
# Import / source provenance manifest (D-11)
# ---------------------------------------------------------------------------

def import_provenance_manifest(module_paths):
    """Record __file__, real SHA-256, purpose for each actually-imported module.

    Hashes the file that is ACTUALLY imported (module.__file__), never a
    hardcoded path. Missing mandatory module -> raises FileNotFoundError
    (fail-closed).
    """
    manifest = {}
    for mod in module_paths:
        try:
            mod_obj = __import__(mod)
        except ImportError as e:
            raise FileNotFoundError(
                f"import_provenance_manifest: mandatory dependency missing: {mod}: {e}"
            )
        mod_file = getattr(mod_obj, "__file__", None)
        if mod_file is None or not os.path.exists(mod_file):
            raise FileNotFoundError(
                f"import_provenance_manifest: module {mod} has no real file: {mod_file!r}"
            )
        with open(mod_file, "rb") as f:
            content_hash = hashlib.sha256(f.read()).hexdigest()
        manifest[mod] = {
            "module": mod,
            "file": os.path.abspath(mod_file),
            "sha256": content_hash,
        }
    return manifest


def source_content_hash_files(file_paths):
    """Content-based SHA-256 over a list of files (path-independent content).

    Fail-closed: any missing file raises FileNotFoundError.
    """
    h = hashlib.sha256()
    for fp in sorted(file_paths):
        if not os.path.exists(fp):
            raise FileNotFoundError(
                f"source_content_hash_files: required source file missing: {fp}"
            )
        with open(fp, "rb") as f:
            h.update(f.read())
        h.update(b"\0")
    return h.hexdigest()


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Governance state checks (fail-closed, read-only)
# ---------------------------------------------------------------------------

def read_governance_state():
    """Read the authoritative EXPLORATORY_ONLY state file.

    Returns the parsed JSON dict, or a sentinel dict with "_load_error" key
    if the file is missing, contains invalid JSON, or cannot be read.
    """
    try:
        with open(GOVERNANCE_STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"_load_error": "missing"}
    except json.JSONDecodeError as e:
        return {"_load_error": f"invalid_json: {e}"}
    except Exception as e:
        return {"_load_error": f"read_error: {e}"}


def verify_governance_state_anchor():
    """Verify the state file against its sidecar SHA-256 anchor.

    Returns (ok: bool, detail: str). FAIL-CLOSED: a missing, unreadable,
    or mismatched anchor blocks the run. The anchor protects against silent
    modification of the state file; it is NOT a cryptographic identity of
    the owner (that would require a separately managed owner key).
    """
    try:
        with open(GOVERNANCE_STATE_ANCHOR_PATH, "r", encoding="utf-8") as f:
            anchor = json.load(f)
    except Exception:
        return False, "anchor missing — fail-closed: state file integrity cannot be verified, run blocked"

    try:
        with open(GOVERNANCE_STATE_PATH, "rb") as f:
            actual = hashlib.sha256(f.read()).hexdigest()
    except Exception as e:
        return False, f"state file unreadable for anchor check: {e}"

    expected = anchor.get("sha256", "")
    if not expected or actual.lower() != expected.lower():
        return False, f"anchor hash mismatch (expected {expected!r}, computed {actual!r}) — possible tampering"
    return True, "anchor OK"


def check_global_research_status():
    """Check the global Research Status.

    Returns (ok: bool, detail: str). The global Research Status must be
    lifted from PAUSED before confirmatory execution. FAIL-CLOSED: if the
    state file is missing, unreadable, or does not explicitly allow
    confirmatory, BLOCK.
    """
    state = read_governance_state()
    load_error = "_load_error" in state
    if load_error:
        return False, f"governance state load error: {state.get('_load_error')}"
    # The state file records confirmatory_status; must be "ALLOWED" for confirmatory
    confirmatory_status = state.get("confirmatory_status", "BLOCKED")
    if confirmatory_status != "ALLOWED":
        return False, f"global Research Status not lifted: confirmatory_status={confirmatory_status!r} (need ALLOWED)"
    return True, "global Research Status lifted"


def check_owner_authorization():
    """Check documented owner authorization for confirmatory.

    Returns (ok: bool, detail: str). The state file must record
    authorized_by == "owner" and mode == "EXPLORATORY_ONLY" as a prerequisite
    for any experimental execution. FAIL-CLOSED: missing or invalid -> BLOCK.
    """
    state = read_governance_state()
    load_error = "_load_error" in state
    if load_error:
        return False, f"governance state load error: {state.get('_load_error')}"
    authorized_by = state.get("authorized_by")
    mode = state.get("mode")
    if authorized_by != "owner" or mode != "EXPLORATORY_ONLY":
        return False, f"owner authorization missing or invalid: authorized_by={authorized_by!r} mode={mode!r} (need owner / EXPLORATORY_ONLY)"
    return True, "owner authorization present"


# ---------------------------------------------------------------------------
# Preregistration identity check (fail-closed)
# ---------------------------------------------------------------------------

def verify_preregistration_identity(preregistration_path):
    """Verify the actual preregistration SHA-256 against the pinned approved SHA.

    Compares the computed SHA-256 of the given preregistration file against
    the pinned SHA-256 from the frozen v1.4.0-AC11 (recorded in
    AC11_PREREGISTRATION_SHA256.txt). FAIL-CLOSED: missing file, unreadable
    file, or hash mismatch -> BLOCK.

    Returns (ok: bool, detail: str).
    """
    try:
        with open(preregistration_path, "rb") as f:
            actual = hashlib.sha256(f.read()).hexdigest()
    except FileNotFoundError:
        return False, f"preregistration file missing: {preregistration_path}"
    except Exception as e:
        return False, f"preregistration file unreadable: {e}"

    expected = PREREGISTRATION_PINNED_SHA256
    if actual.lower() != expected.lower():
        return False, (f"preregistration SHA-256 mismatch: "
                       f"computed={actual} pinned={expected} — "
                       f"DRAFT must never be treated as approved/frozen")
    return True, "preregistration identity matches frozen v1.4.0-AC11"


# ---------------------------------------------------------------------------
# Release-lock verification (fail-closed).
#
# Verifies that the release lock correctly describes the current preregistration
# document, source manifest, code version, protocol version and seed allocation.
# The lock file itself is NOT part of the hashable source-module set (see the
# acyclicity note above), so verifying the lock cannot create a cyclic SHA
# dependency. Returns (ok: bool, detail: str). Any mismatch -> BLOCK.
# ---------------------------------------------------------------------------

def _manifest_content_hash(manifest_path):
    """Recompute _manifest_hash from the manifest file's module entries.

    _manifest_hash = SHA-256 over the sorted module hash values
    (each value as UTF-8 + null byte), deliberately EXCLUDING the
    _manifest_hash field itself. This mirrors make_manifest.py and keeps
    the manifest internally acyclic.
    """
    import json as _json
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = _json.load(f)
    if "_manifest_hash" not in manifest:
        raise FileNotFoundError(
            f"manifest {manifest_path} has no _manifest_hash field")
    entries = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    h = hashlib.sha256()
    for k in sorted(entries):
        h.update(str(entries[k]).encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()


def verify_release_lock(lock_path, preregistration_path, manifest_path,
                        code_version=None, task_manifest_hash=None,
                        seed_allocation=None):
    """Fail-closed verification of the AC-11 release lock.

    Checks:
      * lock's preregistration.sha256 == actual SHA-256 of preregistration file
      * lock's source_manifest.sha256 == recomputed _manifest_hash of manifest
      * lock's code_version == current code version
      * lock's protocol_version == expected protocol version
      * lock's task_manifest_hash == supplied task manifest hash (if given)
      * lock's seed_allocation == supplied seed allocation (if given)

    The lock file is read but never included in the source-module hash set,
    so this check is acyclic. Missing lock file, unreadable lock, invalid JSON,
    or any field mismatch -> (False, detail) — fail-closed, never a silent pass.
    """
    context = "release-lock verification"
    try:
        with open(lock_path, "r", encoding="utf-8") as f:
            lock = json.load(f)
    except FileNotFoundError:
        return False, f"{context}: lock file missing: {lock_path} — BLOCK (fail-closed)."
    except Exception as e:
        return False, f"{context}: lock file unreadable/invalid JSON: {e} — BLOCK (fail-closed)."

    if not isinstance(lock, dict):
        return False, f"{context}: lock content is not a JSON object — BLOCK."

    # 1. Preregistration SHA-256 binding.
    prereg_info = lock.get("preregistration", {})
    expected_prereg_sha = prereg_info.get("sha256")
    if not expected_prereg_sha:
        return False, f"{context}: lock missing preregistration.sha256 — BLOCK."
    try:
        with open(preregistration_path, "rb") as f:
            actual_prereg_sha = hashlib.sha256(f.read()).hexdigest()
    except FileNotFoundError:
        return False, f"{context}: preregistration file missing: {preregistration_path} — BLOCK."
    except Exception as e:
        return False, f"{context}: preregistration file unreadable: {e} — BLOCK."
    if str(actual_prereg_sha).lower() != str(expected_prereg_sha).lower():
        return False, (f"{context}: preregistration SHA-256 mismatch: "
                       f"lock={expected_prereg_sha} actual={actual_prereg_sha} — BLOCK.")

    # 2. Source manifest hash binding (recomputed independently of the lock).
    manifest_info = lock.get("source_manifest", {})
    expected_manifest_sha = manifest_info.get("sha256")
    if not expected_manifest_sha:
        return False, f"{context}: lock missing source_manifest.sha256 — BLOCK."
    try:
        actual_manifest_sha = _manifest_content_hash(manifest_path)
    except FileNotFoundError as e:
        return False, f"{context}: {e} — BLOCK."
    except Exception as e:
        return False, f"{context}: cannot recompute source manifest hash: {e} — BLOCK."
    if str(actual_manifest_sha).lower() != str(expected_manifest_sha).lower():
        return False, (f"{context}: source manifest hash mismatch: "
                       f"lock={expected_manifest_sha} actual={actual_manifest_sha} — BLOCK.")

    # 3. Code version binding.
    lock_code_version = lock.get("code_version")
    current_code_version = code_version if code_version is not None else RELEASE_LOCK_VERSION
    if str(lock_code_version) != str(current_code_version):
        return False, (f"{context}: code_version mismatch: "
                       f"lock={lock_code_version!r} current={current_code_version!r} — BLOCK.")

    # 4. Protocol version binding.
    lock_protocol = lock.get("protocol_version")
    if str(lock_protocol) != str(RELEASE_LOCK_PROTOCOL):
        return False, (f"{context}: protocol_version mismatch: "
                       f"lock={lock_protocol!r} expected={RELEASE_LOCK_PROTOCOL!r} — BLOCK.")

    # 5. Task manifest hash binding (if supplied).
    if task_manifest_hash is not None:
        lock_tmh = lock.get("task_manifest_hash")
        if str(lock_tmh) != str(task_manifest_hash):
            return False, (f"{context}: task_manifest_hash mismatch: "
                           f"lock={lock_tmh!r} current={task_manifest_hash!r} — BLOCK.")

    # 6. Seed allocation identity binding (if supplied).
    if seed_allocation is not None:
        lock_seeds = lock.get("seed_allocation", {})
        for key, expected_val in seed_allocation.items():
            actual_val = lock_seeds.get(key)
            if str(actual_val) != str(expected_val):
                return False, (f"{context}: seed_allocation.{key} mismatch: "
                               f"lock={actual_val!r} expected={expected_val!r} — BLOCK.")

    return True, "release-lock verified: preregistration, source manifest, code/protocol versions, task manifest and seed allocation all bound."


# ---------------------------------------------------------------------------
# Diagnostic-only seed policy — owner-approved allocation (RC4).
#
# Diagnostic execution MUST NOT consume confirmatory series seeds
# (confirm_A=555774268, confirm_B=2026112704) and MUST NOT silently fall back
# to the dev seed (2026112701) or any consumed/prohibited seed.
#
# A single owner-approved diagnostic seed allocation may exist at
# 05_SEEDS_AND_MANIFESTS/AC11_DIAGNOSTIC_SEED_ALLOCATION.json. When present
# and valid, diagnostic-only (Variant A) execution is authorized for exactly
# one run using the allocation's seed. When absent or invalid, every diagnostic
# entrypoint is fail-closed: it raises SystemExit BEFORE any data is generated.
# ---------------------------------------------------------------------------

import json as _json

DIAGNOSTIC_ALLOCATION_FILENAME = "AC11_DIAGNOSTIC_SEED_ALLOCATION.json"


def diagnostic_allocation_path():
    """Absolute path to the diagnostic seed allocation file."""
    return os.path.join(_project_root(), "05_SEEDS_AND_MANIFESTS",
                        DIAGNOSTIC_ALLOCATION_FILENAME)


_DIAGNOSTIC_FORBIDDEN_SEEDS = frozenset({
    555774268,   # confirmatory Series A
    2026112704,  # confirmatory Series B
    2026112701,  # dev/calibration — never diagnostic
    2026112703,  # consumed/prohibited
})


def _collect_forbidden_from_allocation(allocation):
    """Collect all forbidden seed values from an allocation dict."""
    forbidden = set(_DIAGNOSTIC_FORBIDDEN_SEEDS)
    alloc_forbidden = allocation.get("forbidden_seeds", {})
    if isinstance(alloc_forbidden, dict):
        for key, val in alloc_forbidden.items():
            if isinstance(val, list):
                forbidden.update(int(v) for v in val)
            else:
                try:
                    forbidden.add(int(val))
                except (TypeError, ValueError):
                    pass
    return forbidden


def load_diagnostic_allocation():
    """Load and validate the diagnostic seed allocation (fail-closed).

    Returns the allocation dict on success. Raises SystemExit if the
    allocation is missing, unreadable, invalid JSON, missing required
    fields, or the seed is in the forbidden set.
    """
    alloc_path = diagnostic_allocation_path()
    try:
        with open(alloc_path, "r", encoding="utf-8") as f:
            allocation = _json.load(f)
    except FileNotFoundError:
        raise SystemExit(
            "DIAGNOSTIC BLOCK (fail-closed): diagnostic seed allocation "
            f"missing: {alloc_path}. Diagnostic-only execution requires "
            "an owner-approved allocation."
        )
    except Exception as e:
        raise SystemExit(
            f"DIAGNOSTIC BLOCK (fail-closed): cannot read diagnostic "
            f"allocation: {e}"
        )

    if not isinstance(allocation, dict):
        raise SystemExit(
            "DIAGNOSTIC BLOCK (fail-closed): diagnostic allocation is not "
            "a JSON object."
        )

    seed = allocation.get("seed")
    if seed is None:
        raise SystemExit(
            "DIAGNOSTIC BLOCK (fail-closed): allocation missing 'seed' field."
        )
    try:
        seed = int(seed)
    except (TypeError, ValueError):
        raise SystemExit(
            f"DIAGNOSTIC BLOCK (fail-closed): allocation seed is not an "
            f"integer: {seed!r}"
        )

    forbidden = _collect_forbidden_from_allocation(allocation)
    if seed in forbidden:
        raise SystemExit(
            f"DIAGNOSTIC BLOCK (fail-closed): allocation seed {seed} is in "
            "the forbidden set — must not reuse confirmatory/dev/consumed "
            "seeds."
        )

    if not allocation.get("single_use", False):
        raise SystemExit(
            "DIAGNOSTIC BLOCK (fail-closed): allocation not marked "
            "single_use."
        )
    if not allocation.get("diagnostic_only_no_claim_bearing", False):
        raise SystemExit(
            "DIAGNOSTIC BLOCK (fail-closed): allocation not marked "
            "diagnostic-only no claim bearing."
        )
    if not allocation.get("confirmatory_use_prohibited", False):
        raise SystemExit(
            "DIAGNOSTIC BLOCK (fail-closed): allocation does not prohibit "
            "confirmatory use."
        )

    return allocation


def block_diagnostic_no_allocation():
    """Load the diagnostic seed allocation and return its seed (fail-closed).

    No longer unconditionally blocks: if a valid owner-approved allocation
    exists, returns its seed for diagnostic-only execution. If the allocation
    is missing or invalid, raises SystemExit before any data generation.

    Returns
    -------
    int : the validated diagnostic base seed.

    Raises
    ------
    SystemExit : if allocation is missing, invalid, or seed is forbidden.
    """
    allocation = load_diagnostic_allocation()
    return int(allocation["seed"])


# ---------------------------------------------------------------------------
# Diagnostic-only (Variant A) — result schema and status behavior
# ---------------------------------------------------------------------------

# Statuses under Variant A (Diagnostic-only). These are mutually exclusive
# with confirmatory statuses and can NEVER be upgraded to a claim-bearing
# status within this codebase.
DIAGNOSTIC_RUN_COMPLETED = "DIAGNOSTIC_RUN_COMPLETED"
STATISTICAL_VALIDATION_APPROVED = "STATISTICAL_VALIDATION_APPROVED"

# Under Variant A, STATISTICAL_VALIDATION_APPROVED is impossible by design:
# it is not emitted, not settable, and not reachable from diagnostic output.
# Variant B (claim-bearing) is the only mode that could ever activate it, and
# only after prospective approval of δ, family F and family-wise inference.

# Fixed confidence level for per-cell Clopper–Pearson intervals under Variant A.
# Explicit, not inferred from results. Documented in the preregistration DRAFT §10.
DIAGNOSTIC_CP_CONFIDENCE_LEVEL = 0.95


def diagnostic_cell_result(dgp_id, method_name, conf_level, covered, total,
                           true_beta, nominal, mc_in_band, mc_lo, mc_hi,
                           cp_lo, cp_hi, cp_confidence_level,
                           execution_mode="diagnostic", variant="A"):
    """Build a single diagnostic result cell (Variant A schema).

    Schema (unambiguous — distinct from confirmatory PASS/PARTIAL/FAIL):

        {
          "dgp_id": str,
          "method": str,
          "conf_level": float,          # nominal coverage level (0.90/0.95/0.99)
          "covered": int,               # replications whose CI contained true beta
          "total": int,                 # total replications (n_rep, includes invalid)
          "coverage": float,            # covered / total
          "true_beta": float,
          "nominal": float,             # nominal coverage (same as conf_level)
          "mc_in_band": bool,           # MC band screening flag ONLY (Variant A)
          "mc_ci_lo": float,            # fixed MC CI lower bound (screening)
          "mc_ci_hi": float,            # fixed MC CI upper bound (screening)
          "cp_lo": float,               # exact Clopper–Pearson lower bound
          "cp_hi": float,               # exact Clopper–Pearson upper bound
          "cp_confidence_level": float, # explicit confidence level (fixed: 0.95)
          "execution_mode": str,        # "diagnostic"
          "variant": str,               # "A" (diagnostic-only)
          "status": str,                # DIAGNOSTIC_RUN_COMPLETED (when all cells complete)
        }

    Notes:
      - There is NO "pass_mc_ci" field and NO method-level / family-level PASS
        under Variant A. `mc_in_band` is an in-band/out-of-band screening flag
        only — never an equivalence claim, never a validity statement.
      - `coverage = covered / total` where total includes invalid CIs
        (invalid counted as non-covered, preregistration §8 / DEFECT-006).
      - Invalid CIs (NaN/Inf bounds, lo > hi) count as non-covered.
    """
    coverage = float(covered) / float(total) if total > 0 else float("nan")
    return {
        "dgp_id": str(dgp_id),
        "method": str(method_name),
        "conf_level": float(conf_level),
        "covered": int(covered),
        "total": int(total),
        "coverage": float(coverage),
        "true_beta": float(true_beta),
        "nominal": float(nominal),
        "mc_in_band": bool(mc_in_band),
        "mc_ci_lo": float(mc_lo),
        "mc_ci_hi": float(mc_hi),
        "cp_lo": float(cp_lo),
        "cp_hi": float(cp_hi),
        "cp_confidence_level": float(cp_confidence_level),
        "execution_mode": str(execution_mode),
        "variant": str(variant),
        "status": DIAGNOSTIC_RUN_COMPLETED,
    }


def diagnostic_status_is_complete(status):
    """True only if the status is DIAGNOSTIC_RUN_COMPLETED.

    STATISTICAL_VALIDATION_APPROVED can never be returned by this function
    under Variant A — it is not a diagnostic status.
    """
    return status == DIAGNOSTIC_RUN_COMPLETED


def diagnostic_output_cannot_be_claim_bearing(payload):
    """Assert that a diagnostic payload contains no claim-bearing fields.

    Returns (ok: bool, detail: str). Fail-closed: any presence of
    pass_mc_ci at method/family level, any "PASS" status, any
    STATISTICAL_VALIDATION_APPROVED, or any equivalence/validity claim
    causes ok=False.
    """
    if payload is None:
        return False, "diagnostic payload is None"
    if isinstance(payload, dict):
        if payload.get("status") == STATISTICAL_VALIDATION_APPROVED:
            return False, "diagnostic payload carries STATISTICAL_VALIDATION_APPROVED — forbidden under Variant A"
        if payload.get("status") == "PASS":
            return False, "diagnostic payload carries method-level PASS — forbidden under Variant A"
        if payload.get("family_status") == "PASS":
            return False, "diagnostic payload carries family-level PASS — forbidden under Variant A"
        if "pass_mc_ci" in payload:
            return False, "diagnostic payload carries pass_mc_ci — forbidden under Variant A"
        if "equivalence_claim" in payload or "validity_claim" in payload:
            return False, "diagnostic payload carries equivalence/validity claim — forbidden under Variant A"
        # Recurse into cells.
        for key, value in payload.items():
            if isinstance(value, dict):
                ok, detail = diagnostic_output_cannot_be_claim_bearing(value)
                if not ok:
                    return False, f"cell {key}: {detail}"
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        ok, detail = diagnostic_output_cannot_be_claim_bearing(item)
                        if not ok:
                            return False, f"list item: {detail}"
    return True, "diagnostic payload contains no claim-bearing fields (Variant A compliant)"


def confirmatory_cell_to_diagnostic(cell, dgp_id, method_name, conf_level,
                                    cp_confidence_level, n_rep, true_beta):
    """Convert a confirmatory CI cell to a Variant A diagnostic cell.

    The confirmatory cell (from compute_ci_coverage_for_dgp_method) carries
    covered/valid/coverage/pass_mc_ci. The diagnostic cell drops pass_mc_ci
    and adds: total (= n_rep), mc_in_band screening flag, exact
    Clopper–Pearson interval at the fixed confidence level.

    There is NO pass_mc_ci and NO PASS in the diagnostic cell.
    """
    import stats_ac_ci  # local import to avoid hard dependency at module load
    covered = int(cell["covered"])
    total = int(n_rep)
    nominal = float(conf_level)
    coverage = float(cell["coverage"])
    mc_in_band, mc_lo, mc_hi = stats_ac_ci.mc_band_screening_flag(
        coverage, nominal, n_rep)
    cp_lo, cp_hi = stats_ac_ci.clopper_pearson_interval(
        covered, total, cp_confidence_level)
    return {
        "dgp_id": str(dgp_id),
        "method": str(method_name),
        "conf_level": float(conf_level),
        "covered": covered,
        "total": total,
        "coverage": float(coverage),
        "true_beta": float(true_beta),
        "nominal": nominal,
        "mc_in_band": bool(mc_in_band),
        "mc_ci_lo": float(mc_lo),
        "mc_ci_hi": float(mc_hi),
        "cp_lo": float(cp_lo),
        "cp_hi": float(cp_hi),
        "cp_confidence_level": float(cp_confidence_level),
        "execution_mode": "diagnostic",
        "variant": "A",
        "status": DIAGNOSTIC_RUN_COMPLETED,
    }


# ---------------------------------------------------------------------------
# Experiment Gate retrieval (read-only, authoritative)
# ---------------------------------------------------------------------------

def load_real_experiment_gate():
    """Load the ExperimentGate class from the authoritative research_platform module.

    Loads by file path (bypassing any broken package __init__) so the real
    gate implementation is always used. Returns (ExperimentGate class, True)
    on success, or (None, False) with error detail on failure.

    The gate module is NEVER constructed inline or from a test fixture.
    """
    gp = gate_path()
    if not os.path.exists(gp):
        return None, f"gate module not found at {gp}"
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("ac11_experiment_gate", gp)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.ExperimentGate, True
    except Exception as e:
        return None, f"gate module load error: {e}"


def load_real_hypothesis_registry():
    """Load the real HypothesisRegistry from the authoritative research_platform module.

    Returns a HypothesisRegistry instance, or None on failure (gate stays BLOCKED).
    Does NOT create a fake/test registry.
    """
    registry_paths = [
        registry_path(),
        os.path.abspath(
            os.path.join(_project_root(), "research_hyp", "registry.py")
        ),
    ]
    for rp in registry_paths:
        if os.path.exists(rp):
            try:
                import importlib.util
                spec = importlib.util.spec_from_file_location("ac11_hypothesis_registry", rp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "HypothesisRegistry"):
                    # HypothesisRegistry requires the hypotheses store path.
                    # It lives next to the registry module (research_platform/
                    # experiment_engine/hypotheses.jsonl).
                    hyp_store = os.path.join(os.path.dirname(rp), "hypotheses.jsonl")
                    return mod.HypothesisRegistry(hyp_store)
            except Exception:
                continue
    return None


# ---------------------------------------------------------------------------
# Runtime provenance: pin the exact loaded Experiment Gate and Hypothesis Registry
# ---------------------------------------------------------------------------

def get_runtime_provenance():
    """Return a dict with the actual loaded module paths and their SHA-256 hashes.

    This is called at runtime (in main()) to pin the Experiment Gate and
    Hypothesis Registry modules that are actually loaded, not just the runner
    code. Any required manifest key missing must BLOCK; never silently skip.

    Returns dict with keys: experiment_gate, hypothesis_registry, runner_modules.
    """
    import sys

    provenance = {}

    # Experiment Gate (single canonical path via unified root)
    gp = gate_path()
    if os.path.exists(gp):
        with open(gp, "rb") as f:
            provenance["experiment_gate"] = {
                "file": gp,
                "sha256": hashlib.sha256(f.read()).hexdigest()
            }
    else:
        provenance["experiment_gate"] = {"file": gp, "sha256": None, "missing": True}

    # Hypothesis Registry (try both locations)
    found_registry = None
    for rp in [registry_path(),
               os.path.abspath(os.path.join(_project_root(), "research_hyp", "registry.py"))]:
        if os.path.exists(rp):
            found_registry = rp
            break
    if found_registry:
        with open(found_registry, "rb") as f:
            provenance["hypothesis_registry"] = {
                "file": found_registry,
                "sha256": hashlib.sha256(f.read()).hexdigest()
            }
    else:
        provenance["hypothesis_registry"] = {"file": None, "sha256": None, "missing": True}

    # Runner modules (from sys.modules)
    runner_mods = [
        "ac11_runner_common",
        "dgp_ac",
        "stats_ac_ci",
        "stats_ac",
        "dev_tasks",
        "run_ac11_confirmatory_parallel",
        "run_ac11_confirmatory",
    ]
    runner_provenance = {}
    for mod_name in runner_mods:
        mod = sys.modules.get(mod_name)
        if mod is None or not hasattr(mod, "__file__") or not mod.__file__:
            runner_provenance[mod_name] = {"missing": True}
        else:
            mod_file = mod.__file__
            if os.path.exists(mod_file):
                with open(mod_file, "rb") as f:
                    runner_provenance[mod_name] = {
                        "file": os.path.abspath(mod_file),
                        "sha256": hashlib.sha256(f.read()).hexdigest()
                    }
            else:
                runner_provenance[mod_name] = {"file": mod_file, "missing": True}
    provenance["runner_modules"] = runner_provenance

    return provenance


def verify_runtime_provenance_against_manifest():
    """Verify actual runtime provenance against the pinned source manifest.

    This is the PRIMARY provenance check — it validates that the modules
    actually imported at runtime match the pinned manifest. Missing manifest
    or missing required key -> BLOCK (never silently skip).

    Called from main() before any computation starts.
    """
    manifest_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "AC11_SOURCE_MANIFEST_SHA256.json")
    if not os.path.exists(manifest_path):
        raise SystemExit(
            "PROVENANCE BLOCK: source manifest missing: "
            f"{manifest_path} — refusing to start."
        )
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            pinned = json.load(f)
    except Exception as e:
        raise SystemExit(
            f"PROVENANCE BLOCK: cannot read source manifest: {e}"
        )

    # Verify all required runner modules against the manifest
    required_modules = [
        "ac11_runner_common",
        "dgp_ac",
        "stats_ac_ci",
        "stats_ac",
        "dev_tasks",
        "run_ac11_confirmatory_parallel",
        "run_ac11_confirmatory",
    ]
    import sys
    for mod_name in required_modules:
        mod = sys.modules.get(mod_name)
        if mod is None:
            raise SystemExit(
                f"PROVENANCE BLOCK: required module not imported: {mod_name}"
            )
        mod_file = getattr(mod, "__file__", None)
        if mod_file is None or not os.path.exists(mod_file):
            raise SystemExit(
                f"PROVENANCE BLOCK: module {mod_name} has no real file: {mod_file!r}"
            )
        actual_sha = hashlib.sha256(open(mod_file, "rb").read()).hexdigest()
        # Try bare module name, then filename key (make_manifest.py writes
        # "dgp_ac.py" style keys), then absolute path as a legacy fallback.
        pinned_key = mod_name
        if pinned_key not in pinned:
            pinned_key = mod_name + ".py"
        if pinned_key not in pinned:
            path_key = os.path.abspath(mod_file)
            if path_key in pinned:
                pinned_key = path_key
        if pinned_key not in pinned:
            raise SystemExit(
                f"PROVENANCE BLOCK: no pinned hash for {mod_name} in manifest"
            )
        if str(pinned[pinned_key]).lower() != str(actual_sha).lower():
            raise SystemExit(
                f"PROVENANCE BLOCK: SHA-256 mismatch for {mod_name}: "
                f"pinned={pinned.get(pinned_key)} actual={actual_sha} "
                f"— refusing to start."
            )

    # Verify Experiment Gate module if present in manifest
    gate_key = "experiment_engine/experiment_gate.py"
    if gate_key in pinned:
        gp = gate_path()
        if os.path.exists(gp):
            gate_sha = hashlib.sha256(open(gp, "rb").read()).hexdigest()
            if str(pinned[gate_key]).lower() != str(gate_sha).lower():
                raise SystemExit(
                    f"PROVENANCE BLOCK: SHA-256 mismatch for Experiment Gate: "
                    f"pinned={pinned[gate_key]} actual={gate_sha} "
                    f"— refusing to start."
                )

    return True
