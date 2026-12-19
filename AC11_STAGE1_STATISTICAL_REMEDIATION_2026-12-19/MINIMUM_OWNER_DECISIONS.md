# Minimum Owner Decisions — set without which no honest statistical sign-off exists

This is the irreducible set. Four decisions. Everything else in
`OWNER_DECISIONS_REQUIRED.md` can remain open while these four are answered,
but none of them can be deferred if any statistical validity claim is to be made.

---

**D1 — Claim mode.**
Choose exactly one:
* (a) **Descriptive-only.** Report coverage, deviations and intervals; never
  claim validity. Achievable with the current frozen protocol.
* (b) **Inferential validity.** Requires new preregistration, margins, error
  rates and fresh authorization before any confirmatory computation.

*Why blocking:* the frozen band is a non-rejection region and the preregistration
explicitly refuses to turn it into a validity claim.

---

**D2 — Equivalence margins δ₉₀, δ₉₅, δ₉₉ and error rates.**
If D1(b): supply numerical margins and α/β (and whether under/overcoverage are
treated symmetrically). If D1(a): explicitly record "no margins; descriptive only".

*Why blocking:* without pre-specified δ there is no equivalence test and no
defensible meaning of "close enough".

---

**D3 — DGP domain of the claim.**
Choose:
* (a) universal across the frozen DGP domain;
* (b) a named subset with exclusions (at minimum: AC-N12/AC-P10 excluded by
  Reading B; N11 unresolved; methods failing primary A/B excluded);
* (c) descriptive across all DGPs with no domain claim.

*Why blocking:* the current eligible set contains 153 rows with a failing
primary series, 18 A/B conflicts, and several methods with proven implementation
defects. A universal claim is not supportable.

---

**D4 — Series A/B witness and combination rule.**
Choose one exact predicate:
* (a) same passing witness per family in both series:
  `∀f: P_Af ∩ P_Bf ≠ ∅`;
* (b) independent witness per family per series:
  `(∀f: P_Af≠∅) ∧ (∀f: P_Bf≠∅)`.

Also state how duplicate β variants count (independent vs replicated) and how
conflicting A/B primary results are resolved.

*Why blocking:* the frozen preregistration does not disambiguate this, and the
choice changes the overall result. Until answered, cross-series statistical
status is `BLOCKED / OWNER DECISION REQUIRED`.

---

## Consequence of silence

If any of D1–D4 is unanswered, the only honest output is:

`IMPLEMENTATION REMEDIATION COMPLETE — STATISTICAL SIGN-OFF BLOCKED`

with descriptive reporting only. This is exactly the status of this package.
No technical executor may select a default for any of D1–D4, and no successful
test run may be represented as closing them.
