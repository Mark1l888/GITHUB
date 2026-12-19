# AC-11 Final Review Remediation Package — 2026-12-19

**Repository:** `Mark1l888/GITHUB` (commit `232839ab8ee6e3280c935ffcc5c947301b412576`)
**Prepared by:** OpenCode (autonomous research agent, HYBRID 3.0)
**Date:** 2026-12-19
**Status:** Remediation applied — deterministic tests pass. NOT launch-ready.

## Purpose

This package corrects three critical defects found in the published AC-11
candidate (review package `AC11_FINAL_REVIEW_2026-12-19/`), plus associated
inconsistencies. It contains only corrected source files, manifests, the
controlling Owner Decisions Log, deterministic tests, and integrity checksums.

No confirmatory computation was performed. No protected or consumed seeds
(`2026112703`, `555774268`, `2026112704`) were used. No Monte Carlo or
confirmatory execution occurred. AC-11 is NOT launch-ready.

## 1. Sole Authoritative Runner

The staged candidate is the sole intended executable candidate:

| File | SHA-256 |
|------|---------|
| `corrected_candidate/run_ac11_confirmatory_serial_candidate.py` | `FBD6DBEB01953D83A3F81F81FA47A91E733FD38B6EF1E0BC67980F83D4969905` |

The runner-candidate copy (`AC11_RUNNER_CANDIDATE`,
SHA-256 `36337D9939B851899C5C66EC28B66EFC1232140CD68432EDE5E72C7CAAAB1907`) is
**non-authoritative/unbound**. The existing release lock and runtime manifest
bind the staging candidate, which is preserved as the correction base.

Runner self-identity: `R1_SERIAL_CANDIDATE_fbd6dbeb01953d83a3f81f81fa47a91e733fd38b6ef1e0bc67980f83d4969905`

## 2. Corrected Path Resolutions

One unambiguous `project_root()` function (`D:\ft_userdata\`, one level above
the `AC11_CANDIDATE_STAGING/` candidate directory) is used consistently across
runner, common module, gate loader, registry loader, preregistration
verification, and governance checks. No fragile multi-level `..` traversal
remains at call sites.

| Artifact | Resolved path |
|----------|---------------|
| Preregistration | `D:\ft_userdata\AC11_PREREGISTRATION_V1_4_0_AC11.md` (SHA-256 `F79AFAF6…EA2E`, matches pinned value) |
| STOP file | `D:\ft_userdata\user_data\autonomous_stop.txt` (= "STOP", unmodified) |
| Governance state | `D:\ft_userdata\user_data\exploratory_only_state.json` |
| Experiment Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` |
| Hypothesis Registry | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` |

The runner's `_load_hypothesis_registry()` previously resolved to
`research_platform/hypothesis_registry.py` (missing `experiment_engine/`); it
now uses the canonical path.

## 3. STOP Enforcement (Fail-Closed)

The runner now uses `ac11_common.py`'s strict STOP interpreter
(`interpret_stop_file` + `stop_status_blocks`) instead of
`ac11_runner_common.enforce_stop()` (which permitted a missing STOP file).

| STOP state | Result |
|------------|--------|
| Literal "STOP" (actual file) | BLOCKS |
| Missing canonical STOP file | BLOCKS (fail-closed) |
| Unreadable STOP file | BLOCKS |
| Empty STOP file | BLOCKS |
| Any other content | BLOCKS |
| `STOP_CLEAR` | fixture-only; never returned by file interpretation |

A misplaced path is never treated as an absent/clear STOP file. The real STOP
file was not modified.

## 4. Task Manifest Dispositions and Approval State

The published manifest (`candidate_task_manifest.json`, 278 tasks) claims:

| Disposition | Count | Source |
|-------------|-------|--------|
| APPLICABLE | 188 | DQ-1-resolved-per-preregistration-v1.4.0-AC11 (unapproved proposal) |
| BLOCKER_REPORTING | 23 | DQ-1-resolved-per-preregistration-v1.4.0-AC11 (unapproved proposal) |
| METHOD_INAPPLICABLE | 3 | Owner Decisions Log D10 (M-04 Option 1) |
| REPORT_ONLY | 64 | Preregistration v1.4.0-AC11 Element 5 |

**Approval state: NOT APPROVED.** DQ-1 (approved task manifest and exact hash)
is OPEN in the controlling Owner Decisions Log (ratified 2026-12-06). No owner
decision approves the 188/23 classification.

**`BLOCKER_REPORTING` is NOT added to `ac11_common`'s disposition enum.** No
task is silently reclassified to APPLICABLE. The manifest validation rejects
`BLOCKER_REPORTING` (not in `DISPOSITION_VALUES`) and rejects APPLICABLE
entries whose authoritative disposition is `PENDING_OWNER_DECISION`.

The runner derives its execution set exclusively from the validated manifest's
APPLICABLE identities — never independently from `DGP_SIZE_VALID_CI`. Since the
manifest is not owner-approved, the runner refuses all confirmatory execution
with a fail-closed SystemExit before any RNG or computation.

Series A and Series B use the identical validated task-set identity (same
manifest hash, same APPLICABLE identities).

## 5. Proof the Runner Uses the Manifest for Its Workload

`run_confirmation(series, applicable_identities, ctx)` builds `compute_list`
directly from the manifest-derived APPLICABLE identities passed in by `main()`.
`DGP_SIZE_VALID_CI` is no longer used to independently create the workload.

`main()` performs the following before any RNG/computation:
1. Release-lock verification (`verify_release_lock`, fail-closed)
2. STOP enforcement (strict interpreter, fail-closed)
3. Governance state, research status, owner authorization checks
4. Preregistration identity check (SHA-256 vs pinned)
5. **Task manifest validation + owner-approval gate** — every record's
   identity and disposition validated against `ac11_common.task_disposition()`;
   manifest not owner-approved (DQ-1 OPEN) → SystemExit, no computation
6. Experiment Gate + Hypothesis Registry loading
7. Runtime provenance verification against the source manifest

Only after all gates pass would `run_confirmation()` be called with the
validated APPLICABLE identities — and even then, the current governance state
(Research Status PAUSED, can_run_confirmatory NOT ALLOW, critic PENDING,
STOP = STOP) blocks execution.

## 6. Claim-Bearing Tasks Eligible (Owner-Approved Only)

**Zero.** No task manifest is owner-approved (DQ-1 OPEN). The runner refuses
all confirmatory execution until an approved manifest exists. If/when an
owner-approved manifest is provided, only its APPLICABLE task identities may
enter the claim-bearing computation list.

## 7. Controlling Owner Decisions Log

| File | SHA-256 | Description |
|------|---------|-------------|
| `governance/AC11_OWNER_DECISIONS_LOG_RATIFIED_2026-12-06.md` | `C4500437C86DF9CEA147B50A585F68EEED26C18AE9CA6032A60457154CBDBA43` | Current controlling log (D1–D10, OD-1–OD-5, M-13, M-13 erratum APPROVED AND APPENDED 2026-12-06) |
| `governance/AC11_OWNER_DECISIONS_LOG_D1-D9_HISTORICAL.md` | `29ED178CAFF260DF1DDFE5C6DF023F4E5226E9C10DA063749DE72A2F7575A8AC` | Historical/superseded log (D1–D9 only) |

**Key findings from the controlling log:**
- OD-1 = B: canonical runner identity remains **open** (no runner designated)
- OD-2 = C: no RC2 manifest recognized as canonical
- OD-3 = D: no release lock recognized as authoritative
- OD-4 = C: seed-formula conflict unresolved
- OD-5 = B: runtime lock enforcement required before confirmatory execution
- DQ-1 through DQ-5 all OPEN / UNRESOLVED
- M-13 erratum: APPROVED AND APPENDED 2026-12-06 (documentary provenance correction only)
- No confirmatory execution authorized

## 8. Test Results

13 deterministic tests, all PASS. Test source:
`tests/test_ac11_remediation.py`
SHA-256: `8B373EB12ABFA173DE8790E5623759FCE96CF33F950B3884379359FBF01AD7DB`

Test output:
`test_outputs/remediation_test_out.txt`
SHA-256: `6F94C7F7E7D9F129DF703C0A5E4D5F8A86D0E8207BC2D69FECC09EA44350391A`

No candidate source hash claimed for tests whose source is not included.
Tests do not execute confirmatory Monte Carlo or consume reserved seeds.

## 9. Release Lock and Source Manifest Verification

Both `source_manifest.sha256` (content hash) AND `source_manifest.file_sha256`
(raw file hash) are declared in `AC11_RELEASE_LOCK.json` and both are
runtime-verified by `verify_release_lock()`.

| File | SHA-256 |
|------|---------|
| `manifests/AC11_RELEASE_LOCK.json` | `4262DDF9BE2998E74085F0F78818925669DFE45E93A1E5FF47E6331798B9649B` |
| `manifests/candidate_source_manifest.json` | `925FD7243EB5EB77CE213045E5417CD989500CFE2389789CF3F4C5DCBF1911C8` |
| `manifests/AC11_SOURCE_MANIFEST_SHA256.json` | `5618BDD8F45D9FF72D9CF7D0A40A94CC098BF369913211E4872D47ED88D6217B` |
| `manifests/candidate_task_manifest.json` | `5FEC19ABECF75260D24BF9E1B9629D8DE07EC4CC258BFADF3F3DF6B7EF60564F` |
| `manifests/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |

The release lock's `task_manifest_hash`
`65137700747D99AA0E78B44FFD2612384E392FD070B551AFA17CAFBD8BD02A6A` binds
the exact manifest used for checkpoint/resume validation.

## 10. Remaining Approvals (Owner and Independent Critic)

| Item | Status | Required by |
|------|--------|-------------|
| DQ-1 — Approved task manifest and exact hash | OPEN | Owner |
| DQ-2 — Multiplicity denominator | OPEN | Owner + methodologist |
| DQ-3 — Report-only / METHOD_INAPPLICABLE treatment | OPEN | Owner |
| DQ-4 — 148 vs 153 discrepancy | OPEN | Owner |
| DQ-5 — M-04 supporting-record provenance | OPEN | Owner |
| Independent critic signoff (D9) | PENDING | External critic |
| Research Status lifted from PAUSED | NOT DONE | Owner/governance |
| can_run_confirmatory = ALLOW | NOT ALLOW | Authorized governance |
| STOP file addressed | STOP (unmodified) | Governance |
| Canonical runner identity | OPEN (OD-1) | Owner |
| Canonical RC2 manifest | OPEN (OD-2) | Owner |
| Authoritative release lock | OPEN (OD-3) | Owner |

## 11. Integrity

Complete SHA-256SUMS for all 17 package files: `SHA256SUMS.txt`.

## 12. What Is NOT Done

- AC-11 is NOT launch-ready
- No confirmatory execution (Series A or B)
- No Monte Carlo computation
- No protected/consumed seed usage
- No owner approval invented or forged
- No critic signoff claimed
- No R6, Phase-2a, or production-security work
- No changes to STOP files, governance status, or Experiment Gate authorization
