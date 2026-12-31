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

## Entry D10 — AC-P6 × Subsampling Applicability (Decision M-04)

**Formulation:** How should the three AC-P6 × `subsampling_studentized` task entries (beta1 = 0.10, 0.20, 0.40) be classified for confirmatory computation and PASS evaluation?

**Option taken:** Option 1 — Classify all three AC-P6 × `subsampling_studentized` task entries as `METHOD_INAPPLICABLE` (Decision M-04).

**Rationale:**
- Frozen preregistration v1.4.0 §3.7 explicitly identifies AC-N6, AC-N8 and AC-N12 as excluded from the applicable subsampling scope.
- Canonical RC2 implementation delegates AC-P6 to the AC-N8 heavy-tail DGP generator.
- The owner therefore selects the same inapplicability classification for AC-P6 × subsampling.
- AC-P6 is not explicitly named in frozen §3.7. Applying the AC-N8 subsampling restriction to AC-P6 is an explicit owner interpretation based on implementation-level DGP delegation, not literal frozen-preregistration wording.

**Consequences:**
- The three entries remain in the raw RC2 task inventory.
- They are excluded from confirmatory computation and PASS evaluation under this owner interpretation.
- Their exclusion must remain transparently documented in audit and reporting artifacts.
- No other task identities are excluded by M-04.

**Working task-set arithmetic under M-04:**

| Category | Count |
|---|---:|
| Raw RC2 enumeration | 278 |
| AC-P6 × subsampling inapplicable | 3 |
| Working applicable set | 275 |
| Report-only beta1=0.10 | 64 |
| Non-report-only applicable | 211 |
| Applicable subsampling | 23 |
| Core acceptance-evaluable | 188 |

The value 275 is a working applicable task-set count under this owner interpretation. It is not an approved final manifest denominator.

**Separate unresolved matters:**
- Option A / CRN remains the selected seed policy.
- Formal amendment remains `DRAFT — NOT APPROVED — NOT EFFECTIVE`.
- Final task manifest remains `NOT APPROVED`.
- D9 critic signoff remains pending.
- No execution authorization is granted by M-04.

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

---

## Entry OD-1 through OD-5 — Owner-approved decisions (recorded 2026-12-06)

**Formulation:** Record owner-approved choices for decisions OD-1 through OD-5 (owner-approved OD-1–OD-5), as determined by the project owner. This entry is appended per the append-only convention; prior entries D1–D10 are not edited, removed, or replaced.

**Date recorded:** 2026-12-06  
**Authority:** Project owner explicit approval (OD-1 = B, OD-2 = C, OD-3 = D, OD-4 = C, OD-5 = B).  
**Status:** DECISIONS RECORDED — confirmatory execution remains NOT ELIGIBLE until governance preconditions are met.

---

### OD-1 — D1 line 27 interpretation (Version B identity vs manifest consistency)

**Option taken:** B — D1 line 27 recorded only manifest/folder consistency (DEFECT-015 fix: top-level `AC11_SOURCE_MANIFEST_SHA256.json` now contains the correct hash for `run_ac11_confirmatory_parallel.py` `88e1d4f4…` and `_manifest_hash` `28913cf6…`, byte-consistent with `code\SHA256_MANIFEST.json`). It does NOT record standalone approval of Version B (`88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0`) as confirmatory parallel-runner identity.

**Rationale:**
- Line 27 contains no "approve", "select", "designate", or "canonical parallel-runner identity" language; no full 64-hex digest; no test output.
- Line 244 disclaimer: the log "does not authorize, create, or simulate any approval."
- Operative decision (line 23) designates the RC2 directory as sole canonical code base, not a runner identity.
- Owner intent for line 27 remains unknown; this is a cautious interpretation of available evidence, not a proven fact of historical owner intent.
- Version B is not considered approved, nor definitively excluded. Canonical runner identity remains open.

**Consequences:** Canonical runner identity remains open; a separate runner-identity decision is still required. Does not establish Version B as canonical runner. Does not waive Version B's verified defects (consumed seed `2026112703`, superseded `v1.3.0-AC11` binding, hardcoded `critic_signoff=None`). Does not authorize confirmatory execution.

---

### OD-2 — Authoritative manifest for RC2

**Option taken:** C — Neither `28913cf6…` nor `e86c052e…` is recognized as canonical RC2 manifest on the current evidence chain; canonical RC2 manifest identity remains open.

**Rationale:**
- Established contradiction preserved: RC2-linked `28913cf6…` binds Version B (`88E1D4F4…`) + stale serial `F9601335…` (8 modules) and is bound by frozen preregistration v1.4.0 line 9; RC3-era `e86c052e…` binds Version A (`6B189785…`) + canonical serial `DDB5E58C…` (9 modules) and is bound only by RC3-DRAFT locks.
- No document reconciles which manifest governs frozen RC2. No owner approval establishes either manifest as authoritative.
- Asserting either manifest as authoritative would exceed the available evidence.

**Consequences:** No manifest/runner binding asserted for RC2. Does not approve any manifest as final or canonical. Does not bind any runner to RC2. Does not authorize execution.

---

### OD-3 — Authoritative release lock for RC2

**Option taken:** D — None of the detected release locks is recognized as authoritative for RC2 confirmatory execution against frozen preregistration v1.4.0.

**Rationale:**
- L1 (`EA3582A8…`) and L2 (`B73E32A0…`) both claim `lock_version: v1.4.1-rc3` / `protocol_version: v1.4.1-RC3-DRAFT` but bind different manifests and different preregistration SHAs — internal inconsistency.
- L4/L4b candidates (`B9F12686…` / `CDA1CD79…`) bind frozen preregistration `F79AFAF6…` but are CANDIDATE — NOT APPROVED, NOT CANONICAL.
- No lock binds RC2 manifest `28913cf6…`. No lock contains literal runner hashes.
- No canonical lock assigned without proven normative connection.

**Consequences:** Lock gap remains open and documented. Does not approve any release lock. Does not treat any DRAFT or CANDIDATE lock as valid. Does not authorize execution.

---

### OD-4 — comp_seed formula (with vs without btag)

**Option taken:** C — Governance/amendment unresolved; seed conflict remains open. Technical conflict established as FACT: frozen preregistration §2 element 20 (line 74) specifies a 3-argument `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)` with no `beta1_true` and no `btag`, while Version A / Serial implement a 4-argument `comp_seed` adding `btag = int(round(float(beta1_true) * 1000))`. Version B matches the frozen formula literally but pairs it with the consumed seed `2026112703` and superseded `v1.3.0-AC11` binding.

**Rationale:**
- The conflict between the frozen 3-argument formula and the beta-aware 4-argument implementation is verified as FACT across all three runner variants.
- No implementation is declared automatically compliant with frozen preregistration.
- Formal amendment draft exists (`DRAFT — NOT APPROVED — NOT EFFECTIVE`); no amendment is approved by this decision.
- Formal conflict resolution and any amendment remain separate unresolved questions requiring separate owner/governance action.

**Consequences:** No change to seed architecture; no runner seed architecture declared compliant. Does not approve any amendment. Does not change the frozen preregistration. Does not authorize execution.

---

### OD-5 — Runtime verify_release_lock() enforcement

**Option taken:** B — Confirmatory execution is prohibited until genuine runtime lock enforcement exists. `verify_release_lock()` (or equivalent runtime lock enforcement) must be integrated and called before any confirmatory run.

**Rationale:**
- `verify_release_lock()` is defined only in the handoff `ac11_runner_common.py` (L840–929), absent from RC2 common, and never called in any runner (Version A, Version B, Canonical Serial, Stale Serial).
- No runner cryptographically binds to any release lock at execution time; locks exist only as static documents.
- All five runtime enforcement requirements must hold: (1) checking function in the common module of exactly the selected runner; (2) actually called from `main()` of that selected runner; (3) call executes before any confirmatory computation and RNG-consuming operation; (4) check covers owner-approved runner identity, file hashes and protocol identity — noting current `RELEASE_LOCK_PROTOCOL = "v1.4.1-RC3-DRAFT"` would fail-closed against `v1.4.0-AC11`; (5) any mismatch produces fail-closed blocking.
- Function definition or standalone check outside the real execution path is not runtime enforcement.

**Consequences:** Confirmatory execution blocked until runtime enforcement is implemented and verified. Does not authorize confirmatory execution. Does not modify any runner source file. Does not approve any release lock. Does not change any governance state.

---

### Scope and limitations of OD-1 through OD-5

OD-1 through OD-5, individually and collectively, do NOT:
- resolve confirmatory execution;
- approve any manifest;
- approve any runner as canonical;
- approve any release lock;
- approve any multiplicity denominator;
- approve any formal amendment.

All governance preconditions remain unchanged: Research Status = PAUSED; STOP files = STOP; `can_run_confirmatory` = NOT ALLOW; critic signoff = PENDING; Layer 2 = NOT READY; Layer 3 = NOT PRESENT; AC-11 PASS = NOT ESTABLISHED. Confirmatory execution remains NOT ELIGIBLE until ALL governance preconditions are met.

---

### M-13 — Serial runner identity mismatch in M-04 supporting record (unresolved)

**Formulation:** AC-11 D10 M-04 supporting record mixes two serial runner identities: canonical serial `ddb5e58c…` (cited in `AC11_D10_M04_OWNER_DECISION_RECORD.md` L31/L38 against `DGP_SIZE_VALID_CI` lines 491/500/509) and RC2-folder serial `f9601335…` (same entries at lines 469/478/487).

**Status:** UNRESOLVED — M-13 remains not resolved. VERIFIED defect pending a separate append-only erratum.

**Rationale:** M-13 is a supporting-record serial identity mismatch, independently verified as a defect. Correction of M-04 is a documentation/remediation action, not part of OD-1–OD-5 scope. M-04 must not be treated as manifest provenance until corrected via separate append-only erratum.

**Consequences:** M-13 remains unresolved and requires a separate append-only erratum. Does not alter D1–D10 or any prior entry. Does not authorize execution.

---

*No confirmatory execution may proceed until ALL conditions are met. This log does not authorize, create, or simulate any approval.*

--- End of AC11_OWNER_DECISIONS_LOG.md ---

### M-13 ERRATUM - OWNER APPROVAL AND RATIFICATION RECORD
Appended to AC11_OWNER_DECISIONS_LOG.md on 2026-12-06 per explicit owner approval. Append-only extension; the original log content above is unchanged byte-for-byte.

#### A. Owner approval and adoption record

- Date: 2026-12-06
- Owner approval: explicitly granted in this conversation for M-13 erratum append-only incorporation into the authoritative Owner Decisions Log
- Source artifact path: D:/ft_userdata/AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md
- Source artifact SHA-256: B341EF6A4F8DED77563964CA10ACF8F7F78BFEC932D482571F20A10B9ECDC7DB
- Source artifact size: 20,542 bytes
- Associated forensic reconstruction report (read-only, not incorporated into the log): D:/ft_userdata/AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md
- Associated forensic report SHA-256: E7BBCEDD3D4B86E0AE4E36C05DA8CF9EAEDC9424F655BEB540C4D6EB88084156
- Associated forensic report size: 29,314 bytes
- Adoption scope: documentary provenance correction only (M-13 serial-runner provenance attribution in the M-04 supporting record)

The embedded DRAFT - NOT APPROVED - NOT EFFECTIVE labels and statements such as NOT appended in the reproduced source draft describe the draft status before this approval and incorporation. They are preserved as historical source text and are superseded prospectively by the ratification record in Section C following the reproduced erratum.

#### B. Complete approved erratum

# AC-11 D10 Stage M-13 — Append-Only Erratum Draft (PROPOSED — NOT APPROVED — NOT EFFECTIVE)

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Stage:** D10 — M-13 Errata  
**Erratum ID:** M-13-ERRATUM-DRAFT-001  
**Status:** DRAFT — NOT APPROVED — NOT EFFECTIVE — FOR OWNER REVIEW ONLY  
**Date:** 2026-12-06  
**Mode:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP  
**Document relationship:** SEPARATE document. This erratum is NOT appended to `AC11_OWNER_DECISIONS_LOG.md`. It does not modify, replace, or rewrite the original M-04 entry (D10, lines 186–224 of the Owner Decisions Log). It does not approve any amendment, manifest, runner, release lock, or execution.

---

## 1. Purpose

This draft proposes a narrow, factual, append-only erratum correcting a verified serial-runner identity mismatch in the M-04 supporting record (`AC11_D10_M04_OWNER_DECISION_RECORD.md`), identified as defect M-13 in the Owner Decisions Log (lines 342–352). The erratum corrects provenance attribution only; it does not alter the M-04 decision, its rationale, or any historical wording.

---

## 2. Original M-04 supporting-record defect (precisely identified)

### 2.1 Defect statement

The M-04 supporting record `AC11_D10_M04_OWNER_DECISION_RECORD.md` exists in multiple copies that attribute different serial-runner identities to the same `run_ac11_confirmatory.py` / `DGP_SIZE_VALID_CI` references, while both copies apply the source record's own label "canonical RC2" to the cited runner:

| Copy location | File size | L31 (S4) `DGP_SIZE_VALID_CI` lines cited | L38 `run_ac11_confirmatory.py` SHA-256 cited | Serial-runner identity implied |
|---------------|-----------|------------------------------------------|----------------------------------------------|-------------------------------|
| `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 bytes | 491, 500, 509 | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | R1 — current handoff serial-runner file identity |
| `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 bytes | 491, 500, 509 | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | R1 — current handoff serial-runner file identity (R1; byte-identical copy) |
| `D:\ft_userdata\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,058 bytes | 469, 478, 487 | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | R2 — historical serial-runner copy located in the RC2 canonical-code directory (R2) |

The two line-number sets are mutually exclusive: 491/500/509 match R1's actual AC-P6 map-key entries; 469/478/487 match R2's actual AC-P6 map-key entries. A single `run_ac11_confirmatory.py` reference cannot simultaneously have both SHA-256 identities and both line-number sets.

Physical-copy diff between copy 1 and copy 3: exactly five lines differ — 31, 38, 59, 60, and 61. The 26-byte size difference (14,084 vs 14,058 bytes) is entirely at line 38 (copy 1 adds the `(canonical RC2, verified.)` qualifier there); the digest strings and line-number strings on the other changed lines are equal in length.

### 2.2 What is mixed / incorrectly attributed

- Both S4 table rows (L31) in every copy use the source record's own label `Canonical RC2 \`run_ac11_confirmatory.py\``. Only copy 1's L38 adds the qualifier `(canonical RC2, verified.)`; copy 3's L38 cites the R2 digest without that qualifier. These are labels in the source record, not owner approval of any runner.
- Copy 3 is the historical serial-runner copy located in the RC2 canonical-code directory. Its own cited line references 469/478/487 are consistent with R2. The disagreement is between physical copy sets, not within copy 3.

No single copy contains both hashes; the mix-up exists across copies of the same supporting record. M-13 (Owner Decisions Log lines 342–352) correctly identifies this as an unresolved defect.

---

## 3. Correct serial-runner identities and hashes

| Identity | Path | SHA-256 | Size (bytes) | Notes |
|----------|------|---------|--------------|-------|
| R1 — current handoff serial-runner file identity | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` | `DDB5E58C782587E4841192A68182E6B87E19C4F616BE8E967C8AC7D5543F513F` | 65,320 | AC-P6 × subsampling_studentized entries at `DGP_SIZE_VALID_CI` map-key lines 491, 500, 509 |
| R2 — historical serial-runner copy located in the RC2 canonical-code directory | `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\run_ac11_confirmatory.py` | `F9601335AE5C56BE0E6DF4899203F0FD3766D9D0E3CEE9A12E67CD33C4F353EC` | 53,474 | Historical copy; AC-P6 × subsampling_studentized entries at map-key lines 469, 478, 487 |
| Version A parallel runner (identity control, not part of defect) | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` | `6B1897858D944DC7D9F534BC7E7F5A41014B428CD28A304F3A473FEC3EDE809D` | 112,375 | Must not be conflated with either serial runner |
| Version B parallel runner (identity control, not part of defect) | Reference hash only | `88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0` | — | Must not be conflated with either serial runner |

R1 ≠ R2 (different hashes, different sizes, different line numbers). R3 and R4 are parallel runners, distinct from R1 and R2, and are not implicated in M-13.

**Map-key vs method-literal line precision.** The line numbers cited in the M-04 record (L31) and in Section 3 of this erratum are the AC-P6 `DGP_SIZE_VALID_CI` **map-key** lines, not the direct line positions of the `subsampling_studentized` method literals:
- R1: map keys 491, 500, 509; `subsampling_studentized` literals 497, 506, 515.
- R2: map keys 469, 478, 487; `subsampling_studentized` literals 475, 484, 493.
The map-key and literal lines differ; map-key references must not be described as the line positions of the `subsampling_studentized` literals.

---

## 4. Verified facts vs interpretations

### Verified facts
- `AC11_D10_M04_OWNER_DECISION_RECORD.md` exists in at least three physical copies (two byte-identical, one differing), with different serial-runner SHA-256 values cited at L38 and different `DGP_SIZE_VALID_CI` line numbers cited at L31 (S4).
- R1 and R2 are different files with different SHA-256 digests and sizes; their AC-P6 × subsampling_studentized entries occur at different line numbers.
- The Owner Decisions Log M-04 D10 entry (lines 186–224) and M-13 entry (lines 342–352) are part of the authoritative log and were not modified. Measured authoritative-log identity supporting the audit's read-only verification: SHA-256 `06F16B51F20B36A07CAD25E016A3754AC3DB0E5D5E944A5ABEE632A5D384F44A`, 24,920 bytes. This single measured hash supports the read-only check; it does not by itself prove every historical state.
- `dgp_AC_P6_heavy_tails` (`dgp_ac.py` lines 314–316) delegates to `dgp_AC_N8_heavy_tails` — verified by direct reading of the current handoff source in this separate reviewer session.
- Frozen preregistration §3.7 explicitly names AC-N6, AC-N8, AC-N12 and does not mention AC-P6.

### Interpretations (not facts)
- The characterization of the M-04 classification as an "owner interpretation extending §3.7 to AC-P6 by structural inheritance" is an interpretation recorded in M-04 D10 line 196 and the M-04 supporting record section 3; it is not a verbatim preregistration clause.
- Whether `ddb5e58c…` (R1) or `f9601335…` (R2) should be treated as the authoritative provenance source for M-04's DGP citation is an open provenance question; this erratum does not select either.
- OD-1 does not approve Version B as canonical parallel runner, nor definitively exclude it; canonical runner identity remains open.
- OD-2 does not recognize either `28913cf6…` or `e86c052e…` as canonical RC2 manifest.

---

## 5. Original M-04 decision and historical wording — preserved unchanged

The original M-04 entry (Owner Decisions Log D10, lines 186–224) is reproduced below as an abridged, paraphrased excerpt for reference only — it is **not** a verbatim quotation, quotation marks are not used to claim verbatim text, and the original entry is unchanged. This erratum does **not** edit, remove, replace, or rewrite it:

> **Entry D10 — AC-P6 × Subsampling Applicability (Decision M-04)**  
> **Formulation:** How should the three AC-P6 × `subsampling_studentized` task entries (beta1 = 0.10, 0.20, 0.40) be classified for confirmatory computation and PASS evaluation?  
> **Option taken:** Option 1 — Classify all three AC-P6 × `subsampling_studentized` task entries as `METHOD_INAPPLICABLE` (Decision M-04).  
> **Rationale:** Frozen preregistration v1.4.0 §3.7 explicitly identifies AC-N6, AC-N8 and AC-N12 as excluded from the applicable subsampling scope. Canonical RC2 implementation delegates AC-P6 to the AC-N8 heavy-tail DGP generator. The owner therefore selects the same inapplicability classification for AC-P6. AC-P6 is not explicitly named in frozen §3.7. Applying the AC-N8 subsampling restriction to AC-P6 is an explicit owner interpretation based on implementation-level DGP delegation, not literal frozen-preregistration wording.

This erratum leaves that entry exactly as recorded, per the append-only convention (prior entries are never edited or removed).

---

## 6. M-04 classification rationale — validity assessment

**The M-04 Option 1 (`METHOD_INAPPLICABLE`) classification rationale remains valid.** The rationale rests on:

1. Frozen preregistration v1.4.0 §3.7 (AC-N6/N8/N12 exclusion; AC-P6 not named — owner interpretation).
2. AC-P6 → AC-N8 delegation in `dgp_ac.py` lines 314–316 (verified by direct reading).
3. Documented prior-investigation blocker under tested b=4–30 conditions at n=300 for the specified DGPs (AC-N6, AC-N8, AC-N12) and Monte Carlo CI criteria (§5.2): no tested b works on AC-N6/N8/N12 at any level. Simple DGPs can work with DGP-appropriate b values of 8–15. §5.2 documents these prior-investigation results under tested conditions; it is not universal mathematical proof. The disclaimer against claiming universal mathematical impossibility for any future method without a corresponding proof is in §4.2, line 139.

None of these supports depends on the serial-runner identity cited in the supporting record. The M-13 defect is a provenance-citation error; it does not invalidate the M-04 decision or its reasoning. No reconsideration of M-04 is required on account of M-13.

---

## 7. Issues left intentionally open

This erratum does not resolve, and leaves open:

1. **Which manifest governs RC2** (OD-2 open): neither `28913cf6…` nor `e86c052e…` is recognized as canonical RC2 manifest on the current evidence chain.
2. **Canonical runner identity** (OD-1 open): neither Version A nor Version B parallel runner is approved as canonical; no serial runner is designated canonical by OD-1–OD-5.
3. **Which copy of `AC11_D10_M04_OWNER_DECISION_RECORD.md` is authoritative**: the file is not indexed in the handoff manifest; which copy (if any) the owner intends as the provenance source is not established by this erratum.
4. **Whether `ddb5e58c…` (R1) or `f9601335…` (R2) should anchor M-04's DGP citation**: left as a provenance question for owner/governance determination.
5. **Final task manifest denominator (275)**: remains `PENDING FINAL MANIFEST APPROVAL`; not an approved denominator (M-04 record section 8).
6. **OD-3 release-lock gap remains open**: no release lock is recognized as authoritative for any runner that may eventually be selected and explicitly owner-approved, against frozen preregistration v1.4.0.
7. **OD-4 seed-formula conflict**: noted as a separate unresolved issue; this erratum proposes no amendment to OD-4 and changes nothing in OD-4.

---

## 8. Provenance caveats: reconstruction-report checksum discrepancy and independence

**Reconstruction-report checksum discrepancy.** The earlier version of the companion forensic reconstruction report carried a self-declared SHA-256 (`50AD10A3D47FB46770F199F081381E3BE891E09F4A08A7C6F61FF89B46520174`) and size (19,756 bytes) that did not match the bytes inspected by the separate reviewer (inspected at that time: `402209A46CC802CFADE9573198566E06DD880B6CA3C1E5DAFD5339B0B4D4B43E`, 19,864 bytes). That stale self-attestation is not a valid current hash and is not reproduced here as one. The report has been corrected to state that its final SHA-256 and size must be calculated externally after the final write; the final values are reported in the completion response, not inside either document.

**Independence.** The earlier verification described as independent in the same-lineage OpenCode material was **not** external independent confirmation. The current work is a separate reviewer session that rechecked the primary files directly; during that session one adversarial subagent check was used for five key findings, and each finding was then rechecked against primary sources. This delegation detail was disclosed in the prior reviewer narrative but was not independently corroborated by a persistent audit artifact available in the inspected workspace. No institutional or external independence is claimed for any earlier verification lineage.

---

## 9. Remedy statement

**Correct remedy: narrow factual erratum only.** The M-04 decision itself does not require reconsideration. The erratum corrects the serial-runner provenance attribution in the supporting record, distinguishes verified facts from interpretations, preserves the original M-04 entry unchanged, states that the M-04 classification rationale remains valid, and leaves the issues in Section 7 open.

This draft is **NOT approved**, **NOT effective**, and **NOT appended** to `AC11_OWNER_DECISIONS_LOG.md`. It is a separate document submitted for owner review. No governance state is changed by this draft. No confirmatory execution is authorized.

---

## 10. Related references

- Owner Decisions Log: `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` (M-04 at D10 lines 186–224; M-13 at lines 342–352; unchanged)
- M-04 supporting record copies: listed in Section 2.1 above
- Forensic reconstruction report: `D:\ft_userdata\AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` (companion document)
- OD-1 through OD-5 (Owner Decisions Log lines 248–338): do not resolve M-13 and do not authorize its correction

---

## 11. Deferred questions DQ-1 through DQ-5 — remain OPEN / UNRESOLVED

DQ-1 through DQ-5 remain OPEN / UNRESOLVED. This M-13 documentation correction does not resolve any DQ.

The five deferred questions below are taken from Section 7 of the Owner Decision Package (D-A / D-B Consolidated). Their descriptions and statuses reflect that controlling source. M-13 correction does not resolve, close, renumber, merge, or approve any DQ.

### 11.1 DQ-1 — Approved task manifest and exact hash

**Description:** The final task manifest is `NOT APPROVED` (Owner Log D10 L220–223; M-04 L216: "275 is a working applicable task-set count … not an approved final manifest denominator"). Descriptive reconstructed task-set hashes exist (`AC11_D10_unpacked\AC11_D10_TASK_SET_HASHES.json`) for 278/275/64/211/23/188/3, each marked `NEWLY RECONSTRUCTED — NOT APPROVED`. Task manifest approval and denominator selection are separate decisions, not part of OD-1–OD-5 scope.

**Current status:** UNRESOLVED (deferred). Required before use: owner approval of an exact task manifest with serialization and hash; acceptance-evaluable task identity set drawn from the approved manifest only.

**M-13 does not resolve or close DQ-1:** The M-13 erratum concerns serial-runner provenance in the M-04 supporting record only; it does not approve a task manifest or exact hash.

### 11.2 DQ-2 — Multiplicity denominator

**Description:** No approved denominator exists. Counts 278/275/211/188/148/153 are descriptive/working; the 148-versus-153 difference of 5 is unexplained statically. Preregistration L215: Holm applicability not established. Policy L58/L69: no automatic FWER control.

**Current status:** UNRESOLVED (deferred). Multiplicity denominator requires a separate preregistered rule via governed amendment; it is not an identity/seed/manifest/lock decision.

**M-13 does not resolve or close DQ-2:** M-13 does not select or approve any multiplicity denominator.

### 11.3 DQ-3 — Report-only beta1 = 0.10 tasks and the three METHOD_INAPPLICABLE subsampling tasks

**Description:** Report-only beta1 = 0.10 tasks are exploratory (preregistration L59), not acceptance-bearing. The three METHOD_INAPPLICABLE subsampling tasks (3 × AC-P6 × subsampling_studentized) are excluded per M-04 Option 1, but the M-04 supporting record mixes two serial-runner identities (M-13, VERIFIED defect pending append-only erratum), so task-category treatment remains subject to the unresolved classification/manifest questions.

**Current status:** UNRESOLVED (deferred). Task-category treatment is a manifest/acceptance decision (D-D), not an OD-1–OD-5 identity decision.

**M-13 does not resolve or close DQ-3:** M-13 does not classify tasks or settle the multiplicity/manifest questions that DQ-3 depends on.

### 11.4 DQ-4 — 148 versus 153 discrepancy

**Description:** Difference of 5 between unique `(dgp_id, method_name)` pairs (148) and the legacy count "153 compute cells per series" is unexplained in static evidence.

**Current status:** UNRESOLVED (deferred). Reconciliation requires an artifact or owner ruling; it is not part of runner-identity scope.

**M-13 does not resolve or close DQ-4:** M-13 does not reconcile the 148-versus-153 discrepancy; it remains open. DQ-4 (148 vs 153) is explicitly described above and is unresolved.

### 11.5 DQ-5 — M-04 supporting-record serial-runner identity mismatch / provenance issue

**Description:** `AC11_D10_M04_OWNER_DECISION_RECORD.md` L31/L38 cites canonical serial `ddb5e58c…` (`DGP_SIZE_VALID_CI` lines 491/500/509) while the RC2-folder serial `f9601335…` has the same entries at lines 469/478/487. VERIFIED defect; closure evidence = append-only erratum.

**Current status:** UNRESOLVED (deferred). Supporting-record correction is a documentation/remediation action, not an OD-1–OD-5 decision; D-D must not treat M-04 as manifest provenance until corrected.

**M-13 does not resolve or close DQ-5:** M-13 is itself the documentation of this defect; the M-13 correction does not close DQ-5. Closure requires a separate owner-approved append-only erratum formally applied.

**Explicit statement:** DQ-1 through DQ-5 remain OPEN / UNRESOLVED. This M-13 documentation correction does not resolve any DQ.

---

## 12. Document identity, pre-correction identity, and full-diff limitation

**Current erratum identity.** This document is a DRAFT — NOT APPROVED — NOT EFFECTIVE. Its SHA-256 and byte size are calculated externally after the final write; no self-hash is inserted in this document. The externally measured final values are reported in the completion response.

**Previously reported pre-correction identity (this erratum).** Previously reported pre-correction identity, supplied by the correction-stage completion report; original bytes were not located for independent re-verification: SHA-256 `46D53EBD359A8039FAF834FD7B08CA03CA60083F2C8C69B09496F58C16ADCA6A`, 10,943 bytes. This is not the current erratum identity, was not independently verified, and is not a circular self-hash.

**Companion forensic report — previously reported pre-correction identity.** SHA-256 `402209A46CC802CFADE9573198566E06DD880B6CA3C1E5DAFD5339B0B4D4B43E`, 19,864 bytes — supplied by the correction-stage completion report; authentic old bytes were not located by the separate reviewer for independent re-verification. Disclosed in the forensic report as unverified historical metadata; not the current forensic-report identity.

**Full-diff limitation.** Because authentic pre-correction bytes for both documents were not located, complete byte-level diff verification between pre-correction and final states is unavailable. No old text was reconstructed from memory or summaries. This is a verification limitation, not evidence that the final files are incorrect.

---

**End of erratum draft. Status: DRAFT — NOT APPROVED — NOT EFFECTIVE.**

#### C. Ratification and current disposition

- The M-13 erratum is APPROVED and formally APPENDED to the authoritative Owner Decisions Log on 2026-12-06.
- It is effective as a documentary provenance correction only.
- It records the verified discrepancy across the three physical M-04 supporting-record copies and the R1/R2 attribution.
- The historical source copies are not rewritten.
- This ratification does not identify any physical copy as authoritative.
- The canonical runner, manifest and release-lock questions remain open.
- DQ-1 through DQ-5 remain OPEN / UNRESOLVED.
- M-04 Option 1 remains unchanged.
- Any residual M-04 provenance-anchor and physical-copy-authority questions remain unresolved.
- No AC-11 execution is authorized.

M-13 ERRATUM APPROVED AND APPENDED - DOCUMENTARY CORRECTION RECORDED; RESIDUAL PROVENANCE QUESTIONS REMAIN OPEN.

---

## Entry OD-6 — Resolution of OD-4: preserve the frozen three-argument comp_seed formula (Option A)

**Formulation:** Resolve the seed-formula conflict between the frozen three-argument preregistration specification (v1.4.0-AC11 Element 20) and the beta-aware four-argument implementation (R1/Version A). Determine whether to preserve the frozen formula or adopt a beta-aware amendment.

**Option taken:** A — Preserve the frozen three-argument formula exactly:

`comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2^31 − 1)`

Inputs: `series_seed`, `dgp_tag`, `method_tag` only. No `beta1_true`, no beta-specific `btag`. Modulus exactly `2^31 − 1`. Frozen preregistration v1.4.0-AC11 is not modified.

**Rationale:**
- Element 20 (line 74 of frozen preregistration v1.4.0-AC11) specifies exactly three arguments and is silent on `beta1_true`/`btag`.
- OD-4 (Owner Decisions Log lines 300–311) established the conflict between the frozen 3-argument formula and the 4-argument beta-aware implementation as FACT, but left formal amendment unresolved; no amendment is approved by this decision.
- The three-argument formula inherently produces beta-independent seed assignments for task identities sharing the same series, DGP tag, and method tag — an inherent stochastic coupling across beta cells.
- The preregistration does not explicitly specify a common-random-numbers (CRN) methodology; this coupling is documented as actual stochastic behavior, not claimed as protocol intent (see CRN qualification below).
- No change to multiplicity or acceptance policy is made under the authority of this decision.

**CRN behavior qualification:**
- Same-series / same-DGP-tag / same-method-tag tasks across beta values receive the same base `comp_seed` under the approved formula (assuming the same tag mapping). The bootstrap/resampling RNG seed is identical across beta for the same (DGP, method); realized DGP data differs for positive controls because `beta1` is passed to the DGP function.
- This is partial/common randomness in the resampling stage only, not full CRN, and it is not declared as CRN anywhere in the preregistration.
- Future statistical inference must respect any dependence induced by shared random streams; the per-cell acceptance criterion does not require cross-cell independence.
- Do not silently add an independent-cell assumption that contradicts the actual seed design.

**Consequences:**
- OD-4 is resolved as Option A; the seed-formula conflict is closed.
- The candidate runner (OD-7) implements the three-argument formula only; no `btag` argument is introduced anywhere in the candidate seed implementation.
- Series A seed `555774268` (fresh) and Series B seed `2026112704` (reserved) per D6; historical `2026112703` (consumed) remains prohibited.
- Canonical runner identity remains unresolved under OD-1. No manifest, release lock, or execution authorization is granted by this entry.

---

## Entry OD-7 — Resolution of OD-1: isolated candidate-development authorization for a new RC2-compatible parallel runner

**Formulation:** Authorize development of a new RC2-compatible parallel runner candidate in an isolated staging environment. Investigate the R2/Version B code lineage and alternatives (R1, Version A). Select the most technically suitable existing code lineage as a development foundation, but neither existing runner is preselected or approved as canonical.

**Option taken:** AUTHORIZE DEVELOPMENT of an isolated development candidate only.

**Permissions granted:**
- Inspect the R2/Version B code lineage and alternatives (R1, Version A).
- Select the most technically suitable existing code lineage as a development foundation.
- Copy relevant source files into an isolated staging environment outside the `GITHUB` repository.
- Modify the copied candidate source files in that staging environment.
- Implement the frozen three-argument `comp_seed` formula (per OD-6).
- Implement D10 task-disposition logic per the existing owner decision (M-04 Option 1: three AC-P6 × `subsampling_studentized` as `METHOD_INAPPLICABLE`).
- Implement fail-closed runtime release-lock enforcement within the candidate.
- Implement manifest and execution-control interfaces.
- Add unit, integration, static-analysis, and deterministic synthetic-fixture tests.
- Perform candidate-only development verification.
- Produce a complete source provenance and hash manifest.

**Non-authorizations (explicitly NOT approved):**
- No modification of existing production or source runner files.
- No replacement of R1, R2, Version A, or Version B.
- No editing of frozen preregistration v1.4.0-AC11.
- No canonical manifest approval.
- No authoritative release-lock approval.
- DQ-1 through DQ-5 remain OPEN (not closed by this entry).
- No change to production ExperimentGate, HoldoutGuard, STOP files, or Research Status.
- No confirmatory computations; no generation or consumption of confirmatory seeds.
- No publishing or committing the candidate to GitHub.
- No recording of the candidate as an approved execution identity.

**Candidate status marking (mandatory in the candidate configuration):**
- `DEVELOPMENT CANDIDATE — NOT CANONICAL — NOT APPROVED FOR CONFIRMATORY EXECUTION`
- `CANONICAL = FALSE`
- `CONFIRMATORY_EXECUTION_ENABLED = FALSE`
- `MANIFEST_APPROVED = FALSE`
- `RELEASE_LOCK_APPROVED = FALSE`
- The normal confirmatory entry point must fail closed in the current state.
- There must be no command-line flag, environment variable, direct-call path, worker bypass, or debug option that accidentally turns the candidate into an authorized confirmatory runner.
- The candidate may expose isolated development self-tests; no self-test may invoke the actual AC-11 confirmatory computation path.

**Scope and limitations:**
- OD-7 does not approve any runner as canonical. OD-1 canonical runner identity remains unresolved.
- OD-7 authorizes candidate development while canonical runner identity, manifest binding, release-lock approval, DQ closure, D9 approval, and execution authorization each remain subject to their own evidence and approval requirements.
- Any future change to candidate authorization requires a separate owner decision and approval process.

---

## Entry OD-7 scope confirmation

OD-6 and OD-7 are recorded as append-only entries per the log convention. Prior entries D1–D10, OD-1–OD-5, and the M-13 ratification are unchanged. Confirmatory execution remains NOT ELIGIBLE until all governance preconditions are met.

--- End of AC11_OWNER_DECISIONS_LOG.md (OD-6, OD-7 appended 2026-12-07) ---


---

## Entry DQ-1 вЂ” DQ1 task manifest authority and scope (recorded 2026-12-21)

**Formulation:** Reconcile the DQ1 task manifest (`DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json`) with the controlling owner log. The manifest's free-text assertion of owner approval (`owner_decision_recorded: true`, `dq1_decision.decision`: "DQ-1 owner approval recorded", source `HYBRID 3.0 вЂ” DQ-1 Owner Decision Recording and Task Manifest Finalization (owner-approved scope, 2026-12-11)`) is NOT, by itself, traceable owner authority recorded in this log. The controlling owner log (Section 11) lists DQ-1 through DQ-5 as OPEN / UNRESOLVED. This entry closes that gap for DQ-1 only, with an explicit scope that does NOT authorize confirmatory execution.

**Option taken:** Record a dated DQ1 owner decision with the following scope.

**Approved (IS approved):**
1. Existence and integrity of the DQ1 task manifest artifact at `DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json`, SHA-256 `1E68D34E51EC762244E73B69511A3B84527BAFDB94A811DDC0EB41A2D5508D41`, 238,557 bytes.
2. The denominator / candidate identity universe established by the manifest: 211 task identities (83 negative + 128 positive), 422 series executions (211 Series A + 211 Series B), all with disposition `PENDING_OWNER_DECISION`.
3. The reconstructed identity set as serialized in the manifest (task_identity_serialization_sha256 present; identity_count_serialized 211), subject to re-verification against primary source.

**NOT approved (explicitly excluded):**
- Task-level eligibility for any individual identity or series.
- Witness implementation identity (runner, method binding, or code lineage).
- Candidate method selection within any cell.
- The final claim universe.
- The multiplicity family / denominator (DQ-2 remains OPEN).
- Confirmatory execution (Series A / Series B).

**Rationale:**
- The manifest contains 211 identities and 422 series entries, but every identity has disposition `PENDING_OWNER_DECISION`; `confirmatory_authorization` is `false`.
- The controlling owner log previously recorded DQ-1 as OPEN / UNRESOLVED (Section 11.1: "Task manifest approval and denominator selection are separate decisions, not part of OD-1вЂ“OD-5 scope").
- DQ1 closure establishes a denominator / candidate universe only. It conveys no execution permission, no method endorsement, and no claim of statistical validity.
- Research Status remains PAUSED; `can_run_confirmatory` remains NOT ALLOW; Experiment Gate remains BLOCK; D9 remains PENDING; VALID_LOCK remains NOT PROVISIONED.

**Consequences:**
- DQ-1 is moved from OPEN to RECORDED (scope-limited to manifest existence, integrity, and denominator/candidate identity universe).
- It is impossible to misread this entry as execution authorization: confirmatory execution remains NOT ELIGIBLE until ALL governance preconditions are met (canonical code, frozen preregistration, manifest approval, release-lock signature, seed provision, D9 critic signoff APPROVED, Research Status lifted, `can_run_confirmatory` = ALLOW).
- DQ-2 through DQ-5 remain OPEN / UNRESOLVED and are unaffected by this entry.
- No signature, cryptographic attestation, or D9 approval is fabricated or implied by this entry.

**Date recorded:** 2026-12-21  
**Phase:** AC-11 Phase 1 (Post-Audit Reconciliation and Prospective Specification, documentation mode only)  
**Status:** DECISION RECORDED вЂ” confirmatory execution remains NOT ELIGIBLE.

