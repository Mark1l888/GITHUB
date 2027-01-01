# FINAL HEAD SNAPSHOT VERIFICATION FINDINGS

HYBRID AC-11 V7 / F-F03-01 — Findings, classifications, and limitations for the
final published state of the V6 Fetch-Back Correction package at commit
`317e1f36eadb0143a82166757a022014b7940b3c`.

## F-1. Target commit confirmed (VERIFIED)

The GitHub API reports `main` HEAD = `317e1f36eadb0143a82166757a022014b7940b3c`,
matching the immutable target. The commit's direct parent is
`7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`. `b4951ba` is NOT the direct
parent of `317e1f3`; seven commits separate `b4951ba` from `317e1f3`.

## F-2. Package tree exactly 14 files (VERIFIED)

The package directory at `317e1f3` contains exactly 14 blob entries: 12 payload
files, the manifest, and the sidecar. No subdirectories, no duplicates, no
unexpected files, no missing files.

## F-3. `.gitignore` included in manifest payload (VERIFIED)

`.gitignore` (size 25, Git blob SHA-1 `3bbe7b6f...`) is listed as a payload
entry in the current manifest (`total_files = 12`).

## F-4. All 12 payload files independently verified (VERIFIED)

For every payload file, byte size, SHA-256, Git blob SHA-1, tree-entry SHA and
size, and manifest entry all match. Zero mismatches across 12/12 files.

## F-5. Manifest and sidecar independently verified (VERIFIED)

- Manifest: size 1896, SHA-256 `84791c33...`, Git blob SHA-1 `e59d7a37...`,
  `total_files = 12`, includes `.gitignore`.
- Sidecar: size 111, Git blob SHA-1 `6ae4c4c2...`, content equals SHA-256 of
  the exact manifest bytes.

## F-6. Historical V6 FAIL log preserved (VERIFIED)

`F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_2027-01-01/fetchback_log.txt`
has Git blob SHA-1 `44dad615025f59350b444646c04f1671d30c4cb7`, independently
confirmed unchanged. Size 7782 bytes.

## F-7. Stale log classified SUPERSEDED (VERIFIED)

`post_publication_fetchback_log.txt` at the target commit does NOT verify the
final 317e1f3 snapshot. Two discrepancies:

1. It reports an 11-file verification with an old manifest (1768 bytes) that
   omits `.gitignore`; it does not cover the current 12-file manifest (1896
   bytes).
2. It states the parent of `7a1cbfd` is `b4951ba774a2eb9a512d156fc749fcfcd631e016`,
   but GitHub commit metadata shows the actual parent is
   `af3917cbb4fa161cd138fa8ac9fcb0b1097fa281`.

Classification: `SUPERSEDED — verifies an earlier package snapshot, not the final
317e1f3 snapshot`. The stale log was not rewritten in place.

## F-8. Zero failures (VERIFIED)

All 86 verifier checks passed. Zero failures.

## Limitations

- This is a narrow evidence-correction task; it does not claim formal F-F03-01
  closure or D9 verification.
- No confirmatory research, Protected Holdout access, Monte Carlo, or
  Gate/Registry workflows were performed.
- `user_data/autonomous_stop.txt` was not modified.
