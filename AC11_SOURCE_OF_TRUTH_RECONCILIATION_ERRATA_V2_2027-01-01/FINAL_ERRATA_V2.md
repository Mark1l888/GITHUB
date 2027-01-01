# HYBRID AC-11 V7 — Source-of-Truth Reconciliation Errata V2

**Repository:** `Mark1l888/GITHUB`  
**Branch:** `main`  
**Starting commit (verified HEAD):** `0069bc1880060b7ec99aec1022639dd70a82084a`  
**Parent of starting commit:** `974f318e30ab97d70ef60326244c350f025ba5ac`  
**Errata directory (additive):** `AC11_SOURCE_OF_TRUTH_RECONCILIATION_ERRATA_V2_2027-01-01/`

## Purpose

This is a narrowly scoped, additive erratum to the prior AC-11 source-of-truth
reconciliation. It corrects a small number of factual metadata and provenance
claims. It does NOT repeat the complete AC-11 audit and does NOT modify any
source code. No existing files are edited, overwritten, deleted, or renamed.

All hashes are computed from the exact committed Git blob bytes via
`git cat-file blob <blob_sha>`, not from text copied from prior reports or a
CRLF working-tree checkout. The SHA-256 implementation was verified against the
NIST test vector SHA-256("abc") =
`ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad`.
Content extraction was independently confirmed by `git hash-object --stdin`
reproducing each git blob SHA.

## Correction A — Owner Decision Log hash and size

The previous report's `OWNER_DECISION_SOURCE_MAP.csv` recorded an incorrect
SHA-256 and size for the controlling Owner Decisions Log.

Both paths resolve to the same committed Git blob:

- `01_PREREGISTRATION/AC11_OWNER_DECISIONS_LOG.md`
- `04_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md`

Git blob SHA: `337bae45428ce7e3ca09e20cca56c5bc576d2aaf` (both paths; verified identical)

Git tree byte size: `14354` (verified with `git cat-file -s`)

Full SHA-256 from exact committed file bytes:
`ba3b96bab0520d3e0b05d5f5ccffe9e4487f5ccf2583e8df795994c41b4e9595`

Newline format: LF (CR=0, LF=205 in the extracted bytes)

Previous report incorrectly recorded:
- SHA-256: `3A4198EB2AA2A2EB3A401471476BA48859F74AF0F0B2FFB265BB4855EE191C26`
- Size: `29120`

Root cause of the prior error: the previous hash/size were derived from a
PowerShell text-mode redirection of `git cat-file blob`, which produced a
29120-byte corrupted extraction. Binary-safe extraction (`.NET Stream.Read of
`git cat-file blob` stdout) yields exactly 14354 bytes and SHA-256
`ba3b96bab0520d3e0b05d5f5ccffe9e4487f5ccf2583e8df795994c41b4e9595`,
independently confirmed by `certutil -hashfile` and by `git hash-object --stdin`
reproducing blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`.

Decision contents preserved exactly as committed (no inference of completion):
- D1 = RC2 designated.
- D2 = In progress.
- D7 = In progress.
- D8 = DONE — conditional.
- D9 = PENDING.

## Correction B — RC3 manifest line-endings and byte identity

Compared the two exact committed files:

- `AC11_D10_INDEPENDENT_CRITIC_HANDOFF_2026-12-06/04_MANIFESTS/SHA256_MANIFEST_RC3_921.json`
- `AC11_D10_INDEPENDENT_CRITIC_HANDOFF_2026-12-06/04_MANIFESTS/SHA256_MANIFEST_RC3_932.json`

| File | Git blob SHA | Byte size | Full SHA-256 | Newline format |
|------|--------------|-----------|--------------|----------------|
| RC3_921 | `f886d19f390a9e58b06a2e389692a35723983c9d` | 921 | `188f7b579bd1582185186448a397e5a110e5efe94996fdefc8efca1a30e968cd` | LF |
| RC3_932 | `c26eec44d719ed1e82d052963bdfa93e531315ce` | 932 | `da703af188ed7611755b69d6609a3dc75d6ff34d4b5b051fac67addd3e2e1b62` | CRLF |

Verdicts:
- RC3_921 contains LF line endings; RC3_932 contains CRLF line endings.
- RC3_932 is NOT byte-identical to RC3_921 (different git blob identity, different byte size, different full SHA-256).
- The root manifest `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` resolves to the same git blob as RC3_921
  (`f886d19f390a9e58b06a2e389692a35723983c9d`, 921 bytes, same SHA-256), so root manifest content is byte-identical to RC3_921.
- JSON key/value content of RC3_921 and RC3_932 is semantically equivalent after LF normalization (normalized texts equal).
- The previous blanket statement that all examined repository blobs are LF-only is INCORRECT: RC3_932 is CRLF.

## Correction C — Gate import path scope

The RC2 runner is located at:
`AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/run_ac11_confirmatory.py`

It constructs the Gate path by going three parent directories upward from the runner
directory (which reaches the repository root) and joining
`research_platform/experiment_engine/experiment_gate.py`. That resolves to the
repository-root path `research_platform/experiment_engine/experiment_gate.py`.

Verification results:
- The exact repo-root import target `research_platform/experiment_engine/experiment_gate.py` is ABSENT from the committed tree at `0069bc1880060b7ec99aec1022639dd70a82084a` (verified with `git cat-file -e`: fatal: path does not exist).
- The `research_platform` package does NOT exist at the repository root, so the runner's fallback package import (`from research_platform.experiment_engine.experiment_gate import ...`) cannot resolve at repository root.
- A historical nested copy EXISTS at
  `AC11_FINAL_REVIEW_2026-12-19/source/research_platform/experiment_engine/experiment_gate.py`,
  but it is NOT at the computed repository-root import target and does not satisfy that relative path.
- Gate copies in `02_SOURCE_CODE/gate/experiment_gate.py` and `04_GOVERNANCE/experiment_gate.py` are byte-identical
  (both resolve to git blob `7361ea9d5da197e2e112d01523f0f5faa3fed5d3`).
- The Gate is NOT included in the RC2 eight-module source manifest (UNMANIFESTED, per OD-13).
- Existing tests point to the same `research_platform/experiment_engine/experiment_gate.py` path (which is absent at repository root).

Corrected wording: **the committed RC2 runner's expected repository-root Gate import target is absent; a historical nested copy exists but does not satisfy that relative path.**

The Gate was not invoked and no import path was changed.

## Correction D — Reproducible RC2 ZIP archive scan

Enumerated every `.zip` blob in the exact starting commit `0069bc1880060b7ec99aec1022639dd70a82084a`:
the repository tree contains 135 `.zip` entries. Full SHA-256 was computed from
`git cat-file blob <blob_sha>` bytes (binary-safe processing) for all 135 and
compared against the D1-designated RC2 ZIP SHA-256:

`80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c`

Result: NO zip blob matches the D1 hash. All 135 entries are recorded in
`RC2_ARCHIVE_SCAN_135.csv` (no truncation to likely candidates). An independent
spot-check of `AC11_C06_SANDWICH_CORRECTION_PACKAGE.zip` (blob
`ac30ef5b295a1e0c9459d46bc87c543e76a30739`) hashed with `certutil -hashfile`
returned `285df2e0d9597093a08a6f0549d8c9524e0df2d59efb8d42d09025e144fd02e9`,
matching the batch computation.

Conclusion label (preserved, precisely scoped):
`NOT LOCATED IN STARTING COMMIT` — absence is proven only within this commit; it
is not proof that the original archive never existed outside this repository.

The eight RC2 source files and their verified 8/8 manifest identity are kept
separate from the missing ZIP-package identity. D1's designated candidate is not
replaced.

## Correction E — Owner decision conflict remains unresolved

Reconfirmed exact sources:

- Controlling log: `01_PREREGISTRATION/AC11_OWNER_DECISIONS_LOG.md`
- Duplicate: `04_GOVERNANCE/AC11_OWNER_DECISIONS_LOG.md`
- Nested Addendum REV2:
  `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/regression/v32_clean_extract/AC11_OWNER_DECISIONS_ADDENDUM_2026-12-21_REV2.md`

Preserved findings:
- Current owner-log copies are identical (same blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf`).
- Current owner log contains D1–D9 and no DQ-1 or OD-8…OD-15 entries.
- Addendum REV2 contains OD-8 through OD-15 and DQ-1 through DQ-5.
- Addendum REV2 claims Entry DQ-1 was appended to the controlling log, but the
  current committed controlling log does not match the addendum's stated
  post-append identity and does not contain the claimed entry.

Therefore owner-decision provenance remains `CONFLICTED`. No owner decision was
appended, no canonical amended log was chosen, and no owner decision was
fabricated.

## Required final status

- D1-designated RC2 manifest identity: the eight source modules match 8/8.
- Root `02_SOURCE_CODE/` identity: nine files match its own root manifest 9/9; root code is not interchangeable with D1 RC2.
- D1 RC2 ZIP archive identity: `NOT LOCATED IN STARTING COMMIT`.
- Gate import target: absent at exact repository-relative path.
- HAC Inf SE defect: PRESENT in RC2.
- `stop_invalid_fraction_max`: NOT WIRED in RC2.
- Multiplicity: NOT FROZEN.
- Delta/global power: UNRESOLVED.
- Owner decision log/addendum conflict: CONFLICTED.
- F-M02 owner acceptance: PENDING.
- D9: PENDING / NOT APPROVED.

Final status:

**AC-11 CONFIRMATORY STATUS: NOT AUTHORIZED**

This erratum does not approve D9, does not invoke any confirmatory workflow, does
not access Protected Holdout, and does not change Research Status, STOP files, or
any authorization flag.

## Errata artifacts

All files created under `AC11_SOURCE_OF_TRUTH_RECONCILIATION_ERRATA_V2_2027-01-01/`:

1. `FINAL_ERRATA_V2.md` — this document
2. `OWNER_LOG_HASH_CORRECTION.csv` — Correction A
3. `LINE_ENDING_AND_MANIFEST_IDENTITY.csv` — Correction B
4. `GATE_IMPORT_PATH_CORRECTION.csv` — Correction C
5. `RC2_ARCHIVE_SCAN_135.csv` — Correction D (all 135 ZIP entries)
6. `TEST_RESULTS.txt` — consolidated verification results
7. `MANIFEST-SHA256.txt` — manifest of the six payload files
8. `MANIFEST-SHA256.txt.sha256` — detached sidecar for the manifest

The manifest lists exactly the six payload files (excluding itself and its
detached sidecar), with correct full SHA-256 hashes and exact byte sizes, totals
the payload file count and bytes, uses LF line endings, and is identified by a
correct detached SHA-256 sidecar. Manifest and payloads were verified after
GitHub fetch-back.
