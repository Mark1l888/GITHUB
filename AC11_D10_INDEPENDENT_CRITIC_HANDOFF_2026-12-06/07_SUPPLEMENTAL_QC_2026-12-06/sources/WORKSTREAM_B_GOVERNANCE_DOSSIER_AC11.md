# WORKSTREAM B — GOVERNANCE, OWNER DECISIONS AND DQ-1 THROUGH DQ-5
## HYBRID 3.0 AC-11 — Owner-Decision Dossier (READ-ONLY governance analysis)

**Status:** Read-only analysis. No governance records modified, no status changed, no confirmatory computation executed. No owner decision manufactured or assigned.

**Workstream:** B (OD-1 through OD-5; DQ-1 through DQ-5; Owner Decision Package §10.1; D-C seed formula options; final governance decision packet)

---

## 1. OBJECTIVE

Complete a read-only governance review of AC-11 confirmatory-readiness artifacts:
- B1: Verify the actual Owner Decisions Log file (SHA-256 + size) and extract the exact wording of OD-1 through OD-5 (lines 248–338).
- B2: Individually reconstruct DQ-1 through DQ-5 (issue definition, controlling document/section, status, evidence, missing evidence, issue type, OpenCode resolvability, closure criteria, dependencies, blocking status).
- B3: Inspect the Owner Decision Package post-independent-audit (verify path/SHA-256/size; analyze §10.1 classification).
- B4: Preserve the D-C seed formula decision options (D-C-Opt1/Opt2/Opt3) with technical implications, governance consequences, and documents requiring owner approval — without choosing an option.
- B5: Identify all unresolved decisions requiring user authority, grouped logically; do not manufacture owner decisions.

---

## 2. FILES INSPECTED — EXACT HASHES AND PATHS

All hashes computed with `Get-FileHash -Algorithm SHA256`; sizes with `(Get-Item).Length`.

| # | File | SHA-256 | Size (bytes) | Lines | Matches previously reported? |
|---|------|---------|--------------|-------|------------------------------|
| F1 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` | `B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13` | 47,779 | 597 | **YES** (both hash and size) |
| F2 | `D:\ft_userdata\AC11_D10_OWNER_DECISION_PACKAGE_POST_INDEPENDENT_AUDIT.md` | `2BBF47BCF731382A7CFE6C577D99A38A3805AC0A2674EDD04FEC69B082FD0F35` | 60,080 | 658 | **YES** (both hash and size) |

### Provenance observation (F1 vs F2 cross-reference)
F2 (§3 artifact identity table, row 10) records the Owner Decisions Log as SHA-256 `FADACE267240C57445A67BB48BFA2D67644696CEF7B278462F544553106179BB`, 16,370 bytes, 246 lines. That is a **pre-erratum version** of the log (it does not include the M-13 erratum appendix or OD-1 through OD-5, which were appended 2026-12-06). The current authoritative log is F1 (SHA-256 `B6E4713D…`, 47,779 bytes, 597 lines). F2's artifact table therefore references a stale log identity; this is noted as a documentation/provenance discrepancy relevant to DQ-5 but does not alter any decision.

### M-13 erratum source artifacts (as recorded in F1, lines 358–370)
- Source artifact: `D:/ft_userdata/AC11_D10_M13_APPEND_ONLY_ERRATUM_DRAFT.md` — SHA-256 `B341EF6A4F8DED77563964CA10ACF8F7F78BFEC932D482571F20A10B9ECDC7DB`, size 20,542 bytes
- Forensic reconstruction report: `D:/ft_userdata/AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT.md` — SHA-256 `E7BBCEDD3D4B86E0AE4E36C05DA8CF9EAEDC9424F655BEB540C4D6EB88084156`, size 29,314 bytes
- Adoption scope: documentary provenance correction only

---

## 3. COMMANDS / TESTS PERFORMED

All read-only, non-executing:

1. `Get-FileHash -Algorithm SHA256` on F1 → `B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13`
2. `(Get-Item).Length` on F1 → 47,779 bytes
3. `Get-FileHash -Algorithm SHA256` on F2 → `2BBF47BCF731382A7CFE6C577D99A38A3805AC0A2674EDD04FEC69B082FD0F35`
4. `(Get-Item).Length` on F2 → 60,080 bytes
5. Full read of F1 (597 lines) — OD-1 through OD-5 at lines 248–338; M-13 erratum section 11 (DQ-1 through DQ-5) at lines 519–565
6. Full read of F2 (658 lines) — §10.1 decision dependency structure at lines 506–514; D-A through D-E decision cards at sections 4–8; missing-evidence register at section 9; final readiness assessment at section 14
7. Cross-reference grep of F2 for "DQ" — no explicit DQ-1…DQ-5 labels in F2; F2 uses D-A through D-E decision cards instead. DQ descriptions live in F1 M-13 erratum section 11.

No runner executed, no statistical computation performed, no protected artifact modified, no status changed, no record edited.

---

## 4. RESULTS

### B1. OD-1 through OD-5 — exact wording (lines 248–338 of F1)

File F1 verified: SHA-256 `B6E4713DDF9C0B5F9D4DE94C1B4F8D3641D58A56AF443B8C72EED97322689E13`, 47,779 bytes. Both match previously reported values. OD-1 through OD-5 were recorded 2026-12-06 under explicit owner authority (OD-1 = B, OD-2 = C, OD-3 = D, OD-4 = C, OD-5 = B). The section header (line 248) is "Entry OD-1 through OD-5 — Owner-approved decisions (recorded 2026-12-06)".

**OD-1 — D1 line 27 interpretation (Version B identity vs manifest consistency)** (lines 258–269)

> **Option taken:** B — D1 line 27 recorded only manifest/folder consistency (DEFECT-015 fix: top-level `AC11_SOURCE_MANIFEST_SHA256.json` now contains the correct hash for `run_ac11_confirmatory_parallel.py` `88e1d4f4…` and `_manifest_hash` `28913cf6…`, byte-consistent with `code\SHA256_MANIFEST.json`). It does NOT record standalone approval of Version B (`88E1D4F4CCFF43DCD8BF5732B523B4DF7626A799F4ED2C22AAD21DF8760EE9F0`) as confirmatory parallel-runner identity.

Rationale (verbatim, lines 262–267): Line 27 contains no "approve", "select", "designate", or "canonical parallel-runner identity" language; no full 64-hex digest; no test output. Line 244 disclaimer: the log "does not authorize, create, or simulate any approval." Operative decision (line 23) designates the RC2 directory as sole canonical code base, not a runner identity. Owner intent for line 27 remains unknown; this is a cautious interpretation of available evidence, not a proven fact of historical owner intent. Version B is not considered approved, nor definitively excluded. Canonical runner identity remains open.

Consequences (line 269): Canonical runner identity remains open; a separate runner-identity decision is still required. Does not establish Version B as canonical runner. Does not waive Version B's verified defects (consumed seed `2026112703`, superseded `v1.3.0-AC11` binding, hardcoded `critic_signoff=None`). Does not authorize confirmatory execution.

**OD-2 — Authoritative manifest for RC2** (lines 273–283)

> **Option taken:** C — Neither `28913cf6…` nor `e86c052e…` is recognized as canonical RC2 manifest on the current evidence chain; canonical RC2 manifest identity remains open.

Rationale (lines 277–280): Established contradiction preserved: RC2-linked `28913cf6…` binds Version B (`88E1D4F4…`) + stale serial `F9601335…` (8 modules) and is bound by frozen preregistration v1.4.0 line 9; RC3-era `e86c052e…` binds Version A (`6B189785…`) + canonical serial `DDB5E58C…` (9 modules) and is bound only by RC3-DRAFT locks. No document reconciles which manifest governs frozen RC2. No owner approval establishes either manifest as authoritative. Asserting either manifest as authoritative would exceed the available evidence.

Consequences (lines 282–283): No manifest/runner binding asserted for RC2. Does not approve any manifest as final or canonical. Does not bind any runner to RC2. Does not authorize execution.

**OD-3 — Authoritative release lock for RC2** (lines 286–297)

> **Option taken:** D — None of the detected release locks is recognized as authoritative for RC2 confirmatory execution against frozen preregistration v1.4.0.

Rationale (lines 290–294): L1 (`EA3582A8…`) and L2 (`B73E32A0…`) both claim `lock_version: v1.4.1-rc3` / `protocol_version: v1.4.1-RC3-DRAFT` but bind different manifests and different preregistration SHAs — internal inconsistency. L4/L4b candidates (`B9F12686…` / `CDA1CD79…`) bind frozen preregistration `F79AFAF6…` but are CANDIDATE — NOT APPROVED, NOT CANONICAL. No lock binds RC2 manifest `28913cf6…`. No lock contains literal runner hashes. No canonical lock assigned without proven normative connection.

Consequences (lines 296–297): Lock gap remains open and documented. Does not approve any release lock. Does not treat any DRAFT or CANDIDATE lock as valid. Does not authorize execution.

**OD-4 — comp_seed formula (with vs without btag)** (lines 300–311)

> **Option taken:** C — Governance/amendment unresolved; seed conflict remains open. Technical conflict established as FACT: frozen preregistration §2 element 20 (line 74) specifies a 3-argument `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1)` with no `beta1_true` and no `btag`, while Version A / Serial implement a 4-argument `comp_seed` adding `btag = int(round(float(beta1_true) * 1000))`. Version B matches the frozen formula literally but pairs it with the consumed seed `2026112703` and superseded `v1.3.0-AC11` binding.

Rationale (lines 304–308): The conflict between the frozen 3-argument formula and the beta-aware 4-argument implementation is verified as FACT across all three runner variants. No implementation is declared automatically compliant with frozen preregistration. Formal amendment draft exists (`DRAFT — NOT APPROVED — NOT EFFECTIVE`); no amendment is approved by this decision. Formal conflict resolution and any amendment remain separate unresolved questions requiring separate owner/governance action.

Consequences (lines 310–311): No change to seed architecture; no runner seed architecture declared compliant. Does not approve any amendment. Does not change the frozen preregistration. Does not authorize execution.

**OD-5 — Runtime verify_release_lock() enforcement** (lines 314–324)

> **Option taken:** B — Confirmatory execution is prohibited until genuine runtime lock enforcement exists. `verify_release_lock()` (or equivalent runtime lock enforcement) must be integrated and called before any confirmatory run.

Rationale (lines 318–321): `verify_release_lock()` is defined only in the handoff `ac11_runner_common.py` (L840–929), absent from RC2 common, and never called in any runner (Version A, Version B, Canonical Serial, Stale Serial). No runner cryptographically binds to any release lock at execution time; locks exist only as static documents. All five runtime enforcement requirements must hold: (1) checking function in the common module of exactly the selected runner; (2) actually called from `main()` of that selected runner; (3) call executes before any confirmatory computation and RNG-consuming operation; (4) check covers owner-approved runner identity, file hashes and protocol identity — noting current `RELEASE_LOCK_PROTOCOL = "v1.4.1-RC3-DRAFT"` would fail-closed against `v1.4.0-AC11`; (5) any mismatch produces fail-closed blocking. Function definition or standalone check outside the real execution path is not runtime enforcement.

Consequences (lines 323–324): Confirmatory execution blocked until runtime enforcement is implemented and verified. Does not authorize confirmatory execution. Does not modify any runner source file. Does not approve any release lock. Does not change any governance state.

**Scope and limitations of OD-1 through OD-5** (lines 328–338, verbatim):

OD-1 through OD-5, individually and collectively, do NOT:
- resolve confirmatory execution;
- approve any manifest;
- approve any runner as canonical;
- approve any release lock;
- approve any multiplicity denominator;
- approve any formal amendment.

All governance preconditions remain unchanged: Research Status = PAUSED; STOP files = STOP; `can_run_confirmatory` = NOT ALLOW; critic signoff = PENDING; Layer 2 = NOT READY; Layer 3 = NOT PRESENT; AC-11 PASS = NOT ESTABLISHED. Confirmatory execution remains NOT ELIGIBLE until ALL governance preconditions are met.

---

### B2. DQ-1 through DQ-5 — individual reconstruction

Controlling records: F1 (Owner Decisions Log) M-13 erratum section 11, lines 519–565 ("Deferred questions DQ-1 through DQ-5 — remain OPEN / UNRESOLVED"); F2 (Owner Decision Package) sections 7 (D-D task manifest and acceptance denominator) and 9 (missing-evidence register). F2 uses D-A through D-E decision cards rather than explicit "DQ-1…DQ-5" labels; grep of F2 for "DQ" returned no matches. All five DQs remain OPEN / UNRESOLVED; the M-13 erratum (ratified as documentary provenance correction only) does not resolve any DQ (F1 lines 521, 532, 540, 547, 555, 563, 565).

#### DQ-1 — Approved task manifest and exact hash

| Field | Content |
|-------|---------|
| 1. Exact issue definition | The final task manifest is `NOT APPROVED` (Owner Log D10 L220–223; M-04 L216: "275 is a working applicable task-set count … not an approved final manifest denominator"). Descriptive reconstructed task-set hashes exist (`AC11_D10_unpacked\AC11_D10_TASK_SET_HASHES.json`) for 278/275/64/211/23/188/3, each marked `NEWLY RECONSTRUCTED — NOT APPROVED`. Task manifest approval and denominator selection are separate decisions, not part of OD-1–OD-5 scope. |
| 2. Controlling document and section | F1 Owner Decisions Log D10 (lines 186–224), M-04 L216, D10 L220–223; M-13 erratum §11.1 (lines 525–532). Also F2 §7 (D-D-1, D-D-2) and F2 missing-evidence item M-11. |
| 3. Current status | UNRESOLVED (deferred). Required before use: owner approval of an exact task manifest with serialization and hash; acceptance-evaluable task identity set drawn from the approved manifest only. |
| 4. Existing evidence | Reconstructed task-set hashes (278 `C5F7BD83…`, 275 `F3696979…`, 64 `BDD425D8…`, 211 `C7886337…`, 23 `8DAD5BE1…`, 188 `3D426838…`, 3 `8BCF0D20…`), all explicitly marked `NEWLY RECONSTRUCTED — NOT APPROVED`; arithmetic 278−3=275, 275−64=211, 211−23=188 verified statically. |
| 5. Missing evidence | Owner-approved exact task manifest with serialization and hash; approved acceptance-evaluable task identity set. |
| 6. Issue type | Owner-decision (manifest approval + denominator selection). |
| 7. OpenCode can resolve without owner authorization? | NO. Manifest approval and denominator selection are owner decisions; OpenCode must not choose a denominator for convenience or to obtain PASS. |
| 8. Exact closure criteria | Owner approves an exact task manifest (serialization + hash); acceptance-evaluable task identity set drawn from the approved manifest only; denominator rule established by separate preregistered rule via governed amendment (see DQ-2). |
| 9. Depends on another DQ or OD? | Depends on D-D (task manifest + denominator) resolution; related to DQ-2 (multiplicity denominator), DQ-4 (148 vs 153), DQ-3 (task-category treatment). Not an OD-1–OD-5 identity decision. |
| 10. Blocks final execution authorization? | YES — final manifest `NOT APPROVED` is a hard block (F2 section 13/14; no confirmatory execution without approved manifest + D-C seed resolution + Layer 3 governance). |

#### DQ-2 — Multiplicity denominator

| Field | Content |
|-------|---------|
| 1. Exact issue definition | No approved denominator exists. Counts 278/275/211/188/148/153 are descriptive/working; the 148-versus-153 difference of 5 is unexplained statically. Preregistration L215: Holm applicability not established. Policy L58/L69: no automatic FWER control. |
| 2. Controlling document and section | F1 M-13 erratum §11.2 (lines 533–540); preregistration L215; policy L58/L69; open decision L136–139 (δ, FWER procedure, descriptive-vs-claim-bearing, exact-binomial OPEN). Also F2 §7 (D-D-6). |
| 3. Current status | UNRESOLVED (deferred). Multiplicity denominator requires a separate preregistered rule via governed amendment; it is not an identity/seed/manifest/lock decision. |
| 4. Existing evidence | Descriptive counts 278/275/211/188/148/153; family size m=12 (12 negative controls AC-N1…N12, prereg L55, TASK-1) reported as prereg structure, not a multiplicity denominator; effective ~65 independent tests described as descriptive count, not preregistered denominator. |
| 5. Missing evidence | Separate preregistered multiplicity rule (via governed amendment); owner definition or explicit decline of a denominator. |
| 6. Issue type | Technical / owner-decision (multiplicity rule). |
| 7. OpenCode can resolve without owner authorization? | NO. Requires governed amendment + owner decision. OpenCode must not derive denominator from file/task/seed/pair counts. |
| 8. Exact closure criteria | Owner defines or explicitly declines a multiplicity denominator through a separate preregistered rule via governed amendment; not chosen for convenience or to obtain PASS. |
| 9. Depends on another DQ or OD? | Related to DQ-1 (manifest), DQ-4 (148 vs 153), D-D-6. Independent of OD-1–OD-5 identity decisions. |
| 10. Blocks final execution authorization? | YES — no approved multiplicity denominator means no defensible acceptance/PASS evaluation; hard block. |

#### DQ-3 — Report-only beta1 = 0.10 tasks and the three METHOD_INAPPLICABLE subsampling tasks

| Field | Content |
|-------|---------|
| 1. Exact issue definition | Report-only beta1 = 0.10 tasks are exploratory (preregistration L59), not acceptance-bearing. The three METHOD_INAPPLICABLE subsampling tasks (3 × AC-P6 × subsampling_studentized) are excluded per M-04 Option 1, but the M-04 supporting record mixes two serial-runner identities (M-13, VERIFIED defect pending append-only erratum), so task-category treatment remains subject to the unresolved classification/manifest questions. |
| 2. Controlling document and section | F1 M-13 erratum §11.3 (lines 541–548); preregistration L59; Owner Log D10 L190 (M-04 Option 1), L196 (owner interpretation based on implementation-level DGP delegation, not literal frozen-prereg wording); M-13 (lines 342–352). Also F2 §7 (D-D-4, D-D-5; table row METHOD_INAPPLICABLE). |
| 3. Current status | UNRESOLVED (deferred). Task-category treatment is a manifest/acceptance decision (D-D), not an OD-1–OD-5 identity decision. |
| 4. Existing evidence | Prereg L59 (β₁=0.10 exploratory/report only); M-04 Option 1 excludes 3 AC-P6 × subsampling_studentized entries; M-13 verified defect (serial ddb5e58c… lines 491/500/509 vs RC2-folder serial f9601335… lines 469/478/487); working-set arithmetic 278−3=275−64=211. |
| 5. Missing evidence | Owner confirmation that M-04 interpretation stands; owner confirmation of report-only/non-acceptance-bearing treatment downstream tied to approved manifest; M-04 supporting-record correction (append-only erratum) before M-04 is used as manifest provenance. |
| 6. Issue type | Owner-decision / documentation (task-category acceptance treatment + M-13 provenance). |
| 7. OpenCode can resolve without owner authorization? | NO. Task-category acceptance treatment and manifest provenance are owner decisions; M-13 correction is a separate append-only erratum requiring owner approval. |
| 8. Exact closure criteria | Owner confirms report-only tasks are non-acceptance-bearing (prereg L59); owner confirms METHOD_INAPPLICABLE exclusions stand per M-04 Option 1; M-04 supporting record corrected via owner-approved append-only erratum; all tied to approved manifest (DQ-1). |
| 9. Depends on another DQ or OD? | Depends on DQ-1 (approved manifest), DQ-5 (M-04 supporting-record correction); related to D-D-4/D-D-5. Not an OD-1–OD-5 decision. |
| 10. Blocks final execution authorization? | YES — task-category acceptance treatment unresolved means acceptance population undefined; hard block via D-D. |

#### DQ-4 — 148 versus 153 discrepancy

| Field | Content |
|-------|---------|
| 1. Exact issue definition | Difference of 5 between unique `(dgp_id, method_name)` pairs (148) and the legacy count "153 compute cells per series" (AC11_MULTIPLE_TESTING_OPEN_DECISION.md L71–73) is unexplained in static evidence. |
| 2. Controlling document and section | F1 M-13 erratum §11.4 (lines 549–555); AC11_MULTIPLE_TESTING_OPEN_DECISION.md L71–73; EVIDENCE_SEED §3.2. Also F2 §7 (D-D-7). |
| 3. Current status | UNRESOLVED (deferred). Reconciliation requires an artifact or owner ruling; it is not part of runner-identity scope. |
| 4. Existing evidence | 148 unique `(dgp_id, method_name)` pairs (reported); 153 legacy "compute cells per series" (reported/legacy); difference = 5 with no static source explaining it; "effective ~65 independent tests" described as descriptive count, not preregistered denominator. |
| 5. Missing evidence | Reconciliation artifact explaining the difference of 5, or owner ruling on which (if either) count governs. |
| 6. Issue type | Factual / provenance (static discrepancy requiring artifact or owner ruling). |
| 7. OpenCode can resolve without owner authorization? | NO. Requires artifact or owner ruling; OpenCode cannot declare one count authoritative. |
| 8. Exact closure criteria | Owner determines which count (if either) governs, or requires a reconciliation artifact; the difference of 5 explained or a count explicitly declined as denominator. |
| 9. Depends on another DQ or OD? | Related to DQ-2 (multiplicity denominator), D-D-7. Independent of OD-1–OD-5. |
| 10. Blocks final execution authorization? | YES indirectly — unresolved multiplicity denominator (DQ-2) is a hard block; DQ-4 feeds the denominator question. |

#### DQ-5 — M-04 supporting-record serial-runner identity mismatch / provenance issue

| Field | Content |
|-------|---------|
| 1. Exact issue definition | `AC11_D10_M04_OWNER_DECISION_RECORD.md` L31/L38 cites canonical serial `ddb5e58c…` (`DGP_SIZE_VALID_CI` lines 491/500/509) while the RC2-folder serial `f9601335…` has the same entries at lines 469/478/487. VERIFIED defect; closure evidence = append-only erratum. |
| 2. Controlling document and section | F1 Owner Decisions Log M-13 entry (lines 342–352) and M-13 erratum §11.5 (lines 557–565); M-04 supporting-record copies listed in erratum §2.1 (three physical copies: two byte-identical at 14,084 bytes citing serial `ddb5e58c…`, one at 14,058 bytes citing serial `f9601335…`); erratum §3 (R1/R2 identities and hashes). Also F2 missing-evidence item M-13. |
| 3. Current status | UNRESOLVED (deferred). M-13 was ratified as **documentary provenance correction only**. Supporting-record correction is a documentation/remediation action, not an OD-1–OD-5 decision; D-D must not treat M-04 as manifest provenance until corrected. |
| 4. Existing evidence | Verified defect across three physical M-04 supporting-record copies (two byte-identical 14,084-byte copies citing serial `ddb5e58c…` lines 491/500/509; one 14,058-byte copy citing serial `f9601335…` lines 469/478/487); R1 (`DDB5E58C…`, 65,320 bytes, current handoff) vs R2 (`F9601335…`, 53,474 bytes, RC2-folder historical copy) are different files; physical-copy diff = exactly five lines (31, 38, 59, 60, 61), 26-byte size difference entirely at line 38 (`(canonical RC2, verified.)` qualifier); M-13 erratum ratified 2026-12-06 as documentary provenance correction only; erratum explicitly leaves open which copy is authoritative and whether R1 or R2 anchors M-04's DGP citation (erratum §7 items 3–4). |
| 5. Missing evidence | Separate owner-approved append-only erratum **formally applied** (the M-13 documentation correction alone does not close DQ-5); identification of authoritative physical copy of the M-04 supporting record; owner/governance determination of whether R1 or R2 anchors M-04's DGP citation. |
| 6. Issue type | Provenance / documentation (serial-runner identity mismatch in supporting record). |
| 7. OpenCode can resolve without owner authorization? | NO. Closure requires a separate owner-approved append-only erratum formally applied; OpenCode must not treat M-04 as manifest provenance until corrected. |
| 8. Exact closure criteria | Separate owner-approved append-only erratum formally applied correcting or re-pointing the M-04 supporting record before M-04 is used as manifest provenance for D-D; authoritative copy identified; R1/R2 anchoring determined by owner/governance. |
| 9. Depends on another DQ or OD? | DQ-5 is documented by M-13 but NOT closed by it. Related to DQ-3 (METHOD_INAPPLICABLE treatment tied to M-04 record), DQ-1 (M-04 used as manifest provenance for D-D). Independent of OD-1–OD-5 (OD-1 through OD-5 do not resolve M-13 and do not authorize its correction — F1 line 350, erratum §10 ref 5). |
| 10. Blocks final execution authorization? | YES — D-D must not treat M-04 as manifest provenance until corrected; unresolved provenance anchors the manifest/acceptance chain; hard block via D-D/DQ-1. |

**DQ-5 precise remaining requirement (from controlling record F1 §11.5 and erratum §7/C):** DQ-5 remains OPEN / UNRESOLVED. The M-13 erratum is APPROVED and formally APPENDED to the Owner Decisions Log on 2026-12-06, effective as a documentary provenance correction only. It records the verified discrepancy across the three physical M-04 supporting-record copies and the R1/R2 attribution. It does NOT identify any physical copy as authoritative. DQ-1 through DQ-5 remain OPEN / UNRESOLVED; M-04 Option 1 remains unchanged; residual M-04 provenance-anchor and physical-copy-authority questions remain unresolved. Closure requires a **separate owner-approved append-only erratum formally applied** (not merely documented). The M-13 correction itself does not close DQ-5 (F1 lines 563, 565; erratum §C).

---

### B3. Owner Decision Package — §10.1 analysis

**File F2 verified:** `D:\ft_userdata\AC11_D10_OWNER_DECISION_PACKAGE_POST_INDEPENDENT_AUDIT.md`, SHA-256 `2BBF47BCF731382A7CFE6C577D99A38A3805AC0A2674EDD04FEC69B082FD0F35`, 60,080 bytes, 658 lines. Matches previously reported SHA-256.

**§10.1 Decision dependency structure (F2 lines 506–514), verbatim:**

1. **D-A (D1 line 27 interpretation)** must precede or run in parallel with D-B: the meaning of line 27 constrains whether Version B can be treated as a designated identity at all.
2. **D-B (frozen RC2 identity)** must precede D-C: the seed-formula ruling depends on which identity (and which manifest/prereg binding) is recognized as frozen RC2.
3. **D-C → D-D ordering (INFERENCE):** D-C should be resolved before D-D adoption because beta-level seed design determines which task identities are meaningful; this is an analytical ordering, not a proven prerequisite and not a normative requirement of the frozen preregistration.
4. **D-D (task manifest + denominator)** is independent of D-A/D-B in substance but must be resolved before any acceptance evaluation can be defined.
5. **D-E (governance separation)** applies to all of the above; none of D-A–D-D alters Layer 2/Layer 3/governance state.
6. **Layer 2** decision is separate and comes after D-A–D-D; Layer 2 does **not** authorize execution (main audit §14).
7. **Layer 3** execution authorization is separate and comes last; all preconditions (critic APPROVED, can_run_confirmatory=ALLOW, STOP lifted, Research Status lifted) must be met.

**Classification of §10.1 (per task instruction):**

The current classification of §10.1 is: **PROPOSED DECISION-SUPPORT DEPENDENCY — NOT ESTABLISHED AS AN INDEPENDENT BINDING GOVERNANCE RULE.**

- Items 1, 2, 4–7 are verified dependency statements.
- Item 3 is explicitly marked INFERENCE ("this is an analytical ordering, not a proven prerequisite and not a normative requirement of the frozen preregistration").
- §10.1 is part of a DRAFT decision-support package (F2 line 6: "DRAFT FOR OWNER REVIEW ONLY — no owner decision has been made, no amendment approved, no canonical runner selected, no manifest or governance changed").
- §10.1 is NOT an independent binding governance rule. No actual adoption of §10.1 as a binding rule was found in any inspected document.

**Do NOT claim D-C cannot be analyzed before D-B.** Item 2 states D-B "must precede D-C," but item 3 is INFERENCE not normative requirement, and D-C can be analyzed analytically (as F2 §6 does at four levels) independent of a D-B resolution. The dependency is an ordering preference, not a hard gate.

**Do NOT treat §10.1 as binding unless actual adoption is found.** No adoption evidence exists; §10.1 remains decision-support only.

---

### B4. D-C seed formula decision — options preserved (no option chosen)

Source: F2 §6 (Decision Card D-C — comp_seed, FROZEN PREREGISTRATION L74, AND AMENDMENT, lines 254–344), consistent with OD-4 in F1.

**Frozen formula (prereg L74 / SEED-3, verbatim from F2 D-C-5):**
`comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1), independent per (series, DGP, method)` — frozen formula has **no beta term**.

**Implemented forms (F2 D-C level 2, lines 278–281):**
- Serial `ddb5e58c…`: 4-arg `(series_seed, dgp_id, method_name, beta1_true=0.0)` with `btag`; formula `(series_seed×1000003 + dtag×1000 + mtag + btag) mod (2³¹−1)`; `confirm_A` base seed `555774268`; binds frozen v1.4.0-AC11 `F79AFAF6…`.
- Version A `6B189785…`: identical 4-arg with `btag`; `confirm_A` `555774268`; binds frozen v1.4.0-AC11 `F79AFAF6…` (comment calls it "DRAFT").
- Version B `88E1D4F4…`: 3-arg `(series_seed, dgp_id, method_name)`, no beta term; formula `(series_seed×1000003 + dtag×1000 + mtag) mod (2³¹−1)` — matches frozen L74 literally; `confirm_A` base seed `2026112703` — CONSUMED/prohibited; no prereg keys in CONFIG; binds `AC11_PREREGISTRATION_V1_3_0_AC11.md` (superseded).

**D-C-Opt1 — Literal frozen 3-argument formula (F2 line 322):**

> Strictly follow the literal frozen formula (prereg L74, no beta term) — favors Version B's seed formula, but Version B has other verified defects.

| Dimension | Content |
|-----------|---------|
| Technical implications | Aligns seed formula with frozen preregistration L74; Version B's 3-arg form matches literally; but serial↔parallel equivalence fails for B vs serial (no btag → B reuses one bootstrap stream across beta while serial/A give distinct streams per beta). |
| Governance consequences | Formula-level disposition only. Does NOT select/approve Version B. Does NOT make Version B compliant overall. Does NOT establish historical RC2 identity. Does NOT authorize execution. |
| What it resolves | Seed-formula literal alignment with frozen L74 (the 3-arg vs 4-arg conflict at formula level). |
| What it does NOT resolve | Version B's consumed seed `2026112703`; Version B's superseded `v1.3.0-AC11` binding; Version B's governance gaps (minimal guards, `critic_signoff=None`, no registry, hardcoded `holm`); Version B's preregistration binding; serial↔parallel equivalence (L281); any amendment approval; any manifest approval. |
| Downstream changes required | If selected: Version B would still require seed replacement (consumed `2026112703` → `555774268`), preregistration re-binding to frozen v1.4.0, governance guard implementation, equivalence verification (L281) under owner authorization, multiplicity rule, manifest approval, Layer 2/Layer 3 authorization, critic APPROVED. |
| Exact documents requiring owner approval | Frozen preregistration v1.4.0-AC11 remains unchanged (no amendment under Opt1); no amendment document approved; task manifest approval separate (DQ-1/D-D); equivalence verification requires explicit owner authorization; Layer 2 and Layer 3 separate authorizations. |

**D-C-Opt2 — Beta-aware amendment path (F2 line 323):**

> Approve beta-aware seed via formal amendment — favors Version A/serial architecture, but amendment is not approved.

| Dimension | Content |
|-----------|---------|
| Technical implications | Would make Version A/serial seed architecture potentially compliant with a beta term (`btag = int(round(beta1_true*1000))`); requires formal preregistration amendment/addendum to v1.4.0-AC11 (per `AC11_D10_SEED_DECISION_MATRIX.md` L121). |
| Governance consequences | Selecting the path does NOT itself approve or adopt an amendment. Any amendment remains `DRAFT — NOT APPROVED — NOT EFFECTIVE` (per matrix L125 and Owner Log D10 L220–223). |
| What it resolves | Nothing definitively — it is a path selection only; the amendment itself is not approved. |
| What it does NOT resolve | Amendment approval (not obtained); Version A's partial preregistration binding (comment calls it DRAFT; label mismatch v1.4.1-rc1-parallel vs v1.4.0); serial↔parallel equivalence verification (L281, not performed, BLOCKED); governance state unchanged; execution not authorized. |
| Downstream changes required | Formal amendment drafted → owner-approved → effective; then Version A could become seed-compliant; still requires equivalence verification, manifest approval, multiplicity rule, Layer 2/Layer 3, critic APPROVED. |
| Exact documents requiring owner approval | Formal amendment document (currently DRAFT — NOT APPROVED — NOT EFFECTIVE); frozen preregistration v1.4.0-AC11 would be amended (requires new version per L245/L362–374); task manifest separate (DQ-1/D-D). |

**D-C-Opt3 — Evidence insufficient (F2 line 324):**

> Recognize current evidence insufficient to decide (seed conflict unresolved; amendment not approved).

| Dimension | Content |
|-----------|---------|
| Technical implications | No seed-architecture determination made; no runner admissible on seed grounds. |
| Governance consequences | Conflict remains unresolved. Does NOT automatically close D-C. Awaits amendment or owner ruling. |
| What it resolves | Nothing — acknowledges the conflict is unresolved. |
| What it does NOT resolve | The seed conflict itself; amendment status; runner admissibility; any execution. |
| Downstream changes required | Owner ruling on amendment vs literal formula; or await signed D1 package / artifact reconciliation; no runner admissible until D-C resolved + D-D + governance. |
| Exact documents requiring owner approval | Owner decision record (F2 §11 template) for D-C; any subsequent amendment or manifest approval separate. |

**Cross-cutting constraint (F2 §6.10 / master prompt §7):** Do NOT assert amendment; do NOT change frozen preregistration. D-C options are presented without recommendation; the user must not be had an option chosen on their behalf.

**Do NOT conflate D-C options with M-04 record labels including METHOD_INAPPLICABLE.** D-C concerns seed formula; M-04/M-13 concerns task classification and serial-runner provenance. They are distinct decision spaces (though DQ-3/DQ-5 touch both).

---

### B5. Final governance decision packet — unresolved decisions requiring user authority

All decisions below are UNRESOLVED and require user/owner authority. No owner decision is manufactured here.

**Group 1 — Runner identity and manifest (runner/manifest provenance)**
- **D-A (D1 line 27 interpretation):** Does D1 line 27 designate Version B as confirmatory runner identity (D-A-Opt1), only manifest/folder consistency (D-A-Opt2), or is evidence insufficient pending signed D1 package (D-A-Opt3)? Owner intent for line 27 is UNKNOWN. Canonical runner identity remains open.
- **D-B (frozen RC2 identity):** Which artifact chain (if any) constitutes frozen RC2 identity, given competing manifests `28913cf6…` (Version B + stale serial) and `e86c052e…` (Version A + canonical serial), RC3-DRAFT release lock, and staging identity `b7cb6203…`? Neither manifest recognized as canonical (OD-2 = C); no release lock recognized as authoritative (OD-3 = D); `NEITHER VERSION — CANONICAL IDENTITY NOT ESTABLISHED`.
- **OD-1 (already decided = B):** Canonical runner identity remains open; separate runner-identity decision still required (D-B). No new OD assigned.

**Group 2 — Seed formula and amendment (D-C)**
- **D-C (comp_seed, frozen L74 vs beta-aware):** Choose D-C-Opt1 (literal frozen 3-arg), D-C-Opt2 (beta-aware amendment path), or D-C-Opt3 (evidence insufficient). Amendment remains `DRAFT — NOT APPROVED — NOT EFFECTIVE`. No option chosen here; OD-4 (= C) leaves governance/amendment unresolved.

**Group 3 — Task manifest, denominator, and acceptance population (D-D / DQ-1, DQ-2, DQ-4)**
- **DQ-1 (approved task manifest + exact hash):** Final manifest `NOT APPROVED`; 275 is working count not approved denominator. Owner must approve exact manifest with serialization + hash.
- **DQ-2 (multiplicity denominator):** No approved denominator; 148 vs 153 unexplained; Holm applicability not established (prereg L215); no automatic FWER control. Requires separate preregistered rule via governed amendment.
- **DQ-4 (148 vs 153 discrepancy):** Difference of 5 unexplained statically; requires artifact or owner ruling.

**Group 4 — Task-category treatment and M-04 provenance (DQ-3, DQ-5, M-13)**
- **DQ-3 (report-only β₁=0.10 tasks + METHOD_INAPPLICABLE subsampling tasks):** Report-only tasks exploratory/not acceptance-bearing (prereg L59); 3 METHOD_INAPPLICABLE exclusions per M-04 Option 1 but tied to a supporting record with verified serial-identity mismatch. Owner must confirm treatment; tied to approved manifest.
- **DQ-5 (M-04 supporting-record serial-runner identity mismatch):** VERIFIED defect (R1 `ddb5e58c…` vs R2 `f9601335…`). M-13 erratum ratified as documentary provenance correction only — does NOT close DQ-5. Closure requires separate owner-approved append-only erratum formally applied; authoritative copy not identified; R1/R2 anchoring undetermined. D-D must not treat M-04 as manifest provenance until corrected.

**Group 5 — Governance preconditions (hard blocks, unchanged by D-A–D-E)**
- Research Status = PAUSED (not lifted)
- STOP files = STOP (`user_data/autonomous_stop.txt`, `user_data/data_acquisition_stop.txt`) — not to be touched
- `can_run_confirmatory` = NOT ALLOW
- Gate/Registry = without changes
- Critic signoff (D9) = PENDING (not APPROVED; independent critic only; this agent cannot approve)
- Layer 2 = NOT READY
- Layer 3 = NOT PRESENT
- AC-11 PASS = NOT ESTABLISHED
- Formal amendment = DRAFT — NOT APPROVED — NOT EFFECTIVE
- Task manifest = NOT APPROVED
- Serial↔parallel equivalence (prereg L281) = NOT performed; BLOCKED; requires explicit owner authorization to execute

**Grouping logic:** Decisions within a group are logically coupled (e.g., D-A → D-B → D-C forms the identity/seed chain; DQ-1/DQ-2/DQ-4 form the manifest/denominator chain; DQ-3/DQ-5 form the task-provenance chain). Groups are largely sequential per F2 §10.1 (D-A before/parallel D-B; D-B before D-C; D-C before D-D as INFERENCE ordering; D-D before acceptance evaluation; D-E cross-cutting). Layer 2 and Layer 3 come last and do not authorize execution by themselves.

**No confirmatory execution may proceed until ALL conditions are met.** F1 line 244 and line 338; F2 sections 13–14: project is not ready for any confirmatory execution, Monte Carlo, clean-room equivalence run, or statistical computation.

---

## 5. LIMITATIONS

- Read-only analysis only; no records modified, no statuses changed, no computations executed.
- F2's artifact table references a pre-erratum version of the Owner Decisions Log (SHA `FADACE26…`, 16,370 bytes, 246 lines) rather than the current F1 (SHA `B6E4713D…`, 47,779 bytes, 597 lines) — a documentation/provenance discrepancy noted but not resolved here.
- No local `.git` exists to authenticate competing git-blob claims vs the `04_GOVERNANCE` log (F2 D-B-4 / missing-evidence M-8).
- No historical execution logs naming the runner hash actually invoked exist locally (F2 missing-evidence M-6).
- Signed D1 authorization package not located locally (F2 missing-evidence M-1; F2 D-A-11 UNRESOLVED).
- DQ descriptions in F2 are expressed as D-A through D-E decision cards, not explicit "DQ-1…DQ-5" labels; grep of F2 for "DQ" returned no matches. DQ definitions are taken from F1 M-13 erratum §11 (lines 519–565).
- No option in D-C (or any D-A–D-E card) is chosen on the user's behalf; no owner decision is manufactured.
- §10.1 is classified as PROPOSED DECISION-SUPPORT DEPENDENCY — NOT an independent binding governance rule; no adoption found.
- M-13 erratum ratified as documentary provenance correction only; it does not close DQ-5.

---

## 6. UNRESOLVED BLOCKERS

1. Canonical runner identity NOT established (`NEITHER VERSION`) — D-A / D-B open (OD-1 = B leaves it open; OD-2 = C, OD-3 = D).
2. Seed-formula conflict unresolved — D-C open (OD-4 = C); amendment `DRAFT — NOT APPROVED — NOT EFFECTIVE`.
3. Final task manifest NOT APPROVED; no approved denominator — DQ-1 / DQ-2 / DQ-4 open (D-D).
4. M-04 supporting-record serial-identity mismatch NOT closed — DQ-5 open; M-13 erratum is documentary correction only; D-D must not treat M-04 as manifest provenance until corrected.
5. Report-only / METHOD_INAPPLICABLE task-category treatment unconfirmed — DQ-3 open.
6. Governance preconditions all unmet: Research Status PAUSED, STOP files STOP, `can_run_confirmatory` NOT ALLOW, critic signoff PENDING, Layer 2 NOT READY, Layer 3 NOT PRESENT, AC-11 PASS NOT ESTABLISHED.
7. Serial↔parallel equivalence (prereg L281) NOT performed; BLOCKED; requires explicit owner authorization to execute.

---

## 7. RECOMMENDED NEXT ACTION

**Do not execute any confirmatory computation. Do not change any governance record or status. Do not assign new OD numbers or reopen OD-1 through OD-5.**

Present this dossier to the project owner for determination of the five decision cards (D-A through D-E) and the five DQs, in the dependency order of F2 §10.1 (recognizing item 3 as INFERENCE, not a normative prerequisite):

1. **D-A:** Resolve meaning of D1 line 27 (Opt1 / Opt2 / Opt3) — owner intent unknown; signed D1 package not located.
2. **D-B:** Establish (or explicitly leave open) frozen RC2 artifact identity among competing manifests/locks — RC3-DRAFT lock must not be treated as a valid frozen RC2 lock and must not be deleted or rewritten.
3. **D-C:** Resolve frozen L74 vs beta-aware seed (Opt1 / Opt2 / Opt3) — no option chosen here; amendment remains DRAFT — NOT APPROVED — NOT EFFECTIVE; frozen preregistration must not be changed.
4. **D-D:** Approve exact task manifest + hash (DQ-1); define or decline multiplicity denominator (DQ-2); resolve 148 vs 153 (DQ-4); confirm report-only / METHOD_INAPPLICABLE treatment (DQ-3) — no denominator chosen for convenience or to obtain PASS.
5. **DQ-5:** Require a separate owner-approved append-only erratum formally applied to correct/re-point the M-04 supporting record before M-04 is used as manifest provenance; identify authoritative physical copy; determine R1/R2 anchoring.
6. **D-E:** Confirm governance separation is preserved (no D-A–D-D outcome changes Research Status, STOP files, `can_run_confirmatory`, Gate/Registry, critic signoff, or Layer 3 authorization); runner identity, amendment, manifest, Layer 2, and Layer 3 remain separate decisions.

Only after all D-A–D-E and DQ-1–DQ-5 determinations, plus Layer 2 readiness, critic APPROVED (independent), `can_run_confirmatory = ALLOW`, STOP lifted, and Research Status lifted, may Layer 3 execution authorization be considered — and confirmatory execution remains NOT ELIGIBLE until ALL governance preconditions are met.

---

**End of dossier.** Prepared 2026-12-06. Read-only; no records modified; no computations executed; no owner decisions manufactured.
