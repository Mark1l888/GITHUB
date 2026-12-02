# AC-11 Owner Decisions Log — HYBRID 3.0

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\`  
**Date:** 2026-11-29  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Nature:** APPEND-ONLY record of owner decisions taken for AC-11.  
**Source of authority:** Owner Final Decision Package (D1–D9) as issued in the AC-11 Final Authorization & Pre-Launch Mission.  
**Status:** DECISIONS RECORDED — confirmatory execution remains NOT ELIGIBLE until governance preconditions are met.

---

## Convention

Each entry records: decision id, formulation, option taken, rationale, and consequences. Entries are appended only; prior entries are never edited or removed.

---

## Entry D1 — Canonical code (DEFECT-008)

**Formulation:** Designate one canonical AC-11 code version whose SHA-256 is recorded in the execution manifest and used for all confirmatory calculations and checkpoint/resume provenance; archive the other versions read-only (never delete).

**Option taken:** A — Designate `AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` (release candidate RC2, consistency respin of RC1) as the sole canonical code base.

**Rationale:**
- RC2 is a versioned respin of RC1; all RC2 code files are byte-identical to RC1 (release notes §"RC2 — Release Consistency Respin"). No source code, statistical method, acceptance criterion, or governance setting changed between RC1 and RC2.
- RC2 fixes the residual DEFECT-015: the top-level `AC11_SOURCE_MANIFEST_SHA256.json` now contains the correct hash for `run_ac11_confirmatory_parallel.py` (`88e1d4f4…`) and `_manifest_hash` `28913cf6…`, byte-consistent with `code\SHA256_MANIFEST.json`.
- RC1 (directory and ZIP) preserved unmodified read-only; never used as a source of executable code.
- Single source of truth eliminates version ambiguity that would invalidate provenance / SHA-256 linkage.

**Consequences:**
- RC2 source manifest (`28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`) recorded in execution manifest.
- RC2 ZIP SHA-256 verified: `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c` (matches expected canonical value).
- All 8 executable modules' file hashes match `code\SHA256_MANIFEST.json` (verified by `test_manifest_gate.py`).
- `make_manifest.py` is a legacy standalone helper (references a different staging directory), not part of the canonical runtime; correctly excluded from the source manifest.

---

## Entry D2 — Preregistration (v1.4.0-AC11)

**Formulation:** v1.4.0-AC11 becomes the new prospective normative preregistration, replacing v1.3.0-AC11 for the future confirmatory experiment. v1.1.0-FIXED, v1.1.1, v1.2.0 and v1.3.0 are preserved in the historical archive. v1.4.0 openly documents all changes made after receiving previous results. No claim that changes were part of the original preregistration unless true.

**Option taken:** Adopt v1.4.0-AC11 as the new preregistration (this log entry and the finalized document `AC11_PREREGISTRATION_V1_4_0_AC11.md`).

**Rationale:**
- v1.3.0-AC11 §2 element 13 still designates `2026112703` as a "new, independent" confirmatory seed — contradicted by physical evidence (seed consumed: 26/304 Series A computations under v1.1.1-AC11, b=7, no comp_seed). Must be amended.
- Block-length contradiction (b=6 vs b=7) resolved: b=6 = floor(300^(1/3)) canonical; b=7 was an arithmetic error physically used in Series A, not canonical.
- Method-family change (subsampling family cannot be met at n=300) made after development evidence was seen; recorded explicitly as an owner decision.
- All changes enumerated in the preregistration's historical changelog (§17) with reason and normative status; every change is prospective, versioned and transparent.

**Consequences:**
- v1.4.0-AC11 is FROZEN (not DRAFT) after SHA-256 fixation; SHA-256 recorded before any confirmatory calculation.
- v1.3.0-AC11 remains FIXED (historical), SHA-256 `51F7EA466753B4ECB0468B3FBE4EB6810459A4BC816564112EB151F5E7AF0701`.
- v1.4.0-AC11 prospectively governs confirmatory Series A (new seed) and Series B (2026112704).

---

## Entry D3 — AC-N12 / AC-P10 (Reading B)

**Formulation:** Confirm whether AC-N12 (and AC-P10, which maps to AC-N12) is (Reading A) a required size-valid DGP for which CI coverage must be computed and must pass, or (Reading B) a documented statistical blocker for which no coverage is computed and AC-11 may complete with the blocker documented.

**Option taken:** Reading B.

**Rationale:**
- Empirical evidence: no CI method achieves valid coverage on AC-N12 at n=300 (sieve bootstrap, closest performer, reaches 0.8841/0.9369/0.9832 at n_rep=10,000, failing all three levels; root cause: studentized t-statistic std ≈ 1.62 vs nominal 1.0 — structural, not merely finite-n).
- Reading A would make AC-11 infeasible at n=300 (would require an owner-approved redesign — sample size beyond n=300 or a different inference approach — outside this preregistration).
- Reading B is what the rc2 code implements (AC-N12/AC-P10 removed from `DGP_SIZE_VALID_CI`, DEFECT-001).
- No claim of universal mathematical impossibility for any future method is made without a corresponding proof (Reading B documents a limitation of the tested methods at n=300 only).

**Consequences:**
- No CI coverage computed for AC-N12 / AC-P10; documented as genuine blockers with evidence (§5 of preregistration).
- COMPLETED does NOT mean unconditional PASS; genuine failures documented honestly, not forced to PASS.

---

## Entry D4 — Method set (DEFECT-012)

**Formulation:** Confirm whether the 12-method set from v1.3.0-AC11 (9 bootstrap/wild/subsampling + 3 HAC; `subsampling_studentized` with b=6; sieve NOT implemented) is authoritative, or whether the v1.1.0-FIXED 17-method set governs.

**Option taken:** A — 12-method set (v1.3.0-AC11 / rc2 code) is authoritative.

**Rationale:**
- Matches implemented code and tests.
- The 17-method set includes methods that cannot produce studentized CI coverage (permutation, hc_robust) and hac_fixedb_kv (size-invalid everywhere) and subsampling b=7 (arithmetic error).
- The 12-method set is the statistically coherent, implemented set: HAC (3) + bootstrap/wild/bootstrap/subsampling (9).

**Consequences:**
- No return to the 17-method set; no methods added without separate scientific justification.
- Sieve bootstrap remains investigation-only (FAILS AC-N12), not part of the 12-method confirmatory set.

---

## Entry D5 — Documented blockers (subsampling family; AC-N12/AC-P10)

**Formulation:** Document subsampling-family and AC-N12/AC-P10 as real limitations. COMPLETED does not mean unconditional PASS. If a mandatory family does not satisfy the criteria, the report must honestly reflect this.

**Option taken:** Accept — document both as genuine blockers with evidence.

**Rationale:**
- Subsampling at n=300 cannot achieve consistent coverage across all DGPs (no single b achieves coverage within MC CI at all three levels across all DGPs; on AC-N6, AC-N8, AC-N12 no b works at any level, tested b=4–30). The subsampling method-family requirement (≥1 passing method×DGP at all 3 levels) CANNOT BE MET at n=300.
- AC-N12 / AC-P10: all methods SIZE_INVALID or METHOD_INAPPLICABLE; no coverage computed.
- Both documented with evidence (preregistration §5), not forced to PASS.

**Consequences:**
- Honest failure reporting: a method×DGP that fails is reported FAIL, not forced to PASS.
- A required combination that objectively cannot achieve coverage is documented as a blocker with evidence.

---

## Entry D6 — Seed allocation (confirmatory Series A / B)

**Formulation:** Determine confirmatory Series A / B seeding given `2026112703` is physically consumed (26/304 Series A under v1.1.1-AC11, b=7, no comp_seed) and `2026112704` is unused.

**Option taken:**
- `2026112703` — CONSUMED. Re-use prohibited. Not "fresh"; not re-presented as confirmatory.
- `2026112704` — RESERVED, UNUSED. Preserved for Series B.
- New Series A seed: **555774268**, generated via OS cryptographic randomness (`secrets.randbelow(2^31 - 2) + 1`), verified collision-free against all known base seeds, with derive_dgp_seed / comp_seed independence verified between Series A and Series B (153 compute cells each; cross-series value spaces fully disjoint).

**Rationale:**
- D6 mandates a new independent Series A seed generated by `secrets` (OS crypto), not date/time/`hash()`/arbitrary constant.
- `2026112703` is physically used; fresh status not restored by renaming a checkpoint.
- `2026112704` reserved for Series B; two-series principle requires independent fresh seeds (new Series A + reserved Series B).
- No development/calibration seeds (2026112701/0702) repurposed for confirmatory.

**Consequences:**
- New seed fixed in preregistration v1.4.0-AC11 before SHA-256 fixation.
- Seed provenance, selection algorithm and timestamp recorded in `AC11_SEED_HISTORY.md`.
- No multiple seeds generated for result-shopping; single candidate documented.
- Confirmatory Series A uses seed 555774268; Series B uses seed 2026112704 (documented in runbook via `--seed` override).

---

## Entry D7 — SHA-256 (code manifest + preregistration)

**Formulation:** RC2 code manifest and top-level source manifest must be fully agreed. Use actual executable file hashes. Include all imported modules, configurations and runner dependencies. Fix final preregistration hash and code hash before computations.

**Option taken:** A — Record preregistration SHA-256, record code manifest hash, regenerate top-level source manifest against rc2-fixed code (already consistent in RC2).

**Rationale:**
- RC2 fixed the residual DEFECT-015 (stale top-level manifest in RC1). RC2 top-level `AC11_SOURCE_MANIFEST_SHA256.json` now matches `code\SHA256_MANIFEST.json`.
- All 8 executable modules covered by `code\SHA256_MANIFEST.json` (`ac11_runner_common.py`, both runners, `dgp_ac.py`, `stats_ac.py`, `stats_ac_ci.py`, `dev_tasks.py`, `run_main_wrapper.py`).
- `make_manifest.py` excluded (legacy standalone helper, not imported by runners).
- Preregistration SHA-256 fixed before any confirmatory calculation; stored in execution manifest.

**Consequences:**
- `AC11_SOURCE_MANIFEST_SHA256.json` (manifest hash `28913cf6…`) recorded in execution manifest.
- Preregistration SHA-256 recorded in `AC11_PREREGISTRATION_SHA256.txt` after v1.4.0-AC11 fixation.

---

## Entry D8 — Confirmatory authorization (conditional)

**Formulation:** Owner permits preparation and subsequent execution of Series A and Series B, but ONLY after ALL normative, technical and governance preconditions are satisfied. Conditional permission; does not bypass the Experiment Gate.

**Option taken:** A — Permit confirmatory execution contingent on ALL of: Research Status lifted from PAUSED, `autonomous_stop.txt` addressed per governance, `can_run_confirmatory = ALLOW`, critic signoff = APPROVED, preregistration SHA-256 recorded, canonical code version designated (RC2), seed allocation resolved (new Series A seed + reserved Series B seed).

**Rationale:**
- Confirmatory A+B are the basis for AC-11 COMPLETED. Execution without preconditions would violate the preregistration and governance.
- The runner enforces the Experiment Gate fail-closed in `main()` (DEFECT-007).

**Consequences:**
- No confirmatory computation may start until every gate check passes.
- Series B not skipped due to unfavorable Series A outcome; no changes to methods/criteria/DGP scope/parameters between series.
- Stop permitted only at pre-defined stop conditions, technical error, or protocol violation; all stops documented.

---

## Entry D9 — Independent critic signoff

**Formulation:** Independent critic signoff = APPROVED is mandatory before confirmatory execution. Prohibited: self-assigning `critic_signoff=APPROVED`; mimicking an independent auditor; treating own tests as independent verification; skipping mandatory external verification.

**Option taken:** A — Require independent critic signoff = APPROVED (independent critic reviews primary data, code, formulas and evidence independently).

**Rationale:**
- `ExperimentGate.can_run_confirmatory` returns BLOCK unless `critic_signoff == 'APPROVED'` with `critic_id` and an approved review (verified by `test_manifest_gate.py`).
- The final package will be transferred to ChatGPT/OpenAI for separate verification of RC2, preregistration, statistical logic and seed provenance (independent audit bundle).
- This agent does NOT and cannot APPROVE critic signoff; status remains PENDING until the external critic signs.

**Consequences:**
- `INDEPENDENT CRITIC: PENDING` until real external APPROVED signoff.
- Confirmatory eligibility remains NOT ELIGIBLE until critic APPROVED + both preflights pass.
- No governance change (lifting PAUSED, `can_run_confirmatory = ALLOW`) applied before real independent APPROVED signoff + successful preflight.

---

## Governance preconditions summary (all must hold before confirmatory)

| Precondition | Required state | Decided by | Current (this log) |
|---|---|---|---|
| Canonical code version | RC2 designated | Owner (D1) | DONE (RC2) |
| Preregistration | v1.4.0-AC11 FROZEN, SHA-256 recorded | Owner (D2) | In progress |
| AC-N12 / AC-P10 scope | Reading B confirmed | Owner (D3) | DONE (Reading B) |
| Method set | 12 methods confirmed | Owner (D4) | DONE (12 methods) |
| Documented blockers | Subsampling + AC-N12/P10 documented | Owner (D5) | DONE |
| Seed allocation | New Series A (555774268) + Series B (2026112704) reserved | Owner (D6) | DONE |
| SHA-256 | Code + preregistration hashes recorded | Owner (D7) | In progress |
| Confirmatory authorization | Conditional, all preconditions | Owner (D8) | DONE (conditional) |
| Critic signoff | APPROVED (independent) | Independent critic (D9) | PENDING |
| Research Status | Lifted from PAUSED | Owner/governance | NOT DONE (PAUSED) |
| can_run_confirmatory | ALLOW | Authorized governance | NOT DONE (NOT ALLOW) |
| autonomous_stop.txt | Addressed per governance | Governance | NOT DONE (STOP) |

*No confirmatory execution may proceed until ALL conditions are met. This log does not authorize, create, or simulate any approval.*

--- End of AC11_OWNER_DECISIONS_LOG.md ---
