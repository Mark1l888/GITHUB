# F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_FINAL_HEAD_2027-01-01

Additive-only evidence addendum for HYBRID AC-11 V7 / F-F03-01.

## Purpose

Independently verify the final published state of the V6 Fetch-Back Correction
package at the immutable target commit `317e1f36eadb0143a82166757a022014b7940b3c`
on `Mark1l888/GITHUB`, branch `main`, and publish a new additive-only evidence
record. No existing V4/V5/V6/correction artifact was modified, deleted, or
overwritten.

## Immutable target

- Repository: `Mark1l888/GITHUB`
- Branch: `main`
- Target commit: `317e1f36eadb0143a82166757a022014b7940b3c`
- Direct parent: `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`
- Package directory:
  `F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/`

## Contents

| File | Role |
|---|---|
| `README.md` | This file |
| `FINAL_HEAD_SNAPSHOT_VERIFICATION_REPORT.md` | Full verification report with exact facts |
| `FINAL_HEAD_SNAPSHOT_VERIFICATION_FINDINGS.md` | Findings, classifications, and limitations |
| `verify_final_head_snapshot.py` | Read-only verifier (commit metadata, package tree, payloads, manifest, sidecar, historical preservation) |
| `test_verify_final_head_snapshot.py` | Targeted test suite (16 scenarios, incl. negatives) |
| `target_snapshot_fetchback_log.txt` | Fetch-back log for the final 317e1f3 snapshot (12/12 payloads) |
| `test_results.txt` | Actual test-suite output |
| `test_stdout.txt` | Captured test stdout |
| `test_stderr.txt` | Captured test stderr |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json` | Manifest of the 9 payload files in this package |
| `V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json.sha256` | Sidecar: SHA-256 of the manifest bytes |

## Verification result (final 317e1f3 snapshot)

- Commit SHA: `317e1f36eadb0143a82166757a022014b7940b3c` (verified against GitHub)
- Direct parent: `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`
- Recursive tree: `truncated = false`
- Package tree: exactly 14 files (12 payload + manifest + sidecar)
- `.gitignore`: included in the 12-payload manifest
- All 12 payload files: byte size, SHA-256, Git blob SHA-1, and tree-entry SHA/size verified
- Manifest: independently verified (size, SHA-256, Git blob SHA-1, tree entry)
- Sidecar: independently verified; content equals SHA-256 of exact manifest bytes
- Historical V6 FAIL log (`F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_2027-01-01/fetchback_log.txt`): preserved, Git blob SHA-1 `44dad615025f59350b444646c04f1671d30c4cb7`
- Stale `post_publication_fetchback_log.txt`: classified `SUPERSEDED` (verifies an earlier 11-file snapshot at `7a1cbfd`, not the final 12-file snapshot at `317e1f3`); two discrepancies documented
- Zero failures

## Governance (unchanged)

This is a narrow evidence-correction task. It does not constitute confirmatory
research, does not access Protected Holdout data, does not run Monte Carlo or
Gate/Registry workflows, and does not place any orders. All governance flags
remain unchanged:
- `STOP = ACTIVE` (`user_data/autonomous_stop.txt` untouched)
- `Research Status = PAUSED`
- `can_run_confirmatory = NOT ALLOW`

## GitHub links

- Target commit: https://github.com/Mark1l888/GITHUB/commit/317e1f36eadb0143a82166757a022014b7940b3c
- Package tree: https://github.com/Mark1l888/GITHUB/tree/317e1f36eadb0143a82166757a022014b7940b3c/F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01
