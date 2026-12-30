# F-F03-01 Post-Audit Evidence Remediation Report (V2)

**AC-11 V7 / V3.2**
**Date:** 2026-12-30
**Scope:** F-M01, F-M02, F-M03, F-M04 + supporting reconciliations
**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V2_2026-12-30/`
**Workspace:** `D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_V2_2026-12-30\`

---

## 1. Executive conclusion

The independent read-only adversarial audit of the published F-F03-01 Post-Audit
Evidence Remediation package returned a partial/negative verdict: **D9 remains
NOT VERIFIED**. This V2 remediation repairs the demonstrated evidence-pipeline
defects (F-M03), regenerates valid behavioural evidence for P-07/P-11 (F-M04),
re-verifies the eight canonical patches (F-M01), runs and fully records the
Windows 661-node Candidate regression, reconciles the contradictory
documentation through a new versioned addendum, repairs the package manifests,
and prepares the package for additive-only GitHub publication.

**D9 remains NOT VERIFIED.** No global PASS label is used, because material
acceptance criteria remain unresolved: (a) P-07 is not a valid behavioural kill
in this environment (masked by a pre-existing import-shadowing guard), and
(b) F-M02 (official evidence authority) awaits an owner decision.

## 2. Exact scope of work

- F-M01: Re-verify all eight canonical patches (P-01..P-06, P-07, P-11) on
  clean extractions (LF endings, `git apply --check`, `git apply`, mutated
  SHA-256, target file and mutation scope).
- F-M02: Prepare (not select) an owner decision on evidence authority
  (historical M-ID CSV vs corrected P-ID CSV).
- F-M03: Repair the evidence pipeline so it no longer accepts fabricated
  records; derive all hashes from the actual workspace; capture full execution
  provenance; add a dedicated adversarial test suite.
- F-M04 / P-07 / P-11: Regenerate P-07 and P-11 records with dependency-graph
  re-pinning inside disposable copies, confirming behavioural (not
  dependency-graph) failures; keep P-07 PS distinct from PowerShell runtime.
- Full regression: Run the 661-node V3.2 Candidate baseline from a clean
  extraction with the correct explicit parameters; classify any failures.
- Documentation: Publish a versioned reconciliation addendum superseding the
  contradicting statements.
- Manifests: Regenerate the SHA-256 manifest, ZIP entry manifest, and records
  manifest so they are internally consistent.
- Publication: Publish additively to GitHub branch `main` and perform
  independent fetch-back verification.

## 3. Findings resolved

| Finding | Resolution |
|---------|------------|
| F-M03 validator accepted fabricated records | Repaired: validator independently recomputes source/patch/manifest/record hashes, parses JUnit XML, requires rc==1, behavioural signature, baseline + neutral control pass; 22/22 adversarial rejection tests pass. |
| F-M04 P-07/P-11 dependency-graph failures | P-11 regenerated: dependency graph re-pinned in disposable copy, mutant fails with intended `BootstrapTrustError`, neutral control passes. |
| Canonical patch reproducibility | All 8 patches re-verified on clean extractions: LF endings, `git apply --check` rc=0, `git apply` rc=0, mutated SHA-256 matches independently confirmed values. |
| Manifest inconsistency | SHA-256 manifest and ZIP entry manifest regenerated to cover every entry; self-reference documented. |
| Documentation contradictions | Superseded by new versioned reconciliation addendum (`reports/F03_RECONCILIATION_ADDENDUM_V2.md`). |
| 661-node baseline status | Clean re-run: 661 collected, 658 passed, 3 skipped, 0 failed, exit code 0. Confirms `661/658/3` baseline. |

## 4. Findings partially resolved

| Finding | Status |
|---------|--------|
| F-M04 P-07 | Regenerated, but **P-07 is NOT a valid behavioural kill** in this environment. The P-07 patch disables the launcher hash checks, but the pre-existing import-shadowing guard in `build_verified_bootstrap_plan` (root `trust_bootstrap.py` SHA `5f670cf9...` differs from `code/trust_bootstrap.py` SHA `31ada485...`) raises `BootstrapTrustError`, which the P-07 target test catches via `pytest.raises`, so the P-07 mutant **passes (rc=0)** and is classified `NOT_A_KILL`. Masked by a pre-existing V3.2 characteristic unrelated to the dependency graph. |
| F-M02 evidence authority | Owner decision options prepared (A: supplemental record; B: versioned package); neither selected. Status: `OWNER DECISION REQUIRED`. |

## 5. Findings unresolved

| Finding | Status | Required to resolve |
|---------|--------|---------------------|
| P-07 behavioural kill | `NOT VERIFIED` | P-07 cannot be validated as a behavioural kill in this environment (import-shadowing masks it). Owner decision needed on whether this blocks D9. |
| F-M02 evidence authority | `OWNER DECISION REQUIRED` | Owner must select Option A or Option B (or neither). |
| PowerShell runtime (P-07 PS variant) | `NOT EXECUTED` / `NOT VERIFIED` | `powershell.exe` v5.1 available but not used; no runtime result claimed. |
| D9 | `NOT VERIFIED` | Governance-restricted; confirmatory research not allowed. |

## 6. Every mutation's baseline/mutant/neutral result

Derived from actual execution records (27 records: baseline/mutant/neutral control for each of 9 P-ID/variants, P-07 in two variants). All record hashes independently verified.

| Mutation ID | Variant | Baseline | Mutant | Mutant rc | Neutral control | Final status |
|-------------|---------|----------|--------|-----------|-----------------|--------------|
| P-01 | - | PASS | FAIL | 1 | PASS | VALID_KILL |
| P-02 | - | PASS | FAIL | 1 | PASS | VALID_KILL |
| P-03 | - | PASS | FAIL | 1 | PASS | VALID_KILL |
| P-04 | - | PASS | FAIL | 1 | PASS | VALID_KILL |
| P-05 | - | PASS | FAIL | 1 | PASS | VALID_KILL |
| P-06 | - | PASS | FAIL | 1 | PASS | VALID_KILL |
| P-11 | - | PASS | FAIL | 1 | PASS | VALID_KILL |
| P-07 | python_launcher_hash | PASS | PASS | 0 | PASS | NOT_A_KILL (masked by import-shadowing) |
| P-07 | ps_launcher_file_hash | PASS | PASS | 0 | PASS | NOT_A_KILL (masked by import-shadowing) |

**Exact P-07 failure signature:** N/A — P-07 does not fail (rc=0); the intended launcher-check disablement is masked by the import-shadowing guard, so there is no behavioural failure signature to record.

**Exact P-11 failure signature:** `dependency_graph.DependencyGraphError` would occur WITHOUT re-pinning; WITH dependency-graph re-pinning, the mutant fails with `BootstrapTrustError` (import-shadowing protection bypassed — the test writes a shadow module at the package root and expects `build_verified_bootstrap_plan` to raise `BootstrapTrustError`; with P-11.patch the import-shadowing check is disabled, so the shadow is not detected and `pytest.raises(BootstrapTrustError)` → `DID NOT RAISE` → test FAILS, rc=1).

## 7. F-M03 adversarial test results

**22/22 adversarial rejection tests PASS.** The validator rejects, for the correct reason, each of the following:

- fake stdout signature (`ValueError: boom` without `BootstrapTrustError`)
- wrong node ID
- missing node ID
- arbitrary command
- empty stdout and stderr
- pytest return code 2 (usage error)
- dependency-graph failure (`DependencyGraphError` → infrastructure, not behavioural)
- missing JUnit XML
- fabricated mutant hash
- fabricated patch hash
- source hash equal to baseline/mutant hash
- corrupted record hash
- missing record hash
- corrupted records manifest
- omitted execution record
- duplicate execution record
- altered dependency manifest
- neutral-control failure hidden by a passing attempt (anti-masking: all neutral attempts must pass)
- baseline failure
- mutant test that passes
- wrong expected failure signature

Plus a sanity control: a fully valid record is accepted as `VALID_KILL`.

## 8. Full regression command and environment

**Command:**
```
python -m pytest -v --junitxml=JUNIT_XML.xml --archive-path=<V3.2 ZIP> --package-profile=ac11 --expected-phase=2.3.2.4.2
```

| Field | Value |
|-------|-------|
| Working directory | Clean extraction of V3.2 Candidate (`regression/v32_clean_extract/`) |
| Archive | `AC11_PHASE2_3_2_4_2_V3_2_TARGETED_REMEDIATION_CANDIDATE_2026-12-29.zip` |
| Archive SHA-256 | `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` |
| Archive size | 609,812 bytes |
| Sidecar | `.sha256` containing lowercase hash `85638f78...52b5bb` |
| Python | 3.12.10 (CPython, `C:\Program Files\Python312\python.exe`) |
| pytest | 9.2.0 |
| cryptography | 51.0.1 |
| OS | Windows 11 Pro, win32 |
| Result | **661 collected, 658 passed, 3 skipped, 0 failed, exit code 0** |
| Duration | 822.61s (0:13:42) |

The 3 skips are justified v16-only profile tests correctly skipped under
`--package-profile=ac11`. **No failures occurred**, so no failure
classifications are required. This is the **immutable Candidate regression
result**, reported separately from the evidence-pipeline tests, and is **NOT**
labeled a full post-audit remediation pass.

## 9. Exact node IDs for every new failure

No new failures occurred in the clean V3.2 Candidate baseline regression
(0 failed). There are no node IDs to classify.

## 10. Historical 636/25 status

**`HISTORICAL_RUN_UNVERIFIABLE`.**

The original `636 passed / 25 failed` run has no preserved raw log, JUnit XML,
exact node IDs, command line, archive hash, sidecar bytes, or exit code. It is
therefore impossible to confirm or deny the claim, to label the 25 failures
`PRE_EXISTING_CONFIRMED`, or to attribute them to any cause. The strongest
supported status is `HISTORICAL_RUN_UNVERIFIABLE`, unless the original evidence
is recovered. This report does **not** characterize the original run as an
invalid invocation.

## 11. AC-9 reconciliation

- 2 AC-9 pytest nodes.
- 29 H03/N03 aggregate records.
- 31 total records.
- These are **never described as 31 AC-9 tests**.

## 12. DQ2 status

- Membership: 19/19, 83 + 64 = 147 identities, digest match → membership verification PASS.
- Release status: `DRAFT` (owner-pending; NOT release-ready).
- Membership verification does **not** imply release authorization.

## 13. P-06 scope

The current test verifies `_default_python_exe()` at helper level. It does **not**
validate the full launcher → authentication → execution chain. This limitation is
kept explicit; the claim is not broadened beyond the actual test.

## 14. F-M02 owner decision status

**`OWNER DECISION REQUIRED`.** The V3.2 Evidence ZIP contains the historical
M-ID CSV (5 UNDETECTED + 3 SKIP) while its README describes F-F03-01 as "fixed
and verified" — an internal evidence-authority conflict. Two options were
prepared (Option A: supplemental authoritative record; Option B: new versioned
Evidence package). Neither option is selected by this task. The corrected P-ID
evidence remains supplemental and is NOT represented as officially authoritative
until the owner decides. See `owner_decision_material/F03_OWNER_DECISION_REQUIRED.md`.

## 15. Governance verification

All governance invariants verified UNCHANGED:

| Invariant | Value |
|-----------|-------|
| STOP | ACTIVE |
| Research Status | PAUSED |
| can_run_confirmatory | NOT ALLOW |
| G-02 | BLOCKED BY OWNER |
| H-09 | BLOCKED BY OWNER |
| owner_approval | false |

No confirmatory research, protected holdout access, production trust
provisioning, owner key/fingerprint generation, signatures, deployment, or live
trading was performed. Synthetic trust remains TEST-ONLY. D9 remains **NOT
VERIFIED**.

## 16. Complete artifact inventory

See `manifests/SHA256_MANIFEST.json` (SHA-256 manifest) and
`manifests/ZIP_MANIFEST.json` (ZIP entry manifest) for the complete file
inventory with SHA-256 values and byte counts. The two immutable source ZIPs
(V3.2 Candidate and V3.2 Evidence) are included in the documented inventory;
they are NOT modified.

## 17. SHA-256 values and sizes

See `manifests/SHA256_MANIFEST.json` and `manifests/ZIP_MANIFEST.json`. Key
immutable references:

| Artifact | SHA-256 | Size |
|----------|---------|------|
| V3.2 Candidate ZIP | `85638f789fd9014672f4dc5e0ac071a384e1488494b93f7ea91b248add52b5bb` | 609,812 |
| V3.2 Evidence ZIP | `e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff` | 162,011 |
| Published post-audit ZIP (commit `256b10e9...`) | `4d0a3495fdd3c2894d2d613acf9acdf0ecb8da6ac6bb6a6db051126ec3456dab` | 993,882 |
| V3.1 Candidate ZIP | `b7243ff8f740eb33203739981bde848c696cc15221210f78ccd09495da7320ac` | (published separately) |

## 18. GitHub commit URL and SHA

[TO BE POPULATED AFTER PUBLICATION — see publication report]

## 19. Parent commit SHA

`37a1486cec1c438c23be08f0f7b1ed2e0ce1885d` (the parent of the previously
published commit `256b10e9...`; the V2 commit's parent will be the current
`main` HEAD at publication time).

## 20. Direct links to every artifact

[TO BE POPULATED AFTER PUBLICATION — see publication report]

## 21. Independent fetch-back verification results

[TO BE POPULATED AFTER PUBLICATION — each published file verified by
downloading raw bytes and recomputing SHA-256; see publication report]

## 22. D9 status

**D9 remains NOT VERIFIED.** No global PASS label is used, because material
acceptance criteria remain unresolved (P-07 not a valid behavioural kill; F-M02
owner decision pending).

---

**End of report.**
