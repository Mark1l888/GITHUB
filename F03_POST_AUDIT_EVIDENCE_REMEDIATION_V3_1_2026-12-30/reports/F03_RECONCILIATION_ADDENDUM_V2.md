# F-F03-01 Documentation Reconciliation Addendum (V2)

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V2_2026-12-30`
**Date:** 2026-12-30
**Status:** ADDITIVE-ONLY — this document supersedes inaccurate/stale statements in the
previously published package; it does NOT edit, delete, rename, or overwrite any
previously published file.

## 1. Purpose

The previously published F-F03-01 Post-Audit Evidence Remediation package
(commit `256b10e978bff2c6898da53322a13a67642d265f`) contained a number of
contradictory, stale, or inaccurate statements. This addendum documents the
corrected position and explicitly supersedes each inaccurate statement listed
below. No previously published artifact is modified by this addendum.

## 2. Identity of the previously published package

| Field | Value |
|-------|-------|
| Repository | https://github.com/Mark1l888/GITHUB |
| Branch | `main` |
| Published commit | `256b10e978bff2c6898da53322a13a67642d265f` |
| Commit URL | https://github.com/Mark1l888/GITHUB/commit/256b10e978bff2c6898da53322a13a67642d265f |
| Parent commit | `37a1486cec1c438c23be08f0f7b1ed2e0ce1885d` |
| Parent URL | https://github.com/Mark1l888/GITHUB/commit/37a1486cec1c438c23be08f0f7b1ed2e0ce1885d |
| Publication folder | `F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29/` |
| Folder URL | https://github.com/Mark1l888/GITHUB/tree/256b10e978bff2c6898da53322a13a67642d265f/F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29 |
| Main ZIP | `F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29.zip` |
| ZIP size | 993,882 bytes |
| ZIP SHA-256 | `4d0a3495fdd3c2894d2d613acf9acdf0ecb8da6ac6bb6a6db051126ec3456dab` |
| ZIP entries | 195 |

## 3. Statements explicitly superseded

The following statements in the previously published package are INACCURATE,
STALE, or UNSUPPORTED and are superseded by this addendum:

| # | Superseded statement | Corrected position |
|---|---|---|
| 1 | `636 passed / 25 failed` described as independently established. | NOT independently established. The original `636 passed / 25 failed` run has **no preserved raw log, JUnit XML, exact node IDs, command line, archive hash, sidecar bytes, or exit code**. Its status is `HISTORICAL_RUN_UNVERIFIABLE`. |
| 2 | Assertion that all 25 failures were pre-existing infrastructure issues. | Not established; no evidence exists for the 25 failures. A clean re-run of the V3.2 Candidate baseline (see §4) produced **0 failures**. |
| 3 | README statement that the package is not published. | The package WAS published to GitHub (commit `256b10e9...`, folder `F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29/`). |
| 4 | Main report statement that no GitHub publication occurred. | GitHub publication DID occur (see §2). |
| 5 | Publication Report placeholder `<new-sha>`. | Replaced with actual ZIP SHA-256 `4d0a3495...3456dab` and size 993,882 bytes (§2). |
| 6 | Unchecked post-push fetch-back checklist. | Fetch-back verification is performed as part of this V2 remediation (see §14 of the final report; results recorded per published file). |
| 7 | Claim that there are 27 execution records when 56 are present. | The package contains **56 execution-record JSON files**: 27 are listed in `_records_manifest.json` (the canonical baseline/mutant/neutral-control set) and 29 are additional records (repeat baseline/mutant/neutral attempts) NOT listed in the manifest. All 56 are reconciled in this V2 package (see F-M04 report). |
| 8 | Discrepancy between 188 manifest entries and 195 ZIP entries. | The internal SHA-256 text manifest covered only 188 entries (omitting 7); the external ZIP manifest covered all 195. This V2 package regenerates manifests so the SHA-256 manifest covers every entry (see §6). |
| 9 | Stale internal `ZIP_MANIFEST.json` report entry. | The stale entry (incorrect hash/size for the report) is corrected in this V2 package; manifests are generated only after the final report reaches final content. |
| 10 | Incorrect P-07/P-11 behavioural-kill status. | P-11 is a valid behavioural kill (dependency graph re-pinned, mutant fails with the intended `BootstrapTrustError`). P-07 is **NOT** a valid behavioural kill in this environment: the P-07 patch disables the launcher hash checks, but the pre-existing import-shadowing guard in `build_verified_bootstrap_plan` (root `trust_bootstrap.py` SHA `5f670cf9...` differs from `code/trust_bootstrap.py` SHA `31ada485...`) raises `BootstrapTrustError`, which the P-07 target test catches via `pytest.raises`, so the P-07 mutant **passes (rc=0)** and is classified `NOT_A_KILL`. |
| 11 | Inaccurate F-M03 validator PASS claim. | The previous validator accepted fabricated records (arbitrary stdout, fake hashes, empty output, rc=2 usage errors, dependency-graph failures, etc.). The V2 validator independently recomputes source/patch/manifest/record hashes, parses JUnit XML, requires return code exactly 1, requires the behavioural failure signature, requires baseline and neutral control to pass, and rejects all 22 adversarial fabrication cases (see F-M03 report). |
| 12 | Description of the Python-level `.ps1` hash test as PowerShell runtime testing. | The P-07 PS variant is a **Python-level file-hash comparison** of `bootstrap_launcher.ps1` (verifying `ps_launcher_sha256` pin). It does NOT launch or execute PowerShell. `powershell.exe` v5.1 is available on the host but was NOT used; no PowerShell runtime result is claimed. Runtime behaviour is `NOT EXECUTED` / `NOT VERIFIED`. |

## 4. V3.2 Candidate baseline regression (661 nodes)

A clean re-run of the immutable V3.2 Candidate
(SHA-256 `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb`,
size 609,812 bytes) was performed from a clean extraction on the intended
Windows environment:

| Field | Value |
|-------|-------|
| Collected | 661 |
| Passed | 658 |
| Skipped | 3 (justified v16-only profile tests under `--package-profile=ac11`) |
| Failed | 0 |
| Exit code | 0 |
| Duration | 822.61s (0:13:42) |

This confirms the `661/658/3` baseline. It is reported as the **immutable
Candidate regression result**, distinct from the evidence-pipeline tests, and is
**NOT** labeled a full post-audit remediation pass.

## 5. Original `636 passed / 25 failed` run

Status: `HISTORICAL_RUN_UNVERIFIABLE`.

The original run has no preserved raw log, JUnit XML, exact node IDs, command
line, archive hash, sidecar bytes, or exit code. It is therefore not possible to
confirm or deny the `636 passed / 25 failed` claim, to label the 25 failures
`PRE_EXISTING_CONFIRMED`, or to attribute them to any cause. The strongest
supported status is `HISTORICAL_RUN_UNVERIFIABLE`, unless the original evidence
is recovered. This addendum does NOT characterize the original run as an
invalid invocation.

## 6. Manifest and package integrity (V2)

The V2 package corrects the manifest defects:
- The SHA-256 manifest has a clearly defined scope and covers every file (no silent omissions); unavoidable self-reference exclusions (the manifest file itself) are explicitly documented.
- The ZIP entry manifest accurately describes every ZIP entry.
- Every entry's path, size, CRC32, and SHA-256 are verified; the ZIP is CRC-validated and re-verified after extraction into a second clean directory.
- The two immutable source ZIPs (V3.2 Candidate and V3.2 Evidence) are included in the documented inventory.
- The records manifest (`_records_manifest.json`) is included and enumerates all execution records with paths, sizes, and hashes.

## 7. Current F-M03 and F-M04 findings

- **F-M03 (evidence pipeline)**: Repaired. The validator no longer accepts fabricated records. All hashes are derived from the actual execution workspace (no hard-coded mutant hashes); full execution provenance is captured; all 22 adversarial rejection tests pass.
- **F-M04 (P-07/P-11)**: P-11 regenerated with valid behavioural evidence (dependency graph re-pinned, mutant fails with intended `BootstrapTrustError`, neutral control passes). P-07 records regenerated but P-07 is `NOT_A_KILL` because the pre-existing import-shadowing guard masks the launcher-check disablement (see §3, item 10).

## 8. F-M02 owner decision status

Status: `OWNER DECISION REQUIRED`.

The V3.2 Evidence ZIP contains the historical M-ID CSV (5 UNDETECTED + 3 SKIP)
while its README describes F-F03-01 as "fixed and verified" — an internal
evidence-authority conflict. Two options were prepared (Option A: supplemental
authoritative record; Option B: new versioned Evidence package). **Neither
option is selected by this task; the owner must decide.** The corrected P-ID
evidence remains available as supplemental material and is NOT represented as
officially authoritative.

## 9. Governance invariants (unchanged)

- `STOP = ACTIVE`
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`
- `G-02 = BLOCKED BY OWNER`
- `H-09 = BLOCKED BY OWNER`
- `owner_approval = false`

D9 remains **NOT VERIFIED**. No confirmatory research, protected holdout
access, production trust provisioning, or deployment was performed.

## 10. Relationship to the new package

This addendum accompanies the new versioned package
`F03_POST_AUDIT_EVIDENCE_REMEDIATION_V2_2026-12-30/`, published additively to
GitHub (branch `main`) without modifying, deleting, renaming, or overwriting any
previous file.
