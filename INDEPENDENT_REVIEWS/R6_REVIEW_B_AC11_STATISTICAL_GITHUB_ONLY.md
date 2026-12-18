# REVIEW B — AC-11 STATISTICAL METHODOLOGY
## Independent external statistical review — GitHub-only edition

**Package:** R6-ReviewB-GitHub-v1  
**Date:** 2026-12-18 UTC  
**Repository:** https://github.com/Mark1l888/GITHUB  
**Pinned baseline:** 8cba6a3ee7dda5dc66b7bbcfb7eaed39a1b266f8  
**Pinned commit:** https://github.com/Mark1l888/GITHUB/commit/8cba6a3ee7dda5dc66b7bbcfb7eaed39a1b266f8

## 0. MANDATORY ACCESS LIMITATION AND METHOD

You are in a completely new chat and have no access to the owner's computer, local disks, local worktree, private files, Windows runtime, or any D:\... / C:\... paths. Your only project evidence source is the public GitHub repository above. Do not imply you inspected local files or host state. Do not treat claims pasted into this prompt as independently verified.

Review the pinned commit first, record its full SHA, inspect the recursive tree, and use commit-pinned GitHub links for findings. Search relevant canonical files and historical evidence, but do not confuse old snapshots, development material, or superseded versions with the frozen contract. If a necessary file is absent, classify it as **UNVERIFIABLE FROM GITHUB**. If the repository contains contradictory versions, identify the conflict and explain which source has authority and why. If main advanced, report its HEAD separately without silently substituting it.

Do not execute confirmatory computation, consume or regenerate confirmatory seeds, access protected holdout, change governance state, or declare approval on the owner's behalf. You may inspect source and already-published evidence. Distinguish source-level reasoning from reproduced statistical results.

At minimum inspect, if present:
- 01_PREREGISTRATION/AC11_PREREGISTRATION_V1_4_0_AC11.md
- 01_PREREGISTRATION/AC11_OWNER_DECISIONS_LOG.md and 04_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md
- 01_PREREGISTRATION/AC11_MULTIPLE_TESTING_POLICY.md and open-decision records
- 02_SOURCE_CODE/dgp_ac.py, stats_ac.py, stats_ac_ci.py, run_ac11_confirmatory_parallel.py, dev_tasks.py
- 05_SEEDS_AND_MANIFESTS/AC11_FINAL_SEED_ALLOCATION.md, AC11_SEED_HISTORY.md, AC11_SOURCE_MANIFEST_SHA256.json, preflight/readiness/test reports
- task manifests, frozen seed vectors, disposition specifications, CI coverage reports, and tests wherever found;
- historical AC-11 and Validation A/B packages, clearly separated by purpose and version.

## 1. PROJECT CONTEXT AND GOVERNANCE

Project: HYBRID 3.0, Phase AC-11. The project reports:
- Research Status PAUSED; STOP files STOP;
- can_run_confirmatory = NOT ALLOW;
- confirmatory_status = BLOCKED;
- d9_approval_status = PENDING; critic_status = PENDING;
- Protected Holdout CLOSED / NOT_GRANTED; Experiment Gate BLOCK.

No confirmatory computation is reported as completed under the current frozen v1.4.0 contract. No market data or trading orders are involved in this statistical review. Verify claims from repository evidence where possible; do not assume.

## 2. FROZEN CONTRACT IDENTITIES (PROJECT-SUPPLIED; VERIFY)

| Item | Expected identity / status |
|---|---|
| Preregistration SHA-256 (canonical LF) | f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e |
| Task manifest SHA-256 | d71debf1ed2875e151ed3c8a5d7dc47cd21863056e7d603a00ec575d64be6ad6 |
| Seed vectors | 556 = 278 task identities × 2 series |
| Preregistration | v1.4.0-AC11 |
| Task disposition | AC11-TASK-DISPOSITION-v1:DQ1+M04-Option1 |
| Multiplicity policy | AC11_MULTIPLE_TESTING_POLICY:v1.4.0-AC11-mt; Python None means no adjustment; string "none" reportedly invalid |
| Per-series task disposition | acceptance 211; report_only 64; method_inapplicable 3; raw 278 |
| Total matrix | Series A + Series B; 278 raw identities each; 556 total |

Seed allocation supplied by the project:
- development: 2026112701
- calibration: 2026112702
- Series A confirmatory: 555774268 (new seed reportedly generated with OS cryptographic randomness)
- Series B confirmatory: 2026112704 (reserved, reportedly unused)
- consumed/prohibited: 2026112703 (used under superseded v1.1.1, b=7, 26/304 Series A computations, no comp_seed; reuse prohibited)

The reported comp_seed formula is:
(seed_series * 1000003 + dgp_tag * 1000 + method_tag) mod (2^31 - 1).
beta1_true is reportedly ignored (seed independent of beta).

Do not accept any identity or allocation without checking authoritative files and hash/canonicalization rules. Do not use any seed to run confirmatory tests.

## 3. OWNER DECISIONS AND PROPOSED INTERPRETATION

The project decision log is said to contain:

- **D1 — Canonical code:** designate AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed/code/ (RC2) as canonical; RC1 retained read-only. RC2 is described as a versioned respin with byte-identical code except the documented DEFECT-015 source-manifest correction for run_ac11_confirmatory_parallel.py.
- **D2 — Preregistration:** adopt and freeze v1.4.0-AC11, replacing v1.3.0-AC11; changes documented in historical changelog.
- **D3 — AC-N12 / AC-P10:** Reading B; document AC-N12 as a statistical blocker; no coverage computed for AC-N12/AC-P10.
- **D4 — Method set:** 12-method set authoritative; 17-method alternative rejected.
- **D5 — Blockers:** document AC-N12/AC-P10 and the n=300 subsampling limitation.
- **D6 — Seeds:** 2026112703 consumed/prohibited; 2026112704 reserved for Series B; new Series A seed 555774268.
- **D7 — Hashes:** record preregistration and code/source-manifest hashes; project materials previously showed this as in progress.
- **D8 — Conditional authorization:** confirmatory execution allowed only after every governance precondition.
- **D9 — Independent critic:** independent critic status must be APPROVED after review of primary code, data, formulas, and evidence.

Treat this as a summary to verify against the exact log, not as the authoritative source itself.

## 4. REQUIRED STATISTICAL DISTINCTIONS

Maintain strict separation:
- Type I error: false-positive rate;
- power: probability of detecting a true effect;
- multiplicity control: family-wise or other error adjustment;
- CI coverage: empirical coverage versus nominal level;
- economic alpha: economic value net of implementation costs.

**The outstanding statistical purpose of AC-11 is CI coverage under its actual frozen contract.** Passing Type I error, power, multiple-testing tests, security tests, or any economic analysis does not prove CI coverage.

Do not treat the following as confirmatory CI coverage:
- diagnostic or development runs;
- C06-B or PW-HAC;
- synthetic tests;
- R6 security tests;
- Validation A/B results (their scope is Type I/power/multiplicity, not the current CI-coverage contract).

## 5. CORE QUESTIONS

### 5.1 Frozen preregistration and post-development changes

1. Were v1.4.0-AC11 changes genuinely prospective, or do they represent post-hoc rationalization after observing development failures?
2. Is a changelog sufficient, or are independent timestamping, immutable prior versions, disclosure of inspected results, and a defensible decision trail required?
3. Did changing method family, block length, task dispositions, seeds, or acceptance rules compromise confirmatory interpretation?
4. Is RC2 genuinely canonical and are the code/preregistration/task-manifest hashes bound to the exact executable source and task universe?

### 5.2 CI coverage acceptance criteria

1. Identify every nominal coverage level (expected 90%, 95%, 99% only if confirmed by the frozen specification).
2. Determine how Monte Carlo confidence intervals/bands are calculated and whether coverage is accepted when the empirical rate lies within the corresponding MC band around nominal coverage.
3. Assess the MC interval method, replication count, tail handling, and whether the criterion controls false acceptance/rejection appropriately.
4. Identify ambiguity in DGP-specific, method-specific, series-specific, or aggregate acceptance.
5. Determine whether the implementation matches preregistered formulas and whether tests meaningfully detect deviations.

### 5.3 AC-N12 / AC-P10

The owner decision summary states that at n=300 no method from the 12-method set achieves valid coverage for AC-N12. It cites sieve-bootstrap coverage values 0.8841 / 0.9369 / 0.9832 at n_rep=10,000, all outside acceptance, and a studentized t-statistic standard deviation around 1.62 versus nominal 1.0.

Assess:
1. Are these results present, reproducible from published artifacts, and interpreted correctly?
2. Is the failure truly structural for the specified DGP/inference setup, or could another inference method, studentization, scaling, sample-size regime, or long-run variance estimator plausibly work?
3. Is Reading B (documented blocker; no coverage computed) the only defensible disposition under the frozen contract?
4. Is AC-P10 -> AC-N12 mapping correct under the authoritative task manifest?
5. Would testing alternative methods now be exploratory development requiring a new prospective preregistration rather than a silent amendment?

Do not claim universal mathematical impossibility from failure of a finite method set.

### 5.4 Subsampling limitations

Evaluate the claim that at n=300 no single block size b in 4-30 yields acceptable coverage at all three nominal levels across all DGPs. Check whether tested values, DGP set, method definitions, and acceptance bands are adequately documented. Is documenting the blocker defensible, or does the frozen acceptance contract require resolution before AC-11 can be called complete?

### 5.5 Method applicability and task family

1. Are the 3 method_inapplicable task identities per series genuinely inapplicable by mathematical precondition, or are they simply difficult/failing cases?
2. Is excluding them from acceptance while retaining them as explicit dispositions coherent and non-selective?
3. Does the 211 acceptance / 64 report_only / 3 method_inapplicable partition sum correctly to 278 in each series?
4. Is the claim-bearing family 278 task identities per series / 556 total statistically coherent? Does two-series confirmation require both A and B to be executed and reported?
5. Are report_only tasks improperly omitted from family-wise claims or still allowed to inform conclusions?

### 5.6 Multiplicity, TOST, and equivalence

1. Is Python None + the frozen policy ID a valid and unambiguous representation of no adjustment for this particular family?
2. Is no adjustment statistically defensible given the actual confirmatory claims and family structure? Do not assume it is correct merely because frozen.
3. Is TOST/equivalence margin an open item? Does it affect CI-coverage acceptance, multiplicity, or a separate inferential claim? Does it block completion or only a distinct claim?
4. Are family composition and alpha allocation documented without ambiguity?

### 5.7 Seeds and reproducibility

1. Is Series A seed 555774268 generated/recorded adequately? Is OS cryptographic randomness sufficient provenance for seed allocation?
2. Is consumed seed 2026112703 excluded from every confirmatory route and manifest?
3. Is Series B seed 2026112704 genuinely reserved but unused? Verify run logs and seed ledgers. If unused, does the two-series frozen contract make AC-11 incomplete?
4. Are comp_seed derivation, integer overflow/modulo, tag stability, and stream independence correct?
5. Is seed provenance independent enough to prevent selective reruns or seed shopping?

### 5.8 Validation A/B

Check whether Validation A/B outputs are clearly confined to Type I error, power, and multiplicity claims. Identify any text that improperly uses those results as evidence of CI coverage or AC-11 completion.

## 6. PROPOSED COMPLETION DISPOSITION

Proposed disposition:
- AC-11 may be marked administratively completed with explicit blockers (AC-N12/AC-P10 and subsampling family);
- COMPLETED must not mean unconditional PASS;
- failures/blockers must remain visible and not be forced into PASS;
- confirmatory execution still requires all governance preconditions, independent critic signoff, owner authorization, and gate transitions.

Evaluate:
1. Is this disposition statistically defensible?
2. Can AC-11 be called completed if a required DGP has no valid CI method under the frozen contract?
3. Does the answer depend on the wording of the original acceptance specification (e.g. whether every DGP/method is a hard acceptance item)?
4. What exact status vocabulary should be used to avoid equating administrative closure with statistical PASS?
5. Should alternate methods or larger n be explored before closure, and if so under what new preregistration / data-splitting protocol?

## 7. REQUIRED REPORT

Produce a detailed report with:
- reviewer identity / organization and review date;
- package version R6-ReviewB-GitHub-v1;
- pinned commit inspected and any supplemental commits;
- exact commit-pinned files, preregistration clauses, code paths/formulas, and evidence URLs;
- evidence unavailable from GitHub;
- alternative methods, limitations, and explicit verdict: STATISTICALLY_DEFENSIBLE / NOT_STATISTICALLY_DEFENSIBLE / BLOCKED.

For each material finding include severity, reasoning, consequence, and evidence classification: independently verified from pinned GitHub; inferred from accessible source but not independently reproduced; project assertion only; or not verifiable from GitHub.

Clearly distinguish:
- administrative/documentary closure;
- technical execution completeness;
- statistical acceptance;
- confirmatory authorization.

Explicitly state whether Series B was executed; do not infer this from reservation alone. Give a clear answer on whether AC-11 can be considered statistically complete under the frozen contract. Disclose conflicts and prior involvement. Do not fabricate approval and do not decide for the owner.

## 8. GOVERNANCE INVARIANTS

Remain unchanged:
- Research Status PAUSED; STOP files STOP;
- can_run_confirmatory = NOT ALLOW;
- confirmatory_status = BLOCKED;
- d9_approval_status = PENDING; critic_status = PENDING;
- Protected Holdout CLOSED / NOT_GRANTED; Experiment Gate BLOCK.

No confirmatory execution, holdout access, seed consumption, governance transition, or strategy/trading activity is authorized by this review.

**END OF REVIEW B**
