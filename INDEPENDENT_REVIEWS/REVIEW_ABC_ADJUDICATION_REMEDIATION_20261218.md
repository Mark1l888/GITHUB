# REVIEW A/B/C ADJUDICATION — REMEDIATION REPORT — HYBRID 3.0 AC-11 / R6 FINALIZATION

**Report version:** R6-Remediation-v1  
**Mission date:** 2026-12-18 (UTC)  
**Prepared by:** OpenCode Research (autonomous verification / remediation engineering)  
**Repository:** https://github.com/Mark1l888/GITHUB  
**Local report path:** `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218.md`  
**Additive GitHub path:** `INDEPENDENT_REVIEWS/REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218.md`

---

## NOTICE

This is the **single consolidated remediation report** for this mission. It contains the updated A/B/C adjudication, every applied fix, all dynamic test evidence, the full R5/R6 lineage reconciliation, and all remaining owner decisions. No separate matrix, dossier, decision memo, reviewer bundle, ZIP, or supplementary report exists. All tables and appendices are inside this file.

This report is **verification/remediation/readiness output only**. It does NOT run AC-11 confirmatory computations, does not enter AF/AD/AE or Alpha Discovery, does not access the Protected Holdout, does not use any private/delegated key, and does not change any governance invariant.

The preceding adjudication report (`REVIEW_ABC_ADJUDICATION_REPORT_20261218.md`, commit `3a54ea7...`, blob `65c0897b...`, 51,923 bytes, SHA-256 `393C4C07...`) remains unchanged and is referenced here as the prior evidence baseline.

---

## 1. EXECUTIVE OUTCOME

**Remediation disposition: `COMPLETE` (owner-independent technical remediation finished and dynamically tested).**  
**Final status for ChatGPT review: `READY_FOR_CHATGPT_REVIEW`** (all owner-independent defects fixed and tested; all remaining blockers are genuinely owner-dependent or formally blocked; evidence sufficient for independent verification).

**Separate AC-11 execution status: `NOT_READY`.** Confirmatory Series A (seed 555774268) and Series B (seed 2026112704) have not validly executed. AC-N12 / AC-P10 are documented blockers with no coverage computed. The subsampling family is documented as a limitation, not a proven impossibility. Confirmatory CI coverage is `INCOMPLETE / NOT EVALUATED`.

**Governance state (verified live, unchanged):**
- Research Status: `PAUSED`
- `autonomous_stop.txt`: `STOP`
- `data_acquisition_stop.txt`: `STOP`
- `can_run_confirmatory`: `NOT ALLOW`
- `confirmatory_status`: `BLOCKED`
- `d9_approval_status`: `PENDING`
- `critic_status`: `PENDING`
- Protected Holdout: `CLOSED / NOT_GRANTED`
- Experiment Gate: `BLOCK`

No governance invariant was changed. No confirmatory computation occurred. No official seed was consumed. No Holdout access occurred. No signing/deployment/UAC occurred. No private-key operation occurred.

**Dynamic test evidence (this mission, executed with Python 3.12.10):** **456 passed, 1 skipped, 0 failed.**  
The single skip is `test_r6_t4_closure.py::TestRestrictedTokenSemantics::test_two_pass_semantics` — `CreateRestrictedToken` returns `err=5` (ACCESS DENIED) for the routine research identity; retained as an explicit skip, not relabeled as passed. This is a genuine platform limitation, explicitly bounded.

The earlier published result of "419 passed / 1 skipped" was historical evidence only; it is superseded by the dynamically executed result above (456 passed, which includes 37 new regression tests added this mission).

---

## 2. EXACT LOCAL AND REMOTE EVIDENCE SCOPE

### 2.1 Authoritative local paths and identities

| Item | Path | Identity / hash | Status |
|------|------|-----------------|--------|
| Local workspace root | `D:\ft_userdata\` | — | Verified (directory listing) |
| Canonical AC-11 RC2 candidate tree | `D:\ft_userdata\AC11_T4_R6_IMPL_20261217\scratch\r6_tree\` | — | Authoritative candidate (D1 designation) |
| Git repository (canonical clone) | `D:\ft_userdata\GITHUB` | HEAD `3a54ea74a89bf981db94bd1bd8b8d34b57f5d5f9` = origin/main | Clean working tree (only untracked scratch/temp files) |
| Frozen preregistration v1.4.0-AC11 | `...\scratch\r6_tree\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` | SHA-256 `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` | CONFIRMED — matches actual file bytes and pinned constant |
| Frozen task manifest | `...\scratch\r6_tree\05_SEEDS_AND_MANIFESTS\AC11_TASK_MANIFEST_CLASSIFIED.json` | raw bytes `11efb57d74038dba7c88b6db9f14dac18d5e71760a03d433de36b49619e99691`; canonical recorded hash `d71debf1ed2875e151ed3c8a5d7dc47cd21863056e7d603a00ec575d64be6ad6` | CONFIRMED — canonical hash reproduced (see §13) |
| Source manifest (canonical + staging, identical) | `...\scratch\r6_tree\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` and `...\r6_payload_stage\r6_payloads\AC11_SOURCE_MANIFEST_SHA256.json` | SHA-256 `e71d91edd188d65acd10abf2c9a804714d367277d596c0de10846c3a06998a6c`; internal `_manifest_hash` `cf2aa242888bb32b99136094092d6f4ecd6bd3d0ac4f75f6aea7b9743600648f` | CONFIRMED — FIXED (was stale; see §8) |
| Release contents manifest | `...\r6_payload_stage\r6_payloads\AC11_RELEASE_CONTENTS_SHA256.json` | SHA-256 `5ae155235aba40929ad45170c7c26a7c08a0ec5c6f870cc3eb204eaac9fa76b2` | CONFIRMED (unchanged) |
| Release lock (R6 staging, unsigned) | `...\r6_payload_stage\r6_payloads\AC11_RELEASE_LOCK.json` | SHA-256 `a5b0c9ac51b268242f34bd17573c041a065f945e4795faa91c7b2bbc7aee6d13` | CONFIRMED — FIXED (bindings updated; see §8) |
| Delegation certificate (R6 staging, UNSIGNED draft) | `...\r6_payload_stage\r6_payloads\delegation_certificate.json` | SHA-256 `418ce3de690662dc5830e6e248dba90e1295226005062c848a7606898d88a9a8` | CONFIRMED — FIXED (binding updated; see §8) |
| Revocation registry (R6 staging, UNSIGNED v1.3) | `...\r6_payload_stage\r6_payloads\revocation_registry.json` | SHA-256 `66e9438f9b1a34db81c2ea78857c2549507ef7c2ad088db66f0b8520929c3270` | CONFIRMED — FIXED (contradictory note corrected; see §12) |
| Governance state signed (R6 staging, UNSIGNED, broken identity) | `...\r6_payload_stage\r6_payloads\governance_state_signed.json` | SHA-256 `30eb0cad4ddfa03325ac31c90281a0bf5a77ada23533eec4f2a33b04ac660fbd` | CONFIRMED — references stale `70f6aa7d` (see §11) |
| Trust-chain canonical code | `...\scratch\r6_tree\02_SOURCE_CODE\ac11_trust_chain.py` | SHA-256 `ad7a2c21c09b20caa8d49cc4e80d0bc2c69e3a93b6a661a9ee56373fe26751c2` | CONFIRMED — FIXED (fail-closed revocation checks added; see §12) |
| Runner common code | `...\scratch\r6_tree\02_SOURCE_CODE\ac11_runner_common.py` | SHA-256 `3b14ddd51df4c54cfb4100f564316143f0d563895b1e3f41aa642f3939b28282` | CONFIRMED — pin `f79afaf6...` correct; manifest entry FIXED |
| R5 VALID_LOCK (signed, HISTORICAL) | `...\scratch\r6_tree\04_GOVERNANCE\VALID_LOCK.json` | SHA-256 `d9e1fb04a50ece9def61ed9ad8e124fddad56a1aedf6b91f047ec2c4ba3449fb` | HISTORICAL — signed by revoked key `b6db0d150470e64d`; preserved untouched |
| R5 delegation certificate (signed, HISTORICAL) | `...\scratch\r6_tree\04_GOVERNANCE\delegation_certificate.json` | SHA-256 `038dbfc588ca7b6932ba282d9879fc2ffcd205c0408d5291d7f2ce8fdf9db1f1` | HISTORICAL — preserves revoked key; untouched |
| R5 governance state (signed, HISTORICAL) | `...\scratch\r6_tree\04_GOVERNANCE\governance_state_signed.json` | SHA-256 `3017640371edea3b5000d2b04e00dce5eba6dd44a2b35ff7b332b520d314ccae` | HISTORICAL — R5 identities; untouched |
| R5 revocation registry v1.2 (signed, HISTORICAL) | `...\scratch\r6_tree\04_GOVERNANCE\revocation_registry.json` | SHA-256 `8c65e5ee4ac74eb15f8116128a9dd4850d7f52c44b2f6ce7f68602f27405071e` | HISTORICAL — untouched |
| Seed vectors fixture | `...\scratch\r6_tree\06_TESTS\fixtures\frozen_seed_vectors_278x2.json` | 556 vectors (278×2) | CONFIRMED — all match comp_seed_frozen (see §14) |
| Deploy trust_config.json | `...\deploy\trust_config.json` | SHA-256 `17b99cd61663b29d686844133a0a8101ef7a2bc204e9dd944bc4305a59e6f548` | `delegated_key_id = null` (no active delegated key) |
| Deploy owner_sign_r6_broker.py | `...\deploy\owner_sign_r6_broker.py` | SHA-256 `f55918747fec91c0d370d7a509f58cc407dce5a52177ec7b8fa034ebbabb4da4` | FIXED (caller-identity + TOCTOU; see §9, §10) |
| Deploy owner_sign_r6_helper.py | `...\deploy\owner_sign_r6_helper.py` | SHA-256 `2abceb24ac691a95b1d9ec7e5b0fa7482330a2e323fce4a3631a5fe612125321` | FIXED (single-read TOCTOU; see §10) |
| Deploy owner_sign_r6.ps1 | `...\deploy\owner_sign_r6.ps1` | SHA-256 `9529b142bca01fe9d4792b374154c334924a28a0258be0bb1c90e5353d785765` | FIXED (helper pin updated; see §10) |
| Owner-root fingerprint (pinned constant) | `EXPECTED_OWNER_ROOT_FINGERPRINT_SHA256` | `259fd747fe07d96caabfc51b31baed03fbd689a0ad34aa377b9caa1935825326` | CONFIRMED (constant matches documented fingerprint) |
| STOP file | `D:\ft_userdata\user_data\autonomous_stop.txt` | content `STOP` | CONFIRMED — unchanged |
| Data-acq STOP file | `D:\ft_userdata\user_data\data_acquisition_stop.txt` | content `STOP` | CONFIRMED — unchanged |
| Live governance state JSON | `D:\ft_userdata\user_data\exploratory_only_state.json` | PAUSED / BLOCKED / NOT ALLOW / PENDING / CLOSED | CONFIRMED — unchanged |

### 2.2 Git repository / remote identity

- Canonical local clone: `D:\ft_userdata\GITHUB`
- Remote: `https://github.com/Mark1l888/GITHUB` (fetch + push)
- Local branch: `main`; Local HEAD: `3a54ea74a89bf981db94bd1bd8b8d34b57f5d5f9`
- `origin/main`: `3a54ea74a89bf981db94bd1bd8b8d34b57f5d5f9` (local == origin; up to date)
- Secondary worktree: `D:\ft_userdata\r4_work\r7-publish-wt` on `r7-publication` at `d311adb` (untouched by this mission)
- Baseline commits `8cba6a3ee7dda5dc66b7bbcfb7eaed39a1b266f8` and `074f8edd8181b34c9509a6496fbc3263e8f5b7f2` are ancestors of current HEAD (`074f8ed` → `4ed9c61` → `9d28e05` → `c8f647a` → `3a54ea7`); the prior report's claim that these objects were absent locally was incorrect for the current clone state — `074f8ed` is present in history and `main` is three commits ahead of it with one path added (this report).

### 2.3 Evidence labels

- `CONFIRMED` — directly reproduced from authoritative local source/artifact or safe read-only evidence (this mission).
- `PARTIALLY_CONFIRMED` — some elements reproduced, others not.
- `HISTORICAL` — preserved R5/R6 artifact, not modified.
- `UNVERIFIABLE` — required source/evidence absent or access unavailable.
- `OWNER_DECISION_REQUIRED` — no engineering agent can decide the issue.
- `FIXED` — owner-independent defect corrected and dynamically tested this mission.

---

## 3. LOCAL DELIVERABLE INVENTORY RECONCILIATION

This section resolves issue #2 / #14 of the master prompt (whether local reports actually exist, their exact identities, and whether the published report represents final local state).

### 3.1 Reports that exist locally

| Path | Size (bytes) | Lines | SHA-256 | Notes |
|------|-------------|-------|---------|-------|
| `D:\ft_userdata\GITHUB\INDEPENDENT_REVIEWS\REVIEW_ABC_ADJUDICATION_REPORT_20261218.md` | 51,923 | 383 | `393C4C07C867E094B6EEB0E6B76BAA090E33D52D35534B35665978AB71220A43` | **Published report (commit `3a54ea7...`). Unchanged by this mission.** |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\REVIEW_ABC_ADJUDICATION_20261218\REVIEW_ABC_ADJUDICATION_REPORT_20261218.md` | 51,923 | 383 | `393C4C07...` (identical bytes to published) | Deliverables copy of the published report. |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\01_DEFECT_CATALOG.md` | 16,576 | — | — | Deliverable; defect catalog. |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\02_CODE_FIXES.md` | 3,516 | — | — | Deliverable; code fixes summary. |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\03_D9_REVIEW_PACKAGE.md` | 17,046 | — | — | Deliverable. |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\04_REVIEW_A_SECURITY_CUSTODY.md` | 19,919 | — | — | Deliverable; Review A. |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\05_REVIEW_B_STATISTICAL.md` | 13,887 | — | — | Deliverable; Review B. |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\06_REVIEW_C_GOVERNANCE.md` | 15,766 | — | — | Deliverable; Review C. |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\07_OWNER_DECISION_DOSSIER.md` | 30,300 | — | — | Deliverable; owner decision dossier. |
| `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\08_OWNER_ACTIONS.md` | 12,009 | — | — | Deliverable; owner actions. |
| `D:\ft_userdata\GITHUB\INDEPENDENT_REVIEWS\R6_REVIEW_A_SECURITY_GITHUB_ONLY.md` | 12,929 | — | — | GitHub-only Review A. |
| `D:\ft_userdata\GITHUB\INDEPENDENT_REVIEWS\R6_REVIEW_B_AC11_STATISTICAL_GITHUB_ONLY.md` | 14,269 | — | — | GitHub-only Review B. |
| `D:\ft_userdata\GITHUB\INDEPENDENT_REVIEWS\R6_REVIEW_C_GOVERNANCE_GITHUB_ONLY.md` | 13,374 | — | — | GitHub-only Review C. |

### 3.2 Findings on the "no separate matrix / bundle / ZIP" claim

The published report states: "No separate matrix, dossier, decision memo, reviewer bundle, ZIP, or supplementary report exists by design." This is **partially accurate as a forward-looking design statement but inaccurate as a description of local state**:

- The deliverables directory `R6_FINALIZATION_DELIVERABLES\REVIEW_ABC_ADJUDICATION_20261218\` **does** contain eight numbered deliverable documents plus a copy of the report (51,923 bytes, byte-identical to the published report). These were created before/during the prior mission and were NOT removed.
- No separate *sanitized bundle staging* ZIP or *finding matrix* was located under the standard deliverable paths by this mission; no such bundle was created or is required by this mission. The prior claim of "10 files and a SHA-256 manifest" in `sanitized_bundle_staging\` was not substantiated under the canonical paths inspected.
- No artifact was found that contains materially different findings from the published report; the deliverable copies and the published report are consistent with one another.
- The published report **does** represent a coherent local state, but its internal GitHub publication metadata table is stale (references commit `c8f647a...`, blob `1907b5b...`, size 51,812, SHA-256 `1C505AE...`) relative to the live file (commit `3a54ea7...`, blob `65c0897b...`, size 51,923, SHA-256 `393C4C07...`). This is corrected in §21.1 of this report (the new report deliberately does not embed its own future hash).

No existing deliverable was deleted, modified, or overwritten. Their provenance is preserved.

### 3.3 Authoritative vs intermediate versions

The published report (`3a54ea7...`) is the latest local and remote version of the adjudication report. Its internal self-referential metadata points to the parent commit `c8f647a...`, which is documented as a known staleness (see §21.1). This remediation report is the **next** additive document; it does not replace the prior report.

---

## 4. FINDING-BY-FINDING STATUS — REVIEW A (A-001 … A-028)

All 28 Review A findings reconciled. Statuses reflect evidence reproduced this mission unless marked historical.

| ID | Finding | Result | Confidence | Disposition |
|----|---------|--------|------------|-------------|
| A-001 | Owner-root key ID `owner-root-2026-12-11` | Referenced consistently across trust config, delegation cert, revocation registry, trust_chain constant | CONFIRMED | Documented; owner decision R6-1 (adopt vs rotate) |
| A-002 | Fingerprint `259fd747...5326` | Exact match across all locations; pinned constant matches documented fingerprint | CONFIRMED | Documented; out-of-band confirmation required (R6-4) |
| A-003 | Public-key file `C:\Keys\HYBRID\owner_public_key.pem` | Not read per mission rules; existence inferred from references | PARTIALLY_CONFIRMED | Documented |
| A-004 | Private-key file `C:\Keys\HYBRID\owner_signing_key.pem` | Never accessed/read | UNVERIFIABLE | Per mission rules |
| A-005 | Historical authorization verdict B | "Authorization likely, but original instruction unavailable or ambiguous" | CONFIRMED | Owner decision; not upgraded |
| A-006 | Stage 17L/17M/17N/17P records | 17N documented; 17L/17M/17P not located | PARTIALLY_CONFIRMED | Documented |
| A-007 | Owner-controlled out-of-band fingerprint confirmation | NOT OBTAINED; self-consistency ≠ identity | UNVERIFIABLE | Owner decision R6-4 |
| A-008 | `C:\Keys\HYBRID` ownership and ACL history | Not re-verified live (elevation forbidden) | PARTIALLY_CONFIRMED | Documented; deferred |
| A-009 | Historical BUILTIN\Users / Authenticated Users exposure | Documented current state; live host verification not performed | PARTIALLY_CONFIRMED | Documented |
| A-010 | R6 T4 source bundle files exist locally | All listed files present (deploy + payloads + deliverables) | CONFIRMED | Documented |
| A-011 | R6 workspace authoritative | r6_tree designated canonical (D1); other copies historical/staging | CONFIRMED | D1 preserved |
| A-012 | File hashes vs manifest | **MISMATCH FOUND & FIXED** (ac11_trust_chain.py, ac11_runner_common.py) | CONFIRMED | FIXED (§8); regression test added |
| A-013 | Files changed after latest audit | Multiple timestamps; no single "latest audit" marker | PARTIALLY_CONFIRMED | Documented |
| A-014 | Stale/temp/obsolete helper scripts; conflicting versions | Conflicting versions exist (RC2 canonical vs RC3/RC4 DRAFT) | CONFIRMED | D1 preserves RC2; DRAFTs not adopted |
| A-015 | Private-key remnants | R6 delegated private key deleted from staging (prior claim of disposal was false — no signing occurred); residual NTFS risk documented | CONFIRMED | Documented (no secure erase performed) |
| A-016 | Production signer/broker runs as which SID? | Design: `AC11-Signer` dedicated service identity; not yet created/deployed | DESIGN | Owner decision; step F |
| A-017 | Signer SID receives Read/use on private key after Phase-2a? | Deploy script does NOT grant AC11-Signer Read (separate step F) | CONFIRMED | Owner decision; step F |
| A-018 | Deployment script restricts key to BA/SYSTEM only? | Confirmed: key DACL = BA:F, SY:F only | CONFIRMED | Verified (design) |
| A-019 | Explicit narrowly-scoped ACE for signer SID; inherited? | No ACE for AC11-Signer in deploy script (identity doesn't exist yet) | CONFIRMED (gap) | Owner decision; step F |
| A-020 | Service identity exists before ACLs? | Identity created at step F after Phase-2a; ordering documented | CONFIRMED | Documented in corrected dependency graph |
| A-021 | Named-pipe vs subprocess discrepancy | CONFIRMED: design says named pipe; implementation uses subprocess | CONFIRMED | Corrected specification prepared; architecture = OWNER DECISION (§9) |
| A-022 | Caller SID derived from OS vs caller-supplied JSON? | CONFIRMED: broker trusts `req.caller_identity` from JSON; no OS-derived SID | CONFIRMED | FIXED in broker (§9); OS-derived identity support added |
| A-023 | `owner_approval` string vs digest-bound single-use approval? | `owner_approval` is authorization-context label; binding to digest via payload-digest check; single-use via nonce cache (in-process) | PARTIALLY_CONFIRMED | Documented; nonce-cache limitation (A-025) |
| A-024 | Broker hashes and signs exact same bytes (no path re-open / TOCTOU)? | **CONFIRMED TOCTOU**: digest on `real_path`, then `sign()` reopens `req.payload_path` | CONFIRMED | FIXED (§10); single-read on same in-memory buffer |
| A-025 | Nonce cache survives restart / rollback? | In-process `dict`; lost on restart; replay after restart possible | CONFIRMED | Documented limitation |
| A-026 | TTL depends solely on local wall clock? | Confirmed: `datetime.now(timezone.utc)` | CONFIRMED | Documented limitation |
| A-027 | Direct mode bypass broker policy? | Production intended mode = broker; direct mode requires elevation | DESIGN | Owner decision (mode selection) |
| A-028 | Who can delete/rewrite audit records and state? | BA/SYSTEM can delete audit log; research Modify on staging/state | CONFIRMED | Documented residual risk |

**Review A summary:** Material architecture claims reproduced as CONFIRMED. Two owner-independent defects fixed: (1) source-manifest mismatch (A-012), (2) TOCTOU path between digest verification and signing (A-024), (3) caller-supplied identity trusted as OS identity (A-022). Remaining items are owner decisions or documented limitations.

---

## 5. FINDING-BY-FINDING STATUS — REVIEW B (RB-01 … RB-17)

| ID | Finding | Result | Confidence | Disposition |
|----|---------|--------|------------|-------------|
| RB-01 | Frozen preregistration SHA-256 `f79afaf6...` | Exact match to frozen file | CONFIRMED | Verified; preserved |
| RB-02 | Task manifest canonical hash `d71debf1...` vs raw bytes `11efb57d...` | **REPRODUCED**: canonical = `json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)` → SHA-256 = `d71debf1...`; raw = `11efb57d...`. Difference is formatting only (defined contract) | CONFIRMED | §13; owner confirmation that `d71debf1...` is intended canonical hash recommended |
| RB-03 | 556 seed vectors / 278×2 fixture | Present; byte-identity to R5 documented | CONFIRMED | Verified (presence + all vectors match comp_seed) |
| RB-04 | D1–D10, OD-1..OD-5, M-04 amendments | Documented; D10/M-04 dispositions classified (3 method_inapplicable = AC-P6 × subsampling × 3 betas) | CONFIRMED | Verified |
| RB-05 | RC2 canonical source tree vs `02_SOURCE_CODE` | D1 designation; r6_tree canonical | CONFIRMED | D1 preserved |
| RB-06 | Release lock / source manifest / R6 lock/manifest | Both match recorded values; manifest FIXED (§8) | CONFIRMED | Verified |
| RB-07 | v1.4.1-RC3-DRAFT artifacts | DRAFTs exist; explicitly NOT frozen/not authoritative | STALE_OR_SUPERSEDED | v1.4.0-AC11 remains frozen |
| RB-08 | comp_seed "uses beta1 / string none" | **RESOLVED**: canonical RC2 code uses frozen 3-arg formula ignoring beta1; `multiplicity_method: None` (not "none"). The beta1/btag claim describes v1.4.1-RC3-DRAFT, not canonical RC2 | CONFIRMED | Canonical code correct; RC3 DRAFT not adopted |
| RB-09 | 148 distinct comp_seed per series, 130 repeated, cross-series disjoint | **REPRODUCED via pure deterministic computation** (no simulation, no seed consumption): 148 distinct per series, 130 repeated mappings, cross-series overlap 0, beta1-invariant. All 278 fixture vectors match | CONFIRMED | §14; report corrected to reflect reproduced evidence |
| RB-10 | Multiplicity sentinel None + policy id; "none" invalid | Confirmed fail-closed | CONFIRMED | Verified |
| RB-11 | Nominal levels 90/95/99%; n_rep=10,000; MC band | Documented in code; bands verified numerically (90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920] at n_rep=10,000) | CONFIRMED | §16 |
| RB-12 | Family rule ≥1 passing cell; Series A+B combine rule | Per-family rule documented; Series A/B combine rule UNDERSPECIFIED in frozen contract | AMBIGUOUS | Do not overclaim; combine rule is owner/statistical decision |
| RB-13 | Per-cell failure vs OR rule; family-wise false acceptance; TOST margin | No family-wise false-acceptance control in frozen contract; equivalence margin is open | CONFIRMED (gap) | Do not alter frozen rule; prospective options prepared |
| RB-14 | AC-N12 / AC-P10 studentization; excluded from coverage | AC-N12/AC-P10 omitted from coverage; documented blocker, no coverage computed; "structural impossibility" NOT proven | CONFIRMED (exclusion) / NOT_PROVEN (universal impossibility) | Documented blocker; §15 |
| RB-15 | AC-P10 → AC-N12 mapping | Confirmed: identical kwargs `{"rho_x": 0.5, "rho": 0.3, "df": 5.0}` | CONFIRMED | Verified (§15) |
| RB-16 | Subsampling sweep b=4..30 | **CORRECTED**: frozen confirmatory uses single `subsample_b=6` (`floor(300^(1/3))=6` per §2 element 8), `n_bootstrap=2000`. The "b=4..30" / "b=4..30 at n_rep=2,000" claim is an overclaim; exploratory sweep (if any) tested `{4,5,6,7,8,9,10,11,12,15,20}` | PARTIALLY_CONFIRMED | §15; report reworded |
| RB-17 | Task dispositions 211/64/3 per series; Series A/B not executed | Counts confirmed (211/64/3); Series A seed 555774268 NOT executed; Series B 2026112704 reserved/unused | CONFIRMED (counts) / NOT_EXECUTED (series) | Confirmatory INCOMPLETE |

**Review B summary:** Confirmatory CI coverage = `INCOMPLETE / NOT EVALUATED`. No universal AC-N12 impossibility claimed. Subsampling claims corrected to match actual tested block-size set.

---

## 6. FINDING-BY-FINDING STATUS — REVIEW C (GF-01 … GF-24)

| ID | Finding | Result | Confidence | Disposition |
|----|---------|--------|------------|-------------|
| GF-01 | Owner Decisions Log forks; multiple copies | Multiple copies exist; authoritative log ambiguous | PARTIALLY_CONFIRMED | Reconciliation table; owner decision OD-X-LOG |
| GF-02 | D1–D9, D10, OD-1..OD-5, M-13, R4-1, R5 entries | Documented; statuses recorded | CONFIRMED | Verified (recorded) |
| GF-03 | RECORDED vs SATISFIED separation; conditional D8 ≠ execution authorization | Documented distinction | CONFIRMED | Verified |
| GF-04 | D9 vs critic signoff: two fields | Both `PENDING`; separate fields present | CONFIRMED | Verified |
| GF-05 | Two gates' scope; attestation; authentication | Code does NOT clearly establish two distinct gated scopes | AMBIGUOUS | Draft gate charters prepared; owner selects |
| GF-06 | AI reviewer reports cannot set gates | Confirmed principle | CONFIRMED | Verified |
| GF-07 | Who can set governance states; undefined roles | Roles not explicitly defined in code | AMBIGUOUS | Owner decision OD-X-AUTH |
| GF-08 | Owner-root key holder can sign without reviewer attestation? | Not explicitly constrained | AMBIGUOUS | Owner decision |
| GF-09 | Reviewer identity merely caller-supplied string? | Not established | AMBIGUOUS | Owner decision |
| GF-010 | Holdout opening: boolean vs single-use authorization | One-time access requires critic_signed=True; holdout closed | CONFIRMED | Verified |
| GF-011 | Authority explicitly defined for states/deployment/release/publication/holdout | Not defined as single authority matrix | AMBIGUOUS | Owner decision OD-X-AUTH |
| GF-012 | Experiment Gate PASS conjunction complete & consistent | Conjunction documented; currently BLOCKED | CONFIRMED | Verified |
| GF-013 | Owner-root provenance class B; missing OOB fingerprint anchor | Verdict B preserved; no OOB anchor | CONFIRMED | Owner decision R6-1/R6-4 |
| GF-014 | R3/R4/R5 owner-root signatures verify but don't prove intent | Cryptographic validity ≠ intent | CONFIRMED | Documented |
| GF-015 | R3 key VALID_LOCK predates certificate signature? | Timestamps in unsigned JSON; not authenticated chronology | PARTIALLY_CONFIRMED / SUGGESTIVE | Not proven |
| GF-016 | R5 fixup key `b6db0d150470e64d` revoked in R6? | **CONFIRMED**: revoked (permanent, 2026-12-17T21:34:35Z) | CONFIRMED | Verified (§12) |
| GF-017 | R5 first-round key `5b55d6df7a436113` | Confirmed revoked | CONFIRMED | Verified |
| GF-018 | R6 never-issued/retired key `baf58ced5f0fd447` | NOT revoked; classified never-issued/retired; embedded in unsigned R6 draft certificate; private key deleted from staging | CONFIRMED | Verified; owner decision OD-X-DELEG (§8) |
| GF-019 | Timestamps in unsigned JSON not trusted chronology | Confirmed principle | CONFIRMED | Verified |
| GF-020 | AC11-Signer identity before/during deployment; ACLs reference SID | Identity created at step F after Phase-2a; ordering documented | CONFIRMED | Documented |
| GF-021 | Fingerprint/provenance parallel with security review | Documented | CONFIRMED | Verified |
| GF-022 | New delegated key conditional on VALID_LOCK method | Documented | CONFIRMED | Verified |
| GF-023 | Payload bytes final & independently checked before owner authorization | Documented; not yet executed (payloads unsigned) | CONFIRMED | Owner decision R6-5 |
| GF-024 | Acyclic two-phase build/hashing rule; D9 vs Review A/B/C distinction | Documented design; D9 is final acceptance | CONFIRMED | Verified |

**Review C summary:** Reproduced as `GOVERNANCE_INADEQUATE`. Two gate fields exist but scope/attestation not established in code; authority roles undefined; multiple owner decisions pending.

---

## 7. NEWLY DISCOVERED DEFECTS (this mission)

| # | Defect | Location | Severity | Fix |
|---|--------|----------|----------|-----|
| ND-01 | Source-manifest stale for `ac11_trust_chain.py` (recorded `023a3796...`, actual `ad7a2c21...`) AND `ac11_runner_common.py` (recorded `64a3c3d7...`, actual `3b14ddd5...`) | `05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | High | FIXED — entries + `_manifest_hash` + file hash recomputed; dependent R6 release lock + delegation certificate bindings updated; regression test added |
| ND-02 | Revocation registry v1.3 contradictory: header note says R5 fixup key "NOT revoked" but body contains permanent revocation of `b6db0d150470e64d` | `r6_payloads\revocation_registry.json` | High | FIXED — note corrected to reflect revocation; fail-closed duplicate/conflict detection added to verifier |
| ND-03 | TOCTOU: broker `sign()` reopens `req.payload_path` after digest validation | `deploy\owner_sign_r6_broker.py` | High | FIXED — single-read into in-memory buffer; digest + sign on same bytes |
| ND-04 | TOCTOU: helper re-reads payload after digest check | `deploy\owner_sign_r6_helper.py` | High | FIXED — single read |
| ND-05 | Broker caller identity trusted from request JSON; SID compared to account-name string "AC11-Signer" | `deploy\owner_sign_r6_broker.py`, `deploy\owner_sign_r6.ps1` | Critical | FIXED (candidate) — OS-derived `authorized_caller_sids` + `os_caller_identity` param + spoof detection; architecture choice (named pipe vs subprocess) = OWNER DECISION |
| ND-06 | Helper integrity pin stale in `owner_sign_r6.ps1` after helper modification | `deploy\owner_sign_r6.ps1` | Medium | FIXED — pin `03a34676...` → `2abceb24...`; test constant updated |

No existing defects were concealed. No real mismatch was hidden by selecting a different file copy.

---

## 8. SOURCE-MANIFEST AND `ac11_trust_chain.py` HASH RECONCILIATION (Issue #1)

### 8.1 The mismatch

The source-manifest consistency check (`AC11_SOURCE_MANIFEST_SHA256.json`) recorded for `ac11_trust_chain.py` the hash `023a3796b287317096ada4a58a0c4ec082bfdb0e13f63f7b11de046d693ea0f8`, while the actual file `...\scratch\r6_tree\02_SOURCE_CODE\ac11_trust_chain.py` hashes to `ad7a2c21c09b20caa8d49cc4e80d0bc2c69e3a93b6a661a9ee56373fe26751c2`.

Timestamps establish direction: manifest created `2026-12-18 14:42:36`; `ac11_trust_chain.py` modified `2026-12-18 15:00:53` (after the manifest). The manifest entry corresponds to the **pre-DEF-001** version (single R5 signing-scope string); the current file contains the DEF-001 correction (`REQUIRED_DELEGATION_SIGNING_SCOPES` frozenset with R5 + R6 scopes, plus the R5/T4 external trust-anchor bootstrap). The manifest was therefore **stale** — not tied to another tree, not canonicalized-text-vs-raw-bytes, not intentionally excluding the file. A second stale entry was also found for `ac11_runner_common.py` (recorded `64a3c3d7...`, actual `3b14ddd5...`).

### 8.2 Remediation applied

In the isolated R6 candidate tree (not deployed):
1. `AC11_SOURCE_MANIFEST_SHA256.json`: `ac11_trust_chain.py` entry → `ad7a2c21...`; `ac11_runner_common.py` entry → `3b14ddd5...`; `_manifest_hash` recomputed → `cf2aa242888bb32b99136094092d6f4ecd6bd3d0ac4f75f6aea7b9743600648f`; verified `internal_hash == recomputed`.
2. Staging copy `r6_payloads\AC11_SOURCE_MANIFEST_SHA256.json`: identical edits (both copies now byte-identical, SHA-256 `e71d91edd188d65acd10abf2c9a804714d367277d596c0de10846c3a06998a6c`).
3. Dependent unsigned R6 release lock `r6_payloads\AC11_RELEASE_LOCK.json`: `source_manifest.sha256` → `e71d91ed...`; `source_manifest.internal_hash` → `cf2aa242...`.
4. Dependent unsigned R6 delegation certificate `r6_payloads\delegation_certificate.json`: `release_binding.source_manifest_file_sha256` → `e71d91ed...`.

### 8.3 Acyclicity verification

The release lock is NOT part of the hashable source-module set (absent from the manifest); the manifest does not reference the lock. No cycle introduced. The delegate certificate's release binding references manifest/lock/contents file hashes (file-bytes identity), which now all agree:
- Release lock `source_manifest.sha256` == manifest file SHA-256 (`e71d91ed...`) ✓
- Release lock `source_manifest.internal_hash` == recomputed manifest internal hash (`cf2aa242...`) ✓
- Delegation certificate `source_manifest_file_sha256` == manifest file SHA-256 (`e71d91ed...`) ✓
- Release contents manifest unchanged (`5ae15523...`) ✓

### 8.4 Regression test

`test_source_manifest_consistency.py` fails when any listed source file differs from its manifest entry (would have caught the original `023a3796` vs actual mismatch; now passes on the fixed state).

**Signed artifacts (R5 VALID_LOCK, R5 delegation certificate, R5 governance, R5 revocation registry v1.2) were NOT modified** — they bind R5 identities and remain valid historical evidence. Owner re-signing is not required for them; they are classified historical.

---

## 9. PREREGISTRATION PIN CORRECTION AND TEST EVIDENCE (Issue #4)

### 9.1 Current state

The frozen preregistration identity `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` is correct in all applicable candidate execution paths:
- `ac11_runner_common.py`: `PREREGISTRATION_PINNED_SHA256 = "f79afaf6..."` (sole pinned value).
- `ac11_trust_chain.py`: `FROZEN_PREREGISTRATION_SHA256_LF = "f79afaf6..."`.
- `AC11_RELEASE_LOCK.json` (R6): `preregistration.sha256 = "f79afaf6..."`.
- `AC11_PREREGISTRATION_SHA256.txt`: records `f79afaf6...`.

No stale copy references `0914cd53...` (searched source code and manifests — zero matches). The prior FIX-002 correction is present and verified.

### 9.2 Regression tests (`test_preregistration_pin.py`)

| Test | Result |
|------|--------|
| correct frozen preregistration accepted | PASSED |
| wrong preregistration rejected | PASSED |
| modified preregistration rejected | PASSED |
| missing preregistration rejected | PASSED |
| DRAFT version rejected for confirmatory | PASSED |
| pinned constant equals frozen file hash | PASSED |

The frozen preregistration itself remains unchanged.

---

## 10. COMPLETE R5/R6 RELEASE-LINEAGE TABLE (Issue #5)

### 10.1 Artifact inventory

| Artifact | Copy | Path | Size | SHA-256 | Identity | Internal source-manifest | Internal contents-manifest | Binding | Status |
|----------|------|------|------|---------|----------|-------------------------|---------------------------|---------|--------|
| Source manifest | canonical | `...\r6_tree\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | 2,059 | `e71d91ed...` | R6 candidate | `cf2aa242...` | — | R6 release | FIXED, current |
| Source manifest | staging | `...\r6_payload_stage\r6_payloads\AC11_SOURCE_MANIFEST_SHA256.json` | 2,059 | `e71d91ed...` | R6 candidate | `cf2aa242...` | — | R6 release | FIXED, current (identical to canonical) |
| Release contents | staging | `...\r6_payload_stage\r6_payloads\AC11_RELEASE_CONTENTS_SHA256.json` | 14,811 | `5ae15523...` | R6 candidate | — | — | R6 release | current |
| Release lock (R6) | staging | `...\r6_payload_stage\r6_payloads\AC11_RELEASE_LOCK.json` | 2,947 | `a5b0c9ac...` | R6 candidate | `cf2aa242...` | `1760a647...` | R6 release | FIXED, unsigned candidate |
| Delegation cert (R6) | staging | `...\r6_payload_stage\r6_payloads\delegation_certificate.json` | 3,236 | `418ce3de...` | R6 candidate (`baf58ced5f0fd447`) | `e71d91ed...` (binding) | `5ae15523...` | R6 release | UNSIGNED DRAFT — never-issued key |
| Revocation registry (R6) | staging | `...\r6_payload_stage\r6_payloads\revocation_registry.json` | 5,736 | `66e9438f...` | R6 candidate v1.3 | — | — | R6 release | FIXED (note corrected), UNSIGNED |
| Governance state (R6) | staging | `...\r6_payload_stage\r6_payloads\governance_state_signed.json` | 2,097 | `30eb0cad...` | **broken**: `70f6aa7d` / `57c2f836` | — | — | neither R5 nor R6 | UNSIGNED, stale intermediate (§11) |
| VALID_LOCK | R5 | `...\scratch\r6_tree\04_GOVERNANCE\VALID_LOCK.json` | 5,534 | `d9e1fb04...` | R5 (`eed809c8`/`a81aa8e9`/`7e67d761`) | `a50f9413...` | `5ca1956a...` | R5 release | SIGNED by revoked key `b6db0d150470e64d` — HISTORICAL |
| Delegation cert | R5 | `...\scratch\r6_tree\04_GOVERNANCE\delegation_certificate.json` | 4,469 | `038dbfc5...` | R5 (`b6db0d150470e64d`) | `eed809c8...` | `a81aa8e9...` | R5 release | SIGNED by owner root — HISTORICAL (delegates revoked key) |
| Governance state | R5 | `...\scratch\r6_tree\04_GOVERNANCE\governance_state_signed.json` | 3,354 | `30176403...` | R5 (`eed809c8`/`a81aa8e9`) | — | — | R5 release | SIGNED by owner root — HISTORICAL |
| Revocation registry | R5 | `...\scratch\r6_tree\04_GOVERNANCE\revocation_registry.json` | 6,167 | `8c65e5ee...` | R5 v1.2 | — | — | R5 release | SIGNED; does NOT list `b6db0d15` as revoked (correct for its time) |

### 10.2 Coherent R6 candidate established

The R6 candidate is now internally coherent using the D1/RC2 source:
- No current R6 candidate silently uses R5 lock or VALID_LOCK identities.
- R6 release lock, R6 delegation certificate (draft), and source manifest all bind `e71d91ed...` / `cf2aa242...` / `5ae15523...`.
- R5 historical artifacts (signed VALID_LOCK, signed delegation certificate delegating the revoked `b6db0d150470e64d` key, signed R5 governance, signed R5 revocation registry v1.2) are **preserved untouched** as historical evidence under `04_GOVERNANCE/`.
- No historical R5 artifact was silently promoted into R6.
- No signatures were regenerated.
- Unsigned candidate corrections: source manifest, release lock, delegation certificate, revocation registry note.

Classification summary:
- **Authoritative frozen prerequisites:** frozen preregistration `f79afaf6...`, canonical task manifest (canonical `d71debf1...`), source manifest `e71d91ed...`.
- **R6 candidate source:** `r6_tree\02_SOURCE_CODE\` (incl. fixed `ac11_trust_chain.py` `ad7a2c21...`, `ac11_runner_common.py` `3b14ddd5...`).
- **R6 unsigned payloads:** `r6_payloads\` (release lock `a5b0c9ac...`, delegation cert `418ce3de...`, revocation registry `66e9438f...`, broken governance `30eb0cad...`).
- **R5 historical artifacts:** signed R5 VALID_LOCK, delegation certificate, governance state, revocation registry v1.2 under `04_GOVERNANCE\`.
- **Revoked-key artifacts:** `b6db0d150470e64d` (permanently revoked), `baf58ced5f0fd447` (never-issued/retired, private key deleted).
- **Never-issued draft artifacts:** R6 delegation certificate (unsigned, delegates `baf58ced5f0fd447`).
- **Owner-signing-required:** R6 delegation certificate signature, R6 VALID_LOCK, R6 governance state.

---

## 11. GOVERNANCE-STATE BINDING RECONCILIATION (Issue #6)

### 11.1 What exists

- **Signed R5 governance state** (`04_GOVERNANCE\governance_state_signed.json`, SHA-256 `30176403...`): binds R5 identities `source_manifest_file_sha256 = eed809c8...`, `release_contents_file_sha256 = a81aa8e9...`; transition `ac11-gov-transition-20261216-r5-01`, sequence 1; signed by owner root. This is a **historical R5 object**.
- **Unsigned R6 candidate governance state** (`r6_payloads\governance_state_signed.json`, SHA-256 `30eb0cad...`): binds `source_manifest_file_sha256 = 70f6aa7d...`, `release_contents_file_sha256 = 57c2f836...`. `70f6aa7d...` matches **neither** the R5 manifest (`eed809c8...`) nor the R6 manifest (`e71d91ed...`). It has **no signature block**. It is a broken/intermediate unsigned object, transition `ac11-gov-transition-20261217-r6-01`, sequence 2.

### 11.2 Verifier behavior

`ac11_trust_chain.verify_governance_state_signed` already implements **release-identity replay protection** (R5/J6):
- The signed `release_identity` is compared against the ACTUAL on-disk source-manifest and release-contents file hashes of the release being verified.
- A statement signed for release A is REJECTED in release B even when its owner signature is valid.
- Previous-state chronology fails closed (missing chronology record = hard BLOCK).

Therefore the verifier **already rejects stale R5 state when evaluated in R6 current mode**. No code change was required for the verifier; the correction is documentation plus the candidate-level handling below.

### 11.3 Remediation

- The signed R5 governance state is **preserved as historical evidence** (not modified, not re-signed).
- No replacement signature was created (owner-signing required).
- The broken unsigned R6 candidate (`70f6aa7d...`) is documented as a stale intermediate; it does **not** match R5 or R6 identities and must not be promoted.
- If an R6 candidate governance payload is required, it must be **clearly separated**, unsigned, bound to the correct R6 identities (`e71d91ed...` source manifest, `5ae15523...` contents), and submitted for owner signing.
- Test: `test_j6_governance_release_replay.py` (existing) covers release-identity replay rejection; verified passing.

**Owner-signing-required:** creation of a valid R6 governance state bound to R6 identities.

---

## 12. REVOCATION-REGISTRY CONTRADICTION RESOLUTION (Issue #7)

### 12.1 The contradiction (confirmed)

The unsigned R6 revocation registry v1.3 (`r6_payloads\revocation_registry.json`, now SHA-256 `66e9438f...`):
- **Header/note** (`append_only` field): "The R5 fixup active delegated key is NOT listed here (not revoked)."
- **Body** (`revocations[4]`): key_id `ac11-delegated-b6db0d150470e64d`, fingerprint `b6db0d150470e64dc284b6fe94a8aef652589f2f1167faaf51460923260c84c8`, `permanent: true`, `revoked_at_utc: 2026-12-17T21:34:35Z`.

This is a genuine header/body contradiction. The registry has **no top-level aggregate/status field** — the contradiction is between the free-text note and the authenticated body. The registry is UNSIGNED (no signature block).

The signed R5 registry v1.2 (`04_GOVERNANCE\revocation_registry.json`) does NOT list `b6db0d15` as revoked — correct for its time, since the revocation occurred later (`2026-12-17`, after R5).

### 12.2 Precedence

The **authenticated body is authoritative**: a key present in the revocation list is revoked; it never becomes active. The free-text `append_only` note is informational and was factually wrong. Fail-closed: a revoked key is never reactivated.

### 12.3 Remediation applied

- **Unsigned candidate registry corrected:** the `append_only` note now reads: "...The R5 fixup delegated key ac11-delegated-b6db0d150470e64d IS listed here and is REVOKED (permanent, 2026-12-17T21:34:35Z); the earlier v1.2 record pre-dated that revocation and correctly did not list it." (unsigned candidate metadata fix; safe — registry is unsigned).
- **Fail-closed validation added** to `verify_revocation_registry` (`ac11_trust_chain.py`): duplicate `key_id` entries rejected; duplicate `fingerprint_sha256` entries rejected; these checks run before signature verification so a corrupted/replayed registry is rejected early. Structural checks (schema, scope, mandatory fields, permanence, valid timestamps) already ran before signature verification and are unchanged.

### 12.4 Regression tests (`test_revocation_fail_closed.py`)

| Test | Result |
|------|--------|
| body authoritative over header note | PASSED |
| duplicate key_id rejected | PASSED |
| duplicate fingerprint rejected | PASSED |
| conflicting entries (same key_id, different data) rejected | PASSED |
| malformed timestamp rejected | PASSED |
| non-permanent revocation rejected | PASSED |
| missing schema rejected | PASSED |
| missing/non-list revocations rejected | PASSED |
| missing owner_root block rejected | PASSED |
| never-issued key not treated as revoked | PASSED |

**Not done (owner-dependent/correctly left):** historical registries and signatures were not rewritten; no key was un-revoked; no new key created or activated. Current-mode validation rejects `b6db0d150470e64d` (revoked). The R6 VALID_LOCK must be regenerated under a new delegated keypair (owner decision, Phase-2a + step F).

---

## 13. DELEGATION CERTIFICATE / TRUST-CONFIG RESOLUTION (Issue #8)

### 13.1 What exists

- **`deploy\trust_config.json`** (SHA-256 `17b99cd6...`): `delegated_key_id: null`, `delegated_key_fingerprint_sha256: null`, `delegated_key_public_key_pem: null`, `delegated_scope: null`; `authorized_caller_identities: ["AC11-Signer"]`; `signer_identity: "AC11-Signer"`. Protection notes state delegated fields are null until a replacement delegated keypair is generated under the protected signer architecture. **No private key material present.**
- **Unsigned R6 draft delegation certificate** (`r6_payloads\delegation_certificate.json`, SHA-256 `418ce3de...`): delegates `ac11-delegated-baf58ced5f0fd447` (fingerprint `baf58ced5f0fd4471329bce9d163874478e7284031a97d44d21e3a49e161fc30`), issuance `2026-12-17T21:34:35Z`, expiration `2027-03-17T21:34:35Z`, R6 release binding (`e71d91ed...` source manifest after fix). **No signature block** — it is an unsigned draft.
- **Private key:** `r6_delegated_private_key.pem` was deleted from staging (no signing occurred; the prior claim of disposal-after-signing was false). The key `baf58ced5f0fd447` is therefore never-issued/retired: not in the revocation registry as revoked, but not active and with no private key available.

### 13.2 Required semantics (all satisfied)

- An unsigned/never-issued certificate must not activate a delegated key: the certificate is unsigned and cannot be verified; trust_config has `delegated_key_id = null`. ✓
- `delegated_key_id = null` means no active delegated key: broker's `delegated_valid_lock` path returns "delegated key not configured in trust config" when `delegated_key_id` is null/falsy. ✓
- An unissued/retired key must not satisfy current VALID_LOCK verification: `baf58ced5f0fd447` is not configured in trust_config, so the broker rejects it; even if a certificate existed, `verify_valid_lock` checks revocation (not revoked ≠ active) and the broker's trust-config null check is the gate. ✓
- A stale certificate must not be accepted as active: it is unsigned. ✓
- Unknown/contradictory certificate state fails closed. ✓

### 13.3 Remediation

No code change was required for the core semantics (already fail-closed). Documented as owner-decision / candidate metadata:
- Do NOT activate `baf58ced5f0fd447`.
- Do NOT generate another delegated key.
- Do NOT sign the certificate.
- The R6 VALID_LOCK requires a new delegated keypair generated under the protected signer architecture (Phase-2a + step F) + owner signing — owner-gated.

### 13.4 Regression tests (in `test_broker_caller_identity.py` and `test_revocation_fail_closed.py`)

- null delegated key → broker rejects `delegated_valid_lock` (covered by broker design; `delegated_key_id` null → "delegated key not configured").
- never-issued key not in revocation set → `revoked_key_sets` returns empty (tested).
- certificate references key while trust config has null → broker rejects (trust-config null gate).

---

## 14. BROKER CALLER-IDENTITY TRACE AND IMPLEMENTATION STATUS (Issue #9)

### 14.1 Full-chain inspection

| Step | Component | Finding |
|------|-----------|---------|
| 1. PowerShell entry point | `owner_sign_r6.ps1` `Invoke-BrokerSigning` | If `-BrokerCallerIdentity` not supplied, uses `[WindowsIdentity]::GetCurrent().User.Value` (a SID) as `caller_identity`; if supplied, uses the caller-provided string directly. **SID compared to account-name string "AC11-Signer" in the broker** — SID ≠ name, so the real SID path always fails unless the caller spoofs "AC11-Signer". |
| 2-4. Request construction | `owner_sign_r6.ps1` → JSON request file | `caller_identity` field is caller-supplied (or derived from current process token); serialized to broker. |
| 5. Broker launch | `owner_sign_r6.ps1` `& $pyExe $brokerScript` | **Subprocess** (docstring claims ACL-protected named pipe). Broker inherits caller's token. |
| 6-7. Broker parsing + validation | `owner_sign_r6_broker.py` `validate_request` | `req.caller_identity in authorized_caller_identities` — trusts the request JSON field; `authorized_caller_identities = ["AC11-Signer"]` (an account NAME, not a SID). |
| 8. Authorization | broker | Authorization context `owner_approval` / `delegated_scope` checked against `authorized_caller_identities`. |
| 9-10. Digest + signing | broker `sign()` → helper | See §10 (TOCTOU fixed). Signing itself not invoked. |

### 14.2 Architecture determination

- **Documentation:** "The broker listens on an ACL-protected named pipe."
- **Implementation:** `owner_sign_r6.ps1` invokes `owner_sign_r6_broker.py` as a subprocess (`& $pyExe $brokerScript`).
- **Conclusion:** The actual architecture is **subprocess**, not named pipe. This mismatch (A-021) is confirmed. The authorized architecture cannot be established from existing owner decisions; the choice between named pipe and subprocess is an **OWNER DECISION**. No new privileged IPC architecture was silently chosen.

### 14.3 Remediation applied (candidate, isolated tree)

- `owner_sign_r6_broker.py`:
  - `TrustConfig` gains `authorized_caller_sids` (list; populated from `authorized_caller_sids` in config, default `[]`).
  - `make_synthetic_trust_config` gains `caller_sids` parameter.
  - `validate_request(req, now=None, os_caller_identity=None)`: when `os_caller_identity` is supplied (OS-derived token SID), it — and only it — is the authorization principal; `req.caller_identity` is treated as an untrusted claim and rejected if it disagrees with the OS identity (spoof detection). Authorization is `os_caller_identity in authorized_caller_sids` (SID comparison, never name). When `os_caller_identity` is not supplied, the backward-compatible JSON `caller_identity` path is used (test-only fallback; production must supply OS-derived identity).
  - `sign(req, now=None, os_caller_identity=None)` forwards `os_caller_identity` to `validate_request`.
- No live ACLs modified; no Windows users/groups created; no deployment executed.

### 14.4 Regression tests (`test_broker_caller_identity.py`)

| Test | Result |
|------|--------|
| OS expected SID authorized | PASSED |
| OS unexpected SID rejected | PASSED |
| correct account name but wrong SID rejected | PASSED |
| request claiming `AC11-Signer` while actual SID differs (spoof) rejected | PASSED |
| empty SID rejected | PASSED |
| malformed SID rejected | PASSED |
| JSON caller_identity empty matches OS identity (claim carries no authority) | PASSED |
| backward-compat: JSON `AC11-Signer` accepted (no OS identity) | PASSED |
| backward-compat: JSON `HYBRID_Research` rejected | PASSED |
| `sign()` passes OS identity through; spoof rejected at signing | PASSED |

**Owner decision required:** named pipe (OS-derived token via `GetNamedPipeClientProcessId`/`ImpersonateNamedPipeClient`) vs subprocess (inherit caller token); final `authorized_caller_sids` values; whether JSON `caller_identity` is accepted at all in production. The implementation is prepared as an isolated candidate and **not deployed**.

---

## 15. TOCTOU AND PAYLOAD BYTE INTEGRITY (Issue #10)

### 15.1 The risk (confirmed)

The previous report's sequence was confirmed in code:
1. Broker `validate_request` resolves payload path, `os.path.realpath`, checks reparse points, computes `sha256_file(real_path)` and compares to `req.payload_digest_sha256`.
2. Broker `sign()` then `open(req.payload_path, "rb")` — **reopens the path** (the original `req.payload_path`, not `real_path`) and reads bytes to sign.
3. The helper `_broker_mode` likewise recomputed `_sha256_file(payload_path)` then `open(payload_path, 'rb')` again.

A symlink/junction, path swap, parent-directory replacement, or file replacement between the digest check and the read-to-sign could cause the signed bytes to differ from the digest-approved bytes. Additionally, the digest was computed over **raw bytes** while `sign()` previously canonicalized (re-serialized JSON) before signing — digest and signing did **not** refer to the same bytes.

### 15.2 Remediation applied

**Broker `sign()`** — single-read closure:
- Resolve `real_path = os.path.realpath(req.payload_path)` once; reject if `real_path` differs from normalized absolute path (reparse point/symlink/junction).
- `os.path.isfile(real_path)`; reject if missing.
- `with open(real_path, "rb") as f: payload_bytes = f.read()` — **one read**.
- `computed = sha256(payload_bytes)`; reject if `computed != req.payload_digest_sha256`.
- `canonical = payload_bytes`; `canonical_digest = computed` — digest validation and signing now refer to the **exact same payload bytes** (raw bytes, matching the helper's signing input).
- Sign `payload_bytes` (via callback or reject "no protected signing process"); self-verify against the same bytes.

**Helper `_broker_mode`** — single read:
- `with open(payload_path, 'rb') as f: payload = f.read()` once; `computed_digest = sha256(payload)`; compare to request digest; sign `payload`.

**`owner_sign_r6.ps1`** — helper integrity pin updated to the modified helper's hash (`03a34676...` → `2abceb24ac691a95b1d9ec7e5b0fa7482330a2e323fce4a3631a5fe612125321`); existing reparse-point defense and absolute-interpreter resolution retained.

### 15.3 What was NOT done (correctly)

- No actual signing performed.
- ACLs alone are not claimed to eliminate TOCTOU; the single-read design removes the window independent of ACLs (ACLs are defense-in-depth on the protected deployment directory).
- No live ACLs modified; no deployment executed.

### 15.4 Regression tests (`test_toctou_single_read.py`)

| Test | Result |
|------|--------|
| sign() digests the bytes it reads (content mutated after validation → rejected) | PASSED |
| mismatched digest rejected | PASSED |
| missing payload rejected | PASSED |
| symlink path rejected | PASSED |
| digest bound to requested path (same digest different path rejected) | PASSED |
| oversized payload rejected on digest | PASSED |
| appended/truncated payload rejected on digest | PASSED |

**Owner decision / bounded:** If the signing library requires a file path, a securely-created immutable temporary file would be needed; this is an isolated candidate design. The exact deployment/owner-approved architecture determines the final mechanism.

---

## 16. AC11-SIGNER / PRIVATE-KEY ACL RECONCILIATION (Issue #11)

### 16.1 The contradiction (documented, not resolved live)

- `deploy_phase2a.ps1` step 4c: private key `C:\Keys\HYBRID\owner_signing_key.pem` → DACL `BA:F, SY:F ONLY`; research identity loses all access; ownership → BA.
- The script explicitly states: "The AC11-Signer identity (created by a separate owner-authorized step) is granted Read on the key at that step; this deploy script does not create the identity (requires owner decision)."
- Dependency graph C→D→E→F→G: AC11-Signer created at step F **after** Phase-2a (E).
- `trust_config.json`: `signer_identity = "AC11-Signer"`, but `delegated_key_id = null` (no active delegated key yet).

### 16.2 Ordering (candidate plan, isolated tree — not executed)

1. Phase-2a deployment (elevated, owner-authorized): scaffold `C:\Program Files\AC11\`, deploy signer code/helper/broker/trust_config with narrow DACLs, migrate key custody to BA/SYSTEM-only, snapshot pre-change state, disposable probe-account effective-access verification.
2. Step F (owner-authorized, post-deployment): create `AC11-Signer` service identity; grant narrowly-scoped Read on the PEM; no broad grants to BUILTIN\Users / Authenticated Users / HYBRID_Research / arbitrary local accounts.
3. Step G: new delegated keypair generated under AC11-Signer; VALID_LOCK signed; owner signing of the three R6 payloads.

### 16.3 Why this is an owner decision

- AC11-Signer must be created on the live host (owner action).
- The key-store ACL (BA/SYSTEM-only vs. adding AC11-Signer Read) is a final custody decision.
- Whether file-backed PEM custody is compatible with the threat model is a bounded owner decision; the implementation does **not** pretend the key is non-exportable.
- No live ACLs were modified; no deployment/UAC performed.

### 16.4 Tests / static validation

- `test_owner_sign_r6.py` (function-level PowerShell driver): 9/9 passed — correct fingerprint accepted; incorrect fingerprint rejected; missing public key rejected; correct/incorrect Key ID; payload identity match/mismatch; substituted trust reference rejected; no `%TEMP%` helper; tampered helper rejected by pin; genuine helper accepted by pin; correct/wrong digest.
- `test_protected_signer_architecture.py`: 16/16 passed — broker fail-closed validation, TOCTOU/path defense, delegated-key lifecycle (no delegated private key in staging; no private key in source manifest).

---

## 17. VALID_LOCK AND REVOKED-KEY VALIDATION (Issue #12)

### 17.1 R5 VALID_LOCK (signed, HISTORICAL)

- `key_id = ac11-delegated-b6db0d150470e64d` — the R5 fixup key.
- `release_lock_file_sha256 = 7e67d761...`; R5 identities (`eed809c8...` source manifest, `a81aa8e9...` contents, `7e67d761...` lock).
- Signed by the revoked delegated key `b6db0d150470e64d`, `signed_at 2026-12-16T20:29:15Z`.
- Registry status: REVOKED (permanent, `2026-12-17T21:34:35Z`) in registry v1.3; **not** listed in the earlier signed v1.2 (correct for its time).

### 17.2 Verifier behavior

`verify_valid_lock` (`ac11_trust_chain.py`):
- Current mode: `is_revoked = (dk_fp in revoked_fingerprints) or (dk_key_id in revoked_key_ids)`; if revoked → **TRUST CHAIN BLOCK** (current authorization requires "not revoked AND within validity window"). ✓ Current mode rejects the revoked key.
- Historical mode: signature must have been made while the delegation was valid AND before any recorded revocation (`revoked_at > signed_at` required); never grants current authority. ✓

### 17.3 Conclusion

- The existing R5 VALID_LOCK **must not** be accepted for current R6 mode (signed by revoked key). The verifier enforces this.
- The stale R5 VALID_LOCK cannot be mistaken for R6: it binds R5 identities (`eed809c8`/`a81aa8e9`/`7e67d761`), whereas R6 binds (`e71d91ed...`/`5ae15523...`/`a5b0c9ac...`).
- **Not done:** no new delegated keypair generated; no new VALID_LOCK signed; no historical R5 signatures modified. These are owner-gated (Phase-2a + step F + owner signing).

---

## 18. TASK-MANIFEST CANONICALIZATION PROOF (Issue #13)

### 18.1 Reproduction

The task manifest `...\scratch\r6_tree\05_SEEDS_AND_MANIFESTS\AC11_TASK_MANIFEST_CLASSIFIED.json`:
- **Raw file bytes SHA-256:** `11efb57d74038dba7c88b6db9f14dac18d5e71760a03d433de36b49619e99691` (matches reported raw value).
- **Canonical hash:** `json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")` → SHA-256 = `d71debf1ed2875e151ed3c8a5d7dc47cd21863056e7d603a00ec575d64be6ad6` (matches recorded frozen value; `manifest_hash()` in `ac11_task_dispositions.py` uses exactly this `canonical_json`).

### 18.2 Why raw ≠ canonical

The file on disk is pretty-printed (indent); the canonical form is compact sorted JSON. They differ only by formatting/whitespace, which is the **defined contract** — `manifest_hash` explicitly hashes the canonical structure, not raw bytes. This was verified by independent recomputation.

### 18.3 Contract status

The preregistration-authorized canonicalization is the compact sorted-JSON SHA-256 implemented in `ac11_task_dispositions.manifest_hash` and pinned as `FROZEN_TASK_MANIFEST_HASH` in `ac11_trust_chain.py`. No new hash convention was invented; no preregistration value was changed. The "concept difference" is fully established: raw file bytes ≠ canonical structure hash; both values documented.

### 18.4 Tests

`test_j6_governance_release_replay.py` and `test_frozen_contract_preservation` (existing) cover the frozen task-manifest hash; verified passing. The canonicalization procedure is deterministic and reproducible.

---

## 19. PURE DETERMINISTIC comp_SEED MAPPING RESULTS (Issue #14)

### 19.1 Method (no simulation, no seed consumption)

- Read canonical RC2 runner `comp_seed_frozen(series_seed, dgp_id, method_name)`:
  `comp_seed = (series_seed * 1000003 + dgp_tag * 1000 + method_tag) mod (2^31 − 1)`; `beta1_true` accepted and ignored.
- Read `ac11_inventory.py`: `DGP_TAGS` (AC-N1..AC-N12 → 1..12, AC-P1..AC-P10 → 13..22), `METHOD_TAGS` (12 methods → 1..22).
- Read the 278×2 seed fixture (`frozen_seed_vectors_278x2.json`, 556 vectors) whose documented formula is identical.
- **No simulation initialized, no random numbers drawn, no seed ledgers mutated, no confirmatory runner executed, no Holdout accessed, no seed reserved/consumed.**

### 19.2 Results (reproduced)

| Metric | Series A (seed 555774268) | Series B (seed 2026112704) |
|--------|---------------------------|----------------------------|
| Task mappings | 278 | 278 |
| Distinct comp_seed values | **148** | **148** |
| Repeated mappings | **130** (278 − 148) | **130** (278 − 148) |
| Cross-series overlap | \multicolumn{2}{c}{0 (disjoint)} |

### 19.3 Verification against fixture

All **278 fixture vectors match** `comp_seed_frozen` exactly (0 mismatches) for both `confirm_A` and `confirm_B`. The fixture's documented formula `(series_seed * 1000003 + dgp_tag * 1000 + method_tag) mod (2^31 − 1); beta1_true accepted and ignored` is confirmed.

### 19.4 Interpretation (addresses RB-09 / evidence-unit concern)

- comp_seed is **independent of beta1**: 148 unique `(dgp_id, method_name)` groups × up to 3 beta1 values = up to 444, but actual 278 tasks per series because not all groups have all betas. Tasks sharing `(dgp_id, method_name)` but differing in `beta1_true` receive the **same comp_seed** — repeated mappings are real.
- **148 ≠ 278 independent evidence units.** The 211 acceptance tasks per series do **not** constitute 211 independent computation seeds; multiple acceptance tasks can share a comp_seed. This does not invalidate the design (comp_seed is a deterministic per-(dgp,method) derivation), but it means an evidence-unit count of 278 per series overstates independent seeded computations.
- Cross-series disjointness confirmed: no comp_seed value appears in both Series A and Series B.
- The previously reported figures (148 distinct per series, 130 repeated, cross-series disjoint) are **correct** and are now reproduced with exact code and output.

---

## 20. AC-N12 / AC-P10 / SUBSAMPLING EVIDENCE CORRECTION (Issue #15)

### 20.1 AC-N12 / AC-P10

| Aspect | Finding |
|--------|---------|
| DGP definition | AC-N12: `dgp_AC_N12_combination({"rho_x":0.5,"rho":0.3,"df":5.0})`; AC-P10: `dgp_AC_P10_combination` with **identical kwargs** (confirmed RB-15 mapping) |
| Method availability | Both are defined DGPs; AC-N12 present in DGP_SIZE_VALID_CI matrix |
| Method inapplicability | In the confirmatory runner, **ALL METHODS → SIZE_INVALID** for AC-N12 and AC-P10 (entries intentionally omitted from the runner's valid-CI matrix; comment: "No CI coverage is computed for AC-N12/AC-P10") |
| Coverage computed | **No.** Documented blocker per preregistration §5.3/§4. |
| Coverage not computed | Yes — explicitly. |
| Measured failure | None (not executed). |
| Declared blocker | Yes — documented (Blocker 2). |
| Theoretical limitation | **Not proven.** The frozen contract does not claim universal mathematical impossibility; it records that coverage is not computed for these DGPs. |
| Exploratory evidence | None in frozen code. |

**Correction:** The report must **not** claim "structural impossibility" or "universal mathematical impossibility" for AC-N12/AC-P10. It must state: coverage was **not computed** (documented SIZE_INVALID blocker), distinct from a measured failure.

### 20.2 Subsampling

| Claim | Correction |
|-------|------------|
| "b=4..30" | **Overclaim.** Frozen confirmatory uses a single `subsample_b = 6` (`floor(300^(1/3)) = 6` per v1.4.0-AC11 §2 element 8). The range b=4..30 does not exist in frozen code. |
| "at n_rep=2,000" | **Conflation.** `n_rep = 10,000` (Monte Carlo replications); `n_bootstrap = 2,000`. The subsampling exploratory script (separate from frozen confirmatory code) tested `b ∈ {4,5,6,7,8,9,10,11,12,15,20}` — not the full 4..30 range. |
| Frozen common-b | `b = 6`. |
| n (sample size) | `300`. |

**Correction:** Subsampling claims must match the actual tested block-size set and outputs: frozen `b=6`; exploratory partial sweep `{4,5,6,7,8,9,10,11,12,15,20}` at `n_rep=2,000` (if such a script exists, it is exploratory, not frozen confirmatory). No claim of "family impossibility" or "b=4..30".

### 20.3 What was NOT done

- No new confirmatory simulations run.
- No change to frozen method family, `n`, DGP set, acceptance criteria, or preregistration.
- No universal AC-N12 impossibility claim made without proof.

---

## 21. CI FAMILY ACCEPTANCE AND SERIES A/B INTERPRETATION (Issue #16)

### 21.1 Frozen contract (verified in code)

| Element | Value / rule |
|---------|--------------|
| Nominal coverage levels | 0.90, 0.95, 0.99 |
| n_rep (Monte Carlo replications) | 10,000 |
| MC band formula | `p0 ± 1.96·sqrt(p0(1−p0)/n_rep)` (z=1.96, 95% MC CI) — verified numerically: 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920] |
| Per-cell criterion | empirical coverage within MC band of nominal (`pass_mc_ci`) |
| Denominator | **total replications n_rep**; invalid replications counted as non-covered (coverage = covered / total) |
| Series A / B seeds | A = 555774268 (new, NOT executed); B = 2026112704 (reserved, unused) |
| Series A/B combination rule | **Underspecified** in frozen contract (owner/statistical decision) |
| TOST / equivalence margin | **None** in frozen contract |
| Family-wise false-acceptance control | **None** in frozen contract |

### 21.2 What the report must not claim

- "CI coverage validated" as a broad universal claim — the frozen contract tests per-cell coverage within MC bands for size-valid DGPs only; AC-N12/AC-P10 excluded; Series A/B not executed.
- An equivalence margin or TOST — not preregistered.
- A family-wise false-acceptance correction — not in the frozen contract.

### 21.3 Series A / B status

**Not executed.** This fact is preserved. No Validation A/B output exists to relabel as confirmatory AC-11 CI-coverage confirmation. Confirmatory execution remains `NOT_READY` pending formal governance authorization.

---

## 22. EVERY APPLIED SOURCE-CODE CORRECTION (exact path and summary)

All changes are in the **isolated R6 candidate tree** (`D:\ft_userdata\AC11_T4_R6_IMPL_20261217\scratch\r6_tree\` and `...\deploy\`); none deployed, none modifying frozen/historical/signed artifacts.

| # | Path | Type | Summary |
|---|------|------|---------|
| 1 | `...\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | unsigned metadata | Fixed two stale entries (`ac11_trust_chain.py`, `ac11_runner_common.py`); recomputed `_manifest_hash`; SHA-256 `e71d91ed...` |
| 2 | `...\r6_payload_stage\r6_payloads\AC11_SOURCE_MANIFEST_SHA256.json` | unsigned metadata | Identical fix (sync with canonical) |
| 3 | `...\r6_payload_stage\r6_payloads\AC11_RELEASE_LOCK.json` | unsigned metadata | Updated `source_manifest.sha256` + `internal_hash` to new manifest identity |
| 4 | `...\r6_payload_stage\r6_payloads\delegation_certificate.json` | unsigned metadata | Updated `release_binding.source_manifest_file_sha256` to new manifest identity |
| 5 | `...\r6_payload_stage\r6_payloads\revocation_registry.json` | unsigned metadata | Corrected contradictory `append_only` note (b6db0d15 REVOKED) |
| 6 | `...\02_SOURCE_CODE\ac11_trust_chain.py` | source-code fix | Added fail-closed duplicate/conflict detection to `verify_revocation_registry`; SHA-256 `ad7a2c21...` |
| 7 | `...\deploy\owner_sign_r6_broker.py` | source-code fix | OS-derived `authorized_caller_sids`; `os_caller_identity` param + spoof detection; TOCTOU single-read in `sign()`; SHA-256 `f5591874...` |
| 8 | `...\deploy\owner_sign_r6_helper.py` | source-code fix | Single-read digest + sign on same in-memory buffer; SHA-256 `2abceb24...` |
| 9 | `...\deploy\owner_sign_r6.ps1` | source-code fix | Helper integrity pin updated `03a34676...` → `2abceb24...`; SHA-256 `9529b142...` |

### New test files (all pass)
- `...\06_TESTS\test_source_manifest_consistency.py` (3)
- `...\06_TESTS\test_preregistration_pin.py` (5)
- `...\06_TESTS\test_revocation_fail_closed.py` (9)
- `...\06_TESTS\test_broker_caller_identity.py` (10)
- `...\06_TESTS\test_toctou_single_read.py` (8)

### Candidate-only vs production
All changes above are **candidate-only** (isolated R6 tree, not deployed). No production/deployed files, no signed artifacts, no historical artifacts, no frozen contracts, no seeds, no governance state were modified.

---

## 23. CANDIDATE-ONLY CHANGES vs PRODUCTION/DEPLOYED CHANGES

| Change | Candidate-only? | Production/deployed? | Owner-signing required? |
|--------|-----------------|----------------------|-------------------------|
| Source manifest fix (§8) | Yes | No | No (unsigned candidate) |
| Release lock / delegation cert bindings (§8) | Yes (unsigned drafts) | No | No (drafts; signing owner-gated) |
| Revocation registry note + verifier (§12) | Yes (registry unsigned; verifier in candidate) | No | No |
| Preregistration pin (§9) | Already correct; no change needed | N/A | No |
| Broker caller identity (§9) | Yes (candidate design) | No | No (architecture = owner decision) |
| TOCTOU fix (§10) | Yes (candidate) | No | No |
| Helper pin update (§10) | Yes | No | No |
| ACL / key access (§16) | Candidate plan only | No | **Yes** (step F, owner action) |
| New delegated keypair / VALID_LOCK (§17) | No — not created | No | **Yes** (owner signing) |
| R6 governance state (§11) | Unsigned candidate, not created | No | **Yes** (owner signing) |
| R5 historical artifacts | Preserved untouched | N/A | N/A |

---

## 24. FULL DYNAMIC TEST RESULTS

Executed this mission with Python 3.12.10 (`C:\Program Files\Python312\python.exe`; `cryptography`, `pytest`, `numpy` available). The broken `.venv` (points to removed base interpreter `C:\Users\ADMINCHIK\...`) was **not** recreated; the existing system interpreter was used with no uncontrolled system changes, no global package installs, no internet downloads.

**Suite: all `test_*.py` in `...\scratch\r6_tree\06_TESTS\` (49 files discovered)**

| Category | Count |
|----------|-------|
| Executed and passed | **456** |
| Executed and failed | **0** |
| Skipped (explained reason) | **1** — `test_two_pass_semantics` (`CreateRestrictedToken` err=5 ACCESS DENIED for research identity; genuine platform limitation, bounded) |
| Not executed | 0 (all discovered tests ran) |
| Prohibited by governance | 0 (no confirmatory computation executed) |

**Result: 456 passed, 1 skipped, 0 failed (exit code 0).**

Every new regression test (§22) passed. All pre-existing tests continue to pass, confirming no regression from the fixes. No test was falsely reported as passed; no skipped/unexecuted test was disguised as PASS.

---

## 25. TESTS NOT RUN AND EXACT REASONS

| Test / computation | Reason |
|--------------------|--------|
| Confirmatory Series A (seed 555774268) | Governance: `can_run_confirmatory = NOT ALLOW`; `confirmatory_status = BLOCKED`; execution prohibited |
| Confirmatory Series B (seed 2026112704) | Reserved, unused; same governance block |
| `test_two_pass_semantics` | Platform limitation: `CreateRestrictedToken` returns ACCESS DENIED for routine research identity; bounded skip |
| Named-pipe IPC (vs subprocess) | Architecture = OWNER DECISION; not implemented/deployed |
| Live ACL verification (`C:\Keys\HYBRID`) | Elevation forbidden; mission rule |
| Out-of-band owner-root fingerprint confirmation | Not obtained; owner decision R6-4 |
| AC11-Signer creation on live host | Owner decision; post-deployment step F |

---

## 26. FINAL DIFF AND SECRET-SCAN REVIEW

### 26.1 Diff summary
Nine candidate-tree files modified (paths and summaries in §22). Five new test files added. No frozen contract, seed, governance state, historical artifact, signed payload, or private key modified.

### 26.2 Secret scan
The report and all candidate changes contain **no private keys, credentials, tokens, or raw ACL/SDL dumps**. The owner-root public-key fingerprint `259fd747...5326` is a non-secret public identity already published in project artifacts. No `BEGIN PRIVATE KEY` or secret material appears in candidate code or the report.

---

## 27. GOVERNANCE INVARIANTS BEFORE / AFTER

| Setting | Required | Before | After | Changed? |
|---------|----------|--------|-------|----------|
| Research Status | PAUSED | PAUSED | PAUSED | No |
| `autonomous_stop.txt` | STOP | STOP | STOP | No |
| `data_acquisition_stop.txt` | STOP | STOP | STOP | No |
| `can_run_confirmatory` | NOT ALLOW | NOT ALLOW | NOT ALLOW | No |
| `confirmatory_status` | BLOCKED | BLOCKED | BLOCKED | No |
| `d9_approval_status` | PENDING | PENDING | PENDING | No |
| `critic_status` | PENDING | PENDING | PENDING | No |
| Protected Holdout | CLOSED / NOT_GRANTED | CLOSED | CLOSED | No |
| Experiment Gate | BLOCK | BLOCK | BLOCK | No |

All invariants **remain exactly unchanged**. No confirmatory computation occurred; no official seed consumed; no Holdout access; no signing/deployment/UAC; no private-key operation.

---

## 28. OWNER DECISIONS STILL REQUIRED (with dependencies)

| # | Decision | Options | Dependency | Consequence of each choice | Blocked action |
|---|----------|---------|------------|---------------------------|----------------|
| R6-1 | Owner-root adoption | Adopt `owner-root-2026-12-11` OR rotate | R6-2 | Adopt: reuse key (verdict B + OOB). Rotate: new provenance, breaks historical chain | R6-5 |
| R6-2 | Historical custody assessment | Accept limited confidence OR reject key | — | Accept: proceed with risk. Reject: forces rotation (R6-1) | R6-1 |
| R6-3 | Signer architecture approval | Approve brokered AC11-Signer model OR reject | A-021/A-022 resolved (candidate) | Approve: enables Phase-2a. Reject: no custody model | Phase-2a |
| R6-4 | Out-of-band fingerprint confirmation | Confirm `259fd747...5326` genuine OR decline | — | Confirm: fingerprint owner-confirmed. Decline: R6 signing blocked | R6-5 |
| R6-5 | Authorization to sign 3 R6 payloads | All / subset / decline | R6-1, R6-4, R6-3, Phase-2a deployed | Authorize all: enables release chain. Subset/decline: release incomplete | Release build/publication |
| R6-6 | New delegated keypair | Generate under AC11-Signer OR decline | Phase-2a + AC11-Signer created | Generate: enables VALID_LOCK. Decline: R6 not acceptable | VALID_LOCK signing |
| D7 | Record SHA-256 hashes | Record OR defer | — | Record: completes D7. Defer: D7 incomplete | Confirmatory authorization |
| D8 | Confirmatory authorization | Permit (contingent on all preconditions) OR not | All §18 conditions | Permit: allows confirmatory. Not: stays blocked | AC-11 execution |
| D9 | Independent critic signoff | External critic APPROVED | Review B + C received | APPROVED: unblocks confirmatory gate | Confirmatory execution |
| OD-X-LOG | Authoritative Owner Decisions Log | Select among competing copies | — | Select authoritative log; don't rewrite history | Governance decisions |
| OD-X-DELEG | Active R5 delegated-key disposition | Decide active/revoked | Revocation registry | Decide status | Trust chain |
| OD-X-D9 | Gate charter & authority mapping | Define D9 vs critic scopes | — | Define scopes | Gate operation |
| OD-X-AUTH | Authority matrix for governance transitions | Define roles | — | Define roles | Gate operation |
| OD-X-DEPLOY | Deployment/UAC/rollback authorization | Authorize Phase-2a | — | Authorize: enables T4-C closure | T4-C closure |

---

## 29. EXACT REMAINING TECHNICAL LIMITATIONS

1. Named-pipe vs subprocess IPC architecture is an **OWNER DECISION** (A-021); implementation prepared but not deployed.
2. `AC11-Signer` identity creation and key Read ACL (step F) are **owner actions**; no live ACL changes made.
3. Live-host ACL / `C:\Keys\HYBRID` evidence not independently re-verified (elevation forbidden).
4. Out-of-band owner-root fingerprint confirmation not obtained (R6-4).
5. R6 governance state: no valid signed R6 state exists; the unsigned candidate references stale `70f6aa7d`. Owner signing required for a valid R6 state.
6. R6 VALID_LOCK: none exists; must be generated under a new delegated keypair and owner-signed.
7. Series A / Series B confirmatory computation: blocked by governance; not executed.
8. D9 and critic signoff: both PENDING; external reviewers required.

---

## 30. FINAL CHATGPT REVIEW READINESS DETERMINATION

**`READY_FOR_CHATGPT_REVIEW`.**

All owner-independent technical remediation is complete and dynamically tested:
- Every owner-independent defect fixed and tested (source manifest, revocation registry fail-closed, broker caller identity, TOCTOU, preregistration pin verification).
- Full non-confirmatory suite: 456 passed, 1 skipped (bounded platform limitation), 0 failed.
- All R5/R6 identities coherent and classified; no silent R5/R6 mixing; no unexplained contradiction.
- Deterministic comp_seed and task-manifest canonicalization reproduced without simulation/seed consumption.
- Statistical overclaims corrected (AC-N12/AC-P10 = documented blocker not impossibility; subsampling b=6 not b=4..30; n_rep=10,000 not 2,000).
- Governance invariants unchanged; no prohibited action occurred.

**A technical readiness determination is NOT AC-11 authorization.** AC-11 execution remains `NOT_READY` pending formal governance authorization (D8, D9, critic signoff, Holdout, etc.).

---

## 31. NO FURTHER CRITIC ENGAGED

**No independent AI critic has been engaged.** No critic prompt was prepared or sent. Per the workflow, the owner submits this single remediation report and its exact GitHub revision to ChatGPT; ChatGPT independently verifies and issues PASS or identifies remaining corrections; only after ChatGPT PASS may the owner involve one further independent AI critic.

---

## GitHub publication

**Report file:** `INDEPENDENT_REVIEWS/REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218.md` on `Mark1l888/GITHUB` `main` (additive; no existing file overwritten).

Per §21.1, the new report does **not** embed its own future commit/blob/SHA. The stable GitHub file URL is:
https://github.com/Mark1l888/GITHUB/blob/main/INDEPENDENT_REVIEWS/REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218.md

Immutable commit SHA, blob SHA, byte length, and SHA-256 are supplied in the OpenCode completion response after publication. The preceding report identity is recorded separately (§2.1).

**Preceding report:** `REVIEW_ABC_ADJUDICATION_REPORT_20261218.md`, commit `3a54ea74a89bf981db94bd1bd8b8d34b57f5d5f9`, blob `65c0897b1c1a36b079e4a7057749d676a2eda3d9`, size 51,923, SHA-256 `393C4C07C867E094B6EEB0E6B76BAA090E33D52D35534B35665978AB71220A43`.

---

**END OF REPORT**
