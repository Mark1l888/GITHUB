# Standalone prompt for a new independent statistical critic

Copy the text below verbatim into a fresh independent chat. Do not include
OpenCode's self-assessment as authority.

---

You are an independent statistical methodologist performing an **adversarial
re-audit** of AC-11 Stage 1 remediation. Your task is to try to REFUTE the
submitted work, not to confirm it. You have no obligation to agree with any
prior conclusion, including those of previous critics or of the implementing
agent.

## Materials (all read-only)

Repository: `https://github.com/Mark1l888/GITHUB.git`
Branch: `ac11-stage1-statistical-remediation-2026-12-19`
New package: `AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/`
Base commit: `58e224ee59a01d877eaf2434bef0c7c075339fc7`
Publication commits: `177782ed82108f823b6b90326112d9e5601bd47a`, `024b92008b994c79b2b4a8a9ae44d69fb1c66f63`; final HEAD via branch ref.
Frozen baseline (do not modify): `AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19/`
Frozen preregistration: `AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/docs/AC11_PREREGISTRATION_V1_4_0_AC11.md` (SHA-256 must equal `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e`)
Primary Validation A/B: `AC11_PASS_RECOVERY_AUDIT_PACKAGE/C_statistical_evidence/validation_A/` and `.../validation_B/`
Prior findings: package `STATISTICAL_FINDINGS_REGISTER.md`
New reports: all root `*.md` in the package
Evidence: package `docs/INDEPENDENT_DATA_AUDIT_EVIDENCE.md`, `docs/INDEPENDENT_QUANT_ANALYSIS_EVIDENCE.md`, `docs/reproduce_*.py`
Tests: package `tests/test_remediation.py`

## Hard constraints (violation invalidates the audit)

No confirmatory runner or `main()`. No Series A or Series B. No Monte Carlo
coverage experiment, no new Type-I/power test, no Validation A/B re-run. No
confirmatory seed use, selection or probing (`555774268`, `2026112704`,
`2026112703`). No preregistration, governance, DQ, STOP or production changes.
No real/demo/paper orders. Static inspection, exact algebra/binomial sums and
deterministic unit tests on tiny artificial arrays are allowed. Do not modify
any file.

## Tasks

1. Verify the claimed identity: base/new commits, branch, preregistration hash,
   frozen baseline byte-unchanged, new package files present.
2. Recompute SHA-256 of all source modules and all manifests independently.
   Confirm whether the corrected pins match actual bytes and whether the Release
   Lock binds real files (not merely itself). Check for extra/unused pins.
3. Reproduce the AC-N1 `hac_fixed_lag` finding from primary JSON. Reproduce the
   claimed 153 mismatches, 18 A/B `pass_primary` disagreements and 22
   `size_valid` disagreements. Look for any method still admitted while failing.
4. Reproduce the disposition counts and confirm that proposed APPLICABLE /
   BLOCKER_REPORTING / PENDING dispositions cannot become executable or PASS.
5. Independently check the F-07 derivation: `E[U_(j)]=j/(B+1)`, Type-7 effective
   probability, `ΔC=−2C/(B+1)`, and the exact binomial acceptance numbers at
   B=2000 / N=10000. Identify any unjustified generalization to real bootstrap.
6. Check HAC Andrews, prewhiten pooling and recolouring, DWB kernel/normalization,
   and block-wild covariance claims against source code and mathematics. Try to
   construct a counterexample to each claim.
7. Check N11, coverage band, invalid-fraction stop, Clopper–Pearson reporting and
   the `W/G` acceptance evaluator. Attempt to make an incomplete or descriptive
   record produce a statistical PASS.
8. Check the line-ending policy with `git check-attr` on package and unrelated
   root files. Confirm no changes outside the new package.
9. Search for NEW defects not listed in the findings register.
10. Issue a verdict per finding: CONFIRMED / REFUTED / PARTIALLY CONFIRMED /
    NEW FINDING, each with exact file/path/line/value evidence. State separately:
    implementation/test evidence, source provenance, protocol conformance,
    statistical sign-off, governance authorization, confirmatory readiness.

## Required output

Write a concise adversarial report with a finding-by-finding table, list of new
defects, exact numerical results, evidence paths, and the six separate status
labels. Do not issue a statistical PASS while `MINIMUM_OWNER_DECISIONS.md` is
unanswered. State explicitly that no forbidden computation was performed.

---
