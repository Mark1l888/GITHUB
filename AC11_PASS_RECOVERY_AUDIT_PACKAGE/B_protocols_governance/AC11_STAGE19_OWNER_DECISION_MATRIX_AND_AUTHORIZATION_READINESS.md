# HYBRID 3.0 — STAGE 19: OWNER DECISION MATRIX AND FORMAL REMEDIATION AUTHORIZATION READINESS

**Project:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Original objective (unchanged):** Genuine AC-11 PASS under frozen preregistration v1.4.0-AC11 with all nine conjunctive §16 conditions satisfied.  
**Baseline:** published Stage 18 report `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE18_STAGE17_ERRATA_AND_OWNER_DECISION_READINESS_AUDIT.md`, commit `ec751971624a4656b62ef56bb01a74525800ff68`.  
**Report (GitHub target):** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE19_OWNER_DECISION_MATRIX_AND_AUTHORIZATION_READINESS.md`.  
**Mode:** STRICT READ-ONLY decision-matrix preparation. No implementation, no simulation, no Gate call, no owner decision, no critic appointment.  
**Date:** 2026-12-03.

---

## 1. Executive conclusion

Stage 19 converts the blocking Owner Decisions identified in Stage 18 into an unambiguous decision matrix. It does **not** decide any of them, does **not** authorize remediation, and does **not** start Stage 20.

Verified state at the time of this report:

- `origin/main` is exactly the Stage 18 publication commit `ec751971624a4656b62ef56bb01a74525800ff68` (parent `87d2f1a0f43f21fa5052fc5c15649fc27ed72783`). There are **no commits after Stage 18** on `main` or on any fetched remote branch dated after Stage 18.
- The append-only Owner Decisions Log still has git blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`. **No new owner decision, no amendment and no new authorization after Stage 18 exists.** D1–D9 remain the operative decisions.
- Frozen preregistration v1.4.0-AC11 is unchanged: blob `aa61b566debe3bf24114a0176e39f7f90df54167`, SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`. The frozen RC2 eight-file manifest aggregate remains `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`.
- Research Status = PAUSED; `user_data\autonomous_stop.txt` = `STOP`; `user_data\data_acquisition_stop.txt` = `STOP`; `can_run_confirmatory` = NOT ALLOW; independent critic signoff = PENDING. Confirmatory A `555774268` and B `2026112704` remain reserved and unused; historical `2026112703` remains consumed and prohibited.
- Stage 18's matrices are preserved verbatim in substance: §16 = **4 SATISFIED (#4, #5, #8, #9); 4 NOT SATISFIED (#1, #2, #3, #6); 1 SCIENTIFICALLY UNCERTAIN (#7)**. §20 = **3 DONE (#5, #6, #7); 3 NOT DONE (#1, #2, #3); 1 PENDING (#4)**. Formal completion of §20 #7 does not erase the technical defect that T1 still embeds consumed seed `2026112703`.
- No Gate was executed in Stage 18 or Stage 19. The predicted BLOCK from static source inspection is a **static prediction**, not an observed runtime verdict.
- A separate, **pre-existing** governance document (`AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md`, dated 2026-12-02) records further owner decisions E.1–E.11 that must be taken before Confirmatory, together with `Release authority = BLOCKED`, `OWNER_AUTHENTICITY = NOT ESTABLISHED` and `family_size = 633` as an unapproved candidate. These predate Stage 18; they are not post-Stage-18 changes, but they are unresolved authority relevant to the overall path.

OD-A through OD-F are necessary, separable and now formulated with explicit options. D1 is **not reopened**: T1 remains the owner-designated canonical RC2 source directory. OD-B addresses only the residual question of keeping T1 as the working canonical directory or making a byte-identical version-controlled copy. Tracked Gate/Registry components are **not** assumed authoritative for T1; their authority is the subject of OD-D.

**Final Stage 19 status: `BLOCKED_BY_UNRESOLVED_AUTHORITY`.** The OD-A–OD-F matrix itself is complete and unambiguous, but two classes of unresolved authority prevent declaring the overall authorization docket ready: (1) the pre-existing Owner Trust Root decisions E.1–E.11, Release authority BLOCKED, `OWNER_AUTHENTICITY = NOT ESTABLISHED` and the unapproved `family_size = 633` candidate, all of which the briefing requires to be resolved before Confirmatory; and (2) internal contradictions in Stage 18's own docket wording that must not be silently inherited. Stage 19 does not resolve either class. No decision was taken, no remediation was authorized, and no execution precondition was met.

---

## 2. Exact repository and governance state

### 2.1 Git state (primary inspection, fetch performed)

| Item | Value |
|---|---|
| Remote `origin` | `https://github.com/Mark1l888/GITHUB.git` |
| `origin/main` after fetch | `ec751971624a4656b62ef56bb01a74525800ff68` |
| Parent of `origin/main` | `87d2f1a0f43f21fa5052fc5c15649fc27ed72783` |
| Commits after Stage 18 | **NONE** (`git log --all --since=2026-12-03` empty) |
| Stage 19 publication base | new worktree detached at `ec751971624a4656b62ef56bb01a74525800ff68` |
| Stage 19 change scope | exactly one added report file; no other file added, modified or deleted |

### 2.2 Published artifact identities

| Artifact | Git blob | Raw SHA-256 / hash |
|---|---|---|
| Stage 18 report (published) | `8c038273a1bde2def185c01fd59566a904d8dd8a` | `430082AD25E7B62E09980086ECC06FFC0E0CD3D4E8AE8882D68A254998E7AEA2` |
| Owner Decisions Log | `337bae45428ce7e3ca09e20cca56c5bc576d2aaf` | unchanged since Stage 18 |
| Frozen preregistration v1.4.0-AC11 | `aa61b566debe3bf24114a0176e39f7f90df54167` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| Frozen RC2 manifest aggregate | T1 static manifest | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` |

Line-ending discipline: on this Windows checkout `core.autocrlf=true` and `.gitattributes` contains `* text=auto`, so raw working-tree bytes of tracked Markdown files can contain CRLF and hash differently from the LF blob. All hashes quoted above are the LF/canonical bytes or git-normalized blob identities. A raw CRLF checkout hash must not be mistaken for a content change.

### 2.3 Source trees kept separate

| Tree | Path | Status |
|---|---|---|
| **T1** | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` | D1 canonical RC2; external to git; all eight raw LF files match `28913cf6…` |
| **T2** | `…\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\` | tracked mirror; LF-normalized hashes match T1; CRLF checkout; **not canonical by virtue of hash equality** |
| **T3** | `…\02_SOURCE_CODE\` with `…\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` (`e86c052e…`) | different source identity; four of eight files diverge; referenced by RC3/RC4 Release Lock, not by D1/D7 |
| External Gate / Registry | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (`4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`) and Registry `…\hypothesis_registry.py` (`60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979`) with data store `…\hypotheses.jsonl` (`e4f031c3…`) | actually loaded by T1; outside tracked project; **not owner-designated** |
| Tracked Gate / Registry | `…\02_SOURCE_CODE\gate\experiment_gate.py` (`d906f28ba455ed4d49e58bacbb3a81efb2c3e1d509bc7d0bf56de9abbeed54d0`) and `…\02_SOURCE_CODE\hypothesis_registry.py` (`776257065e1647a62aa04c92bf7bd7182943adf5e54ce99ff215557dc7f61b08`) | auditable, but not automatically authoritative for T1 |

The static eight-file manifest includes `run_main_wrapper.py` as entry #6 (`52d234be…`). The runtime `sys.modules` hash functions omit it. These are **different layers**: adding the wrapper to runtime hash coverage is not adding it to the static manifest a second time.

### 2.4 Governance state

| Item | Current value | Consequence |
|---|---|---|
| Research Status | PAUSED | §20 #1 NOT DONE |
| `autonomous_stop.txt` | `STOP` (6 bytes) | §20 #2 NOT DONE |
| `data_acquisition_stop.txt` | `STOP` | no acquisition |
| `can_run_confirmatory` | NOT ALLOW | §20 #3 NOT DONE; no execution |
| Independent critic signoff | PENDING | §20 #4 PENDING; D9 mandates genuine external review |
| Confirmatory A seed | `555774268` reserved, unused | D6; not consumed by Stage 19 |
| Confirmatory B seed | `2026112704` reserved, unused | D6; not consumed by Stage 19 |
| Historical seed | `2026112703` consumed, prohibited | T1 still embeds it; implementation blocker |
| Release Lock | stale RC3 identity (`v1.4.1-rc3`, `e86c052e…`) | must be regenerated only after final freeze and reviews |

---

## 3. Owner Decisions after Stage 18

Method: primary git inspection (`fetch`, `rev-parse`, `log --all`), direct reads of the published Owner Decisions Log in both the Stage 18 worktree and the older local staging copy, and targeted searches of governance files for post-Stage-18 approval/authorization language.

Findings:

1. The Owner Decisions Log is append-only and its published blob is unchanged (`337bae45…`). Its entries are D1–D9, dated 2026-11-29. No D10 or later log entry exists. Proposed D10/D11/D12 items appear only as proposals in `AC11_OWNER_DECISION_REQUEST.md`; they are not decisions and create no authority.
2. No commit after Stage 18 exists on any remote branch fetched from `origin`; the additional remote branches (`ac11-owner-trust-*`, `ac11-rc3-*`, `ac11-rc4-*`, anti-loop branches) predate Stage 18 and contain no new owner authorization for AC-11 remediation.
3. No new document was found that changes the frozen preregistration, the manifest, the STOP files, Research Status, `can_run_confirmatory`, seed reservation, or critic requirement.
4. D8 is a **conditional confirmatory authorization** tied to preconditions; it is not a remediation-scope authorization. It cannot be read as OD-A approval.
5. D9 prohibits self-approval and assigns the APPROVED verdict to a genuine independent critic. No appointment or verdict exists.
6. A broader, pre-existing owner-decision set exists: `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` (2026-12-02) lists E.1–E.11 as owner-only decisions that must be taken before Confirmatory and records `Release authority = BLOCKED`, `OWNER_AUTHENTICITY = NOT ESTABLISHED`, `family_size = 633` as an unapproved candidate, and identity/authenticity conditions that are not established. These are **not new after Stage 18**, but Stage 18's unqualified phrase "exact owner decisions remaining" is too broad: it applies to the narrow Stage 17 remediation docket, not to the whole governance corpus. Stage 19 does not decide E.1–E.11.

Conclusion: **no post-Stage-18 state change requiring reconciliation was found.** The blocking items are owner decisions: OD-A–OD-F are formulated here, and the separate E.1–E.11 set remains with the owner. Absence of objection is not consent.

### 3.1 Stage 18 wording defects observed in Stage 19 (informational; Stage 18 not edited)

Adversarial re-reading of Stage 18 identified internal wording defects. They do not change the mandated §16/§20 counts and are recorded here so they are not inherited by Stage 19 or later stages:

- **X9 self-contradiction:** Stage 18 §3 line 86 declares "eight modules + wrapper" a double-count, but §8 E1 line 284 repeats that phrasing. Correct form: eight modules **including** the wrapper.
- **OD-B option inconsistency:** Stage 18 §10 line 321 offers "formally redesignate" while line 332 says D1 is binding and must not be reopened. Stage 19 excludes redesignation (§4 OD-B).
- **Raw-SHA label:** Stage 18 §2.2 labels CRLF-checkout file hashes as "raw SHA-256 of published bytes"; the quoted values are LF/canonical bytes. Stage 19 states the line-ending distinction explicitly (§2.2).
- **OD-F status contradiction:** Stage 18 §10 calls OD-F optional/non-blocking while §11 BLK-08 marks it as blocking original PASS. Stage 19 treats OD-F as optional, with no §16/§20 effect.
- **§16 #1 paraphrase:** Stage 18 drops "constant α", the AC-P9 descriptive exception and the §6 matrix qualifier. The status (NOT SATISFIED) is unchanged; the full condition text is not weakened by this report.
- **"Owner-designated Gate/Registry" wording:** Stage 18 §8 E1 uses the phrase as a settled category, but Stage 18 §10 and Stage 17 state no designation exists. Stage 19 leaves authority to OD-D.
- **Method citation:** Stage 18 §9 cites §6/§9 for the twelve method identifiers, which are actually in preregistration §2 element 6. Static matching status is unaffected.
- **Internal critic attribution:** Stage 18 records an internal `independent-critic` session with "CONFIRMED 5/5" but no artifact establishing a D9 formal appointment or APPROVED signoff. Stage 19's internal streams are likewise not the D9 critic.

No Stage 18 file was edited; these observations are addendum-only.

---

## 4. Owner Decision matrix OD-A – OD-F

For every decision: current fact, exact problem, admissible options with consequences, risks/dependencies, recommendation, and the exact action the owner must state. No option below has been taken.

### OD-A — Protocol-preserving remediation authorization

**Current fact.** T1 is pinned to `v1.3.0-AC11` strings and embeds consumed seed `2026112703`; its runtime hash closure is incomplete, its wrapper contains hard-coded paths outside T1, its tests target different trees, and `ExperimentGate()` is constructed without Registry or permitted data sources. Frozen v1.4.0-AC11 requires fixed methods/parameters, fresh seeds, fail-closed provenance and SHA-256 fixation. No owner document authorizes the technical edits needed to close these discrepancies; D8's conditional permission is not a remediation authorization.

**Exact problem.** "Remediation" currently conflates four different authorization categories with different identity effects. A blanket authorization would silently change code identity and provenance.

The four categories below are **separate authorization axes**. Category A-P and category A-M both concern manifest-listed files, but they are listed separately because protocol conformance and non-conformance implementation repairs have different justifications; either one changes code identity if it changes bytes.

| Axis | Content authorized | Technical consequence | Risk / dependency |
|---|---|---|---|
| A0 — defer | nothing in any category | All blockers remain open | No path to genuine PASS; honest but static |
| A-P — protocol-conformance corrections only | version pins (`v1.3.0-AC11` → frozen `v1.4.0-AC11`), seed pin (`2026112703` → `555774268`), preregistration filename/hash references | These values live inside manifest-listed runner files, so any such edit changes one or more of the eight digests → **OD-C new identity**; frozen statistical rules themselves are NOT changed | Must not alter §16 criteria, DGP inventory, methods, acceptance thresholds or the frozen preregistration; must not be represented as retaining `28913cf6…` |
| A-M — other manifest-listed source changes | runtime-hash coverage correction (wrapper/Gate/Registry), `module.__file__` guards, hard-coded wrapper path corrections, test applicability | Also changes manifest-listed bytes → **OD-C new identity**; no second static wrapper entry | Depends on OD-D for Gate/Registry identity; line-ending normalization must be explicit |
| A-G — Gate / Registry / data store / provenance wiring | authoritative component choice, passing Registry to Gate, hypothesis registration, `permitted_data_sources`, mutable data snapshot, environment identity | External identity has no git blob; tracked component requires re-pointing (also A-M/OD-C); mutable registry data must not be inserted into the immutable eight-file manifest | Depends on OD-D; registration is data mutation, not a review |
| A-H — optional hardening only | review↔code/prereg/manifest hash binding, signed artifacts, CRLF guards, environment lock | No frozen-protocol requirement is created or changed | Depends on OD-F; must not be promoted into §16/§20 |

**Recommendation.** For owner consideration: A-P and A-G are required to close documented protocol/Gate discrepancies; A-M is required to close runtime-hash and path defects; A-H is discretionary. Decide A-P, A-M, A-G and A-H **separately** (A0 is available for any axis). Do not merge them into a blanket authorization. This is a recommendation only — Stage 19 authorizes nothing, and no axis authorizes Gate execution or confirmatory computation.

**Exact owner action required.** A written decision stating for each axis: "A-P AUTHORIZED / DEFERRED / REJECTED", "A-M AUTHORIZED / DEFERRED / REJECTED", "A-G AUTHORIZED / DEFERRED / REJECTED", "A-H AUTHORIZED / DEFERRED / REJECTED", plus the explicit sentence that no Gate call, no confirmatory computation and no change to frozen preregistration v1.4.0-AC11 is authorized by this decision.

### OD-B — Canonical RC2 identity

**Current fact.** D1 already designates T1 (`D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`) as the sole canonical code base, with aggregate `28913cf6…`. T2 has LF-normalized content hashes equal to T1 but is a tracked CRLF mirror and is not designated. T3 is a different identity. D1 is binding and is **not reopened**.

**Exact problem.** The only residual question is operational: keep T1 as the working canonical source directory, or create a version-controlled copy that is byte-identical to T1 and explicitly fix its status. Equality of normalized hashes does not make T2 canonical.

| Option | Meaning | Technical consequence | Risk / dependency |
|---|---|---|---|
| B1 — keep T1 | T1 remains the working canonical directory; no copy designated | No new content identity; no git blob for the executable tree | Provenance must record external absolute path and raw file hashes; no git-native audit trail for T1 itself |
| B2 — byte-identical version-controlled copy | Owner authorizes a new controlled copy of T1's exact bytes with explicit status "byte-identical copy of D1-designated RC2" | Content identity stays `28913cf6…` if bytes are exactly preserved; new git blob identity is added | Git `text=auto`/`autocrlf` can convert line endings and change bytes; must preserve LF bytes and verify hashes; copy must not silently become canonical or replace T1 |
| B0 — defer | no change | Remediation target remains undecided in practice, although D1 remains legally binding | Blocks any implementation start |

**Explicitly excluded:** redesignating T2 or T3 as canonical, or reopening D1. Those would require a new owner decision and are outside Stage 19.

**Recommendation.** B1 (retain T1 as the working canonical directory) unless the owner requires a git-native byte snapshot; in that case B2 with explicit byte verification. If B2 is chosen, the decision must name the exact destination path and state that it is a byte-identical copy, not a redesignation.

**Exact owner action required.** "D1 is confirmed as binding; T1 remains canonical. Option B1 retained OR option B2 authorized for byte-identical copy at `<explicit path>` with status recorded as copy, not redesignation."

### OD-C — Source changes and new identity designation

**Current fact.** The frozen RC2 manifest aggregate is `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`, computed over eight files: `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`, `stats_ac.py`, `stats_ac_ci.py`. `run_main_wrapper.py` is entry #6 of the **static** manifest even though it is absent from the **runtime** `sys.modules` hash closure. `make_manifest.py` is excluded per D1/D7. The Release Lock currently binds RC3 (`e86c052e…`), not RC2.

**Exact problem.** Any authorized byte change to any manifest-listed file invalidates `28913cf6…`. Changed code cannot keep the name "unchanged RC2". Manifest regeneration and a new identity designation must follow the final byte freeze, not precede it. D6 fixed seeds; it did not decide code identity (Stage 17's "OD-C = D6" footnote is wrong).

| Option | Trigger | Technical consequence | Risk / dependency |
|---|---|---|---|
| C0 — no source change | no remediation authorized | `28913cf6…` retained; blockers BLK-02/03 remain | Genuine §20/§16 closure remains impossible |
| C1 — byte-identical copy only | OD-B option B2 | Content identity `28913cf6…` retained; git identity added | Must verify byte equality, not LF-normalized equality only |
| C2 — authorized source change | OD-A A-P, A-M or A-G involving source bytes | New aggregate value must be generated after the **final** freeze; code must receive a **new explicit identity designation**; previous RC2 identity must be archived as historical, not reused | Critic review target, manifest, self-audit and Release Lock all depend on the final bytes; changing bytes after review invalidates the review |
| C3 — no redesignation after change | attempted retention of old identity | Provenance statement becomes false | Rejected as factually invalid; listed only to record that it is not admissible |

**Constraints.** Do not add `run_main_wrapper.py` to the static manifest a second time. Do not conflate static manifest membership with runtime hash closure. Do not mix T1, T2 and T3. The new aggregate value cannot be named before the final bytes exist.

**Recommendation.** C2 if OD-A authorizes source edits; otherwise C0/C1. The owner must designate the new identity **after** the freeze and explicitly state that the old RC2 identity applies only to the unchanged historical bytes.

**Exact owner action required.** "After the final authorized source freeze, regenerate the manifest and designate the resulting code identity as `<name>`; `28913cf6…` remains the identity of the unchanged historical RC2 bytes only."

### OD-D — Authoritative Gate / Registry / data store / gate_token

**Current fact.** T1 actually loads the external Gate `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` (`4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`) and an external Registry `…\hypothesis_registry.py` (`60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979`) whose data store `…\hypotheses.jsonl` (`e4f031c3…`, 56 lines, 227,566 bytes) lies outside the tracked project. Neither external implementation was explicitly owner-designated. The tracked implementations (`d906f28b…` Gate, `77625706…` Registry) exist but are not automatically authoritative for T1. Static source shows `gate = ExperimentGate()` with no Registry → `registry=None`; `permitted_data_sources=None` → empty set; `data_source="synthetic"` therefore fails the permitted-source check. `hypotheses.jsonl` contains no `AC-11-CI-COVERAGE` record and zero APPROVED reviews. T1 does not import `gate_token` directly, but the external Gate loads it internally (`experiment_gate.py:66–96`, external SHA-256 `8e62a5e3…`); tracked `gate_token.py` is `173dbe49…`. Its authority is therefore an actual-use question, not a hypothetical one. **No Gate call was executed; no BLOCK verdict was observed.**

**Exact problem.** The owner must name which implementations and which mutable data store are authoritative, and must decide whether gate_token is part of the controlled identity. Tracked status alone does not confer authority for T1; external hashing alone does not confer authority either.

| Option | Meaning | Technical consequence | Risk / dependency |
|---|---|---|---|
| D1 — external implementations as used by T1 | Designate the external Gate/Registry actually loaded by T1, with pinned SHA-256 and controlled snapshot of the data store | No git blob for those files; identity must be recorded by external hash and path; data store remains mutable and outside tracked project | Requires explicit hash pinning, data-store snapshot/versioning and path stability; OD-A A-G needed for plumbing |
| D2 — tracked implementations | Designate tracked Gate/Registry as authoritative | Auditable git blobs; requires re-pointing T1 imports and migrating/creating Registry data | Import path change is a source change → OD-C; migration of mutable data must be separately authorized; must not silently convert registry data into immutable manifest entries |
| D3 — explicitly controlled alternative | Owner names a different, controlled implementation set and exact paths | Same evidence requirements as D1/D2, plus explicit designation | Must not be a vague "use whatever works"; depends on OD-A A-G and OD-C |
| D4 — defer | no designation | Gate wiring stays undefined; static prediction of failure remains | Blocks Gate/Registry work; no execution |

**Sub-decisions required in the same owner decision:** (a) authoritative Gate path + hash; (b) authoritative Registry path + hash; (c) authoritative `hypotheses.jsonl` data store path and snapshot rule; (d) whether `gate_token.py` is in scope — it is loaded internally by the external Gate even though T1 does not import it directly — and, if in scope, its authoritative path + hash; (e) explicit `permitted_data_sources` value for the synthetic-only experiment (the empty default fails); (f) authorization to register `AC-11-CI-COVERAGE` in the chosen Registry — registration is data mutation, not a fake review.

**Recommendation.** Recommended default for owner consideration: D1 — designate the external implementations actually loaded by T1, pin their external SHA-256 and place the data store under a controlled snapshot rule; this avoids unrequested source re-pointing. Choose D2 only if the owner requires git-auditable identities and separately authorizes import re-pointing (OD-C) plus registry data migration. D3 only with fully named paths and hashes. In every case the owner answers (a)–(f). Do not infer authority from git tracking or from current import behavior. The static BLOCK prediction must not be recorded as an observed Gate result.

**Exact owner action required.** "Authoritative Gate = `<path>` with SHA-256 `<hash>`; authoritative Registry = `<path>` with SHA-256 `<hash>`; authoritative data store = `<path>` with snapshot rule `<rule>`; gate_token status = `<used/not used, path and hash>`; permitted_data_sources = `<explicit value>`; registration of hypothesis `AC-11-CI-COVERAGE` is `<authorized/not authorized>`."

### OD-E — Independent critic appointment and verdict

**Current fact.** D9 mandates a genuine independent critic with `critic_signoff = 'APPROVED'` and `critic_id`; self-assignment, mimicking an independent auditor and treating own tests as independent verification are prohibited. Signoff is PENDING, no critic is appointed, and the Registry contains zero APPROVED reviews. Stage 19's internal adversarial verification is **not** a formal appointment and issues no verdict.

**Exact problem.** Appointment authority and verdict authority are distinct. The owner may appoint a critic but may not issue, predetermine, synthesize or backdate the verdict. Stage 19 does not appoint OpenCode (or any other agent) as the project's formal independent critic; no such appointment is created by this report.

| Option | Meaning | Technical consequence | Risk / dependency |
|---|---|---|---|
| E1 — appoint named external critic | Owner appoints a specific, named, independent reviewer | Review can be performed only on the final exact source identity and frozen preregistration | Must occur after OD-A/C final freeze; appointment is not an APPROVED verdict |
| E2 — defer appointment | no review | §20 #4 remains PENDING; Gate cannot pass; no confirmatory | Blocks execution |
| E3 — self-approval / OpenCode as formal critic | attempted shortcut | Explicitly prohibited by D9 and by Gate check 3 | Not admissible; recorded only to exclude it |

**Materials to transfer on appointment:** final source tree identity (aggregate + per-file hashes), frozen preregistration v1.4.0-AC11 with SHA-256 `F79AFAF6…`, regenerated manifest after freeze, authoritative Gate/Registry identity from OD-D, exact evidence paths, seed provenance (A `555774268`, B `2026112704`, historical `2026112703` consumed), and the list of §16/§20 conditions. The review target must be the exact final bytes, never a tree that may change afterwards.

**Verdict and provenance recording:** the genuine critic records `critic_id`, `verdict`, `comment` and timestamp in the authoritative Registry/review artifact; the artifact identity and the critic's identity are independently verified before Release Lock creation. A verdict of APPROVED cannot be presumed; REFUTED or other outcomes must be preserved.

**Recommendation.** E1 after the final freeze; no APPROVED verdict may be anticipated in Stage 19.

**Exact owner action required.** "I appoint `<named independent critic>` as reviewer of the final frozen identity `<identity>`; I do not predetermine or issue the verdict; the verdict must be recorded with `critic_id` and independently verified for provenance."

### OD-F — Optional trust hardening

**Current fact.** Stage 18 §8 E5 identifies optional hardening: review-to-code/prereg/manifest hash binding, signed review artifacts, environment identity capture, runtime closure guards and CRLF normalization guards. Frozen §20 and §16 do not mandate these items. Stage 18 §10 classifies OD-F as **optional**, not a blocker.

**Exact problem.** Optional recommendations must not be silently promoted into mandatory §16/§20 criteria or used to claim AC-11 closure.

| Option | Meaning | Technical consequence | Risk / dependency |
|---|---|---|---|
| F1 — adopt listed hardening in full | Add hash binding, signed artifacts, environment identity, closure guards | Extra provenance work; may require source/config changes | If source files change, OD-C applies; must remain labelled optional governance hardening, not frozen-protocol requirement |
| F2 — adopt subset | Owner names the specific measures | Only named measures apply | Must enumerate; no implicit adoption |
| F3 — defer/reject | no hardening beyond frozen requirements | No new criteria created | Provenance gaps remain documented, not falsely closed |

**Recommendation.** F3 (defer) unless the owner identifies a binding governance need; if adopted, use F2 with an explicit list. Any adopted measure must be recorded as owner-chosen hardening with its source of authority, never as a §16/§20 requirement.

**Exact owner action required.** "Optional hardening items adopted: `<explicit list>`; all others deferred; none is added to §16 or §20."

---

## 5. Recommended sequence of owner decisions

1. **OD-A** — decide the four authorization axes separately (A-P, A-M, A-G, A-H). This defines what may be touched.
2. **OD-B** — confirm D1/T1 and decide B1 or B2. This defines the working canonical tree.
3. **OD-D** — designate Gate, Registry, data store, gate_token status, permitted sources and hypothesis registration. Needed before plumbing can be designed.
4. **OD-C** — accept in advance that authorized byte changes create a new identity; designate the new identity **after** the final freeze, not before. (The decision rule can be agreed now; the name follows the bytes.)
5. **OD-E** — appoint a named critic **after** the final freeze and manifest regeneration; do not predetermine the verdict.
6. **OD-F** — decide optional hardening; keep it out of §16/§20.

No technical action follows automatically from these decisions beyond what each decision explicitly authorizes.

---

## 6. Dependency graph

```
OD-A (scope)  ──►  OD-B (target tree) ──►  authorized remediation (future stage)
      │                                        │
      └──►  OD-D (Gate/Registry/data store) ────┤
                                                ▼
                                     FINAL SOURCE FREEZE
                                                │
                          ┌─────────────────────┼──────────────────────┐
                          ▼                     ▼                      ▼
                   manifest regen        self-audit (§16 #6)     OD-C identity designation
                          │                     │                      │
                          └────────────> OD-E critic review (exact final identity)
                                                │
                                    review-provenance verification
                                                │
                                                ▼
                                        Release Lock regeneration
                                                │
                                  six pre-Gate §20 checks (#1,#2,#4,#5,#6,#7)
                                                │
                                        real Gate evaluation (#3)
                                                │
                                  seven-condition §20 recheck
                                                │
                             separate authorization: Confirmatory A (555774268)
                             separate authorization: Confirmatory B (2026112704)
                                                │
                                   final §16 adjudication (all nine)
```

Edges of importance:

- Remediation depends on OD-A, OD-B, OD-D. It does **not** depend on OD-F unless the owner adopts a hardening that requires source changes (then OD-C applies).
- Manifest regeneration depends on the final freeze, not on the start of remediation.
- Critic review depends on the final frozen identity, manifest and OD-E appointment; reviewing an unfinalized tree cannot close §20 #4.
- Release Lock depends on verified review provenance, not merely on the existence of a review file.
- Gate evaluation depends on six pre-Gate checks and explicit authorization; it is never placed before those checks.
- Confirmatory seeds require separate owner authorizations; neither is consumed by any Stage 19 action.

**Stage 19 terminates before the first arrows are executed.**

---

## 7. Explicit questions requiring owner answers

1. OD-A: for each axis separately — A-P (protocol-conformance corrections), A-M (other manifest-listed source repairs), A-G (Gate/Registry/data store/provenance wiring), A-H (optional hardening) — is it AUTHORIZED, DEFERRED or REJECTED?
2. OD-B: keep T1 as working canonical directory (B1), or authorize a byte-identical version-controlled copy (B2) at which exact path? (D1 is not reopened.)
3. OD-C: does the owner accept that authorized byte changes create a new identity, and what naming rule will be applied after the final freeze?
4. OD-D: what are the exact authoritative paths and hashes for Gate, Registry, data store and gate_token; what is the permitted-data-sources value; is registration of `AC-11-CI-COVERAGE` authorized?
5. OD-E: who is the named independent critic, when is appointment made, and what materials define the review target? (The owner cannot issue APPROVED.)
6. OD-F: which optional hardening measures, if any, are adopted, and how is their non-normative status recorded?
7. Does the owner explicitly reaffirm that no Gate call, no confirmatory computation, no seed use, no STOP/PAUSED change and no preregistration change is authorized by these decisions?
8. Does the owner confirm the scope relationship between the OD-A–OD-F remediation docket and the separate Owner Trust Root E.1–E.11 decisions (including release authority, owner authenticity and the `family_size = 633` candidate), and state which set is to be resolved first? Stage 19 does not decide or merge them.

---

## 8. Actions that remain strictly forbidden

Even after the owner answers the questions above, the following remain prohibited without separate, explicit authorization:

- Any real, demo or paper order; any private API key; any production change.
- Running the Gate or `can_run_confirmatory` outside a separately authorized stage.
- Confirmatory A or B computations; use, consumption, generation or reallocation of seeds `555774268`, `2026112704` or `2026112703`.
- Access to the protected holdout; numerical-equivalence tests or development/calibration computations without separate authorization.
- Editing frozen preregistration v1.4.0-AC11, the frozen manifest, the Owner Decisions Log, Release Lock, Research Status, STOP files, `can_run_confirmatory`, or any existing Stage 8–18 report.
- Editing source code, tests, Gate, Registry or its data store before the corresponding OD-A/OD-D decision is made in writing.
- Any fabricated owner approval, critic appointment, critic verdict or Gate result.
- Treating Stage 19 as authorization for Stage 20, remediation, execution or PASS.

---

## 9. Invariants and preserved Stage 18 results

| Invariant | Required value | Stage 19 state |
|---|---|---|
| Frozen preregistration | v1.4.0-AC11 | UNCHANGED |
| Preregistration SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | UNCHANGED |
| Frozen RC2 manifest aggregate | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | UNCHANGED |
| Confirmatory A seed | `555774268` reserved, unused | UNCHANGED |
| Confirmatory B seed | `2026112704` reserved, unused | UNCHANGED |
| Historical seed | `2026112703` consumed, prohibited | UNCHANGED |
| Research Status | PAUSED | UNCHANGED |
| `autonomous_stop.txt` | STOP | UNCHANGED |
| `can_run_confirmatory` | NOT ALLOW | UNCHANGED |
| Independent critic signoff | PENDING | UNCHANGED |
| §16 nine conjunctive criteria | none excluded or weakened | PRESERVED |
| D1 | T1 canonical RC2 | NOT REOPENED |

**§16 (Stage 18, preserved):** 4 SATISFIED (#4, #5, #8, #9); 4 NOT SATISFIED (#1, #2, #3, #6); 1 SCIENTIFICALLY UNCERTAIN (#7). PASS requires all nine.

**§20 (Stage 18, preserved):** 3 DONE (#5, #6, #7); 3 NOT DONE (#1, #2, #3); 1 PENDING (#4). Row #7 is formally DONE by D6 + preregistration; T1's embedded consumed seed `2026112703` is a separate technical implementation blocker, not a formal-precondition failure.

Static prediction is not an observed result: the Gate was not called, so no BLOCK verdict exists in evidence.

---

## 10. Self-review and evidence

Pre-publication self-review performed against primary sources:

- D1 wording checked in the Owner Decisions Log: T1 is designated; no reinterpretation, no reopening.
- Stage 18 §7 checked for Gate wording: no executed Gate; static prediction only; this report repeats that distinction.
- T1/T2/T3 kept separate in §2.3 and in OD-B/OD-C/OD-D; LF-normalized equality of T2 is not treated as canonical designation.
- Static eight-file manifest membership distinguished from runtime hash closure in §2.3, OD-A and OD-C; wrapper not double-counted.
- §16 and §20 counts reproduced exactly from Stage 18 §11.1/§11.2; seven §20 rows retained.
- Protected files not modified: frozen preregistration, manifest, log, Release Lock, STOP files, Research Status, source trees, Gate, Registry and data store.
- Published diff limited to this one new report file.
- Adversarial re-check found Stage 18 internal wording defects; they are recorded in §3.1 without editing Stage 18 and without changing §16/§20 counts.
- Pre-existing E.1–E.11 owner decisions were found in the Owner Trust Root briefing. They are not post-Stage-18 changes, but they are unresolved authority, so the final status is `BLOCKED_BY_UNRESOLVED_AUTHORITY` rather than `OWNER_DECISIONS_READY`.

Key evidence paths:

- `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE18_STAGE17_ERRATA_AND_OWNER_DECISION_READINESS_AUDIT.md` (published, commit `ec75197…`)
- `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_OWNER_DECISIONS_LOG.md` (D1 lines 19–36; D6 110–129; D7 133–147; D8 151–164; D9 168–182)
- `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_PREREGISTRATION_V1_4_0_AC11.md` (§0, §2, §11, §14, §16, §20)
- `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\SHA256_MANIFEST.json`
- `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` and `hypotheses.jsonl`
- `D:\ft_userdata\user_data\autonomous_stop.txt`, `data_acquisition_stop.txt`

Internal independent verification: three read-only specialist streams (engineering, governance/data, adversarial critic) were asked to refute the load-bearing facts. Their findings were reconciled before publication; they did not appoint a formal project critic and did not issue approvals.

---

## 11. Final status

**`BLOCKED_BY_UNRESOLVED_AUTHORITY`**

OD-A–OD-F are formulated completely and without ambiguity, but the overall authorization docket is not clean: pre-existing Owner Trust Root decisions E.1–E.11, `Release authority = BLOCKED`, `OWNER_AUTHENTICITY = NOT ESTABLISHED`, the unapproved `family_size = 633` candidate and Stage 18's internal wording contradictions remain unresolved by the owner. No new post-Stage-18 change was found; this status records unresolved authority, not a state change. No decision was made by Stage 19. No remediation, source freeze, manifest regeneration, critic review, Release Lock change, Gate call, seed use or confirmatory computation is authorized. Work stops after publication of this report, pending explicit owner decisions.

*End of Stage 19 report.*
