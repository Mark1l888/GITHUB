# Independent Critic Handoff — AC-11 Stage 1 remediation

**This handoff is prepared, NOT executed.** Per the owner's instruction, no new
independent critic was launched after publication. The published material must
first be independently verified; only after a separate PASS may it be passed to
a repeat critic.

## 1. Objective of the second audit

Adversarially verify whether the two prior `STATISTICAL NO-GO` conclusions have
been correctly resolved **and** search for new defects. Do not assume OpenCode's
claims are correct. Try to refute each one.

## 2. Identity

| Item | Value |
|---|---|
| Repository | `https://github.com/Mark1l888/GITHUB.git` |
| Base commit | `58e224ee59a01d877eaf2434bef0c7c075339fc7` |
| Previous commit | `161d201d58dea6c6252594d1f9f69d29721dcbd7` |
| New branch | `ac11-stage1-statistical-remediation-2026-12-19` |
| Publication commit | `177782ed82108f823b6b90326112d9e5601bd47a` (Stage 1.1 initial) |
| EOL/checksum correction commit | `024b92008b994c79b2b4a8a9ae44d69fb1c66f63` (Stage 1.1 EOL) |
| Stage 1.2 functional/evidence commit | `ea81c744f663d10b3faaa8690cfb2d770ef70356` |
| Stage 1.2 documentation identity correction | `084ddaae2d6f60808b3931f35dc822bf8a561a07` |
| Stage 1.3 checksum/evidence correction | new tip commit produced by this task; resolve via `git ls-remote origin ac11-stage1-statistical-remediation-2026-12-19` |
| Final remote HEAD | do not hardcode — resolve from the live branch reference at audit time: `git ls-remote origin ac11-stage1-statistical-remediation-2026-12-19` (or the GitHub API). Historical commits: Stage 1.2 functional/evidence `ea81c744…`; Stage 1.2 documentation identity correction `084ddaae…`; Stage 1.3 checksum/evidence correction = current tip. |
| Frozen preregistration SHA-256 | `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` |
| Frozen baseline | `AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19/` (unchanged) |
| New package | `AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/` |

## 3. Material provided

* New package (sources mirror, corrected manifests, guardrails, tests, docs).
* Frozen preregistration copy: `docs/AC11_PREREGISTRATION_V1_4_0_AC11.md`.
* Frozen Stage 8 V2 baseline in the same repo (do not modify).
* Primary Validation A/B JSONs:
  `AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_{A,B}/`.
* Prior findings: `STATISTICAL_FINDINGS_REGISTER.md` (20 items with dispositions).
* New reports: `REMEDIATION_REPORT.md`, `SOURCE_PROVENANCE_AUDIT.md`,
  `ELIGIBILITY_CROSSWALK.md`, `TASK_DISPOSITION_CROSSWALK.md`,
  `BOOTSTRAP_FINITE_B_ANALYSIS.md`, `ACCEPTANCE_LOGIC_SPEC.md`,
  `PROSPECTIVE_METHOD_CORRECTIONS.md`, `ACCEPTANCE_CLAIM_OPTIONS.md`.
* Full independent evidence: `docs/INDEPENDENT_DATA_AUDIT_EVIDENCE.md` (278-row
  crosswalk), `docs/INDEPENDENT_QUANT_ANALYSIS_EVIDENCE.md` (derivations),
  `docs/C06B_C01_C08_N12_STATIC_AUDIT.md` and `docs/c06_evidence/` (frozen vs
  corrected C06-B source plus historical-impact classification).
* Tests and reproduction scripts: `tests/`, `docs/reproduce_*.py`.

## 4. Prior findings and statuses

All 20 findings with exact evidence, verification label, resolution, action and
residual risk are in `STATISTICAL_FINDINGS_REGISTER.md`. Headline statuses:

* Source manifest: frozen V2 FAIL, new candidate PASS.
* Eligibility: AC-N1 `hac_fixed_lag` VERIFIED; 152 additional mismatches VERIFIED;
  18 A/B conflicts VERIFIED; procedure-transfer question PARTIAL.
* Disposition: proposal/authority split VERIFIED; pending tasks non-executable.
* HAC/prewhiten/DWB/block-wild: VERIFIED defects; corrections are prospective.
* F-07: VERIFIED under idealized assumptions; real-bootstrap magnitude INFERRED.
* N11: VERIFIED pooled 600 observations; owner decision open.
* Band arithmetic VERIFIED; "in band" ≠ validity VERIFIED from prereg §10.

## 5. Changes made

Engineering only: corrected manifests and Release Lock draft; new deterministic
guardrails implementing frozen-prereg safeguards; tests; documentation. No
statistical algorithm in the frozen mirror was changed. See
`REMEDIATION_REPORT.md` §3.

## 6. Mathematical arguments used

* Order statistics: `E[U_(j)]=j/(B+1)`; Type-7 effective probability
  `p_eff=(1+(B−1)p)/(B+1)`; `ΔC=−2C/(B+1)`; exact binomial acceptance sums.
* Overdispersion argument for shared-bandwidth / pooled-φ coupling.
* Double-counting of `(1−φ)²` already present in `(X*'X*)^{-1}`.
* `E[v_t v_s]=0` for independent per-time block-wild multipliers.
* Clopper–Pearson inversion via beta quantiles.
* Exact prereg `W/G` predicates.

## 7. Tests passed

67 new deterministic tests + 13 frozen Stage 8 regression tests. No RNG, no
confirmatory run, no seed use. Full raw output to be attached in `test_outputs/`.

## 8. Owner decisions still open

Four blockers in `MINIMUM_OWNER_DECISIONS.md`: claim mode; margins/errors; DGP
domain; A/B witness & combination rule. Eleven further items in
`OWNER_DECISIONS_REQUIRED.md`. None decided.

## 9. Actions forbidden to the critic

Same as for the executor: no confirmatory runner/main, no Series A/B, no Monte
Carlo coverage experiment, no Validation A/B re-run, no Type-I/power re-test, no
confirmatory seed use or probing, no preregistration/governance/STOP edits, no
real/demo/paper orders, no production changes. Static analysis and deterministic
unit tests on tiny artificial arrays are allowed.

## 10. Prospective vs descriptive parts

* **Prospective candidate only:** `PROSPECTIVE_METHOD_CORRECTIONS.md`,
  `manifests/AC11_RELEASE_LOCK.json` (draft), any corrected-method design.
* **Descriptive only:** `descriptive_coverage_report()`, acceptance evaluator
  outputs, F-07 analytic numbers, crosswalk tables.
* **Evidence only:** frozen V2 baseline, primary A/B JSONs, independent
  subagent reports in `docs/`.

## 11. Specific adversarial probes (the critic should try to refute)

1. Does the runtime now accept all six required modules against the corrected
   pin manifest, with no extra hidden pins?
2. Is any primary-failing method still admitted to an acceptance-bearing set?
3. Do A/B differences get masked by an unapproved tie-break?
4. Does any descriptive flag get converted into statistical validity?
5. Is the prewhiten variance formula correct, and is `vcov` consistent with `se`?
6. Does DWB preserve the needed conditional covariance, or only multiplier AR?
7. Does block-wild preserve serial dependence under any multiplier scheme used?
8. Is F-07 generalized beyond the idealized assumptions without labelling?
9. Is any invalidated C06-B evidence accidentally promoted?
10. Is N11's 600 observations used as n=300 anywhere?
11. Can a pending/blocker task become executable or PASS-counted?
12. Does the new Release Lock sign only itself, or the actual module bytes?
13. Do tests use mocks that leave the real production path untested?

## 12. Acceptance criteria for the critic's own verdict

A critic PASS requires: every prior finding either closed with evidence or
explicitly left open with an owner-decision reason; no new critical defect;
clear separation of the six status classes; and an explicit statement that no
forbidden computation was performed. A `STATISTICAL PASS` is **not** available
while `MINIMUM_OWNER_DECISIONS.md` is unanswered.
