# Owner Decisions Required — full register

This is a decision register, not a request to decide optional improvements.
Items marked **[BLOCKER]** are necessary for any honest statistical sign-off;
others are important but do not alone prevent technical publication.
No item below was decided by the technical executor.

---

### 1. [BLOCKER] Descriptive-only or inferential validity claim
**Question:** May AC-11 report only descriptive coverage, or is an inferential
"method valid" claim intended?
**Evidence:** prereg §10 explicitly treats band membership as diagnostic and
leaves equivalence margin open; F-16.
**Options:** (A) descriptive-only; (B) inferential with pre-specified margins.
**Pros/cons:** A is achievable now but yields no validity claim; B permits a
validity claim but requires new preregistration and forbidden-now computation.
**Consequence:** determines whether any PASS statement is possible at all.
**Recommendation:** A for the current package; B only in a new protocol.
**Why owner:** scientific meaning of "COMPLETED" is a governance decision.
**Until decided:** no statistical sign-off; no "valid" wording.

### 2. [BLOCKER] Equivalence margins at 90/95/99
**Question:** What δ₉₀, δ₉₅, δ₉₉ define "close enough to nominal"?
**Evidence:** binomial SEs ≈0.0030/0.0022/0.0010 at N=10,000; prereg §10 leaves
margin open.
**Options:** fixed absolute δ per level; relative tolerance; none (descriptive).
**Pros/cons:** absolute δ is interpretable but arbitrary without rationale;
relative δ avoids scale issues near 99%; none avoids false precision.
**Consequence:** without δ, TOST/equivalence cannot be run.
**Recommendation:** none until a scientific justification is supplied.
**Why owner:** δ is a scientific tolerability judgment.
**Until decided:** no equivalence or validity claim.

### 3. [BLOCKER] One- vs two-sided error and acceptable risks
**Question:** Are undercoverage and overcoverage equally harmful? What α and β?
**Evidence:** F-07 predicts undercoverage; prereg uses two-sided band but no
false-acceptance control.
**Options:** two-sided equivalence; one-sided non-inferiority (undercoverage only);
specify α/β explicitly.
**Consequence:** controls which error is protected; Holm does not control false
acceptance.
**Why owner:** risk policy.
**Until decided:** no inferential claim.

### 4. [BLOCKER] Universal DGP-domain claim vs limited claim
**Question:** Does the claim cover all frozen DGPs or a stated subset?
**Evidence:** 153 eligible rows fail a primary series; N12/P10 excluded; N11
ambiguous; hetero DGPs have classical studentization.
**Options:** universal (requires all cells sound); per-family/domain limited;
descriptive across all.
**Consequence:** universal claim is not supportable by current evidence.
**Why owner:** scope of the scientific claim.
**Until decided:** no universal validity wording.

### 5. Series A/B combination rule
**Question:** AND of two independently completing series, or a pooled analysis?
**Evidence:** prereg §7 says both A and B are bases for completion; §11 requires
independent seeds.
**Options:** independent AND; same-witness requirement; pooled.
**Recommendation:** independent AND *plus* explicit witness rule (item 6).
**Why owner:** interpretive choice with material statistical consequences.

### 6. Same witnesses vs independent witnesses in A/B
**Question:** Must the same (dgp,method) pass in both series, or is one passing
witness per family per series sufficient?
**Evidence:** two exact predicates in `ACCEPTANCE_LOGIC_SPEC.md` §3; prereg does
not disambiguate.
**Until decided:** cross-series result is `BLOCKED / OWNER DECISION REQUIRED`.

### 7. Duplicate β effect-size scenarios
**Question:** Are β=0.2 and β=0.4 independent evidence given equivariance and
shared draws?
**Evidence:** shift-equivariant pivot, identical innovations/design; 65 records
per β.
**Options:** treat as independent (currently implied); treat as replicated
variants; report one as primary and others as sensitivity.
**Recommendation:** do not count as independent without justification.
**Why owner:** evidence-unit definition.

### 8. N11 and n=600
**Question:** multiple-hypothesis design, separate n=600 design, report-only, or
excluded from CI coverage?
**Evidence:** `dgp_ac.py:224-241` pools two y's sharing x to 600 observations.
**Recommendation:** exclude from n=300 CI-coverage acceptance pending decision.
**Why owner:** design intent.

### 9. Eligibility when Validation A/B conflict
**Question:** Tie-break rule when one series passes and the other fails (18 such
rows); or fail-closed?
**Evidence:** F-04/F-05.
**Recommendation:** fail-closed (require both) unless justified otherwise.
**Why owner:** changes acceptance sets.

### 10. Historical Type-I test vs actual CI procedure
**Question:** May size-validity from bootstrap-null-imposed rejection tests be
transferred to unrestricted studentized bootstrap-t CI eligibility?
**Evidence:** F-06; prereg §6 inheritance assertion.
**Recommendation:** require separate justification; do not transfer silently.
**Why owner:** statistical methodology.

### 11. B=2000 / quantile convention after F-07
**Question:** keep B and Type-7; add finite-B allowance; increase B; or change
quantile convention?
**Evidence:** ΔC and exact acceptance probabilities in
`BOOTSTRAP_FINITE_B_ANALYSIS.md`.
**Options:** see that document §7.
**Until decided:** B and convention unchanged; interpretation must be limited.

### 12. HAC Andrews / prewhiten correction or exclusion
**Question:** prospective correction with new preregistration, or exclude these
methods from eligibility?
**Evidence:** F-10/F-11.
**Recommendation:** exclude from acceptance until a prospective corrected method
is separately validated.
**Why owner:** method specification is frozen.

### 13. DWB and block-wild status
**Question:** retain, prospectively correct, or exclude?
**Evidence:** F-12/F-13 proofs.
**Recommendation:** mark NOT ELIGIBLE pending prospective validation.
**Why owner:** validity claim.

### 14. Dependence-robustness claim in frozen DGP domain
**Question:** Is a dependence-robustness claim wanted at all, or only iid/hetero?
**Evidence:** serial covariance annihilation in block-wild; DWB kernel mismatch.
**Recommendation:** no dependence-robustness claim under current implementation.
**Why owner:** claim scope.

### 15. New methods / new DGP domain in separate preregistration
**Question:** authorize a new preregistration for corrected methods and/or
broader DGP domain?
**Evidence:** all prospective corrections require it.
**Why owner:** protocol authority.

### 16. C06-B / C01 / C08 / AC-N12
**Question:** promote any of these alternatives, or keep current blocker status?
**Evidence:** C06-B corrected sandwich has no Monte Carlo evidence; C01/C08
primary artifacts unavailable; Reading B excludes N12/P10.
**Recommendation:** `UNVERIFIED / NOT ELIGIBLE FOR PROMOTION`; no new algorithms.
**Why owner:** promotion decision.

---

## Non-blockers (do not require owner action for publication)

* Cosmetic formatting, documentation wording, test organization, manifest
  regeneration in the new candidate — already completed by the executor.
* Reporting-only representation of `BLOCKER_REPORTING` — implemented as
  non-authorizing classification; no owner decision needed to *record* it.
* Exact descriptive reporting (Clopper–Pearson etc.) — available without a claim.
