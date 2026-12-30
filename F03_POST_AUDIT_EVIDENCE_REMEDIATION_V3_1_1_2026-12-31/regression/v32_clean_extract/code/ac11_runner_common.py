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

    Structural gaps (missing DGPs / methods / CI levels) still short-circuit
    with SIZE_INVALID. Per-CI validity problems (non-finite fields, invalid
    covered/valid counts, coverage out of [0,1], mc_ci_lo > mc_ci_hi) are
    collected across all results. When ``stop_invalid_fraction_max`` is not
    None, the aggregate invalid-CI fraction is computed and the result is
    BLOCKED (fail-closed) whenever it strictly exceeds the threshold — so a
    run with >50% invalid CIs can never be promoted to canonical output.
    """
    details = {
        "checked_dgps": [], "missing_dgps": [], "missing_methods": [],
        "missing_ci_levels": [], "non_finite_fields": [],
        "invalid_counts": [], "coverage_bounds_issues": [],
        "invalid_ci_entries": [], "total_ci_entries": 0,
        "invalid_fraction": None,
        "stop_invalid_fraction_max": stop_invalid_fraction_max,
        # Verdict helpers when below threshold / threshold not configured.
        "_has_computation_issue": False,
        "_has_coverage_issue": False,
    }

    if not isinstance(all_results, dict) or len(all_results) == 0:
        return "COMPUTATION_INVALID", "no results present", details

    # All required DGPs present (structural — short-circuit).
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
                details["total_ci_entries"] += 1

                ci_invalid = False
                ci_reasons = []

                if not isinstance(c, dict):
                    ci_invalid = True
                    ci_reasons.append("not a dict")
                    details["_has_computation_issue"] = True
                else:
                    # Mandatory fields present.
                    for field in ("covered", "valid", "coverage", "nominal",
                                  "mc_ci_lo", "mc_ci_hi", "pass_mc_ci", "true_beta"):
                        if field not in c:
                            ci_invalid = True
                            ci_reasons.append(f"missing field {field}")
                            details["_has_computation_issue"] = True
                            break

                    if not ci_invalid:
                        # Numeric fields finite.
                        for field in ("coverage", "mc_ci_lo", "mc_ci_hi", "true_beta"):
                            v = c.get(field)
                            if v is not None and not (isinstance(v, (int, float)) and np.isfinite(v)):
                                details["non_finite_fields"].append(f"{dgp_id}/{m_key}/{key}/{field}={v!r}")
                                ci_invalid = True
                                ci_reasons.append(f"non-finite {field}")
                                details["_has_computation_issue"] = True
                                break

                    if not ci_invalid:
                        # valid count sanity.
                        valid = c.get("valid")
                        covered = c.get("covered")
                        if isinstance(valid, (int, float)) and isinstance(covered, (int, float)):
                            if valid < 0 or covered < 0 or covered > valid:
                                details["invalid_counts"].append(f"{dgp_id}/{m_key}/{key}: valid={valid} covered={covered}")
                                ci_invalid = True
                                ci_reasons.append("invalid covered/valid counts")
                                details["_has_computation_issue"] = True
                            elif n_rep is not None and valid > n_rep:
                                details["invalid_counts"].append(f"{dgp_id}/{m_key}/{key}: valid={valid} > n_rep={n_rep}")
                                ci_invalid = True
                                ci_reasons.append(f"valid count {valid} exceeds n_rep {n_rep}")
                                details["_has_computation_issue"] = True

                    if not ci_invalid:
                        # Coverage within [0, 1] when valid.
                        coverage = c.get("coverage")
                        if coverage is not None and np.isfinite(coverage) and valid:
                            if not (0.0 <= coverage <= 1.0):
                                details["coverage_bounds_issues"].append(
                                    f"{dgp_id}/{m_key}/{key}: coverage={coverage}")
                                ci_invalid = True
                                ci_reasons.append(f"coverage {coverage} out of [0,1]")
                                details["_has_coverage_issue"] = True

                    if not ci_invalid:
                        # MC CI bounds finite and lo <= hi.
                        lo = c.get("mc_ci_lo"); hi = c.get("mc_ci_hi")
                        if lo is not None and hi is not None:
                            if np.isfinite(lo) and np.isfinite(hi) and lo > hi:
                                ci_invalid = True
                                ci_reasons.append("mc_ci_lo > mc_ci_hi")
                                details["_has_coverage_issue"] = True

                if ci_invalid:
                    details["invalid_ci_entries"].append(f"{dgp_id}/{m_key}/{key}: {'; '.join(ci_reasons)}")

    # --- Aggregate invalid-fraction enforcement (fail-closed) ----------------
    if stop_invalid_fraction_max is not None:
        total = details["total_ci_entries"]
        invalid = len(details["invalid_ci_entries"])
        fraction = (invalid / total) if total > 0 else 0.0
        details["invalid_fraction"] = fraction
        if fraction > stop_invalid_fraction_max:
            return "BLOCKED", (
                f"invalid CI fraction {fraction:.6f} ({invalid}/{total}) "
                f"exceeds stop threshold {stop_invalid_fraction_max}"
            ), details

    # Existing structural verdicts (per-entry issues below threshold, or
    # threshold not configured -> original behaviour preserved).
    if details["missing_dgps"] or details["missing_ci_levels"]:
        return "SIZE_INVALID", "structural gaps in results", details
    if details["invalid_ci_entries"]:
        if details["_has_coverage_issue"] and not details["_has_computation_issue"]:
            return "COVERAGE_INVALID", "coverage bounds invalid", details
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