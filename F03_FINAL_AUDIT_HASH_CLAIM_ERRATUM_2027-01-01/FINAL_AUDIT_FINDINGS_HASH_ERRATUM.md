# FINAL AUDIT FINDINGS HASH ERRATUM

HYBRID AC-11 V7 / F-F03-01 — F-02 SHA-256 claim correction

## 1. Purpose

Narrow documentary correction. This erratum supersedes exactly one incorrect
SHA-256 statement published in the V2 Final Audit Addendum. No other statement,
file, or commit in that addendum is altered. The addendum remains a historical
published artifact.

## 2. Corrected statement

### Incorrect previous statement (superseded)

File:
`F03_FINAL_HEAD_TREE_AND_STALE_LOG_VERIFICATION_V2_FINAL_AUDIT_2027-01-01/FINAL_AUDIT_FINDINGS.md`
(V2 Final Audit Addendum, commit `30bbca3f51c45515a07c5b6cbeb6f15aff091bba`,
section "Limitations", line 90).

Incorrect claim: "the actual old manifest SHA-256 (recomputed from fetched bytes
in the V2 live run) was `47407bba8db4da0ad19068babbfb75122857fc230d930f2c4bc60aa131527bae`"
and that "the live F-02 classification would consequently be `UNVERIFIED` rather
than `SUPERSEDED` in a live re-run."

This claim is incorrect.

### Correct independently computed SHA-256

Old manifest (immutable URL):
`https://raw.githubusercontent.com/Mark1l888/GITHUB/7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf/F03_POST_PUBLICATION_FETCHBACK_VERIFICATION_V6_CORRECTED_2027-01-01/V3_1_3_1_VERIFIER_REMEDIATION_MANIFEST.json`

| Attribute | Value |
|-----------|-------|
| SHA-256 (recomputed from exact GitHub bytes) | `a98e3689da7827f39003ac5b1c0588df4df0d27a5cfe91d8359423d0844505f8` |
| Size | 1768 bytes |
| Payload count (`total_files`) | 11 |
| Git blob SHA-1 | `7a5b9c6ef6b86a550b39a3954844e9c6c2986162` |
| Old commit | `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf` |
| Includes `.gitignore` | No |

## 3. Supporting immutable GitHub evidence

- Old commit `7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf`:
  https://github.com/Mark1l888/GITHUB/commit/7a1cbfd72912fcb3f092b92d2ede2783b38f0fcf
- Target commit `317e1f36eadb0143a82166757a022014b7940b3c`:
  https://github.com/Mark1l888/GITHUB/commit/317e1f36eadb0143a82166757a022014b7940b3c
- GitHub reports the actual parent of `7a1cbfd` as
  `af3917cbb4fa161cd138fa8ac9fcb0b1097fa281`.
- The same digest `a98e3689da7827f39003ac5b1c0588df4df0d27a5cfe91d8359423d0844505f8`
  appears in (a) the immutable stale log, (b) the historical manifest sidecar,
  and (c) the independently recomputed digest of the fetched manifest bytes.
- The target manifest at `317e1f3` has 1896 bytes, 12 payload entries, and
  includes `.gitignore`; it is a different manifest from the old one, which is
  why the digests differ. The stale log's URL matches the canonical immutable
  old-manifest URL.

## 4. Corrected F-02 interpretation

With the corrected SHA-256 `a98e3689da7827f39003ac5b1c0588df4df0d27a5cfe91d8359423d0844505f8`,
the stale-log SHA-256 claim matches the digest recomputed from the fetched
old-manifest bytes. When the corrected verifier's other conditions are satisfied
(canonical URL provenance, manifest schema, parent/target relationship), the
evidence supports the F-02 `SUPERSEDED` classification rather than `UNVERIFIED`.
The prior `47407bba...` statement is therefore incorrect.

## 5. Scope and governance

- Additive publication only to `Mark1l888/GITHUB`, branch `main`; no
  force-push, reset, rebase, amend, deletion, or modification of earlier paths.
- No confirmatory research, no Protected Holdout access, no Gate/Registry
  invocation, no orders.
- `STOP = ACTIVE` (`user_data/autonomous_stop.txt` untouched);
  `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`.
- Formal F-F03-01 closure / D9 verification is NOT claimed.

## 6. Package integrity

- `MANIFEST-SHA256.txt`: SHA-256 of each payload file, one line per file,
  format `<sha256>  <relative path>`.
- `MANIFEST-SHA256.txt.sha256`: `.sha256` sidecar; SHA-256 of
  `MANIFEST-SHA256.txt`, same format.
