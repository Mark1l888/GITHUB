# AC-11 Stage 1.5 — Independent Re-Audit Corrections and Evidence Hardening

**Package:** `AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19`
**Audited commit (immutable pre-audit baseline):** `d412faadd6c7626db6833ecffa02302dbce6fc5f`
**Parent:** `befcabf71845efd1d30f708eb4f4fad7dd4e9dd3`
**Branch:** `ac11-stage1-statistical-remediation-2026-12-19`
**Frozen preregistration:** v1.4.0-AC11, SHA-256 `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e`
**Frozen baseline:** `AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19` (byte-unchanged)

**Mandate:** Independent re-audit corrections and evidence hardening of Stage 1. NOT a new statistical validation, NOT a new statistical method, NOT confirmatory execution. All restricted computations (confirmatory runner, Series A/B, Monte Carlo, protected seeds `555774268`/`2026112704`/`2026112703`) were NOT executed. Frozen statistical source under `corrected_candidate/` was NOT modified.

---

## 1. Initial state verification (per Section 1)

| Check | Result |
|---|---|
| Local branch | `ac11-stage1-statistical-remediation-2026-12-19` |
| Stage 1.5 baseline HEAD (commit `b290a66`, already published) | `b290a66b0d05ed2d2a77204a27df307e588bb62d` |
| Parent of Stage 1.5 baseline | `d412faadd6c7626db6833ecffa02302dbce6fc5f` ✓ |
| Remote branch HEAD (verified before push) | `b290a66b0d05ed2d2a77204a27df307e588bb62d` (matches local) ✓ |
| `main` baseline | Remote `main` at `bb46c427b92d36a261d03281cb3f78c845c523b3`; local clone's `main` was stale at `dcc14ec...` (four commits behind remote) and was NOT modified; Stage 1.5 commits are on the feature branch, not `main` |
| Working tree | Untracked pre-existing user work preserved; no reset/clean/force-push |
| Existing uncommitted user work | Preserved |

---

## 2. Work performed (mapped to task sections)

### 2.1 Section 3 — Independent triage of both audit reports

The two referenced adversarial reports (Russian C06-B recalculation; English NF-01–NF-13 re-audit) were not present as readable files in the repository snapshot. Each defect area conveyed in the tasking (Sections 4–11) was independently verified against the Stage 1 sources and primary artifacts. Auditor arithmetic was not accepted blindly; contradictions with primary data were resolved from source and recorded (e.g. NF-01 `pass_primary` both-fail within APPLICABLE = 47 per primary data vs the conveyed 43, which is internally inconsistent with `any fail = 65` and the 18 disagreements).

### 2.2 Section 4 — Eligibility interpretation (critical)

Corrected all statements that could misuse 153 as the number of size-invalid rows. Precise labels established and independently recomputed from primary Validation A/B JSONs (0 missing files/records):

| Predicate | All 278 rows | Proposed APPLICABLE (188) |
|---|---|---|
| `pass_primary` at-least-one-series-fails | 153 | 65 |
| `pass_primary` both-series-fails | 135 | 47\* |
| `size_valid` at-least-one-series-fails | 111 | 61 |
| `size_valid` both-series-fails | 89 | 43 |

\* Independently recomputed = 47; the conveyed 43 is inconsistent with 65 any-fail and 18 disagreements (65−47=18). 43 is the `size_valid` both-series count.

Additional: 42 rows fail `pass_primary` only due to power (size valid in both); `pass_primary` A/B disagreements = 18; `size_valid` A/B disagreements = 22 (18 contained in size-valid disagreements + 4 size-only).

### 2.3 Section 5 — Andrews bandwidth defect

Documented in `PROSPECTIVE_METHOD_CORRECTIONS.md` §1: `_andrews_bandwidth` applies an extra square to `alpha_hat`; lag from replicate 0 reused across batch; raw residuals not score process; `x` unused. Explicitly described as defective, non-validated. `size_valid` results cannot establish validity of a corrected Andrews method. Source mirror unchanged; historical results kept as historical evidence.

### 2.4 Section 6 — C06-B I01 test-helper correction

Corrected `tests/test_remediation.py::_c06_slope_se` to unpack `beta, u, w, score, bread_irls, jac_bread` (actual corrected contract). Re-derived deterministic I01 on tiny artificial input:
- frozen SE = 0.0382686142 (unchanged expectation)
- corrected SE = 0.0482110625 (old test's 0.98618276 was the ×26 artifact)
- corrected/frozen ratio = 1.25980685 (old `>10.0` assertion replaced)
- scaled (×3) corrected SE = 0.05009889

Added shape and return-order assertions so the defect cannot silently recur. Test I01 passes. C06-B not promoted (dev-only, unverified).

### 2.5 Section 7 — Guardrail limitations

Hardened `remediation/guardrails.py` (smallest safe change; diagnostic-only, NOT wired into frozen runner, no acceptance engine):
- Reject `bool` for `invalid`/`total` in `enforce_invalid_fraction_stop` (bool is subclass of `int`).
- Docstring documents that `threshold=1.0` never trips and callers must use `< 1.0` for an active stop.
- All functions carry explicit "diagnostic-only / NOT statistical validity" language.

Added adversarial tests: F02b (bool-as-count), F02c (NaN/Inf fraction), F02d (threshold=1.0 never trips).

### 2.6 Section 8 — Task manifest / false DQ-1 authority

Corrected `manifests/candidate_task_manifest.json`:
- `disposition_source` on all 278 records changed from `DQ-1-resolved-per-preregistration-v1.4.0-AC11` to `proposal-only-per-preregistration-v1.4.0-AC11; NOT owner-authorized; does not resolve DQ-1`.
- All 278 task identities, dispositions, and proposal counts (APPLICABLE 188, BLOCKER_REPORTING 23, REPORT_ONLY 64, METHOD_INAPPLICABLE 3) preserved.
- `task_manifest_hash` set to `NOT CERTIFIABLE` in both the manifest and the Release Lock.
- Deterministic validation added (tests C02b, C02c): `disposition_source` is not an authorized source and confers no execution eligibility; canonical semantic hash unchanged (941143d6…).
- Manifest file hash recomputed → `3aa20d838a823e42574e690f015fdb08f47a0de6be8cc86d64c8a73196cde234`; updated in `SHA256SUMS.txt` and `manifests/AC11_RELEASE_LOCK.json` (`task_manifest_file_sha256`).

### 2.7 Section 9 — Errata document

Created `STAGE1_REAUDIT_ERRATA.md` covering §9.1–§9.8: eligibility labels, AC-N12 distinction, AC-N11 n=300 vs 600, C06-B, DWB null-vs-CI, finite-B, prewhitening intercept, F-14/F-07 collision. No historical JSON, frozen DGP, or preregistration modified.

### 2.8 Section 10 — Evidence hygiene

- `test_outputs/stage1_remediation_tests.txt`, `stage8_regression_tests.txt`, `verify_package.txt`: converted from UTF-16LE+BOM+CRLF to UTF-8 without BOM and LF. Exact textual results preserved (no re-execution claimed).
- `docs/reproduce_crosscheck_counts.py`: hardcoded absolute Windows paths replaced with repository-relative paths configurable via `AC11_STAGE1_V2_PACKAGE` and `AC11_PRIMARY_EVIDENCE` env vars. Script re-run: reproduces 153 / 18 / 22 / 0 missing. Read-only; deterministic counts only.
- Documentation claims corrected: source modules byte-identical to V2 at audited commit; hash manifests establish integrity relative to that commit (not an external signature); `SHA256SUMS.txt` self-excluded and Git commit is the effective version anchor; Release Lock is a draft, no authorization; environment not claimed cryptographically sealed.

### 2.9 Section 11 — External execution dependencies

Statically inspected runner references (`experiment_gate.py`, `hypothesis_registry.py`, `autonomous_stop.txt`, `exploratory_only_state.json`, external gate/DQ state):
- Some are inside the repository; several (external gate/registry/STOP state) are external to this snapshot.
- None have actual pinned hashes in this package; checks are conditional and skipped when hashes absent.
- The package does NOT prove their identity; it assumes their presence.
- External files were NOT changed, NOT bypassed, NOT executed.
- Unresolved external-state dependency reported as **UNVERIFIED**.

---

## 3. Targeted deterministic tests executed

Allowed: deterministic, tiny artificial fixtures only. No confirmatory runner, no RNG/DGP/coverage, no protected seeds.

Command: `py -m pytest tests/test_remediation.py -q -p no:cacheprovider` (run from the package directory)

Final result: **72 passed, 0 failed**.

All 72 tests pass, including:
- I01 (C06-B corrected helper, ratio 1.25980685)
- F02b/F02c/F02d (guardrail bool/NaN/threshold)
- C02b/C02c (manifest non-authority, identity/duplicates)
- D01 (Andrews shared-bandwidth detector)
- B01/B02 (eligibility from primary JSON)
- H02 (N11 static structure)
- E01/E02 (finite-B Type-7 algebra)
- J01 (checksum-manifest completeness through the production verifier)

Historical intermediate state (superseded): immediately after the Finding B duplicate-test removal and before manifest regeneration, `test_J01_correct_full_metifest_passes` reported a stale-checksum mismatch (71 passed, 1 failed J01). That failure was an artifact of the deliberately edited `test_remediation.py` digest not yet being reflected in `SHA256SUMS.txt`; it is NOT a statistical or functional failure. After regenerating `SHA256SUMS.txt` from final bytes, J01 passes and the suite is 72/72.

Final pytest output artifact: `test_outputs/stage1_5_final_pytest.txt` (72 passed; UTF-8, no BOM, LF).

Note: the README's historical claim of "67 new deterministic tests" predates later additions; the current deterministic suite is 72 tests (after the Finding B duplicate `test_C04` removal removed one redundant collection node but the comprehensive 4-disposition body is retained).

---

## 4. Hash and manifest integrity (post-change)

After all source edits, the following files changed and their SHA-256 are reflected in `SHA256SUMS.txt`:
- `remediation/guardrails.py`
- `tests/test_remediation.py` (Finding B: duplicate `test_C04` removed; comprehensive 4-disposition body retained)
- `manifests/candidate_task_manifest.json`
- `manifests/AC11_RELEASE_LOCK.json`
- `test_outputs/stage1_remediation_tests.txt`
- `test_outputs/stage8_regression_tests.txt`
- `test_outputs/verify_package.txt`
- `test_outputs/stage1_5_final_pytest.txt` (new Finding C artifact)
- `STAGE1_REAUDIT_ERRATA.md`, `STAGE1_REAUDIT_FINDING_DISPOSITION.md`, `STAGE1_5_REMEDIATION_REPORT.md` (updated)
- `SHA256SUMS.txt` itself (self-excluded)

`SHA256SUMS.txt` was regenerated from final bytes (excluding itself) and all package checksums were verified against working-tree bytes: **51 entries, ALL OK**. After the finalization commit, checksums are verified against raw Git blob bytes on the committed branch.

`manifests/candidate_task_manifest.json` file SHA-256: `3aa20d838a823e42574e690f015fdb08f47a0de6be8cc86d64c8a73196cde234`.

Source mirror byte identity vs frozen V2: re-verified (test A07) — all eight modules in `corrected_candidate/` are byte-identical to `AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19/`.

Historical test-output logs (preserved as evidence, not relabeled as final):
- `test_outputs/stage1_remediation_tests.txt` — reports 67 passed; historical Stage 1.4/1.5 snapshot, converted UTF-16LE+BOM+CRLF → UTF-8 LF.
- `test_outputs/verify_package.txt` — reports 47 manifest entries; historical snapshot, converted UTF-16LE+BOM+CRLF → UTF-8 LF.
- `test_outputs/stage8_regression_tests.txt` — historical Stage 8 snapshot, converted UTF-8 LF.
The final Stage 1.5 run is `test_outputs/stage1_5_final_pytest.txt` (72 passed).

---

## 5. Final acceptance conditions

| # | Condition | Status |
|---|---|---|
| 1 | Every permitted documentation correction complete | DONE (erratum + disposition + this report) |
| 2 | C06 I01 helper corrected + targeted deterministic test passes | DONE (test I01 passes) |
| 3 | Guardrail limitations hardened or classified diagnostic-only | DONE (hardened + diagnostic-only) |
| 4 | False DQ-1-resolved metadata corrected / blocked from authoritative interpretation | DONE (proposal-only label; NOT CERTIFIABLE) |
| 5 | 153/111/42 counts unambiguous and independently reproducible from existing records | DONE (recomputed from primary JSON: 153/135/111/89/42) |
| 6 | Andrews formula defect documented, not represented as valid | DONE |
| 7 | N11, N12, DWB, finite-B, prewhitening limitations accurately described | DONE (erratum §9.2–9.7) |
| 8 | Manifest/checksum integrity restored after all changes | DONE (51 entries; verified against working-tree bytes; re-verified against raw Git blob bytes after commit) |
| 9 | Source mirror and frozen preregistration unchanged | DONE (test A07; frozen prereg untouched) |
| 10 | No restricted computation, protected seed use, or governance modification | DONE |
| 11 | Remote branch and commit evidence verified | DONE (remote feature-branch HEAD verified equals committed SHA `6b5467567c2d9293ab923d84d48157918ebdae0a`; direct parent is `368e781...`; `main` unchanged at remote `bb46c427b92d36a261d03281cb3f78c845c523b3`) |

---

### 5.1 Finalization (Stage 1.5.1) — Finding B and C reconciliation

This report was reconciled to the final published state through narrowly scoped commits on `ac11-stage1-statistical-remediation-2026-12-19`. The publication chain is:

1. Stage 1.5 publication: `b290a66b0d05ed2d2a77204a27df307e588bb62d`, parent `d412faadd6c7626db6833ecffa02302dbce6fc5f`.
2. Stage 1.5.1 reconciliation: `368e7817e77aa18c2f0960d2d98266b2645342b4`, parent `b290a66b0d05ed2d2a77204a27df307e588bb62d`.
3. Checksum correction follow-up: `6b5467567c2d9293ab923d84d48157918ebdae0a`, parent `368e7817e77aa18c2f0960d2d98266b2645342b4`.

`6b5467567c2d9293ab923d84d48157918ebdae0a` became the verified remote feature-branch HEAD before this final documentation correction. Its direct parent is `368e781...` (not `b290a66...`). No statistical investigation was repeated and no frozen statistical source was touched.

The final `main` SHA remains `bb46c427b92d36a261d03281cb3f78c845c523b3`, unchanged.

**Finding B — duplicate pytest function name:** `tests/test_remediation.py` contained two definitions of `test_C04_report_only_and_blocker_are_not_acceptance_bearing`. Python shadows the earlier definition, so the earlier comprehensive body (4 dispositions: REPORT_ONLY, BLOCKER_REPORTING, METHOD_INAPPLICABLE, PENDING_OWNER_DECISION) was never collected; the redundant second definition (2 dispositions) silently omitted METHOD_INAPPLICABLE and PENDING_OWNER_DECISION coverage. The duplicate predated Stage 1.5 (present in the `d412fa` baseline). Removed the redundant second definition; retained the comprehensive 4-disposition body. No other duplicate test names exist in the file. Guardrail semantics unchanged.

**Finding C — stale test-output artifacts:** `test_outputs/stage1_remediation_tests.txt` (reported 67 passed) and `test_outputs/verify_package.txt` (reported 47 manifest entries) are historical snapshots, not the final Stage 1.5 state. They were converted UTF-16LE+BOM+CRLF → UTF-8 LF and preserved as historical evidence. Added `test_outputs/stage1_5_final_pytest.txt` capturing the actual final run (72 passed, UTF-8, no BOM, LF).

No confirmatory runner, Series A/B, Monte Carlo, or protected seeds were used. No statistical validity claim is based on these deterministic unit tests.

## 6. Mandatory final status

Even if every permitted Stage 1.5 task passes, the final status remains:

> **STAGE 1.5 TECHNICAL / EVIDENCE REMEDIATION COMPLETE — STATISTICAL SIGN-OFF BLOCKED**

* D1–D4 remain OPEN.
* Research Status remains PAUSED.
* STOP remains unchanged.
* Confirmatory execution remains PROHIBITED.
* No method becomes validated or deployable.
* No overall PASS is reported.

Items left OPEN and why:
* **D1–D4** (owner decisions): claim mode, margins, DGP domain, A/B witness/combination rule — require owner authorization; not decided here.
* **DQ-1/DQ-2/DQ-3**: open per governance records; not altered.
* **C06-B / C01 / C08 / AC-N12 / DWB / N11**: unverified; not promoted.
* **External gate/registry/STOP state**: UNVERIFIED (external to snapshot).
