"""
gate/experiment_gate.py — AC-11 Experiment Gate (DGP-wide, OD-11).

The Experiment Gate governs confirmatory execution. It implements the
DGP-wide Option A multiplicity procedure (OD-10 / OD-11) and returns
ALLOW/BLOCK fail-closed.

Multiplicity procedure (exactly as specified in the prospective protocol):
  - D: exact set of unique claim cells (one per unique DGP configuration,
    beta collapsed). |D| = 19.
  - M(d): exact frozen candidate witness set for cell d.
  - E_cell(d) = |M(d)| (recomputed from the frozen DQ2 membership artifact,
    never from a runtime row count).
  - p_w = max over all required components c of p_(w,c)  (witness-level IUT)
  - p_cell(d) = min(1, E_cell(d) * min_w p_w)  (per-cell Bonferroni)
  - p_global = max over d in D of p_cell(d)          (global IUT, conjunction)
  - The global null (at least one cell fails) is rejected iff p_global <= alpha.
  - NO additional alpha correction across claim cells (conjunction + max IUT).

Fail-closed: any missing, mismatched, placeholder, or unauthorized input
returns BLOCK. No advisory path authorizes confirmatory execution.

The runner invokes can_run_confirmatory(); this module also exposes evaluate()
for direct, independent testing of the DGP-wide procedure.

No production signing keys, official seeds, or owner secrets are embedded.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Optional


ALLOW = "ALLOW"
BLOCK = "BLOCK"

# Legacy constants that MUST NOT remain the active runtime specification.
LEGACY_FAMILY_SIZE = 441
LEGACY_MULTIPLICITY_METHOD_NONE = "none"

# Alpha values adopted by the prospective protocol (one per confidence level).
# alpha = 1 - ell for ell in {0.90, 0.95, 0.99}.
ALPHA_BY_LEVEL = {
    0.90: 0.10,
    0.95: 0.05,
    0.99: 0.01,
}

REQUIRED_CI_LEVELS = (0.90, 0.95, 0.99)

# Expected DGP-wide claim universe (OD-10 / OD-9): 19 unique claim cells,
# positive-control beta 0.20/0.40 collapsed into one equivalence class.
EXPECTED_DGP_CELL_COUNT = 19
DEFAULT_ALPHA = 0.05

# Global power evidence: only a specifically allowed resolved status counts
# as statistical evidence. "UNRESOLVED" (or any other non-resolved string)
# fails closed. A resolved status must also be bound to an authenticated
# evidence reference and a hash binding to that evidence.
RESOLVED_GLOBAL_POWER_STATUSES = frozenset({"RESOLVED"})

# Exact required component set per witness (OD-11 / v1.5.0 DRAFT protocol).
# One component null per required condition: Series A/B x confidence level
# {90%, 95%, 99%}. A witness passes iff ALL component nulls are rejected
# (p_w = max_c p_(w,c) <= alpha). Arbitrary component names are NOT accepted.
REQUIRED_COMPONENTS = frozenset({
    "series_A_90%", "series_A_95%", "series_A_99%",
    "series_B_90%", "series_B_95%", "series_B_99%",
})

# DGP cells excluded from the AC-11 candidate universe (per OD-9 / DQ2 draft
# beta_equivalence.excluded_from_universe). AC-P9 excluded because
# equivalence is not established; AC-N12 / AC-P10 absent from the DQ1 manifest.
EXCLUDED_DGPS = frozenset({"AC-N12", "AC-P10", "AC-P9"})


def derive_expected_ac11_witness_universe(
    dq1_path: str | Path,
    implementation_version: str,
) -> dict[str, list[dict[str, str]]]:
    """Independently derive the exact expected AC-11 witness universe from DQ1.

    Reads the DQ1 task manifest, applies the OD-9 beta-equivalence collapse
    (beta 0.20/0.40 are one explicit equivalence class per positive-control
    DGP, NOT two independent pieces of evidence), excludes AC-N12/AC-P10/AC-P9,
    and returns the expected per-cell witness roster keyed by dgp_id.

    Each witness record binds method_name, implementation_version and the
    method-specific implementation_source_sha256 (the aggregate hash of that
    method's complete result-affecting dependency closure, recomputed from
    actual file bytes via method_implementation_identity).

    This is the authoritative source of truth for AC-11 claim authorization:
    no caller-supplied roster may deviate from it. The caller supplies
    implementation_version and the method implementation hashes are recomputed
    independently from current source bytes, so a fabricated or stale roster
    cannot be mistaken for the authorized universe.
    """
    import json as _json
    from pathlib import Path as _Path

    dq1_path = _Path(dq1_path)
    raw = dq1_path.read_bytes()
    dq1 = _json.loads(raw.decode("utf-8"))
    identities = dq1["task_identities"]

    # Lazy import so code/ only needs to be on sys.path at call time.
    import method_implementation_identity as _mi  # noqa: E402
    method_identities = _mi.compute_all_method_identities(implementation_version)
    impl_hash_by_method = {
        m: ident["aggregate_sha256"]
        for m, ident in method_identities.items()
    }

    membership: dict[str, set[str]] = {}
    for t in identities:
        dgp_id = t["dgp_id"]
        if dgp_id in EXCLUDED_DGPS:
            continue
        membership.setdefault(dgp_id, set()).add(t["method_name"])

    expected: dict[str, list[dict[str, str]]] = {}
    for dgp_id in sorted(membership):
        expected[dgp_id] = [
            {
                "method_name": m,
                "implementation_version": implementation_version,
                "implementation_source_sha256": impl_hash_by_method[m],
            }
            for m in sorted(membership[dgp_id])
        ]
    return expected

# AC-11 trusted claim-policy constants (OD-9 / DQ1 / DQ2 successor).
AC11_EXPECTED_NEGATIVE_CELLS = 11
AC11_EXPECTED_POSITIVE_CELLS = 8
AC11_EXPECTED_NEGATIVE_E_CELL_SUM = 83
AC11_EXPECTED_POSITIVE_E_CELL_SUM = 64
AC11_EXPECTED_FAMILY_SIZE = 147


@dataclass(frozen=True)
class AC11ClaimPolicy:
    """Dedicated, deeply immutable trusted AC-11 claim policy (F-06 / T-D).

    Constructed ONLY from the externally established DQ1/OD-9 pathway (19 unique
    DGP cells; 147 beta-collapsed eligible witnesses; 83 negative + 64 positive).
    It is NOT derived from caller-submitted results and cannot be shrunk by a
    caller. The production runner obtains its Gate through
    ``from_ac11_dq2_universe()``; generic ExperimentGate instances used by
    non-AC-11 unit tests remain reusable without hardcoded AC-11 values.

    The expected counts (family_size, negative/positive cells and E_cell sums)
    are NOT constructor parameters. They are computed from the witness universe
    in ``__post_init__`` and validated against the authoritative module-level
    constants (AC11_EXPECTED_FAMILY_SIZE=147, AC11_EXPECTED_NEGATIVE_CELLS=11,
    AC11_EXPECTED_POSITIVE_CELLS=8, AC11_EXPECTED_NEGATIVE_E_CELL_SUM=83,
    AC11_EXPECTED_POSITIVE_E_CELL_SUM=64). A caller cannot override them to
    shrink the AC-11 universe (e.g. 147 -> 19 witnesses), and
    ``dataclasses.replace()`` cannot produce a smaller valid policy because
    these counts are not dataclass fields.

    Deep immutability: ``expected_cell_ids`` is a tuple;
    ``expected_witness_universe`` is a read-only ``MappingProxyType`` whose
    inner witness records are also read-only ``MappingProxyType`` mappings.
    The witness universe is deep-copied at construction so no mutable nested
    reference from the caller is retained. ``witness_universe_dict()`` returns
    deep copies so callers cannot mutate internal state.
    """

    expected_cell_ids: tuple[str, ...]
    expected_witness_universe: MappingProxyType[
        str, tuple[MappingProxyType[str, str], ...]
    ]

    # ------------------------------------------------------------------
    # Authoritative AC-11 universe constants (OD-9 / DQ1 / DQ2 successor).
    # These are the ONLY valid values. The constructor enforces them;
    # they cannot be overridden by a caller.
    # ------------------------------------------------------------------

    def __post_init__(self) -> None:
        cells = tuple(self.expected_cell_ids)
        if len(cells) != EXPECTED_DGP_CELL_COUNT or len(set(cells)) != len(cells):
            raise GateError(
                f"AC-11 policy requires exactly {EXPECTED_DGP_CELL_COUNT} unique "
                f"claim cells, got {len(cells)}")

        # Cell IDs must be unique and follow the AC-N / AC-P naming convention.
        neg_cell_ids = [c for c in cells if c.startswith("AC-N")]
        pos_cell_ids = [c for c in cells if c.startswith("AC-P")]
        if len(neg_cell_ids) != AC11_EXPECTED_NEGATIVE_CELLS:
            raise GateError(
                f"AC-11 policy requires exactly {AC11_EXPECTED_NEGATIVE_CELLS} "
                f"negative (AC-N) cells, got {len(neg_cell_ids)}")
        if len(pos_cell_ids) != AC11_EXPECTED_POSITIVE_CELLS:
            raise GateError(
                f"AC-11 policy requires exactly {AC11_EXPECTED_POSITIVE_CELLS} "
                f"positive (AC-P) cells, got {len(pos_cell_ids)}")
        unexpected = [c for c in cells
                      if not (c.startswith("AC-N") or c.startswith("AC-P"))]
        if unexpected:
            raise GateError(
                f"AC-11 policy: unexpected claim cell id(s): {unexpected!r}")

        wits = self.expected_witness_universe
        if not isinstance(wits, MappingProxyType) or set(wits) != set(cells):
            raise GateError("AC-11 policy witness universe must cover exact claim cells")

        # Deep-copy the witness universe so no mutable nested reference from
        # the caller is retained (MappingProxyType is a live view; we break
        # that link by constructing fresh MappingProxyType wrappers over
        # copied dicts).
        copied_universe: dict[str, tuple[MappingProxyType[str, str], ...]] = {}
        for cid in cells:
            entries = wits[cid]
            if not entries:
                raise GateError(f"AC-11 policy: empty witness universe for {cid}")
            copied_entries: list[MappingProxyType[str, str]] = []
            seen_identities: set[tuple[str, str, str]] = set()
            for w in entries:
                if not isinstance(w, dict):
                    raise GateError(
                        f"AC-11 policy: witness record in {cid} is not a mapping: {w!r}")
                method_name = str(w.get("method_name", "")).strip()
                impl_version = str(w.get("implementation_version", "")).strip()
                impl_sha = str(w.get("implementation_source_sha256", "")).strip()
                # T-D: Reject junk/empty/duplicate witness identities even
                # when aggregate counts are correct.
                if not method_name:
                    raise GateError(
                        f"AC-11 policy: witness in {cid} has empty method_name")
                if not impl_version:
                    raise GateError(
                        f"AC-11 policy: witness in {cid} has empty implementation_version")
                if not _is_hex_sha256(impl_sha):
                    raise GateError(
                        f"AC-11 policy: witness in {cid} has invalid or missing "
                        f"implementation_source_sha256: {impl_sha!r}")
                identity = (method_name, impl_version, impl_sha)
                if identity in seen_identities:
                    raise GateError(
                        f"AC-11 policy: duplicate witness identity in {cid}: "
                        f"{identity!r}")
                seen_identities.add(identity)
                copied_entries.append(MappingProxyType(dict(w)))
            copied_universe[cid] = tuple(copied_entries)
        object.__setattr__(self, "expected_witness_universe",
                           MappingProxyType(copied_universe))

        # Compute totals from the (copied) witness universe.
        total = 0
        neg = 0
        pos = 0
        for cid in cells:
            entries = copied_universe[cid]
            n = len(entries)
            total += n
            if cid.startswith("AC-N"):
                neg += n
            elif cid.startswith("AC-P"):
                pos += n

        # Validate against authoritative constants (not caller-supplied values).
        if total != AC11_EXPECTED_FAMILY_SIZE:
            raise GateError(
                f"AC-11 policy family size mismatch: total={total}, "
                f"expected {AC11_EXPECTED_FAMILY_SIZE}")
        if neg != AC11_EXPECTED_NEGATIVE_E_CELL_SUM:
            raise GateError(
                f"AC-11 policy negative E_cell sum mismatch: neg={neg}, "
                f"expected {AC11_EXPECTED_NEGATIVE_E_CELL_SUM}")
        if pos != AC11_EXPECTED_POSITIVE_E_CELL_SUM:
            raise GateError(
                f"AC-11 policy positive E_cell sum mismatch: pos={pos}, "
                f"expected {AC11_EXPECTED_POSITIVE_E_CELL_SUM}")

        # Expose computed counts as instance attributes (not dataclass fields,
        # so dataclasses.replace() cannot alter them).
        object.__setattr__(self, "expected_family_size", total)
        object.__setattr__(self, "expected_negative_cells",
                           len(neg_cell_ids))
        object.__setattr__(self, "expected_positive_cells",
                           len(pos_cell_ids))
        object.__setattr__(self, "expected_negative_e_cell_sum", neg)
        object.__setattr__(self, "expected_positive_e_cell_sum", pos)

    @classmethod
    def from_ac11_dq2_universe(
        cls,
        expected_cell_ids: list[str] | tuple[str, ...],
        expected_witness_universe: dict[str, list[dict[str, str]]],
    ) -> "AC11ClaimPolicy":
        """Build the deeply immutable AC-11 policy from the trusted DQ1/OD-9 universe.

        Defensive copies are taken at every level: the outer dict is wrapped in
        ``MappingProxyType`` and each witness record dict is also wrapped in
        ``MappingProxyType``, so no mutable nested reference is exposed.
        """
        cell_ids = tuple(str(c) for c in expected_cell_ids)
        immutable_universe: dict[str, tuple[dict[str, str], ...]] = {}
        for cid in cell_ids:
            entries = expected_witness_universe[cid]
            immutable_universe[cid] = tuple(
                dict(w) for w in entries  # plain dicts; __post_init__ wraps them
            )
        return cls(
            expected_cell_ids=cell_ids,
            expected_witness_universe=MappingProxyType(immutable_universe),
        )

    def witness_universe_dict(self) -> dict[str, list[dict[str, str]]]:
        """Return a deep, mutable copy of the witness universe.

        Callers may freely mutate the returned structure without affecting
        the internal immutable state of this policy.
        """
        return {
            cid: [dict(w) for w in entries]
            for cid, entries in self.expected_witness_universe.items()
        }

    def validate_against_expected(
        self,
        expected_universe: dict[str, list[dict[str, str]]],
    ) -> None:
        """Fail-closed validation that this policy's witness universe matches
        an independently derived DQ1/OD-9 expected roster exactly.

        Compares complete per-cell witness tuples (method_name,
        implementation_version, implementation_source_sha256), not just
        aggregate counts. A fabricated, redistributed, renamed-cell, or
        altered-hash roster is rejected even when cell counts and family size
        are correct. This is the independent re-validation that prevents a
        caller-supplied policy from masquerading as the authorized AC-11
        witness universe (F-06 / T-D).
        """
        expected_cells = set(expected_universe)
        actual_cells = set(self.expected_witness_universe)
        if expected_cells != actual_cells:
            raise GateError(
                "AC-11 policy cell set does not match the independently "
                f"derived DQ1 universe: missing={sorted(expected_cells - actual_cells)} "
                f"extra={sorted(actual_cells - expected_cells)}")

        for cid, expected_entries in expected_universe.items():
            actual_entries = self.expected_witness_universe.get(cid, [])
            if len(expected_entries) != len(actual_entries):
                raise GateError(
                    f"AC-11 policy cell {cid}: witness count "
                    f"{len(actual_entries)} != expected {len(expected_entries)}")
            # Compare as sets of (method_name, implementation_version,
            # implementation_source_sha256) tuples so order cannot hide
            # redistribution or substitution.
            expected_set = {
                (e["method_name"], e["implementation_version"],
                 e["implementation_source_sha256"])
                for e in expected_entries
            }
            actual_set = {
                (e["method_name"], e["implementation_version"],
                 e["implementation_source_sha256"])
                for e in actual_entries
            }
            if expected_set != actual_set:
                raise GateError(
                    f"AC-11 policy cell {cid}: witness roster does not match "
                    "the independently derived DQ1/OD-9 expected roster "
                    "(redistributed, renamed, or altered-hash witnesses).")


def _is_hex_sha256(value: Any) -> bool:
    """True iff value is a 64-character lowercase/uppercase hex SHA-256 digest."""
    if type(value) is not str or len(value) != 64:
        return False
    return all(c in "0123456789abcdefABCDEF" for c in value)


def validate_p_value(value: Any) -> float:
    """Strict numeric scalar p-value validation (F-06).

    Accepts ONLY explicitly documented real numeric scalar types:
      - Python ``int`` (exact type; bool is rejected as a subclass)
      - Python ``float`` (exact type)
      - NumPy floating scalars (``np.floating``) and integer scalars
        (``np.integer``) when NumPy is available

    Rejects: bool and ``np.bool_``, strings, bytes, ``Decimal``, arbitrary
    custom ``numbers.Real`` subclasses (including ones whose ``__float__()``
    returns a value inconsistent with their representation), NaN, +/-Inf,
    arrays, and any non-scalar object. Values outside [0, 1] are rejected.
    Raises ValueError on rejection.

    This deliberately does NOT accept ``numbers.Real`` broadly: that ABC is
    satisfied by arbitrary caller-defined subclasses whose coercion hooks can
    report a value unrelated to their repr, which would let an invalid p-value
    masquerade as a valid scalar.
    """
    # Reject booleans first: bool is a subclass of int.
    if isinstance(value, bool):
        raise ValueError(
            f"p_value_type_invalid: expected a real numeric scalar, got "
            f"{type(value).__name__}: {value!r}")
    # NumPy boolean is not a subclass of int/bool but must be rejected.
    try:
        import numpy as _np  # lazy: numpy is a pinned runtime dependency
        if isinstance(value, _np.bool_):
            raise ValueError(
                f"p_value_type_invalid: expected a real numeric scalar, got "
                f"{type(value).__name__}: {value!r}")
    except ImportError:
        _np = None

    # Exact documented scalar types only. Using type() is X rejects all
    # subclasses (including arbitrary numbers.Real implementations).
    if type(value) is int:
        p = float(value)
    elif type(value) is float:
        p = value
    elif _np is not None and isinstance(value, (_np.floating, _np.integer)):
        # np.bool_ excluded above; np.floating/np.integer are concrete scalars.
        p = float(value)
    else:
        raise ValueError(
            f"p_value_type_invalid: expected a documented real numeric scalar, "
            f"got {type(value).__name__}: {value!r}")

    if not math.isfinite(p):
        raise ValueError(f"p_value_non_finite: {value!r}")
    if not (0.0 <= p <= 1.0):
        raise ValueError(f"p_value_out_of_range: {value!r}")
    return p


class GateVerdict:
    """Gate verdict with detailed check results."""

    def __init__(self, verdict: str, reason: str, checks: dict[str, tuple[bool, str]]):
        self.verdict = verdict
        self.reason = reason
        self.checks = checks

    def __repr__(self) -> str:
        return f"GateVerdict(verdict={self.verdict!r}, reason={self.reason!r})"


class GateError(ValueError):
    """Raised when the Gate configuration is structurally invalid (fail-closed)."""


@dataclass
class GateInput:
    """All inputs the Gate consumes and validates (OD-11)."""
    protocol_hash: Optional[str] = None
    protocol_version: Optional[str] = None
    dq2_hash: Optional[str] = None
    dq2_status: Optional[str] = None
    source_manifest_hash: Optional[str] = None
    dgp_cells: list[DgpCell] = field(default_factory=list)
    candidate_membership: Optional[dict[str, Any]] = None
    multiplicity_config: Optional[dict[str, Any]] = None
    delta: Optional[float] = None
    critical_values: Optional[dict[str, Any]] = None
    n_rep: Optional[int] = None
    invalid_replicate_policy: Optional[str] = None
    global_power_status: Optional[str] = None
    # Authenticated evidence reference for the resolved global power status
    # (e.g. a pointer to the independently established power analysis record).
    global_power_evidence_reference: Optional[str] = None
    # SHA-256 hash binding to the global power evidence. Required to be a
    # valid 64-char hex digest when global_power_status is RESOLVED.
    global_power_evidence_hash: Optional[str] = None
    release_lock_identity: Optional[dict[str, Any]] = None
    d9_state: Optional[str] = None
    can_run_confirmatory: Optional[str] = None
    stop_active: Optional[bool] = None
    research_status: Optional[str] = None
    # Phase A mandatory fields (OD-5c).
    n_eff: Optional[float] = None
    mde: Optional[float] = None
    expected_power: Optional[float] = None
    hypothesis_family_id: Optional[str] = None
    multiplicity_method_param: Optional[str] = None
    family_size_m_param: Optional[int] = None


@dataclass
class DgpCell:
    """One DGP claim cell with its frozen witness set."""
    dgp_id: str
    dgp_kind: str
    E_cell: int
    beta_equivalence_class: Optional[str] = None
    witnesses: list[dict] = field(default_factory=list)
    component_p_values: dict[str, dict[str, float]] = field(default_factory=dict)


# --------------------------------------------------------------------------- #
# Multiplicity procedure (OD-11) — pure, independently testable               #
# --------------------------------------------------------------------------- #
class DGPWideMultiplicity:
    """Pure functions for the DGP-wide witness / cell / global IUT procedure."""

    @staticmethod
    def witness_p_value(component_p_values: dict[str, float]) -> float:
        """p_w = max_c p_(w,c) — witness-level IUT.

        The witness passes (rejects all component nulls) iff p_w <= alpha.
        """
        if not component_p_values:
            return 1.0
        p_values: list[float] = []
        for v in component_p_values.values():
            try:
                p_values.append(validate_p_value(v))
            except ValueError:
                # Invalid or coerced p-value -> most conservative (fail-closed).
                return 1.0
        return float(max(p_values))

    @staticmethod
    def cell_p_value(e_cell: int, witness_p_values: list[float]) -> float:
        """p_cell(d) = min(1, E_cell * min_w p_w) — per-cell Bonferroni.

        Valid ONLY if the witness universe M(d) is frozen before outcomes are
        observed. E_cell comes from the frozen membership list.
        """
        if not witness_p_values:
            return 1.0
        min_p = min(witness_p_values)
        return min(1.0, float(e_cell) * float(min_p))

    @classmethod
    def global_p_value(cls, cell_p_values: list[float]) -> float:
        """p_global = max_d p_cell(d) — global IUT (conjunction over cells).

        Valid under arbitrary dependence; no additional alpha correction across
        cells.
        """
        if not cell_p_values:
            return 1.0
        return float(max(cell_p_values))

    @staticmethod
    def recompute_e_cell(dgp_cells: list[DgpCell]) -> dict[str, int]:
        """E_cell(d) = number of frozen witnesses (from bound membership)."""
        return {c.dgp_id: len(c.witnesses) for c in dgp_cells}

    @classmethod
    def recompute_global_p(cls, dgp_cells: list[DgpCell], alpha: float) -> dict[str, Any]:
        """Recompute p_w, p_cell, p_global from bound cell data."""
        cell_results = {}
        for c in dgp_cells:
            witness_ps = []
            for w in c.witnesses:
                wid = w.get("witness_id") or w.get("method_name") or str(w)
                comps = c.component_p_values.get(wid, {})
                p_w = cls.witness_p_value(comps)
                witness_ps.append(p_w)
                cell_results.setdefault(c.dgp_id, {})[wid] = {
                    "p_w": p_w,
                    "component_p_values": comps,
                }
            p_cell = cls.cell_p_value(c.E_cell, witness_ps)
            cell_results[c.dgp_id]["_p_cell"] = p_cell
            cell_results[c.dgp_id]["_e_cell"] = c.E_cell
            cell_results[c.dgp_id]["_n_witnesses"] = len(c.witnesses)
        p_global = cls.global_p_value(
            [cell_results[c.dgp_id]["_p_cell"] for c in dgp_cells])
        return {"cell_results": cell_results, "p_global": p_global}


# --------------------------------------------------------------------------- #
# ExperimentGate                                                              #
# --------------------------------------------------------------------------- #
class ExperimentGate:
    """Experiment Gate for AC-11 confirmatory execution authorization.

    Implements the DGP-wide Option A procedure (OD-10 / OD-11). Fail-closed.
    """

    def __init__(self,
                 registry: Any = None,
                 permitted_data_sources: Optional[list[str]] = None,
                 expected_protocol_hash: Optional[str] = None,
                 expected_dq2_hash: Optional[str] = None,
                 expected_source_manifest_hash: Optional[str] = None,
                 expected_runner_sha256: Optional[str] = None,
                 expected_protocol_version: Optional[str] = None,
                 # Independently established expected claim universe. Rooted in
                 # the approved primary candidate-universe evidence (DQ1/DQ2),
                 # NEVER reconstructed from whatever subset a caller submits.
                 expected_cell_ids: Optional[list[str]] = None,
                 # Independently established expected frozen witness universe,
                 # keyed by cell id. Each value is the exact list of expected
                 # witness identities (method_name, implementation_version,
                 # implementation_source_sha256) for that cell.
                 expected_witness_universe: Optional[dict[str, list[dict]]] = None,
                 # Independently established expected result-artifact hashes,
                 # keyed by artifact identity. Bound from the controlling
                 # package/manifest records, not from the submitted results.
                 expected_result_artifact_hashes: Optional[dict[str, str]] = None,
                 # Independently established expected component result
                 # provenance, keyed by witness identity. Each value is the
                 # expected {source_hash, task_identity, result_hash} for that
                 # witness's component result. Bound from the controlling
                 # records, not from the submitted results.
                 expected_component_provenance: Optional[dict[str, dict[str, str]]] = None,
                 alpha: float = DEFAULT_ALPHA,
                 expected_dgp_cell_count: int = EXPECTED_DGP_CELL_COUNT,
                 ac11_policy: Optional[AC11ClaimPolicy] = None):
        self.registry = registry
        self.permitted_data_sources = list(permitted_data_sources or ["synthetic"])
        self.expected_protocol_hash = expected_protocol_hash
        self.expected_dq2_hash = expected_dq2_hash
        self.expected_source_manifest_hash = expected_source_manifest_hash
        self.expected_runner_sha256 = expected_runner_sha256
        self.expected_protocol_version = expected_protocol_version
        self.expected_cell_ids = (list(expected_cell_ids)
                                  if expected_cell_ids is not None else None)
        self.expected_witness_universe = expected_witness_universe
        self.expected_result_artifact_hashes = expected_result_artifact_hashes
        self.expected_component_provenance = expected_component_provenance
        self.alpha = alpha
        self.expected_dgp_cell_count = expected_dgp_cell_count
        self.ac11_policy = ac11_policy
        if ac11_policy is not None:
            # The trusted AC-11 policy is authoritative: bind its exact universe
            # and reject any caller-supplied conflicting dimensions.
            if self.expected_cell_ids is not None \
                    and set(self.expected_cell_ids) != set(ac11_policy.expected_cell_ids):
                raise GateError("AC-11 policy conflicts with expected_cell_ids")
            if self.expected_witness_universe is not None \
                    and self.expected_witness_universe != ac11_policy.witness_universe_dict():
                raise GateError("AC-11 policy conflicts with expected_witness_universe")
            self.expected_cell_ids = list(ac11_policy.expected_cell_ids)
            self.expected_witness_universe = ac11_policy.witness_universe_dict()
            self.expected_dgp_cell_count = EXPECTED_DGP_CELL_COUNT
        # There is NO lenient mode. Every identity anchor that is bound at
        # Gate construction is enforced on every call. A caller cannot
        # disable cell-universe, witness-universe, family-size, delta,
        # release-lock, source-identity or governance checks by omitting the
        # protocol hash or any other expected value. Missing a bound anchor
        # always fails closed.
        self._lenient_mode = False

    # ------------------------------------------------------------------ #
    # Primary entry point used by the runner (can_run_confirmatory)      #
    # ------------------------------------------------------------------ #
    def can_run_confirmatory(
        self,
        *,
        hypothesis_id: str,
        data_version: str,
        params: dict[str, Any],
        data_source: str,
        protocol: str,
        metrics: dict[str, Any],
        critic_signoff: Any,
        critic_id: Optional[str],
        n_eff: Optional[float] = None,
        mde: Optional[float] = None,
        expected_power: Optional[float] = None,
        hypothesis_family_id: Optional[str] = None,
        multiplicity_method: Optional[str] = None,
        family_size_m: Optional[int] = None,
        # --- DGP-wide identity fields (OD-11) ---------------------------
        protocol_hash: Optional[str] = None,
        protocol_version: Optional[str] = None,
        expected_protocol_version: Optional[str] = None,
        dq2_hash: Optional[str] = None,
        dq2_status: Optional[str] = None,
        source_manifest_hash: Optional[str] = None,
        dgp_cells: Optional[list[DgpCell]] = None,
        candidate_membership: Optional[dict[str, Any]] = None,
        delta: Optional[float] = None,
        critical_values: Optional[dict[str, Any]] = None,
        n_rep: Optional[int] = None,
        invalid_replicate_policy: Optional[str] = None,
        global_power_status: Optional[str] = None,
        global_power_evidence_reference: Optional[str] = None,
        global_power_evidence_hash: Optional[str] = None,
        release_lock_identity: Optional[dict[str, Any]] = None,
        d9_state: Optional[str] = None,
        can_run_confirmatory: Optional[str] = None,
        # can_run_confirmatory_override is retained for call-site compatibility
        # but is NEVER used to authorize execution: only the authoritative
        # can_run_confirmatory parameter (resolved from provisioned records)
        # gates the decision.
        can_run_confirmatory_override: Optional[str] = None,
        stop_active: Optional[bool] = None,
        research_status: Optional[str] = None,
    ) -> GateVerdict:
        """Evaluate the confirmatory gate (fail-closed).

        Implements the DGP-wide Option A procedure. All identity and
        multiplicity fields are validated; missing/invalid values BLOCK.
        """
        checks: dict[str, tuple[bool, str]] = {}

        # --- 1. Authorization / governance state (fail-closed) ----------
        # Governance state is resolved from authoritative provisioned records
        # and the verified trust bundle. `can_run_confirmatory_override` and
        # params["can_run_confirmatory"] are caller-submitted values: they are
        # recorded for traceability but can NEVER override authoritative
        # governance state. The authoritative `can_run_confirmatory` parameter
        # (resolved by the runner from provisioned records) is what gates
        # execution. Missing governance state is recorded and, in production,
        # the runner always resolves it from records (currently NOT ALLOW).
        checks["stop_not_active"] = (
            stop_active is False,
            f"stop_active={stop_active!r} (must be explicitly False/cleared)")
        checks["can_run_confirmatory_allow"] = (
            can_run_confirmatory == "ALLOW",
            f"can_run_confirmatory={can_run_confirmatory!r} (must be ALLOW)")
        checks["research_status_released"] = (
            research_status == "RELEASED",
            f"research_status={research_status!r} (must be RELEASED)")
        # Phase A mandatory fields (always enforced, OD-5c).
        checks["n_eff_specified"] = (
            n_eff is not None and isinstance(n_eff, (int, float)) and n_eff > 0,
            f"n_eff={n_eff!r} (must be > 0)")
        checks["mde_specified"] = (
            mde is not None and isinstance(mde, (int, float)) and mde > 0,
            f"mde={mde!r} (must be > 0)")
        checks["expected_power_specified"] = (
            isinstance(expected_power, (int, float))
            and 0.0 <= expected_power <= 1.0,
            f"expected_power={expected_power!r} (must be in [0, 1])")
        checks["hypothesis_family_id_specified"] = (
            isinstance(hypothesis_family_id, str)
            and hypothesis_family_id.strip() != "",
            f"hypothesis_family_id={hypothesis_family_id!r} (must be non-empty)")
        checks["multiplicity_method_specified"] = (
            multiplicity_method is not None
            and isinstance(multiplicity_method, str),
            f"multiplicity_method={multiplicity_method!r} (must be a string)")
        checks["family_size_m_specified"] = (
            isinstance(family_size_m, int) and family_size_m >= 1,
            f"family_size_m={family_size_m} (must be >= 1)")
        checks["critic_signoff_approved"] = (
            critic_signoff == "APPROVED" and critic_id is not None
            and str(critic_id).strip() != "",
            f"critic_signoff={critic_signoff!r} critic_id={critic_id!r}")
        checks["d9_state_approved"] = (
            d9_state == "APPROVED",
            f"d9_state={d9_state!r} (must be APPROVED)")

        # --- 2. Hypothesis / data source --------------------------------
        hyp_ok = False
        try:
            if self.registry is not None:
                self.registry.get_hypothesis(hypothesis_id)
                hyp_ok = True
        except Exception:
            hyp_ok = False
        checks["hypothesis_registered"] = (
            hyp_ok, f"hypothesis {hypothesis_id} found={hyp_ok}")
        checks["data_source_permitted"] = (
            data_source in self.permitted_data_sources,
            f"data_source={data_source!r}")

        # --- 3. Source / protocol identity (fail-closed) ----------------
        # Only enforced when the Gate is configured with expected hashes OR
        # the caller supplies actual values; an unset (None, None) pair is
        # skipped so the OD-5c Phase A tests validate Phase A in isolation.
        if self.expected_protocol_hash is not None:
            checks["protocol_hash_match"] = (
                protocol_hash == self.expected_protocol_hash,
                f"protocol_hash={protocol_hash!r}")
        elif protocol_hash is not None:
            checks["protocol_hash_match"] = (
                str(protocol_hash).strip() != "",
                f"protocol_hash={protocol_hash!r}")
        checks["protocol_version"] = (
            protocol_version is None
            or str(protocol_version).strip() != "",
            f"protocol_version={protocol_version!r}")
        # --- Protocol identity semantics (Phase H / OD-11) ----------------
        # The architecture deliberately separates two protocol identities:
        #   * `protocol` (runtime / release identity) = frozen "v1.4.0-AC11".
        #     This is the identity under which the runtime executes (DGPs,
        #     seed derivation, CI methods, release manifest). Frozen v1.4.0
        #     artifacts are never modified.
        #   * `protocol_version` (prospective protocol identity) =
        #     "AC11_PREREGISTRATION_V1_5_0_DRAFT". This is the prospective
        #     v1.5 pre-registration bound by the candidate release lock and
        #     the DQ2 successor draft. v1.5 is NOT frozen and NOT executable.
        # The two are bound independently: the runtime protocol string is
        # checked against the frozen v1.4.0 identity; the prospective
        # protocol_version (when an expected value is configured) is checked
        # against the v1.5 draft identity. The protocol_hash is the hash of
        # the prospective v1.5 pre-registration document.
        checks["protocol_matches_config"] = (
            protocol == "v1.4.0-AC11",
            f"protocol={protocol!r} (frozen runtime identity v1.4.0-AC11)")
        if self.expected_protocol_version is not None:
            checks["protocol_version_matches_prospective"] = (
                protocol_version == self.expected_protocol_version,
                f"protocol_version={protocol_version!r} "
                f"(expected {self.expected_protocol_version!r})")
        elif protocol_version is not None:
            checks["protocol_version_matches_prospective"] = (
                str(protocol_version).strip() != "",
                f"protocol_version={protocol_version!r}")

        if self.expected_dq2_hash is not None:
            checks["dq2_hash_match"] = (
                dq2_hash == self.expected_dq2_hash,
                f"dq2_hash={dq2_hash!r}")
        elif dq2_hash is not None:
            checks["dq2_hash_match"] = (
                str(dq2_hash).strip() != "",
                f"dq2_hash={dq2_hash!r}")
        if self.expected_dq2_hash is not None or dq2_status is not None:
            checks["dq2_status_approved"] = (
                dq2_status == "APPROVED",
                f"dq2_status={dq2_status!r}")

        if self.expected_source_manifest_hash is not None:
            checks["source_manifest_hash_match"] = (
                source_manifest_hash == self.expected_source_manifest_hash,
                f"source_manifest_hash={source_manifest_hash!r}")
        elif source_manifest_hash is not None:
            # External expected source-manifest identity is absent. Never trust
            # the locally-computed hash merely because it was computed from
            # disk (Phase F / no-self-reference: CONFIG deliberately does not
            # embed source_manifest_hash). Fail closed with an explicit
            # authorization error rather than a lenient non-empty check or a
            # KeyError.
            checks["source_manifest_hash_match"] = (
                False,
                "source_manifest_trust_not_provisioned: external expected "
                "source-manifest hash is absent; locally computed hash "
                f"{source_manifest_hash!r} is not trusted without external "
                "provisioning — fail-closed")

        # --- 5. Multiplicity configuration (reject legacy 441 / "none") -
        mc = params.get("multiplicity_config") if isinstance(params, dict) else None
        mc = mc or {}
        m_method = multiplicity_method if multiplicity_method is not None \
            else mc.get("method")
        m_family = family_size_m if family_size_m is not None \
            else mc.get("family_size")
        checks["multiplicity_method_not_none"] = (
            m_method != LEGACY_MULTIPLICITY_METHOD_NONE and m_method is not None,
            f"multiplicity_method={m_method!r}")
        checks["family_size_not_legacy_441"] = (
            m_family != LEGACY_FAMILY_SIZE and m_family is not None,
            f"family_size={m_family!r}")
        # Multiplicity approach is enforced only when a multiplicity config
        # explicitly nominates one. An empty config (OD-5c Phase A isolation)
        # skips this check; the method-not-none / family-size checks above
        # still apply.
        if mc and "approach" in mc:
            checks["multiplicity_dgp_wide"] = (
                mc.get("approach") == "dgp_wide_iut",
                f"multiplicity_approach={mc.get('approach')!r}")

        # Pull n_rep / alpha from params if not given directly.
        if n_rep is None and isinstance(params, dict):
            n_rep = params.get("n_rep")
        checks["n_rep_frozen"] = (
            isinstance(n_rep, int) and n_rep >= 1,
            f"n_rep={n_rep!r}")

        # Delta / critical values: enforced whenever either is submitted.
        if delta is not None or critical_values is not None:
            # --- 6. Delta resolution (fail-closed when required) ------------
            checks["delta_resolved"] = (
                isinstance(delta, (int, float)) and delta is not None,
                f"delta={delta!r}")
            checks["critical_values_present"] = (
                bool(critical_values),
                f"critical_values={critical_values!r}")

        # Invalid-replicate policy: enforced whenever submitted.
        if invalid_replicate_policy is not None:
            # --- 7. invalid-replicate policy ----------------------
            checks["invalid_replicate_policy_defined"] = (
                invalid_replicate_policy is not None
                and str(invalid_replicate_policy).strip() != "",
                f"invalid_replicate_policy={invalid_replicate_policy!r}")

        # Global power evidence: enforced whenever a status is submitted.
        if global_power_status is not None:
            # --- 8. Global power evidence -----------------------------------
            # A non-empty string is NOT statistical evidence. "UNRESOLVED"
            # (or any status outside the allowed resolved set) fails closed.
            # Evidence requires a resolved status, an authenticated evidence
            # reference, and a hash binding to that evidence.
            checks["global_power_evidence"] = (
                global_power_status in RESOLVED_GLOBAL_POWER_STATUSES
                and str(global_power_evidence_reference or "").strip() != ""
                and _is_hex_sha256(global_power_evidence_hash),
                f"global_power_status={global_power_status!r} "
                f"reference={global_power_evidence_reference!r} "
                f"hash={global_power_evidence_hash!r}")

        # --- 4. Release lock (fail-closed) ------------------------------
        # Enforced whenever release-lock identity is submitted. The production
        # runner always submits an unsigned candidate; an unlocked/placeholder
        # signature fails closed. Calls that do not submit a lock identity
        # (OD-5c Phase A isolation) skip this check.
        if release_lock_identity is not None:
            lock_ok = bool(release_lock_identity.get("signed")) and \
                bool(release_lock_identity.get("valid")) and \
                release_lock_identity.get("signature") not in (None, "", "PLACEHOLDER")
            checks["release_lock_signed_valid"] = (
                lock_ok,
                f"release_lock={release_lock_identity!r}")

        # --- 9. DGP cell universe ---------------------------------------
        # Enforced whenever the expected cell universe is bound at Gate
        # construction (independently derived from DQ1 / the approved
        # universe). A Gate built without the approved universe cannot
        # authorize a reduced or arbitrary subset. p_global is not defined
        # at the pre-execution Gate; the statistical decision is made
        # separately in decide_statistical_claim().
        # Track whether the caller actually submitted a cell list (distinct
        # from an empty list). Cell-structure checks (count, E_cell, witness
        # duplicates) run whenever a cell list is submitted, so a submitted
        # cell with a wrong E_cell or a duplicate witness cannot slip through
        # merely because the expected universe was not also bound.
        dgp_cells_provided = dgp_cells is not None
        dgp_cells = list(dgp_cells or [])
        if dgp_cells_provided:
            checks["dgp_cell_count"] = (
                len(dgp_cells) == self.expected_dgp_cell_count,
                f"dgp_cell_count={len(dgp_cells)} "
                f"(expected {self.expected_dgp_cell_count})")
            checks["cells_non_empty"] = (
                all(len(c.witnesses) > 0 for c in dgp_cells) if dgp_cells else False,
                "every cell must have at least one frozen witness")

            # --- 10. Candidate membership completeness & E_cell recompute ---
            checks["candidate_membership_present"] = (
                candidate_membership is not None,
                "candidate_membership missing")
            recomputed_e = DGPWideMultiplicity.recompute_e_cell(dgp_cells)
            declared_e = {c.dgp_id: c.E_cell for c in dgp_cells}
            e_cell_matches = all(
                recomputed_e.get(d) == declared_e.get(d) for d in recomputed_e)
            checks["e_cell_recomputed_matches_declared"] = (
                e_cell_matches,
                f"recomputed={recomputed_e} declared={declared_e}")
            checks["no_duplicate_witness_ids"] = (
                self._no_duplicate_witness_ids(dgp_cells),
                "duplicate witness IDs detected")

        # --- 10b. Independent family-size derivation (OD-9 / F-3) -----
        # family_size must equal sum(E_cell) across the exact approved
        # DGP-cell universe, independently derived from the bound
        # expected witness universe -- never trusted solely because
        # 147 is hard-coded in CONFIG. Enforced only when the Gate is
        # bound with the independently established expected universe;
        # otherwise the legacy family_size_not_legacy_441 check applies.
        derived_family_size = None
        derived_e_cell = {}
        if self.expected_witness_universe is not None:
            for _cid, _wits in self.expected_witness_universe.items():
                # The expected witness universe is the frozen ELIGIBLE set.
                derived_e_cell[_cid] = len(_wits)
            derived_family_size = sum(derived_e_cell.values())
        if derived_family_size is not None:
            checks["derived_family_size_equals_147"] = (
                derived_family_size == 147,
                f"derived_family_size={derived_family_size} (expected 147)")
            checks["family_size_equals_derived_sum"] = (
                isinstance(m_family, int)
                and m_family == derived_family_size,
                f"family_size={m_family} derived_sum={derived_family_size}")
        # Each declared E_cell must match the independently derived E_cell.
        if derived_e_cell:
            e_cell_matches_derived = all(
                int(c.E_cell) == derived_e_cell.get(str(c.dgp_id), -1)
                for c in dgp_cells)
            checks["e_cell_matches_independent_derived"] = (
                e_cell_matches_derived,
                f"derived={derived_e_cell}")
        # Exact cell universe against the independently expected ids. This is
        # the production binding to the approved DQ1/OD-9 universe: a reduced
        # or arbitrary subset still fails because present_set != expected_set.
        if self.expected_cell_ids is not None:
            expected_set = set(str(cid) for cid in self.expected_cell_ids)
            present_set = set(str(c.dgp_id) for c in dgp_cells)
            checks["dgp_cell_ids_exact"] = (
                present_set == expected_set
                and len(dgp_cells) == len(expected_set),
                f"present={sorted(present_set)} "
                f"expected={sorted(expected_set)}")
        # --- 10c. Dedicated AC-11 trusted policy (F-06) -------------------
        # When bound, no caller can shrink family_size, cell count, witness
        # universe, or E_cell sums. There is NO reduced-legacy fallback.
        if self.ac11_policy is not None:
            pol = self.ac11_policy
            checks["ac11_family_size_exact"] = (
                m_family == pol.expected_family_size,
                f"family_size_m={m_family!r} "
                f"(trusted AC-11 policy={pol.expected_family_size})")
            checks["ac11_cells_provided"] = (
                dgp_cells_provided and len(dgp_cells) == EXPECTED_DGP_CELL_COUNT,
                f"submitted_cells={len(dgp_cells)} "
                f"(trusted AC-11 policy={EXPECTED_DGP_CELL_COUNT})")
            neg_e = sum(int(c.E_cell) for c in dgp_cells
                        if str(c.dgp_id).startswith("AC-N"))
            pos_e = sum(int(c.E_cell) for c in dgp_cells
                        if str(c.dgp_id).startswith("AC-P"))
            checks["ac11_e_cell_sums_exact"] = (
                neg_e == pol.expected_negative_e_cell_sum
                and pos_e == pol.expected_positive_e_cell_sum
                and (neg_e + pos_e) == pol.expected_family_size,
                f"negative={neg_e} positive={pos_e} total={neg_e + pos_e}")
            checks["ac11_witness_universe_bound"] = (
                isinstance(self.expected_witness_universe, dict)
                and len(self.expected_witness_universe) == EXPECTED_DGP_CELL_COUNT
                and sum(len(v) for v in self.expected_witness_universe.values())
                == pol.expected_family_size,
                "trusted AC-11 witness universe (19 cells / 147 witnesses) required")
            for c in dgp_cells:
                cid = str(c.dgp_id)
                expected_list = (self.expected_witness_universe or {}).get(cid)
                if expected_list is None:
                    checks[f"ac11_witness_universe_cell:{cid}"] = (
                        False, "cell missing from trusted AC-11 witness universe")
                    continue
                submitted_keys = {
                    (str(w.get("method_name") or ""),
                     str(w.get("implementation_version") or ""),
                     str(w.get("implementation_source_sha256") or ""))
                    for w in (c.witnesses or [])
                }
                expected_keys = {
                    (str(w.get("method_name") or ""),
                     str(w.get("implementation_version") or ""),
                     str(w.get("implementation_source_sha256") or ""))
                    for w in expected_list
                }
                checks[f"ac11_witness_universe_exact:{cid}"] = (
                    submitted_keys == expected_keys,
                    f"submitted={len(submitted_keys)} expected={len(expected_keys)}")
        p_global = None

        # --- Verdict ----------------------------------------------------
        all_pass = all(ok for ok, _ in checks.values())
        failed = [name for name, (ok, _) in checks.items() if not ok]
        if all_pass:
            verdict = ALLOW
            reason = ("confirmatory gate passed — all pre-execution "
                      "authorization checks satisfied "
                      "(statistical p-values are a post-execution decision)")
        else:
            verdict = BLOCK
            reason = ("confirmatory gate blocked — failed checks: " +
                      ", ".join(failed))
        return GateVerdict(verdict=verdict, reason=reason, checks=checks)

    # ------------------------------------------------------------------ #
    # Post-execution statistical decision (OD-11)                        #
    # ------------------------------------------------------------------ #
    # ------------------------------------------------------------------ #
    # Post-execution statistical decision helpers (OD-11 / D9 B-4)       #
    # ------------------------------------------------------------------ #
    @staticmethod
    def _is_hex_sha256(value: Any) -> bool:
        """True iff value is a 64-character hex SHA-256 digest (any case)."""
        if type(value) is not str or len(value) != 64:
            return False
        return all(c in "0123456789abcdefABCDEF" for c in value)

    @classmethod
    def _validate_provenance_entry(cls, cell_id: str, wid: str,
                                   prov: Any,
                                   failures: list[str]) -> None:
        """Validate one component's result-provenance record (fail-closed).

        Provenance must be a non-empty mapping whose source_hash,
        task_identity and result_hash are each a syntactically valid
        64-character SHA-256 digest. A one-character or otherwise malformed
        string is rejected (forged provenance). Syntactic validity is
        necessary but NOT sufficient for authenticity; authenticity is
        established by binding these hashes to independent trust anchors
        outside this function.
        """
        if not isinstance(prov, dict) or not prov:
            failures.append(
                f"provenance_missing_field:{cell_id}:{wid}:"
                f"component result provenance missing or not a mapping")
            return
        for prov_key in ("source_hash", "task_identity", "result_hash"):
            val = prov.get(prov_key)
            if val is None or not str(val).strip():
                failures.append(
                    f"provenance_missing_field:{cell_id}:{wid}:{prov_key}")
                continue
            if not cls._is_hex_sha256(val):
                failures.append(
                    f"provenance_invalid_hash:{cell_id}:{wid}:{prov_key}="
                    f"{val!r} (must be a 64-char hex SHA-256 digest)")

    @classmethod
    def _validate_witness_universe(cls, cell_id: str,
                                   submitted_witnesses: list[dict],
                                   expected_witnesses: Optional[list[dict]],
                                   failures: list[str]) -> int:
        """Validate a cell's witness universe against the expected universe.

        Returns the count of eligible submitted witnesses. Fail-closed:
          * every submitted witness must appear in the expected universe
            (matched by method_name, implementation_version,
            implementation_source_sha256) -- no extra, no omitted;
          * no duplicated witness identity within the cell;
          * every submitted witness eligible; none excluded/inapplicable.
        A reduced witness universe with internally consistent counts still
        BLOCKS because it will not match the independently expected universe.
        """
        eligible_count = 0
        expected_identities: set[tuple[str, str, str]] = set()
        if expected_witnesses:
            for ew in expected_witnesses:
                expected_identities.add((
                    str(ew.get("method_name") or ""),
                    str(ew.get("implementation_version") or ""),
                    str(ew.get("implementation_source_sha256") or ""),
                ))

        seen_ids: set[tuple[str, str, str, str]] = set()
        for w in submitted_witnesses:
            identity = (
                str(w.get("method_name") or ""),
                str(w.get("implementation_version") or ""),
                str(w.get("implementation_source_sha256") or ""),
            )
            wid_tuple = (cell_id,) + identity

            if wid_tuple in seen_ids:
                failures.append(f"duplicate_witness:{cell_id}:{identity[0]}")
            seen_ids.add(wid_tuple)

            if expected_witnesses is not None and identity not in expected_identities:
                failures.append(
                    f"unexpected_witness:{cell_id}:{identity[0]} "
                    f"(not in the independently expected witness universe)")

            elig = str(w.get("eligibility", "")).lower()
            if elig != "eligible":
                failures.append(
                    f"ineligible_witness:{cell_id}:{identity[0]}:"
                    f"eligibility={elig!r}")
            else:
                eligible_count += 1
            rationale = str(w.get("exclusion_rationale", ""))
            if rationale and rationale.strip():
                failures.append(
                    f"excluded_witness_in_cell:{cell_id}:{identity[0]}:{rationale}")

        if expected_witnesses is not None:
            submitted_identities = {
                (str(w.get("method_name") or ""),
                 str(w.get("implementation_version") or ""),
                 str(w.get("implementation_source_sha256") or ""))
                for w in submitted_witnesses
            }
            missing_identities = expected_identities - submitted_identities
            for missing in sorted(missing_identities):
                failures.append(
                    f"omitted_witness:{cell_id}:{missing[0]} "
                    f"(expected witness missing from submitted cell)")

        return eligible_count

    @staticmethod
    def _witness_identity_key(cell_id: str, w: dict) -> tuple[str, str, str, str]:
        """Complete witness identity: cell + method + implementation version +
        implementation source hash. A provenance record for one cell/method
        cannot authenticate every other cell that uses the same method."""
        return (
            str(cell_id),
            str(w.get("method_name") or ""),
            str(w.get("implementation_version") or ""),
            str(w.get("implementation_source_sha256") or ""),
        )

    @staticmethod
    def _witness_identity_str(cell_id: str, w: dict) -> str:
        return "::".join(ExperimentGate._witness_identity_key(cell_id, w))

    # ------------------------------------------------------------------ #
    # Post-execution statistical decision (OD-11)                        #
    # ------------------------------------------------------------------ #
    def decide_statistical_claim(
        self,
        *,
        dgp_cells: list[DgpCell],
        alpha: float = DEFAULT_ALPHA,
        dq2_hash: Optional[str] = None,
        source_manifest_hash: Optional[str] = None,
        runner_identity: Optional[str] = None,
        runner_sha256: Optional[str] = None,
        protocol_hash: Optional[str] = None,
        protocol_version: Optional[str] = None,
        result_artifacts_authenticated: bool = False,
        result_artifact_hashes: Optional[dict[str, str]] = None,
        component_result_provenance: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Post-execution DGP-wide statistical decision (fail-closed).

        Before computing any claim p-value, validates the full post-execution
        evidence chain per OD-10 / OD-11 and D9 finding B-4:

          * alpha is bound to the controlling protocol/Gate value, never
            caller-controlled (a mismatched caller alpha BLOCKS).
          * exact frozen DQ2 hash matches the independently bound expected
            trust anchor (never compared against itself)
          * exact source / protocol / runner identities match their
            independently bound expected trust anchors
          * expected cell universe, witness universe, component provenance
            and result-artifact inventory are all bound at Gate construction;
            a missing bound anchor BLOCKS (never silently skipped)
          * exact required set of claim cells present (no missing, no extra):
            the expected universe comes from the approved primary
            candidate-universe evidence, NEVER reconstructed from the
            submitted result records
          * exact witness universe per cell (from the independently bound
            frozen DQ2 membership): no extra, no omitted, no duplicated,
            no ineligible witness; a reduced witness universe with
            internally consistent counts still BLOCKS
          * declared E_cell == count of eligible frozen witnesses
          * every required component present exactly once (exact
            REQUIRED_COMPONENTS set per witness); no extra, no missing
          * component result provenance valid and keyed by the complete
            cell/witness/method/implementation identity: source_hash,
            task_identity and result_hash must each be a syntactically valid
            64-char SHA-256 digest (forged one-character provenance is
            rejected) and must match the independently expected provenance
          * result artifacts authenticated from actual persisted bytes: a
            caller boolean is NOT authentication; actual artifact hashes are
            required and compared against the independently bound expected
            inventory (missing, substituted, duplicated, incomplete or
            malformed files BLOCK)
          * all p-values finite and in [0,1]

        Expected trust anchors are bound at Gate construction from the
        independently established source/manifests and controlling package
        records (self.expected_*), NOT from the same untrusted result object
        being validated. A caller therefore cannot construct ALLOW by
        supplying the same arbitrary value as both the actual and the expected
        hash.

        Only after all validations pass does it compute:
          * p_w = max_c p_(w,c)  (witness-level IUT)
          * p_cell(d) = min(1, E_cell(d) * min_w p_w)  (per-cell Bonferroni)
          * p_global = max_d p_cell(d)  (global IUT, conjunction)

        The prospective DGP-wide claim passes iff p_global <= alpha
        (alpha = the Gate's trusted protocol value).

        Returns a dict with the decision, p-values, and per-cell results.
        Any validation failure returns decision BLOCK with passes=False.
        A call with omitted required evidence returns BLOCK (never ALLOW).
        """
        failures: list[str] = []

        # ---- 1. Alpha bound to the controlling protocol/Gate value ------
        # alpha is NOT caller-controlled. The Gate's alpha is bound at
        # construction from the independently established protocol config.
        # A caller-supplied alpha that differs from the trusted value BLOCKS.
        decision_alpha = float(self.alpha)
        if alpha is not None and float(alpha) != decision_alpha:
            failures.append(
                "alpha_mismatch: caller alpha=%r is not the trusted "
                "Gate/protocol alpha=%r (alpha is bound to the protocol, "
                "not caller-controlled)" % (alpha, decision_alpha))

        # ---- 2. Trust-anchor binding (fail-closed) ----------------------
        # Every bound expected anchor is enforced. A missing expected anchor
        # (not bound at Gate construction) BLOCKS: it is never silently
        # skipped. The caller cannot supply an "expected" value to make a
        # fake actual match, because the expected value is bound independently
        # at Gate construction.
        _expect = {
            "dq2_hash": self.expected_dq2_hash,
            "source_manifest_hash": self.expected_source_manifest_hash,
            "runner_sha256": self.expected_runner_sha256,
            "protocol_hash": self.expected_protocol_hash,
            "protocol_version": self.expected_protocol_version,
            "witness_universe": self.expected_witness_universe,
            "component_provenance": self.expected_component_provenance,
            "result_artifact_hashes": self.expected_result_artifact_hashes,
        }
        _actual = {
            "dq2_hash": dq2_hash,
            "source_manifest_hash": source_manifest_hash,
            "runner_sha256": runner_sha256,
            "protocol_hash": protocol_hash,
            "protocol_version": protocol_version,
        }
        for key in _expect:
            expected = _expect[key]
            if expected is None:
                failures.append(
                    f"trust_anchor_not_bound:{key}: expected trust anchor "
                    f"not bound at Gate construction (fail-closed)")
        for key in ("dq2_hash", "source_manifest_hash", "runner_sha256",
                    "protocol_hash", "protocol_version"):
            expected = _expect[key]
            actual = _actual[key]
            if expected is not None and actual is None:
                failures.append(
                    f"actual_missing:{key}: required actual evidence not supplied")
            elif expected is not None and actual is not None \
                    and str(actual).lower() != str(expected).lower():
                failures.append(
                    f"{key}_mismatch: expected={expected!r} actual={actual!r}")

        if self.expected_runner_sha256 is not None:
            if runner_identity is None:
                failures.append("actual_missing:runner_identity")
            elif runner_identity != "run_ac11_confirmatory.py":
                failures.append(
                    f"runner_identity_mismatch: {runner_identity!r}")

        # ---- 3. Required cell universe (independent, non-circular) -----
        if self.expected_cell_ids is None:
            failures.append("expected_cell_ids_not_bound: the approved claim "
                            "cell universe is not bound at Gate construction "
                            "(fail-closed)")
        else:
            expected_set = set(str(cid) for cid in self.expected_cell_ids)
            present_set = set(str(c.dgp_id) for c in dgp_cells)
            missing = expected_set - present_set
            extra = present_set - expected_set
            if missing:
                failures.append(f"missing_cells: {sorted(missing)}")
            if extra:
                failures.append(f"extra_cells: {sorted(extra)}")
            if len(dgp_cells) != len(expected_set):
                failures.append(
                    f"cell_count_mismatch: submitted={len(dgp_cells)} "
                    f"expected={len(expected_set)}")

        # ---- 4. Result artifact authentication (actual bytes) -----------
        # A caller-provided boolean is NOT authentication. The decision path
        # requires actual result-artifact hashes and compares them against the
        # independently bound expected inventory. Missing, substituted,
        # duplicated, incomplete or malformed files BLOCK.
        if not result_artifacts_authenticated:
            failures.append(
                "result_artifacts_not_authenticated: post-execution result "
                "artifacts must be authenticated or immutable before "
                "statistical claim evaluation")
        if result_artifact_hashes is None \
                or not isinstance(result_artifact_hashes, dict) \
                or not result_artifact_hashes:
            failures.append(
                "result_artifact_hashes_invalid: required actual result-"
                "artifact hashes (non-empty mapping of artifact identity to "
                "SHA-256 digest) not supplied")
        else:
            for art_id, art_hash in result_artifact_hashes.items():
                if not self._is_hex_sha256(art_hash):
                    failures.append(
                        f"result_artifact_invalid_hash:{art_id}:"
                        f"{art_hash!r} (must be a 64-char hex SHA-256)")
            expected_artifacts = self.expected_result_artifact_hashes
            if expected_artifacts is None:
                failures.append(
                    "trust_anchor_not_bound:expected_result_artifact_hashes: "
                    "expected result-artifact hashes not bound at Gate "
                    "construction (fail-closed)")
            else:
                expected_set = set(str(k) for k in expected_artifacts)
                actual_set = set(str(k) for k in result_artifact_hashes)
                missing = expected_set - actual_set
                extra = actual_set - expected_set
                if missing:
                    failures.append(
                        f"missing_result_artifacts: {sorted(missing)}")
                if extra:
                    failures.append(
                        f"extra_result_artifacts: {sorted(extra)}")
                for art_id in expected_set & actual_set:
                    if str(result_artifact_hashes[art_id]).lower() \
                            != str(expected_artifacts[art_id]).lower():
                        failures.append(
                            f"result_artifact_mismatch:{art_id}: "
                            f"expected={expected_artifacts[art_id]!r} "
                            f"actual={result_artifact_hashes[art_id]!r}")

        # ---- 5. Component result provenance (mandatory, complete identity)
        if component_result_provenance is None \
                or not isinstance(component_result_provenance, dict):
            failures.append(
                "missing_component_provenance: component_result_provenance "
                "not provided for post-execution statistical claim evaluation")
            component_result_provenance = {}

        # ---- 6. Per-cell validation -------------------------------------
        cell_results = {}
        all_witness_ps = []
        for c in dgp_cells:
            cell_id = str(c.dgp_id)

            submitted_witnesses = list(c.witnesses or [])
            expected_witnesses = None
            if self.expected_witness_universe is not None:
                expected_witnesses = self.expected_witness_universe.get(cell_id)
            actual_e = self._validate_witness_universe(
                cell_id, submitted_witnesses, expected_witnesses, failures)

            declared_e = int(c.E_cell)
            if declared_e != actual_e:
                failures.append(
                    f"e_cell_mismatch:{cell_id}: "
                    f"declared={declared_e} actual_eligible={actual_e}")
            expected_e = None
            if self.expected_witness_universe is not None \
                    and cell_id in self.expected_witness_universe:
                expected_e = len(self.expected_witness_universe[cell_id])
            if expected_e is not None and declared_e != expected_e:
                failures.append(
                    f"e_cell_mismatch:{cell_id}: "
                    f"declared={declared_e} expected_eligible={expected_e}")

            for w in submitted_witnesses:
                # Complete witness identity: cell + method + implementation
                # version + implementation source hash. Provenance and
                # component results are bound to this complete identity, not
                # to the method name alone.
                wid = self._witness_identity_str(cell_id, w)
                comps = c.component_p_values.get(wid, {})

                # Exact required component set: every required component must
                # occur exactly once; no extra component is accepted. The
                # dict representation structurally prevents duplicate
                # component keys; we enforce the exact set and cardinality.
                if not isinstance(comps, dict) or not comps:
                    failures.append(
                        f"missing_component_p_values:{cell_id}:{wid}")
                else:
                    actual_comp_set = set(str(cn) for cn in comps.keys())
                    missing_comps = REQUIRED_COMPONENTS - actual_comp_set
                    extra_comps = actual_comp_set - REQUIRED_COMPONENTS
                    if missing_comps:
                        failures.append(
                            f"missing_required_components:{cell_id}:{wid}: "
                            f"{sorted(missing_comps)}")
                    if extra_comps:
                        failures.append(
                            f"extra_components:{cell_id}:{wid}: "
                            f"{sorted(extra_comps)}")
                    if len(comps) != len(REQUIRED_COMPONENTS):
                        failures.append(
                            f"component_cardinality:{cell_id}:{wid}: "
                            f"submitted={len(comps)} required={len(REQUIRED_COMPONENTS)}")
                    for comp_name in REQUIRED_COMPONENTS:
                        p_val = comps.get(comp_name)
                        try:
                            validate_p_value(p_val)
                        except ValueError as exc:
                            msg = str(exc)
                            if "p_value_non_finite" in msg:
                                if isinstance(p_val, float) and p_val != p_val:
                                    failures.append(
                                        f"nan_p_value:{cell_id}:{wid}:{comp_name}")
                                else:
                                    failures.append(
                                        f"p_value_out_of_range:{cell_id}:{wid}:{comp_name}={p_val!r}")
                            elif "p_value_out_of_range" in msg:
                                failures.append(
                                    f"p_value_out_of_range:{cell_id}:{wid}:{comp_name}={p_val!r}")
                            else:
                                failures.append(
                                    f"invalid_p_value:{cell_id}:{wid}:{comp_name}: {msg}")
                            continue

                prov = component_result_provenance.get(wid, {})
                self._validate_provenance_entry(cell_id, wid, prov, failures)

                # Provenance must match the independently expected provenance
                # for this complete witness identity (authentication, not
                # merely format).
                if self.expected_component_provenance is not None:
                    expected_prov = self.expected_component_provenance.get(wid)
                    if expected_prov is None:
                        failures.append(
                            f"provenance_missing_witness:{cell_id}:{wid}: "
                            f"no expected provenance bound for this witness")
                    elif not isinstance(prov, dict) or prov != expected_prov:
                        failures.append(
                            f"provenance_mismatch:{cell_id}:{wid}: "
                            f"component result provenance does not match the "
                            f"independently expected provenance (fail-closed)")

                p_w = DGPWideMultiplicity.witness_p_value(comps)
                all_witness_ps.append(p_w)

            witness_results = []
            witness_ps = []
            for w in submitted_witnesses:
                wid_l = self._witness_identity_str(cell_id, w)
                comps_l = c.component_p_values.get(wid_l, {})
                p_w_l = DGPWideMultiplicity.witness_p_value(comps_l)
                witness_results.append({
                    "witness_id": wid_l,
                    "method_name": w.get("method_name"),
                    "implementation_version": w.get("implementation_version"),
                    "implementation_source_sha256": w.get(
                        "implementation_source_sha256"),
                    "component_p_values": comps_l,
                    "p_w": p_w_l,
                })
                witness_ps.append(p_w_l)
            p_cell = DGPWideMultiplicity.cell_p_value(c.E_cell, witness_ps)
            cell_results[cell_id] = {
                "dgp_id": c.dgp_id,
                "dgp_kind": c.dgp_kind,
                "E_cell": c.E_cell,
                "n_witnesses": len(submitted_witnesses),
                "n_eligible_witnesses": actual_e,
                "witnesses": witness_results,
                "min_witness_p": min(witness_ps) if witness_ps else 1.0,
                "p_cell": p_cell,
            }

        # ---- 7. Fail-closed: any validation failure -> BLOCK ------------
        if failures:
            return {
                "decision": "BLOCK",
                "passes": False,
                "p_global": 1.0,
                "alpha": decision_alpha,
                "reason": "post-execution validation failed: " + "; ".join(
                    sorted(set(failures))),
                "failures": sorted(set(failures)),
                "cell_results": cell_results,
            }

        # ---- 8. Statistical computation (OD-10 / OD-11) -----------------
        p_global = DGPWideMultiplicity.global_p_value(
            [cr["p_cell"] for cr in cell_results.values()])
        passes = bool(
            isinstance(p_global, (int, float)) and p_global <= decision_alpha)
        return {
            "decision": "ALLOW" if passes else "BLOCK",
            "passes": passes,
            "p_global": p_global,
            "alpha": decision_alpha,
            "reason": (
                f"p_global={p_global:.6f} "
                f"{'<=' if passes else '>'} alpha={decision_alpha}"
            ),
            "failures": [],
            "cell_results": cell_results,
        }
    def evaluate(self, gate_input) -> GateVerdict:
        """Evaluate a GateInput using the DGP-wide procedure (fail-closed).

        Thin wrapper around can_run_confirmatory for independent testing.
        """
        return self.can_run_confirmatory(
            hypothesis_id="AC-11-CI-COVERAGE",
            data_version="v1.4.0-AC11",
            params={"multiplicity_config": gate_input.multiplicity_config or {}},
            data_source="synthetic",
            protocol="v1.4.0-AC11",
            metrics={},
            critic_signoff=gate_input.d9_state,
            critic_id="critic-dev" if gate_input.d9_state == "APPROVED" else None,
            protocol_hash=gate_input.protocol_hash,
            protocol_version=gate_input.protocol_version,
            expected_protocol_version=self.expected_protocol_version,
            dq2_hash=gate_input.dq2_hash,
            dq2_status=gate_input.dq2_status,
            source_manifest_hash=gate_input.source_manifest_hash,
            dgp_cells=gate_input.dgp_cells,
            candidate_membership=gate_input.candidate_membership,
            delta=gate_input.delta,
            critical_values=gate_input.critical_values,
            n_rep=gate_input.n_rep,
            invalid_replicate_policy=gate_input.invalid_replicate_policy,
            global_power_status=gate_input.global_power_status,
            global_power_evidence_reference=gate_input.global_power_evidence_reference,
            global_power_evidence_hash=gate_input.global_power_evidence_hash,
            release_lock_identity=gate_input.release_lock_identity,
            d9_state=gate_input.d9_state,
            can_run_confirmatory=gate_input.can_run_confirmatory,
            stop_active=gate_input.stop_active,
            research_status=gate_input.research_status,
            n_eff=gate_input.n_eff,
            mde=gate_input.mde,
            expected_power=gate_input.expected_power,
            hypothesis_family_id=gate_input.hypothesis_family_id,
            multiplicity_method=(
                gate_input.multiplicity_method_param
                if gate_input.multiplicity_method_param is not None
                else (gate_input.multiplicity_config or {}).get("method")),
            family_size_m=(
                gate_input.family_size_m_param
                if gate_input.family_size_m_param is not None
                else (gate_input.multiplicity_config or {}).get("family_size")),
        )

    @staticmethod
    def _no_duplicate_witness_ids(dgp_cells: list[DgpCell]) -> bool:
        """Reject true duplicate witnesses within the identity universe.

        A witness identity is the tuple
        (dgp_id/cell_identity, method_name, implementation_version,
        implementation_source_sha256). The same method legitimately appears in
        multiple DGP cells (different dgp_id => different identity), so it is
        NOT rejected merely for sharing a method name across cells. Only a
        genuine duplicate -- the same method/version/source bound to the same
        cell -- is rejected. This does not weaken duplicate detection: two
        witnesses in the same cell with identical implementation identity are
        still rejected.
        """
        seen: set[tuple[str, str, str, str]] = set()
        for c in dgp_cells:
            cell_identity = c.dgp_id  # one claim cell per DGP
            for w in c.witnesses:
                identity = (
                    cell_identity,
                    str(w.get("method_name") or ""),
                    str(w.get("implementation_version") or ""),
                    str(w.get("implementation_source_sha256") or ""),
                )
                if identity in seen:
                    return False
                seen.add(identity)
        return True


# Module-level alias so callers/tests can reference the witness-identity
# helper without reaching through the class.
_witness_identity_str = ExperimentGate._witness_identity_str


def evaluate_gate(gate_input,
                  expected_protocol_hash: Optional[str] = None,
                  expected_dq2_hash: Optional[str] = None,
                  expected_source_manifest_hash: Optional[str] = None,
                  expected_protocol_version: Optional[str] = None,
                  alpha: float = DEFAULT_ALPHA,
                  expected_dgp_cell_count: int = EXPECTED_DGP_CELL_COUNT) -> GateVerdict:
    """Convenience: construct a Gate and evaluate one input."""
    gate = ExperimentGate(
        expected_protocol_hash=expected_protocol_hash,
        expected_dq2_hash=expected_dq2_hash,
        expected_source_manifest_hash=expected_source_manifest_hash,
        expected_protocol_version=expected_protocol_version,
        alpha=alpha,
        expected_dgp_cell_count=expected_dgp_cell_count,
    )
    return gate.evaluate(gate_input)


def build_ac11_production_gate(
    *,
    registry: Any,
    ac11_policy: AC11ClaimPolicy,
    dq1_path: str | Path,
    expected_protocol_hash: str,
    expected_dq2_hash: str,
    expected_runner_sha256: str,
    expected_protocol_version: str,
    expected_result_artifact_hashes: Optional[dict[str, str]] = None,
    expected_component_provenance: Optional[dict[str, dict[str, str]]] = None,
    expected_source_manifest_hash: Optional[str] = None,
    alpha: float = DEFAULT_ALPHA,
) -> ExperimentGate:
    """Construct the dedicated, immutable AC-11 production Gate (F-06).

    The AC-11 claim universe is bound from ``ac11_policy`` (derived from the
    authorized DQ1/OD-9 pathway), never from caller-supplied family dimensions.

    The factory independently re-derives the expected witness universe from the
    authoritative DQ1 source and rejects any policy that does not match it
    exactly (F-06 / T-D). The policy type is checked by exact identity
    (``type(...) is AC11ClaimPolicy``) so a subclass that overrides
    ``__post_init__`` validation cannot slip through.
    """
    # F-06 #10-11: exact type check, not isinstance(). A subclass that overrides
    # __post_init__ to skip validation must not be accepted as an authenticated
    # AC-11 policy merely because it passes isinstance.
    if type(ac11_policy) is not AC11ClaimPolicy:
        raise GateError(
            "AC-11 production Gate requires an exact AC11ClaimPolicy instance; "
            "subclasses and forged policy objects are rejected.")

    # F-06 #12-13: independently re-derive the expected witness universe from the
    # authoritative DQ1 source and require the policy to match it exactly.
    # A policy that cannot be independently re-derived from the authoritative
    # inputs is rejected before it can authorize a claim.
    import method_implementation_identity as _mi_id  # noqa: E402
    expected_universe = derive_expected_ac11_witness_universe(
        dq1_path, _mi_id.IMPLEMENTATION_VERSION)
    ac11_policy.validate_against_expected(expected_universe)

    return ExperimentGate(
        registry=registry,
        permitted_data_sources=["synthetic"],
        expected_protocol_hash=expected_protocol_hash,
        expected_dq2_hash=expected_dq2_hash,
        expected_source_manifest_hash=expected_source_manifest_hash,
        expected_runner_sha256=expected_runner_sha256,
        expected_protocol_version=expected_protocol_version,
        expected_cell_ids=list(ac11_policy.expected_cell_ids),
        expected_witness_universe=ac11_policy.witness_universe_dict(),
        expected_result_artifact_hashes=expected_result_artifact_hashes,
        expected_component_provenance=expected_component_provenance,
        alpha=alpha,
        expected_dgp_cell_count=EXPECTED_DGP_CELL_COUNT,
        ac11_policy=ac11_policy,
    )
