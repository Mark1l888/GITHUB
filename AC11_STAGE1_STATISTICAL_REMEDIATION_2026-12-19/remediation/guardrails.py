"""Deterministic AC-11 Stage 1 remediation guardrails.

STATUS: CORRECTED IMPLEMENTATION CANDIDATE — NOT owner-approved, NOT
confirmatory-authorizing. This module implements safeguards that are ALREADY
MANDATED by the frozen preregistration v1.4.0-AC11 (invalid-fraction stop,
full denominator, descriptive coverage reporting) and transparent
acceptance-evaluation logic. It DOES NOT implement any new statistical method.

Hard rules observed here:
  * no RNG, no Monte Carlo, no seed consumption, no confirmatory pipeline;
  * no modification of frozen preregistration or governance state;
  * 'in band' is descriptive only and is never a statistical PASS;
  * unresolved owner decisions always evaluate to BLOCKED / OWNER DECISION REQUIRED.
"""

from __future__ import annotations

import hashlib
import math
import os
from typing import Any, Iterable, Mapping, Sequence

# Frozen preregistration v1.4.0-AC11 §8 / §9 constants (read-only transcription).
PREREG_N_REP = 10_000
PREREG_N_BOOTSTRAP = 2_000
PREREG_Z = 1.96
STOP_INVALID_FRACTION_MAX = 0.50  # §8: "Method returns NaN for >50% ... stop"
FROZEN_LEVELS = (0.90, 0.95, 0.99)

DISPOSITION_APPLICABLE = "APPLICABLE"
DISPOSITION_REPORT_ONLY = "REPORT_ONLY"
DISPOSITION_BLOCKER_REPORTING = "BLOCKER_REPORTING"
DISPOSITION_METHOD_INAPPLICABLE = "METHOD_INAPPLICABLE"
DISPOSITION_PENDING = "PENDING_OWNER_DECISION"

# Authoritative dispositions are owned by ac11_common.task_disposition(). Only
# these two categories are recognized as authoritative in the frozen candidate.
AUTHORITATIVE_NONEXECUTABLE = frozenset({
    DISPOSITION_REPORT_ONLY,
    DISPOSITION_METHOD_INAPPLICABLE,
    DISPOSITION_PENDING,
    DISPOSITION_BLOCKER_REPORTING,  # reporting-only classification, never authorizing
})


class GuardrailError(ValueError):
    """Raised when input is incomplete, inconsistent or would bypass a safeguard."""


# ---------------------------------------------------------------------------
# 1. Invalid-fraction stop (frozen preregistration §8). Missing field => BLOCK.
# ---------------------------------------------------------------------------
def enforce_invalid_fraction_stop(coverage_stats: Mapping[str, Any],
                                  threshold: float = STOP_INVALID_FRACTION_MAX) -> str:
    """Return 'OK' or 'FAILED' for the frozen >50% invalid stop condition.

    Fail-closed: any missing/non-finite invalid_fraction or invalid>total
    raises GuardrailError. This closes the V2 defect where
    quality_validate_results(stop_invalid_fraction_max=...) accepted the
    argument but never used it.
    """
    for key in ("invalid", "total", "invalid_fraction"):
        if key not in coverage_stats:
            raise GuardrailError(f"missing {key!r} — cannot evaluate stop rule")
    invalid = coverage_stats["invalid"]
    total = coverage_stats["total"]
    frac = coverage_stats["invalid_fraction"]
    if not isinstance(invalid, int) or not isinstance(total, int):
        raise GuardrailError("invalid/total must be integers")
    if total <= 0 or invalid < 0 or invalid > total:
        raise GuardrailError(f"invalid/total inconsistent: {invalid}/{total}")
    if isinstance(frac, bool) or not isinstance(frac, (int, float)) or not math.isfinite(frac):
        raise GuardrailError(f"invalid_fraction not finite: {frac!r}")
    if abs(frac - invalid / total) > 1e-12:
        raise GuardrailError("invalid_fraction inconsistent with invalid/total")
    if not isinstance(threshold, (int, float)) or not (0.0 <= threshold <= 1.0):
        raise GuardrailError(f"invalid threshold {threshold!r}")
    return "FAILED" if frac > threshold else "OK"


# ---------------------------------------------------------------------------
# 2. Exact descriptive coverage reporting (no RNG).
# ---------------------------------------------------------------------------
def clopper_pearson_interval(covered: int, total: int, conf: float = 0.95) -> tuple[float, float]:
    """Exact (conservative) Clopper-Pearson binomial confidence interval.

    Derived by inverting the binomial tail: lower = BetaInv(alpha/2; x, n-x+1),
    upper = BetaInv(1-alpha/2; x+1, n-x). Uses scipy's regularized incomplete
    beta inverse when available; raises GuardrailError otherwise (fail-closed).
    Boundary conventions: x=0 -> lower 0; x=n -> upper 1.
    """
    if not isinstance(covered, int) or not isinstance(total, int):
        raise GuardrailError("covered/total must be integers")
    if total <= 0 or not (0 <= covered <= total):
        raise GuardrailError(f"invalid covered/total: {covered}/{total}")
    if not (0.0 < conf < 1.0):
        raise GuardrailError(f"invalid conf {conf!r}")
    try:
        from scipy.stats import beta as _beta
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise GuardrailError("scipy required for exact Clopper-Pearson interval") from exc
    alpha = 1.0 - conf
    lo = 0.0 if covered == 0 else float(_beta.ppf(alpha / 2.0, covered, total - covered + 1))
    hi = 1.0 if covered == total else float(_beta.ppf(1.0 - alpha / 2.0, covered + 1, total - covered))
    return lo, hi


def acceptance_band(nominal: float, n_rep: int = PREREG_N_REP,
                    z: float = PREREG_Z) -> tuple[float, float]:
    """Frozen MC band: nominal ± z*sqrt(nominal(1-nominal)/n_rep)."""
    if not (0.0 < nominal < 1.0):
        raise GuardrailError(f"invalid nominal {nominal!r}")
    if n_rep <= 0:
        raise GuardrailError("n_rep must be positive")
    hw = z * math.sqrt(nominal * (1.0 - nominal) / n_rep)
    return nominal - hw, nominal + hw


def descriptive_coverage_report(coverage_stats: Mapping[str, Any], nominal: float,
                                n_rep: int = PREREG_N_REP,
                                conf: float = 0.95) -> dict[str, Any]:
    """Descriptive-only report. NEVER a statistical validity claim.

    invalid intervals remain non-covered in the full denominator (frozen §8).
    """
    for key in ("covered", "valid", "invalid", "total", "coverage"):
        if key not in coverage_stats:
            raise GuardrailError(f"missing {key!r}")
    cov, valid, invalid, total = (coverage_stats["covered"], coverage_stats["valid"],
                                  coverage_stats["invalid"], coverage_stats["total"])
    if not all(isinstance(v, int) for v in (cov, valid, invalid, total)):
        raise GuardrailError("counts must be integers")
    if valid + invalid != total or total != n_rep or cov > valid or cov < 0:
        raise GuardrailError(f"count identity violated: covered={cov} valid={valid} "
                             f"invalid={invalid} total={total} n_rep={n_rep}")
    observed = cov / total
    if abs(observed - float(coverage_stats["coverage"])) > 1e-12:
        raise GuardrailError("coverage field inconsistent with covered/total")
    lo, hi = acceptance_band(nominal, n_rep)
    cp_lo, cp_hi = clopper_pearson_interval(cov, total, conf)
    return {
        "covered": cov,
        "total_attempts": total,
        "valid": valid,
        "invalid": invalid,
        "invalid_fraction": invalid / total,
        "empirical_coverage": observed,
        "signed_deviation_from_nominal": observed - nominal,
        "mc_band": [lo, hi],
        "in_band_descriptive": bool(lo <= observed <= hi),
        "clopper_pearson_ci": [cp_lo, cp_hi],
        "invalid_fraction_stop": enforce_invalid_fraction_stop(coverage_stats),
        "claim_status": "DESCRIPTIVE_ONLY — NOT statistical validity",
    }


# ---------------------------------------------------------------------------
# 3. Family / series acceptance evaluation (exact frozen predicates).
# ---------------------------------------------------------------------------
def evaluate_cell(per_level_reports: Mapping[str, Mapping[str, Any]]) -> bool:
    """W = AND over required levels of descriptive in-band flags.

    Input keys must cover exactly FROZEN_LEVELS; missing level => False
    (fail-closed, never a PASS on incomplete records).
    """
    expected = {f"{int(l*100)}%" for l in FROZEN_LEVELS}
    if set(per_level_reports) != expected:
        return False
    return all(bool(per_level_reports[k].get("in_band_descriptive")) for k in expected)


def evaluate_family(cell_witnesses: Mapping[Any, bool], eligible: Iterable[Any]) -> bool:
    """G_f = OR over eligible j of W_j. Empty eligible => False."""
    elig = list(eligible)
    if not elig:
        return False
    return any(bool(cell_witnesses.get(j, False)) for j in elig)


def evaluate_series(family_results: Mapping[str, bool]) -> bool:
    """Series result = AND over required families HAC/bootstrap/wild-bootstrap."""
    required = ("HAC", "bootstrap", "wild-bootstrap")
    return all(bool(family_results.get(f, False)) for f in required)


def evaluate_series_pair(series_a: Mapping[str, bool], series_b: Mapping[str, bool],
                         interpretation: str | None,
                         witness_a: Mapping[str, Iterable[Any]] | None = None,
                         witness_b: Mapping[str, Iterable[Any]] | None = None) -> dict[str, Any]:
    """Cross-series result under one of two valid logical interpretations.

    interpretation == 'same_witness': the SAME passing (dgp,method) witness must
        exist in each family in both series -> intersection of witness sets.
        Requires explicit passing-witness sets per family in witness_a/witness_b;
        without them the result is BLOCKED (never a silent boolean pass-through).
    interpretation == 'independent_witness': each series independently has at
        least one passing witness in each family -> AND of the two series results.
    Any other value (including None) => BLOCKED / OWNER DECISION REQUIRED.
    """
    blocked = {
        "status": "BLOCKED / OWNER DECISION REQUIRED",
        "same_witness_predicate": None,
        "independent_witness_predicate": None,
        "statistical_signoff": "NOT GRANTED — owner decision required",
    }
    if interpretation not in ("same_witness", "independent_witness"):
        return dict(blocked, reason="Cross-series witness interpretation is not "
                    "owner-approved by frozen preregistration v1.4.0-AC11.")
    required = ("HAC", "bootstrap", "wild-bootstrap")
    a = evaluate_series(series_a)
    b = evaluate_series(series_b)
    if interpretation == "independent_witness":
        return {
            "status": "EVALUATED (descriptive witnesses only)",
            "interpretation": interpretation,
            "result": bool(a and b),
            "predicate": "(∀f: P_Af≠∅) ∧ (∀f: P_Bf≠∅)",
            "statistical_signoff": "NOT GRANTED — descriptive band cannot establish validity",
        }
    # same_witness: require actual witness identity sets for every family.
    if witness_a is None or witness_b is None:
        return dict(blocked, reason="same_witness requires explicit passing-witness "
                    "sets per family for both series; none supplied.")
    if any(f not in witness_a or f not in witness_b for f in required):
        return dict(blocked, reason="same_witness: missing family in witness sets.")
    intersections = {f: set(witness_a[f]) & set(witness_b[f]) for f in required}
    result = a and b and all(len(v) > 0 for v in intersections.values())
    return {
        "status": "EVALUATED (descriptive witnesses only)",
        "interpretation": interpretation,
        "result": bool(result),
        "predicate": "∀f: P_Af ∩ P_Bf ≠ ∅",
        "intersections": {f: sorted(v) for f, v in intersections.items()},
        "statistical_signoff": "NOT GRANTED — descriptive band cannot establish validity",
    }


# ---------------------------------------------------------------------------
# 4. Disposition / execution fail-closed checks.
# ---------------------------------------------------------------------------
def assert_no_pending_executable(records: Iterable[Mapping[str, Any]]) -> None:
    """Raise if any proposed APPLICABLE/BLOCKER_REPORTING record is treated as executable.

    Authoritative dispositions come from ac11_common.task_disposition(); a
    manifest's own 'disposition' claim is never authority to compute or PASS.
    """
    for r in records:
        proposed = str(r.get("disposition", ""))
        if proposed in (DISPOSITION_BLOCKER_REPORTING, DISPOSITION_PENDING,
                        DISPOSITION_REPORT_ONLY, DISPOSITION_METHOD_INAPPLICABLE):
            # These may be recorded, but an execution flag must never be set.
            if r.get("executable") is True or r.get("pass_counted") is True:
                raise GuardrailError(f"non-authorizing disposition made executable: {r!r}")
        if proposed == DISPOSITION_APPLICABLE:
            # APPLICABLE in a proposal is NOT approval; authority must be supplied
            # explicitly and separately by an owner decision record.
            if r.get("executable") is True and not r.get("owner_decision_ref"):
                raise GuardrailError(f"proposed APPLICABLE made executable without owner authority: {r!r}")


def verify_source_manifest_consistency(candidate_manifest: Mapping[str, Any],
                                       runtime_pin: Mapping[str, Any],
                                       module_paths: Mapping[str, str],
                                       runtime_modules: Iterable[str]) -> dict[str, Any]:
    """Check runtime provenance without importing or executing candidate modules.

    Guarantees: every loadable module is pinned in the full source manifest;
    every pin matches actual bytes; the runtime pin manifest covers EXACTLY the
    modules the frozen verifier checks (no extra/unused pins, no missing pins).
    """
    def modname(key):
        return key[:-3] if str(key).endswith(".py") else str(key)

    expected_files = set(module_paths)
    expected_names = {modname(k) for k in expected_files}
    runtime_expected = {modname(k) for k in runtime_modules}
    if not runtime_expected.issubset(expected_names):
        raise GuardrailError(f"runtime modules not in module_paths: {runtime_expected - expected_names}")
    cand_sources = {modname(k) for k in candidate_manifest.get("source_files", [])}
    cand_hashes = {modname(k): v for k, v in candidate_manifest.get("source_hashes", {}).items()}
    if cand_sources != expected_names:
        raise GuardrailError(f"source_files != actual modules: {cand_sources ^ expected_names}")
    if set(cand_hashes) != expected_names:
        raise GuardrailError(f"source_hashes keys mismatch: {set(cand_hashes) ^ expected_names}")
    runtime_keys = {modname(k) for k in runtime_pin if k not in ("_manifest_hash", "schema")}
    if runtime_keys != runtime_expected:
        raise GuardrailError(
            f"runtime pins != runtime modules: extra={runtime_keys - runtime_expected}, "
            f"missing={runtime_expected - runtime_keys}")
    for file_key, path in module_paths.items():
        name = modname(file_key)
        with open(path, "rb") as f:
            actual = hashlib.sha256(f.read()).hexdigest()
        if str(cand_hashes[name]).lower() != actual.lower():
            raise GuardrailError(f"candidate pin mismatch for {name}: {cand_hashes[name]} vs {actual}")
        if name in runtime_expected and str(runtime_pin[name]).lower() != actual.lower():
            raise GuardrailError(f"runtime pin mismatch for {name}: {runtime_pin[name]} vs {actual}")
    return {"modules_checked": len(expected_names), "all_pins_match": True,
            "runtime_modules_checked": len(runtime_expected),
            "no_extra_pins": True, "no_missing_pins": True}
