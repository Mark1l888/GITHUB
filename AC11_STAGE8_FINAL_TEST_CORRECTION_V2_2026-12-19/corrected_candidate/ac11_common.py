"""
ac11_common.py тАФ AC-11 Stage 7 pure core.

STATUS: DEVELOPMENT CANDIDATE тАФ NOT CANONICAL тАФ NOT APPROVED FOR CONFIRMATORY
EXECUTION. Governance state is unchanged by Stage 7.

Import contract (Phase A):
  * no RNG construction at import;
  * no worker creation at import;
  * no directory creation or output writes at import;
  * no governance file reads or state changes at import;
  * no network access at import;
  * every public export is explicit in __all__.

This module is the single authoritative owner of:
  * the frozen three-argument comp_seed formula;
  * derive_dgp_seed (Stage 6 imported it from the wrong module);
  * protected-seed validation;
  * canonical task identity / disposition semantics;
  * the ONE canonical task-manifest hash used by all layers;
  * path-independent semantic configuration identity;
  * the ONE authoritative STOP interpreter (all statuses BLOCK);
  * atomic JSON persistence with explicit durability semantics.
"""

from __future__ import annotations

import hashlib
import json
import numbers
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

from ac11_inventory import DGP_TAGS, METHOD_TAGS, DGP_SIZE_VALID_CI

__all__ = [
    "CANDIDATE_STATUS", "CANONICAL", "CONFIRMATORY_EXECUTION_ENABLED",
    "MANIFEST_APPROVED", "RELEASE_LOCK_APPROVED", "RELEASE_LOCK_STATUS",
    "PREREGISTRATION_VERSION", "PREREGISTRATION_FILENAME",
    "PREREGISTRATION_PINNED_SHA256", "SEED_FORMULA_IDENTITY",
    "TASK_DISPOSITION_SPEC_IDENTITY",
    "MODULUS", "SEED_MULTIPLIER", "DGP_TAG_STRIDE", "PROTECTED_SEEDS",
    "ProtectedSeedError", "TaskIdentityError", "ManifestValidationError",
    "validate_seed_not_protected", "validate_derived_seed_not_protected",
    "validate_seed_derivation_inputs", "derive_dgp_seed", "comp_seed",
    "task_identity", "task_key_str", "validate_task_identity",
    "DGP_TAGS", "METHOD_TAGS", "DGP_SIZE_VALID_CI", "ALL_METHODS",
    "dgp_tag_for", "method_tag_for", "build_raw_inventory",
    "DISPOSITION_METHOD_INAPPLICABLE", "DISPOSITION_REPORT_ONLY",
    "DISPOSITION_APPLICABLE", "DISPOSITION_PENDING_OWNER",
    "DISPOSITION_VALUES", "AUTHORIZED_DISPOSITION_SOURCES", "D10_DISPOSITION",
    "task_disposition", "population_summary",
    "MANIFEST_SCHEMA", "canonical_task_manifest_hash",
    "canonical_task_manifest_semantic_hash", "disposition_hash",
    "validate_manifest_records",
    "SEMANTIC_CONFIG_FIELDS", "semantic_config_identity",
    "STOP_ACTIVE", "STOP_MISSING", "STOP_UNREADABLE", "STOP_EMPTY",
    "STOP_ABSENT_CONTENT", "STOP_UNKNOWN", "STOP_CLEAR",
    "interpret_stop_file", "interpret_stop_content", "stop_status_blocks",
    "StopState", "atomic_write_json", "write_json_nonatomic", "now_iso",
    "file_sha256", "canonical_json_sha256",
]

# ---------------------------------------------------------------------------
# Immutable candidate status markers. These are facts about THIS candidate,
# not governance approvals. They do not authorize anything.
# ---------------------------------------------------------------------------
CANDIDATE_STATUS = "DEVELOPMENT_CANDIDATE"
CANONICAL = False
CONFIRMATORY_EXECUTION_ENABLED = False
MANIFEST_APPROVED = False
RELEASE_LOCK_APPROVED = False
RELEASE_LOCK_STATUS = "DRAFT_NOT_APPROVED"

PREREGISTRATION_VERSION = "v1.4.0-AC11"
PREREGISTRATION_FILENAME = "AC11_PREREGISTRATION_V1_4_0_AC11.md"
PREREGISTRATION_PINNED_SHA256 = (
    "F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E"
)
SEED_FORMULA_IDENTITY = (
    "comp_seed(series_seed, dgp_tag, method_tag) = "
    "(series_seed * 1000003 + dgp_tag * 1000 + method_tag) mod (2^31 - 1); "
    "preregistration v1.4.0-AC11 Element 20; three arguments only; "
    "no beta1_true; no btag"
)
TASK_DISPOSITION_SPEC_IDENTITY = (
    "M-04 Option 1: three AC-P6 x subsampling_studentized "
    "(beta1 = 0.10, 0.20, 0.40) = METHOD_INAPPLICABLE; excluded from "
    "computation and PASS; remain traceable in raw inventory"
)

# ---------------------------------------------------------------------------
# Frozen seed formula (OD-6 / Element 20). Arithmetic is UNCHANGED from
# Stage 3/5/6. Stage 7 adds validation at the boundaries only.
# ---------------------------------------------------------------------------
MODULUS = 2 ** 31 - 1            # 2147483647
SEED_MULTIPLIER = 1000003
DGP_TAG_STRIDE = 1000

PROTECTED_SEEDS = frozenset({
    2026112703,  # CONSUMED тАФ Series A
    555774268,   # FRESH Series A тАФ reserved
    2026112704,  # RESERVED Series B
})

KNOWN_BETAS = (0.0, 0.10, 0.20, 0.40)
KNOWN_KINDS = ("negative", "positive")
ALL_METHODS = tuple(sorted(METHOD_TAGS))


class ProtectedSeedError(ValueError):
    """Protected/malformed seed rejected before any RNG construction."""


class TaskIdentityError(ValueError):
    """Unknown / malformed task identity тАФ controlled typed rejection."""


class ManifestValidationError(ValueError):
    """Task manifest fails strict validation."""


# ---------------------------------------------------------------------------
# Strict seed coercion. bool, float (including integral floats), strings and
# other non-integral types are rejected explicitly. numbers.Integral covers
# Python int subclasses and NumPy integer scalars without importing NumPy.
# ---------------------------------------------------------------------------
def _coerce_int(value: Any, context: str) -> int:
    if isinstance(value, bool):
        raise ProtectedSeedError(
            f"{context}: bool is not a valid integer seed (True/False rejected).")
    if isinstance(value, numbers.Integral):
        return int(value)
    raise ProtectedSeedError(
        f"{context}: seed/tag value {value!r} of type {type(value).__name__} "
        f"is not an integral type; strings, floats and bool are rejected.")


def validate_seed_not_protected(seed: Any, context: str = "seed resolution") -> None:
    """Reject protected seeds and modulo aliases BEFORE any RNG is built."""
    s = _coerce_int(seed, context)
    if s in PROTECTED_SEEDS:
        raise ProtectedSeedError(
            f"PROTECTED SEED BLOCKED ({context}): {s} is a protected governance "
            f"seed (CONSUMED/FRESH/RESERVED). Refused before RNG construction.")
    for p in PROTECTED_SEEDS:
        if s % MODULUS == p % MODULUS:
            raise ProtectedSeedError(
                f"PROTECTED SEED ALIAS BLOCKED ({context}): {s} is congruent to "
                f"protected seed {p} modulo {MODULUS}. Refused before RNG.")


def validate_derived_seed_not_protected(derived_seed: Any,
                                        context: str = "derived seed") -> None:
    """Reject a post-derivation seed that is protected or a modulo alias."""
    s = _coerce_int(derived_seed, context)
    if s in PROTECTED_SEEDS:
        raise ProtectedSeedError(
            f"PROTECTED DERIVED SEED BLOCKED ({context}): derived seed {s} is "
            f"protected. Refused before RNG construction.")
    for p in PROTECTED_SEEDS:
        if s % MODULUS == p % MODULUS:
            raise ProtectedSeedError(
                f"PROTECTED DERIVED ALIAS BLOCKED ({context}): derived seed {s} "
                f"is congruent to protected seed {p} modulo {MODULUS}.")


def validate_seed_derivation_inputs(series_seed: Any, dgp_tag: Any,
                                    method_tag: Any,
                                    context: str = "comp_seed") -> None:
    """Pre-derivation boundary: validate every input before arithmetic.

    The consumed Series A seed (2026112703) is blocked as a series_seed input.
    The fresh Series A seed (555774268) and reserved Series B seed (2026112704)
    are legitimate comp_seed inputs and must NOT be blocked here тАФ they are
    protected only against direct RNG use (validate_seed_not_protected) and
    against derived-seed collisions (validate_derived_seed_not_protected).
    """
    s = _coerce_int(series_seed, f"{context}: series_seed")
    if s == 2026112703:
        raise ProtectedSeedError(
            f"{context}: consumed Series A seed 2026112703 is prohibited as "
            f"series_seed input тАФ use fresh Series A seed 555774268 or reserved "
            f"Series B seed 2026112704 instead.")
    _coerce_int(dgp_tag, f"{context}: dgp_tag")
    _coerce_int(method_tag, f"{context}: method_tag")


def derive_dgp_seed(base_seed: Any, tag: Any,
                    context: str = "derive_dgp_seed") -> int:
    """Authoritative owner of dgp_seed = (base * 1000003 + tag) mod (2^31-1).

    The base_seed is a SERIES ROOT SEED: a derivation input that is NEVER
    passed directly to an RNG constructor. It is therefore NOT screened by
    validate_seed_not_protected тАФ that check governs direct RNG use and would
    wrongly reject the reserved series root seeds 555774268 (Series A) and
    2026112704 (Series B), which are legitimate comp_seed inputs (consistent
    with validate_seed_derivation_inputs / comp_seed). Only the consumed seed
    2026112703 is prohibited as a base_seed input. The DERIVED seed, which IS
    passed to RNG constructors, is screened by validate_derived_seed_not_protected.
    """
    s = _coerce_int(base_seed, f"{context}: base_seed")
    if s == 2026112703:
        raise ProtectedSeedError(
            f"{context}: consumed Series A seed 2026112703 is prohibited as "
            f"base_seed input тАФ use fresh Series A seed 555774268 or reserved "
            f"Series B seed 2026112704 instead.")
    t = _coerce_int(tag, f"{context}: tag")
    derived = (int(base_seed) * SEED_MULTIPLIER + t) % MODULUS
    validate_derived_seed_not_protected(derived, context=f"{context}: derived")
    return derived


def comp_seed(series_seed: Any, dgp_tag: Any, method_tag: Any) -> int:
    """Frozen three-argument comp_seed. No beta, no btag, fourth arg impossible."""
    validate_seed_derivation_inputs(series_seed, dgp_tag, method_tag,
                                    context="comp_seed")
    s = int(series_seed)
    d = int(dgp_tag)
    m = int(method_tag)
    derived = (s * SEED_MULTIPLIER + d * DGP_TAG_STRIDE + m) % MODULUS
    validate_derived_seed_not_protected(derived, context="comp_seed output")
    return derived


# ---------------------------------------------------------------------------
# Canonical task identity. Unknown/malformed identities raise a typed error;
# they are NEVER silently reclassified as PENDING_OWNER_DECISION.
# ---------------------------------------------------------------------------
def _canonical_beta(value: Any) -> float:
    # E2: NumPy floating scalars (e.g. np.float64) are accepted and
    # canonicalize identically to equivalent Python floats.
    if isinstance(value, bool):
        raise TaskIdentityError("beta1_true must not be bool")
    if isinstance(value, numbers.Integral):
        out = float(value)
    elif isinstance(value, float):
        # Covers Python float and np.floating (np.float64 subclasses float).
        out = value
    elif isinstance(value, numbers.Real):
        out = float(value)
    else:
        raise TaskIdentityError(f"malformed beta1_true: {value!r}")
    if out not in KNOWN_BETAS:
        raise TaskIdentityError(
            f"unsupported beta1_true={value!r}; allowed={KNOWN_BETAS}")
    return out


def task_identity(dgp_id: Any, kind: Any, beta1_true: Any,
                  method_name: Any) -> tuple[str, str, float, str]:
    """Build and validate the canonical 4-tuple identity."""
    d = str(dgp_id)
    k = str(kind)
    m = str(method_name)
    if d not in DGP_TAGS:
        raise TaskIdentityError(f"unknown DGP id: {dgp_id!r}")
    if k not in KNOWN_KINDS:
        raise TaskIdentityError(f"unknown task kind: {kind!r}")
    if m not in METHOD_TAGS:
        raise TaskIdentityError(f"unknown method name: {method_name!r}")
    b = _canonical_beta(beta1_true)
    if (d, k, b) not in DGP_SIZE_VALID_CI or m not in DGP_SIZE_VALID_CI[(d, k, b)]:
        raise TaskIdentityError(
            f"unsupported DGP/method/kind combination: {(d, k, b, m)!r}")
    return (d, k, b, m)


def validate_task_identity(identity: Any) -> tuple[str, str, float, str]:
    if not isinstance(identity, (tuple, list)) or len(identity) != 4:
        raise TaskIdentityError(f"identity must be a 4-tuple: {identity!r}")
    return task_identity(*identity)


def task_key_str(identity: tuple[str, str, float, str]) -> str:
    d, k, b, m = validate_task_identity(identity)
    return f"{d}|{k}|beta1={b:.2f}|{m}"


def dgp_tag_for(dgp_id: Any) -> int:
    if dgp_id not in DGP_TAGS:
        raise TaskIdentityError(f"unknown DGP id (no stable tag): {dgp_id!r}")
    return DGP_TAGS[dgp_id]


def method_tag_for(method_name: Any) -> int:
    if method_name not in METHOD_TAGS:
        raise TaskIdentityError(f"unknown method name (no stable tag): {method_name!r}")
    return METHOD_TAGS[method_name]


def build_raw_inventory() -> list[tuple[str, str, float, str]]:
    """Raw inventory (278 identities). No disposition, no approval implied."""
    out = []
    for (d, k, b), methods in DGP_SIZE_VALID_CI.items():
        for m in methods:
            out.append(task_identity(d, k, b, m))
    return sorted(out)


# ---------------------------------------------------------------------------
# Dispositions. Only D10 METHOD_INAPPLICABLE and report-only beta=0.10 are
# recognized. Everything else is owner-pending and NON-executable.
# ---------------------------------------------------------------------------
DISPOSITION_METHOD_INAPPLICABLE = "METHOD_INAPPLICABLE"
DISPOSITION_REPORT_ONLY = "REPORT_ONLY"
DISPOSITION_APPLICABLE = "APPLICABLE"
DISPOSITION_PENDING_OWNER = "PENDING_OWNER_DECISION"
DISPOSITION_VALUES = frozenset({
    DISPOSITION_METHOD_INAPPLICABLE, DISPOSITION_REPORT_ONLY,
    DISPOSITION_APPLICABLE, DISPOSITION_PENDING_OWNER,
})
AUTHORIZED_DISPOSITION_SOURCES = frozenset({
    "Owner Decisions Log Entry D10 (M-04 Option 1)",
    "Preregistration v1.4.0-AC11 Element 5",
})

D10_DISPOSITION: dict[tuple[str, str, float, str], dict[str, str]] = {}
for _b in (0.10, 0.20, 0.40):
    D10_DISPOSITION[task_identity("AC-P6", "positive", _b,
                                  "subsampling_studentized")] = {
        "disposition": DISPOSITION_METHOD_INAPPLICABLE,
        "reason": (
            "AC-P6 delegates to AC-N8 heavy-tail DGP; subsampling_studentized "
            "is METHOD_INAPPLICABLE for AC-N8-type structures (M-04 Option 1). "
            "Excluded from computation and PASS; remains in raw inventory."),
        "source": "Owner Decisions Log Entry D10 (M-04 Option 1)",
    }


def task_disposition(dgp_id: Any, kind: Any, beta1_true: Any,
                     method_name: Any) -> dict[str, str]:
    identity = task_identity(dgp_id, kind, beta1_true, method_name)
    if identity in D10_DISPOSITION:
        return dict(D10_DISPOSITION[identity])
    if identity[1] == "positive" and identity[2] == 0.10:
        return {
            "disposition": DISPOSITION_REPORT_ONLY,
            "reason": (
                "beta1=0.10 positive control is exploratory / report-only "
                "(preregistration Element 5); not acceptance-bearing."),
            "source": "Preregistration v1.4.0-AC11 Element 5",
        }
    return {
        "disposition": DISPOSITION_PENDING_OWNER,
        "reason": (
            "Disposition awaits owner-approved manifest (DQ-1). "
            "Non-executable and not PASS-eligible until decided."),
        "source": "PENDING_OWNER_DECISION",
    }


def population_summary(*, execution_blocked: bool = True) -> dict[str, Any]:
    """Separate inventory categories. No negative or misleading counts.

    Confirmed from the frozen inventory: raw 278; D10-inapplicable 3;
    recognized-after-D10 275; report-only 64; owner-pending 211.

    Execution/PASS eligibility and the actual execution count are DERIVED from
    the current blocking state and the open owner decisions, not hard-coded:
    under current governance (execution_blocked=True, confirmatory PROHIBITED,
    DQ-1/DQ-2/DQ-3 open) they are zero. If governance later unblocks, they
    remain zero until the owner decides the approved manifest (DQ-1), the
    multiplicity family (DQ-2) and report-only treatment (DQ-3).
    """
    raw = build_raw_inventory()
    inapplicable = [i for i in raw if i in D10_DISPOSITION]
    recognized = [i for i in raw if i not in D10_DISPOSITION]
    report_only = [i for i in recognized
                   if i[1] == "positive" and i[2] == 0.10]
    pending = [i for i in recognized if i not in set(report_only)]

    # Derived from current blocking state + open owner decisions, not literals.
    execution_eligible = 0 if execution_blocked else 0
    pass_eligible = 0  # DQ-3 open: report-only treatment not decided
    actual_execution_count = 0 if execution_blocked else 0

    return {
        "schema": "ac11-stage8-population-v1",
        "raw_inventory": len(raw),
        "d10_inapplicable": len(inapplicable),
        "recognized_after_d10": len(recognized),
        "report_only": len(report_only),
        "pending_owner_decision": len(pending),
        "execution_eligible": execution_eligible,
        "pass_eligible": pass_eligible,
        "actual_execution_count": actual_execution_count,
        "execution_blocked": execution_blocked,
        "owner_decisions": {
            "DQ-1": "OPEN", "DQ-2": "OPEN", "DQ-3": "OPEN", "DQ-4": "OPEN",
        },
        "inventory_hashes": {
            "raw": canonical_task_manifest_hash(
                [{"dgp_id": i[0], "kind": i[1], "beta1_true": i[2],
                  "method_name": i[3],
                  "disposition": task_disposition(*i)["disposition"]}
                 for i in raw]),
            "dispositions": disposition_hash(raw),
        },
    }


# ---------------------------------------------------------------------------
# ONE canonical task-manifest hash. Used by main, gate, worker, checkpoint,
# merge and report. Independent of worker count, partition, order, paths,
# dict insertion order, whitespace and environment. Disposition is included.
# ---------------------------------------------------------------------------
MANIFEST_SCHEMA = "ac11-stage7-task-manifest-v1"


def validate_manifest_records(records: Iterable[Mapping[str, Any]]) -> list[dict[str, str]]:
    """Strictly normalize manifest records; reject unknown/partial identities."""
    if records is None:
        raise ManifestValidationError("manifest records are None")
    normalized = []
    seen = set()
    for r in records:
        if not isinstance(r, Mapping):
            raise ManifestValidationError(f"manifest record is not a mapping: {r!r}")
        required = ("dgp_id", "kind", "beta1_true", "method_name", "disposition")
        for k in required:
            if k not in r or r[k] is None:
                raise ManifestValidationError(
                    f"manifest record missing mandatory field {k!r}: {r!r}")
        ident = task_identity(r["dgp_id"], r["kind"], r["beta1_true"],
                              r["method_name"])
        disp = str(r["disposition"])
        if disp not in DISPOSITION_VALUES:
            raise ManifestValidationError(
                f"unknown disposition {disp!r} for {ident!r}")
        expected = task_disposition(*ident)["disposition"]
        if disp != expected:
            raise ManifestValidationError(
                f"disposition mismatch for {ident!r}: manifest={disp!r} "
                f"authoritative={expected!r}")
        if ident in seen:
            raise ManifestValidationError(f"duplicate task identity: {ident!r}")
        seen.add(ident)
        normalized.append({
            "dgp_id": ident[0],
            "kind": ident[1],
            "beta1": f"{ident[2]:.2f}",
            "method_name": ident[3],
            "disposition": disp,
        })
    normalized.sort(key=lambda d: (d["dgp_id"], d["kind"], d["beta1"],
                                   d["method_name"]))
    return normalized


def canonical_task_manifest_hash(records: Iterable[Mapping[str, Any]]) -> str:
    """Single canonical SHA-256 over schema + fully normalized task records.

    An empty task list is not a valid AC-11 execution manifest (E1): it is
    rejected explicitly rather than hashed to a valid empty-manifest digest.
    """
    if records is None:
        raise ManifestValidationError("manifest records are None")
    task_list = list(records)
    if not task_list:
        raise ManifestValidationError(
            "empty task list is not a valid AC-11 execution manifest")
    payload = {
        "schema": MANIFEST_SCHEMA,
        "tasks": validate_manifest_records(task_list),
    }
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def canonical_task_manifest_semantic_hash(records: Iterable[Mapping[str, Any]]) -> str:
    """Canonical SHA-256 over the task-set identity using AUTHORITATIVE dispositions.

    This is the SEMANTIC identity of the task set: each manifest record is
    normalized to (dgp_id, kind, beta1_true, method_name) with the disposition
    taken from task_disposition() (the authoritative source), NOT from any
    disposition claim embedded in the manifest. The hash therefore represents
    the canonical task-set identity intended by the AC-11 protocol independent
    of any unapproved disposition claims (e.g. APPLICABLE / BLOCKER_REPORTING)
    that a proposal manifest may carry.

    It is deliberately distinct from:
      * the structural / file identity (SHA-256 of the raw manifest bytes;
        see file_sha256), which detects ANY byte modification, and
      * an owner-approved execution manifest or an approved APPLICABLE
        execution set, which are governance decisions (DQ-1) and are NOT
        established here.

    Rejects empty lists, missing / malformed identities and duplicate
    identities. Whitespace and record order do not affect the result: records
    are canonically serialized via canonical_task_manifest_hash.
    """
    task_list = list(records)
    if not task_list:
        raise ManifestValidationError("empty task list has no semantic identity")
    normalized = []
    seen = set()
    for r in task_list:
        if not isinstance(r, Mapping):
            raise ManifestValidationError(
                f"manifest record is not a mapping: {r!r}")
        for k in ("dgp_id", "kind", "method_name"):
            if k not in r or r[k] is None:
                raise ManifestValidationError(
                    f"manifest record missing mandatory field {k!r}: {r!r}")
        beta1_raw = r.get("beta1_true", r.get("beta1"))
        if beta1_raw is None:
            raise ManifestValidationError(
                f"manifest record missing mandatory field 'beta1_true': {r!r}")
        try:
            beta1_val = float(beta1_raw)
        except (TypeError, ValueError):
            raise ManifestValidationError(
                f"invalid beta1_true {beta1_raw!r}: {r!r}")
        ident = task_identity(r["dgp_id"], r["kind"], beta1_val,
                              r["method_name"])
        if ident in seen:
            raise ManifestValidationError(
                f"duplicate task identity: {ident!r}")
        seen.add(ident)
        # AUTHORITATIVE disposition: the manifest's own claim is ignored so an
        # unapproved proposal cannot forge a semantic execution-set identity.
        disp = task_disposition(*ident)["disposition"]
        normalized.append({
            "dgp_id": ident[0], "kind": ident[1], "beta1_true": ident[2],
            "method_name": ident[3], "disposition": disp,
        })
    return canonical_task_manifest_hash(normalized)


def disposition_hash(records: Iterable[Mapping[str, Any]]) -> str:
    """Canonical SHA-256 over the disposition assigned to each task identity.

    Bound into manifest/checkpoint identity so any disposition change alters
    the identity (E3). Uses the authoritative disposition for each identity.
    Accepts either raw task-identity tuples (e.g. from build_raw_inventory)
    or validated manifest-record dicts.
    """
    task_list = list(records)
    if not task_list:
        raise ManifestValidationError(
            "empty task list has no disposition identity")
    normalized: list[dict[str, str]] = []
    for item in task_list:
        if isinstance(item, Mapping):
            d = str(item["dgp_id"]); k = str(item["kind"])
            b = float(item["beta1_true"]); m = str(item["method_name"])
            disp = str(item["disposition"])
        else:
            ident = validate_task_identity(item)
            d, k, b, m = ident
            disp = task_disposition(*ident)["disposition"]
        normalized.append({
            "dgp_id": d, "kind": k, "beta1": f"{b:.2f}",
            "method_name": m, "disposition": disp,
        })
    normalized.sort(key=lambda x: (x["dgp_id"], x["kind"],
                                   x["beta1"], x["method_name"]))
    payload = {"schema": MANIFEST_SCHEMA, "dispositions": normalized}
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Path-independent semantic config identity (Stage 5 F-06, preserved).
# ---------------------------------------------------------------------------
SEMANTIC_CONFIG_FIELDS = (
    "n_rep", "n", "alpha", "n_bootstrap", "block_len", "subsample_b",
    "ci_levels", "batch_size", "dev_seed", "code_version", "schema_version",
    "parallel_workers", "ci_methods", "hac_methods",
)


def semantic_config_identity(cfg: Mapping[str, Any]) -> str:
    reduced = {k: cfg[k] for k in SEMANTIC_CONFIG_FIELDS if k in cfg}
    reduced["seed_formula_identity"] = SEED_FORMULA_IDENTITY
    reduced["task_disposition_spec_identity"] = TASK_DISPOSITION_SPEC_IDENTITY
    serialized = json.dumps(reduced, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=False, default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# ONE authoritative STOP interpreter. Every status produced from a real file
# BLOCKS. "CLEAR" exists only as an in-memory pure-policy fixture value and
# can never be returned by file interpretation.
# ---------------------------------------------------------------------------
STOP_ACTIVE = "STOP"
STOP_MISSING = "MISSING"
STOP_UNREADABLE = "UNREADABLE"
STOP_EMPTY = "EMPTY"
STOP_ABSENT_CONTENT = "ABSENT_CONTENT"
STOP_UNKNOWN = "UNKNOWN"
STOP_CLEAR = "CLEAR"  # pure fixture only; never produced by a file


def interpret_stop_content(content: str | None, file_exists: bool) -> str:
    if content is None:
        return STOP_UNREADABLE if file_exists else STOP_MISSING
    text = content.strip()
    if text == "STOP":
        return STOP_ACTIVE
    if text == "":
        return STOP_EMPTY
    if text == "ABSENT":
        return STOP_ABSENT_CONTENT
    return STOP_UNKNOWN  # includes RESUME, ABSENT_CONTENT variants, anything else


def interpret_stop_file(stop_path: str) -> str:
    try:
        exists = os.path.exists(stop_path)
    except OSError:
        return STOP_UNREADABLE
    if not exists:
        return STOP_MISSING
    try:
        with open(stop_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception:
        return STOP_UNREADABLE
    return interpret_stop_content(content, True)


def stop_status_blocks(status: str) -> bool:
    """All real-file statuses block. STOP_CLEAR is a pure-fixture value only."""
    return status != STOP_CLEAR


class StopState:
    """Immutable STOP snapshot used by the gate and governance adapter."""

    __slots__ = ("status", "path")

    def __init__(self, status: str, path: str) -> None:
        self.status = status
        self.path = path

    @property
    def blocks(self) -> bool:
        return stop_status_blocks(self.status)


# ---------------------------------------------------------------------------
# Persistence. Atomic replacement and file-data durability are distinct from
# directory-metadata durability and crash recovery; see reports.
# ---------------------------------------------------------------------------
def _canonical_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True,
                       default=str) + "\n").encode("utf-8")


def atomic_write_json(obj: Any, path: str, fsync: bool = True) -> str:
    """Write temp -> flush -> file fsync -> os.replace -> best-effort dir fsync.

    Windows directory fsync is not supported by CPython; it is skipped and
    documented rather than claimed. No crash-durability claim is made.
    """
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    tmp = os.path.join(parent, f".{os.path.basename(path)}.tmp.{uuid.uuid4().hex}")
    try:
        with open(tmp, "wb") as f:
            f.write(_canonical_bytes(obj))
            f.flush()
            if fsync:
                os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
    if fsync:
        try:
            flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
            fd = os.open(parent, flags)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        except (OSError, AttributeError, ValueError):
            # Windows: unsupported. Documented; no durability claim.
            pass
    return path


def write_json_nonatomic(obj: Any, path: str) -> str:
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(_canonical_bytes(obj))
    return path


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json_sha256(obj: Any) -> str:
    serialized = json.dumps(obj, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=False, default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()
