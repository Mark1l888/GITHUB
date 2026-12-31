"""
DQ2 membership verification — independently recompute from DQ1 task manifest.

Verifies that the DQ2 successor cell E_cell values and witness counts match
the DQ1 task manifest primary source. This is a development-mode check only;
DQ2 remains DRAFT — NOT APPROVED — NOT EXECUTABLE.

Methodology (controlling OD-9 / OD-10 / OD-11 / DQ2 method-specific beta-equivalence rule):
  * E_cell(d) = number of eligible candidate witnesses in claim cell d.
  * E_cell is recomputed from the frozen DQ1 membership list, NOT from the
    number of rows in any task manifest and NOT from DQ2's own declared counts.
  * Formal beta-labelled identities (211) are NOT used as E_cell.
  * BETA EQUIVALENCE PER OD-9 (controlling addendum, section OD-9):
    Positive-control beta 0.20 and beta 0.40 are one EXPLICIT EQUIVALENCE
    CLASS per positive-control DGP, for ALL methods (bootstrap /
    wild-bootstrap / studentized / subsampling AND HAC), NOT two independent
    pieces of evidence.

    Basis (verified from primary source, code/dgp_ac.py POSITIVE_CONTROL_DGPS):
      - Positive-control DGPs delegate to their AC-N* counterparts with the
        same seed. y(0.40) = y(0.20) + 0.20*x with identical X and residuals.
      - For percentile-bootstrap, studentized-bootstrap, wild-bootstrap,
        subsampling, and HAC CI methods: adding c·X to Y shifts the slope
        estimator by c, leaves residuals/SE/bootstrap statistics unchanged,
        shifts CI bounds by c, and leaves the coverage indicator unchanged —
        PROVIDED the standard error is finite.

    Controlling OD-9 wording (AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md,
    SHA-256 50c4b87fc021e5d52da4361430cc8d5e12983e7e119ad30b9dad42433d2990e0):
    beta=0.20 and beta=0.40 are an EXPLICIT EQUIVALENCE CLASS per
    positive-control DGP, NOT two independent pieces of evidence. The stated
    basis holds PROVIDED the standard error is finite. Explicit HAC exception /
    Inf-SE mask: hac_confidence_intervals (code/stats_ac.py) validity mask
    (~np.isnan(se)) & (se > 0) does NOT reject Inf SE; infinite CI bounds are
    counted as valid and would count as covered (defect; corrected in canonical
    source via np.isfinite(se) & (se > 0)). AC-P9 (regime effect,
    beta_weak=0.10 / beta_strong=0.40) is a special case where equivalence is
    NOT established. The phrase "all methods, including HAC after the Inf-SE
    defect is corrected" is an implementation interpretation, NOT verbatim
    owner-decision wording.

  * Excluded from universe: AC-N12, AC-P10, AC-P9.
  * Negative DGPs have beta1=0.0 only, so each (dgp_id, method_name) row is
    already a unique identity (no collapse).

  Resulting universe (mechanically derived from DQ1 primary source per OD-9):
    147 = 83 negative + 64 positive (beta collapsed for ALL methods).

The verifier independently derives the correct beta-collapsed membership from
DQ1, then verifies every DQ2 cell individually (E_cell + witness roster), the
positive/negative/grand totals, and fails on duplicate or unexpected
membership.
"""
import json
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent

DQ1_PATH = REPO_ROOT / "DQ1_OWNER_APPROVAL" / "AC11_DQ1_TASK_MANIFEST.json"
DQ2_PATH = REPO_ROOT / "AC11_DQ2_SUCCESSOR_DRAFT.json"

# DGPs excluded from the DQ2 candidate universe (per DQ2 draft
# beta_equivalence.excluded_from_universe and excluded_from_universe_summary).
EXCLUDED_DGPS = {"AC-N12", "AC-P10", "AC-P9"}

CONTROLLING_OD9_SOURCE = "AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md"
CONTROLLING_OD9_SHA256 = (
    "50c4b87fc021e5d52da4361430cc8d5e12983e7e119ad30b9dad42433d2990e0"
)
CONTROLLING_OD9_WORDING = (
    "beta=0.20 and beta=0.40 are an EXPLICIT EQUIVALENCE CLASS per "
    "positive-control DGP, NOT two independent pieces of evidence. Basis: "
    "identical seed/X/eps and invariance provided the standard error is finite. "
    "Exception: hac_confidence_intervals validity mask (~np.isnan(se)) & "
    "(se > 0) does NOT reject Inf SE; infinite CI bounds are counted as valid "
    "and would count as covered (defect). AC-P9 (regime effect, "
    "beta_weak=0.10 / beta_strong=0.40) is a special case where equivalence is "
    "not established."
)

# All positive-control DGPs in the accepted OD-9 equivalence-class universe
# (147 = 83 negative + 64 positive). AC-P9 is excluded because equivalence is
# not established; AC-N12 / AC-P10 are absent from the DQ1 manifest.
BETA_EQUIVALENT_POSITIVE_DGPS = {
    "AC-P1", "AC-P2", "AC-P3", "AC-P4", "AC-P5", "AC-P6", "AC-P7", "AC-P8",
}

# No separate HAC method exception in the implemented equivalence-class
# treatment: the OD-9 HAC Inf-SE exception is a documented validity defect of
# the historical CI mask, corrected in canonical source; OD-9 also records the
# AC-P9 caveat. This set is intentionally empty; do not describe the collapse
# as verbatim owner-decision wording.
HAC_METHODS: set[str] = set()


def _is_beta_collapsed(dgp_id, method_name):
    """True when beta 0.20/0.40 collapse applies to this (dgp, method).

    Per the accepted OD-9 equivalence-class treatment (with the documented
    HAC Inf-SE exception and AC-P9 caveat), beta is collapsed on all
    beta-equivalent positive DGPs and for all negative DGPs (single beta value,
    nothing to collapse).
    """
    # Negative DGPs (beta1=0.0 only): single beta, key excludes beta.
    if dgp_id not in BETA_EQUIVALENT_POSITIVE_DGPS:
        return True
    # Beta-equivalent positive DGP: accepted OD-9 equivalence-class collapse
    # (HAC Inf-SE exception and AC-P9 caveat documented in module docstring).
    return True


# Expected DQ2 structure (recomputed from DQ1 primary source with beta
# equivalence per controlling OD-9: 147 = 83 negative + 64 positive).
EXPECTED_DGP_CELL_COUNT = 19
EXPECTED_NEGATIVE_CELLS = 11
EXPECTED_POSITIVE_CELLS = 8
EXPECTED_NEGATIVE_E_CELL_SUM = 83
EXPECTED_POSITIVE_E_CELL_SUM = 64
EXPECTED_GRAND_TOTAL_E_CELL = 147
EXPECTED_UNIQUE_PAIRS = 147


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _identity_key(dgp_id, method_name, beta1):
    """Build the membership identity key for a DQ1 row.

    Per the accepted OD-9 equivalence-class treatment (HAC Inf-SE exception
    and AC-P9 caveat documented above):
      - Negative DGPs (beta1=0.0 only): key = (dgp_id, method_name).
      - Positive-control DGPs (AC-P1..AC-P8): key = (dgp_id, method_name) —
        beta 0.20/0.40 collapsed into one equivalence class.
    AC-P9 is excluded because equivalence is not established.
    """
    return (dgp_id, method_name)  # collapsed: beta ignored for all methods


def _raw_identity_key(dgp_id, method_name, beta1):
    """Raw pre-collapse identity key for duplicate detection in DQ1.

    Two DQ1 rows with the same (dgp_id, method_name, beta1) are a true
    duplicate identity, regardless of collapse rules.
    """
    return (dgp_id, method_name, beta1)


def derive_beta_collapsed_membership(dq1):
    """Independently derive method-specific beta-collapsed membership.

    Returns:
        membership: dict[dgp_id] = set of identity keys (eligible witnesses).
            Each key is either (dgp_id, method_name) [collapsed] or
            (dgp_id, method_name, beta1) [HAC, separate].
        raw_counts: dict[dgp_id] = number of raw DQ1 rows (pre-collapse).
        pair_counts: dict[dgp_id] = number of unique identities after collapse
            (this is E_cell).
        duplicates: list of duplicate identity keys detected (must be empty).
        unexpected: list of dgp_ids not in the expected 19-cell universe.
        dgp_ids: sorted list of dgp_ids in the derived universe.
    """
    identities = dq1["task_identities"]

    # Excluded DGPs are dropped entirely (not enumerated in the universe).
    filtered = [t for t in identities if t["dgp_id"] not in EXCLUDED_DGPS]

    # Collect raw rows per identity key to detect duplicates and support
    # the method-specific beta-collapse.
    # Duplicate detection uses the RAW pre-collapse key (dgp_id, method_name,
    # beta1): two DQ1 rows identical in all three fields are a true duplicate.
    raw_key_counts = Counter()
    for t in filtered:
        raw_key = _raw_identity_key(
            t["dgp_id"], t["method_name"], float(t["beta1_true"]))
        raw_key_counts[raw_key] += 1

    # Duplicate detection: any raw (dgp_id, method_name, beta1) occurring more
    # than once is a duplicate identity in the source manifest.
    duplicates = [key for key, count in raw_key_counts.items() if count > 1]

    # Build method-specific beta-collapsed membership.
    membership: dict[str, set] = defaultdict(set)
    raw_counts: dict[str, int] = Counter()
    pair_counts: dict[str, int] = Counter()

    for t in filtered:
        dgp_id = t["dgp_id"]
        method_name = t["method_name"]
        beta1 = float(t["beta1_true"])
        raw_counts[dgp_id] += 1

        key = _identity_key(dgp_id, method_name, beta1)
        membership[dgp_id].add(key)

    for dgp_id, keys in membership.items():
        pair_counts[dgp_id] = len(keys)

    # Unexpected membership: any excluded DGP ID appearing in the original
    # DQ1 identities (checked before filtering, so excluded DGPs are
    # detected even though they are dropped from membership).
    dgp_ids_in_source = {t["dgp_id"] for t in identities}
    unexpected = sorted(dgp_ids_in_source & EXCLUDED_DGPS)

    return {
        "membership": {k: set(v) for k, v in membership.items()},
        "raw_counts": dict(raw_counts),
        "pair_counts": dict(pair_counts),
        "duplicates": duplicates,
        "unexpected": unexpected,
        "dgp_ids": sorted(membership.keys()),
    }


def _identity_key_to_method_name(key):
    """Extract method_name from an identity key (always collapsed)."""
    return key[1]  # (dgp_id, method_name)


def _identity_key_to_beta(key):
    """Extract beta1 from an identity key. Always None (beta collapsed)."""
    return None


def verify_dq2(dq1, dq2):
    """Verify every DQ2 cell against independently derived DQ1 membership.

    Returns (ok, report) where ok is True only if every check passes.
    """
    report = {
        "checks": [],
        "dq1_unique_dgp_ids": 0,
        "dq1_unique_pairs_total": 0,
        "dq2_cell_count": 0,
        "dq2_negative_e_cell_sum": 0,
        "dq2_positive_e_cell_sum": 0,
        "dq2_grand_total": 0,
        "per_cell": [],
        "all_cells_ok": False,
        "totals_ok": False,
        "duplicates": [],
        "unexpected": [],
    }

    derived = derive_beta_collapsed_membership(dq1)
    membership = derived["membership"]
    pair_counts = derived["pair_counts"]
    raw_counts = derived["raw_counts"]

    report["duplicates"] = derived["duplicates"]
    report["unexpected"] = derived["unexpected"]
    report["dq1_unique_dgp_ids"] = len(derived["dgp_ids"])
    report["dq1_unique_pairs_total"] = sum(pair_counts.values())

    # Fail-closed on duplicate or unexpected membership in DQ1.
    if derived["duplicates"]:
        report["checks"].append((
            False,
            f"DUPLICATE DQ1 identities detected: {derived['duplicates']}"))
    if derived["unexpected"]:
        report["checks"].append((
            False,
            f"UNEXPECTED DQ1 membership (excluded DGP present): "
            f"{derived['unexpected']}"))

    dq2_cells = dq2["cells"]
    dq2_counts = dq2.get("counts", {})
    report["dq2_cell_count"] = len(dq2_cells)
    report["dq2_negative_e_cell_sum"] = dq2_counts.get("negative_E_cell_sum")
    report["dq2_positive_e_cell_sum"] = dq2_counts.get("positive_E_cell_sum")
    report["dq2_grand_total"] = dq2_counts.get("grand_total_E_cell")

    # Structure checks.
    report["checks"].append((
        len(dq2_cells) == EXPECTED_DGP_CELL_COUNT,
        f"DQ2 cell count={len(dq2_cells)} (expected {EXPECTED_DGP_CELL_COUNT})"))
    neg_cells = [c for c in dq2_cells if c.get("dgp_kind") == "negative"]
    pos_cells = [c for c in dq2_cells if c.get("dgp_kind") == "positive"]
    report["checks"].append((
        len(neg_cells) == EXPECTED_NEGATIVE_CELLS,
        f"negative cells={len(neg_cells)} (expected {EXPECTED_NEGATIVE_CELLS})"))
    report["checks"].append((
        len(pos_cells) == EXPECTED_POSITIVE_CELLS,
        f"positive cells={len(pos_cells)} (expected {EXPECTED_POSITIVE_CELLS})"))

    # Per-cell verification: each cell individually.
    all_cells_ok = True
    dq2_negative_sum = 0
    dq2_positive_sum = 0
    dq2_grand = 0

    for cell in dq2_cells:
        dgp_id = cell["dgp_id"]
        dgp_kind = cell.get("dgp_kind")
        declared_e = cell.get("E_cell")
        declared_witnesses = cell.get("witnesses", [])
        declared_witness_count = len(declared_witnesses)

        # Independently derived E_cell for this DGP.
        derived_keys = membership.get(dgp_id, set())
        derived_e = len(derived_keys)
        derived_raw = raw_counts.get(dgp_id, 0)

        # Witness roster from DQ2 (method names only — beta is collapsed per
        # OD-9, so beta1_true is NOT part of the witness identity).
        dq2_witness_keys = set()
        for w in declared_witnesses:
            m = w.get("method_name")
            if m is None:
                continue
            dq2_witness_keys.add((dgp_id, m))

        # Duplicate witness identities within the cell.
        cell_witness_list = []
        for w in declared_witnesses:
            m = w.get("method_name")
            if m is None:
                continue
            cell_witness_list.append((dgp_id, m))
        cell_dup = len(cell_witness_list) != len(set(cell_witness_list))

        # Membership match: DQ2 roster must equal derived membership exactly.
        roster_matches = dq2_witness_keys == derived_keys
        e_matches_declared = derived_e == declared_e
        e_matches_witnesses = derived_e == declared_witness_count

        cell_ok = (
            roster_matches and e_matches_declared and e_matches_witnesses
            and not cell_dup
            and dgp_id not in EXCLUDED_DGPS
        )
        if not cell_ok:
            all_cells_ok = False

        if dgp_kind == "negative":
            dq2_negative_sum += declared_e if declared_e is not None else 0
        elif dgp_kind == "positive":
            dq2_positive_sum += declared_e if declared_e is not None else 0
        dq2_grand += declared_e if declared_e is not None else 0

        # Build display lists for the report.
        derived_methods = sorted(
            _identity_key_to_method_name(k) for k in derived_keys
        )
        dq2_methods = sorted(
            str(w.get("method_name"))
            for w in declared_witnesses
            if w.get("method_name") is not None
        )

        report["per_cell"].append({
            "cell_id": cell.get("cell_id"),
            "dgp_id": dgp_id,
            "dgp_kind": dgp_kind,
            "declared_E": declared_e,
            "derived_E": derived_e,
            "raw_rows": derived_raw,
            "declared_witnesses": declared_witness_count,
            "derived_witnesses": len(derived_keys),
            "roster_matches": roster_matches,
            "cell_ok": cell_ok,
            "duplicate_within_cell": cell_dup,
            "missing_in_dq2": sorted(
                _identity_key_to_method_name(k)
                for k in (derived_keys - dq2_witness_keys)
            ),
            "unexpected_in_dq2": sorted(
                str(w.get("method_name"))
                for w in declared_witnesses
                if w.get("method_name") is not None
                and (dgp_id, w.get("method_name")) not in derived_keys
            ),
        })
        report["checks"].append((
            cell_ok,
            f"{cell.get('cell_id')} {dgp_id}: declared_E={declared_e} "
            f"derived_E={derived_e} raw_rows={derived_raw} "
            f"witnesses={declared_witness_count} derived={len(derived_keys)} "
            f"{'OK' if cell_ok else 'MISMATCH'}"))

    report["all_cells_ok"] = all_cells_ok
    report["dq2_negative_e_cell_sum"] = dq2_negative_sum
    report["dq2_positive_e_cell_sum"] = dq2_positive_sum
    report["dq2_grand_total"] = dq2_grand

    # Totals verification: independently derived from DQ1.
    dq1_negative = sum(v for k, v in pair_counts.items() if k.startswith("AC-N"))
    dq1_positive = sum(v for k, v in pair_counts.items() if k.startswith("AC-P"))
    dq1_grand = dq1_negative + dq1_positive

    totals_ok = (
        dq2_negative_sum == EXPECTED_NEGATIVE_E_CELL_SUM
        and dq2_positive_sum == EXPECTED_POSITIVE_E_CELL_SUM
        and dq2_grand == EXPECTED_GRAND_TOTAL_E_CELL
        and dq1_negative == EXPECTED_NEGATIVE_E_CELL_SUM
        and dq1_positive == EXPECTED_POSITIVE_E_CELL_SUM
        and dq1_grand == EXPECTED_UNIQUE_PAIRS
        and dq2_negative_sum == dq1_negative
        and dq2_positive_sum == dq1_positive
        and dq2_grand == dq1_grand
        and dq2_counts.get("negative_E_cell_sum") == EXPECTED_NEGATIVE_E_CELL_SUM
        and dq2_counts.get("positive_E_cell_sum") == EXPECTED_POSITIVE_E_CELL_SUM
        and dq2_counts.get("grand_total_E_cell") == EXPECTED_GRAND_TOTAL_E_CELL
    )
    report["totals_ok"] = totals_ok

    report["checks"].append((
        dq1_negative == EXPECTED_NEGATIVE_E_CELL_SUM,
        f"DQ1 negative E_cell sum={dq1_negative} "
        f"(expected {EXPECTED_NEGATIVE_E_CELL_SUM})"))
    report["checks"].append((
        dq1_positive == EXPECTED_POSITIVE_E_CELL_SUM,
        f"DQ1 positive E_cell sum={dq1_positive} "
        f"(expected {EXPECTED_POSITIVE_E_CELL_SUM})"))
    report["checks"].append((
        dq1_grand == EXPECTED_UNIQUE_PAIRS,
        f"DQ1 grand total unique pairs={dq1_grand} "
        f"(expected {EXPECTED_UNIQUE_PAIRS})"))
    report["checks"].append((
        dq2_negative_sum == dq1_negative,
        f"DQ2 negative sum={dq2_negative_sum} vs DQ1={dq1_negative}"))
    report["checks"].append((
        dq2_positive_sum == dq1_positive,
        f"DQ2 positive sum={dq2_positive_sum} vs DQ1={dq1_positive}"))
    report["checks"].append((
        dq2_grand == dq1_grand,
        f"DQ2 grand total={dq2_grand} vs DQ1={dq1_grand}"))
    report["checks"].append((
        dq2_counts.get("negative_E_cell_sum") == EXPECTED_NEGATIVE_E_CELL_SUM,
        f"DQ2 declared negative_E_cell_sum="
        f"{dq2_counts.get('negative_E_cell_sum')} "
        f"(expected {EXPECTED_NEGATIVE_E_CELL_SUM})"))
    report["checks"].append((
        dq2_counts.get("positive_E_cell_sum") == EXPECTED_POSITIVE_E_CELL_SUM,
        f"DQ2 declared positive_E_cell_sum="
        f"{dq2_counts.get('positive_E_cell_sum')} "
        f"(expected {EXPECTED_POSITIVE_E_CELL_SUM})"))
    report["checks"].append((
        dq2_counts.get("grand_total_E_cell") == EXPECTED_GRAND_TOTAL_E_CELL,
        f"DQ2 declared grand_total_E_cell="
        f"{dq2_counts.get('grand_total_E_cell')} "
        f"(expected {EXPECTED_GRAND_TOTAL_E_CELL})"))

    # DQ2 declared counts must equal independently computed sums.
    report["checks"].append((
        dq2_negative_sum == dq2_counts.get("negative_E_cell_sum"),
        "DQ2 computed negative sum matches declared"))
    report["checks"].append((
        dq2_positive_sum == dq2_counts.get("positive_E_cell_sum"),
        "DQ2 computed positive sum matches declared"))
    report["checks"].append((
        dq2_grand == dq2_counts.get("grand_total_E_cell"),
        "DQ2 computed grand total matches declared"))

    all_ok = (
        not derived["duplicates"]
        and not derived["unexpected"]
        and all(ok for ok, _ in report["checks"])
        and all_cells_ok
        and totals_ok
    )
    return all_ok, report


def main():
    dq1 = load_json(DQ1_PATH)
    dq2 = load_json(DQ2_PATH)

    all_ok, report = verify_dq2(dq1, dq2)

    print("=" * 70)
    print("DQ2 MEMBERSHIP VERIFICATION (independent from DQ1 primary source)")
    print("=" * 70)

    print(f"\nDQ1 source: {DQ1_PATH}  ({sha256_file(DQ1_PATH)})")
    actual_dq2_sha = sha256_file(DQ2_PATH)
    print(f"DQ2 draft:  {DQ2_PATH}  ({actual_dq2_sha})")
    # Independent pin check (F-03): compare actual DQ2 bytes against the
    # authoritative externally pinned constant in code/ac11_release_lock.py.
    sys.path.insert(0, str(REPO_ROOT / "code"))
    import ac11_release_lock as _lock
    pin_ok = actual_dq2_sha.lower() == _lock.DQ2_FAMILY_ARTIFACT_SHA256.lower()
    print(f"DQ2 authoritative pin: {_lock.DQ2_FAMILY_ARTIFACT_SHA256} "
          f"(match={pin_ok})")
    if not pin_ok:
        all_ok = False

    print(f"\nDQ1 unique DGP IDs (post-exclusion): {report['dq1_unique_dgp_ids']}")
    print(f"  DGPs: {sorted(c['dgp_id'] for c in report['per_cell'])}")
    print(f"DQ1 unique identities (method-specific beta-collapsed): "
          f"{report['dq1_unique_pairs_total']}")

    print(f"\nDQ2 cells: {report['dq2_cell_count']}")
    print(f"  negative cells: {sum(1 for c in report['per_cell'] if c['dgp_kind']=='negative')}")
    print(f"  positive cells: {sum(1 for c in report['per_cell'] if c['dgp_kind']=='positive')}")

    print("\nPer-cell verification (DQ1-derived E_cell vs DQ2 declared):")
    print(f"  {'cell':<6} {'dgp':<9} {'kind':<9} {'declared':<9} {'derived':<8} "
          f"{'raw_rows':<9} {'wit_decl':<9} {'wit_der':<8} status")
    for c in report["per_cell"]:
        status = "OK" if c["cell_ok"] else "MISMATCH"
        print(f"  {c['cell_id']:<6} {c['dgp_id']:<9} {c['dgp_kind']:<9} "
              f"{str(c['declared_E']):<9} {c['derived_E']:<8} "
              f"{c['raw_rows']:<9} {c['declared_witnesses']:<9} "
              f"{c['derived_witnesses']:<8} {status}")
        if not c["roster_matches"]:
            print(f"      missing_in_dq2: {c['missing_in_dq2']}")
            print(f"      unexpected_in_dq2: {c['unexpected_in_dq2']}")
        if c["duplicate_within_cell"]:
            print(f"      DUPLICATE witness within cell")

    print(f"\nTotals verification:")
    print(f"  Negative E_cell sum:  DQ1={sum(c['derived_E'] for c in report['per_cell'] if c['dgp_kind']=='negative')} "
          f"DQ2_declared={report['dq2_negative_e_cell_sum']} "
          f"expected={EXPECTED_NEGATIVE_E_CELL_SUM}")
    print(f"  Positive E_cell sum:  DQ1={sum(c['derived_E'] for c in report['per_cell'] if c['dgp_kind']=='positive')} "
          f"DQ2_declared={report['dq2_positive_e_cell_sum']} "
          f"expected={EXPECTED_POSITIVE_E_CELL_SUM}")
    print(f"  Grand total:          DQ1={report['dq1_unique_pairs_total']} "
          f"DQ2_declared={report['dq2_grand_total']} "
          f"expected={EXPECTED_GRAND_TOTAL_E_CELL}")

    print(f"\nDuplicate DQ1 identities: {report['duplicates'] if report['duplicates'] else 'none'}")
    print(f"Unexpected DQ1 membership: {report['unexpected'] if report['unexpected'] else 'none'}")

    # Highlight the beta-collapse demonstration for positive controls.
    # Per the accepted OD-9 equivalence-class treatment (HAC Inf-SE exception
    # and AC-P9 caveat documented above), beta 0.20/0.40 is collapsed into one
    # class per positive-control DGP, so every key is (dgp_id, method_name).
    print("\nBeta-collapse demonstration (positive controls, OD-9):")
    derived = derive_beta_collapsed_membership(dq1)
    for dgp in ("AC-P1", "AC-P2", "AC-P6"):
        raw = derived["raw_counts"].get(dgp, 0)
        pairs = derived["pair_counts"].get(dgp, 0)
        separate = sum(1 for k in derived["membership"].get(dgp, set())
                       if len(k) == 3)
        print(f"  {dgp}: {raw} raw rows -> {pairs} unique identities after "
              f"beta collapse (E_cell) [{separate} separate beta identities "
              f"(expected 0 per OD-9)]")

    print(f"\nAll checks passed: {all_ok}")
    failed = [name for name, (ok, _) in zip(
        [f"check-{i}" for i in range(len(report['checks']))],
        report["checks"]) if not ok]
    if failed:
        print(f"Failed checks: {failed}")

    if all_ok:
        print("\n*** DQ2 MEMBERSHIP VERIFIED against DQ1 primary source ***")
        return 0
    else:
        print("\n*** DQ2 MEMBERSHIP MISMATCH — review required ***")
        return 1


if __name__ == "__main__":
    sys.exit(main())
