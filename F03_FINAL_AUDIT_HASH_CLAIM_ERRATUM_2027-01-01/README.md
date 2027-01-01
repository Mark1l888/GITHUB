# F03_FINAL_AUDIT_HASH_CLAIM_ERRATUM_2027-01-01

HYBRID AC-11 V7 / F-F03-01 — SHA-256 claim erratum (documentary correction only)

## Package contents

| File | Role |
|------|------|
| `README.md` | This package overview |
| `FINAL_AUDIT_FINDINGS_HASH_ERRATUM.md` | The erratum: incorrect previous statement, correct independently computed SHA-256, supporting immutable GitHub evidence, corrected F-02 interpretation |
| `MANIFEST-SHA256.txt` | SHA-256 manifest covering the payload files (`README.md`, `FINAL_AUDIT_FINDINGS_HASH_ERRATUM.md`) |
| `MANIFEST-SHA256.txt.sha256` | `.sha256` sidecar for `MANIFEST-SHA256.txt` |

## What this corrects

The V2 Final Audit Addendum
`F03_FINAL_HEAD_TREE_AND_STALE_LOG_VERIFICATION_V2_FINAL_AUDIT_2027-01-01/FINAL_AUDIT_FINDINGS.md`
(published at commit `30bbca3f51c45515a07c5b6cbeb6f15aff091bba`, section "Limitations", line 90)
states that the actual old-manifest SHA-256 recomputed from fetched bytes was
`47407bba8db4da0ad19068babbfb75122857fc230d930f2c4bc60aa131527bae`
and that the live F-02 classification would consequently be `UNVERIFIED`.

That statement is incorrect. Independent recomputation from the exact GitHub bytes of
the old manifest gives `a98e3689da7827f39003ac5b1c0588df4df0d27a5cfe91d8359423d0844505f8`.

## Publication rules observed

- Additive only: this is a new directory on `main`. No existing file was modified,
  deleted, rewritten, force-pushed, reset, rebased, or amended.
- The prior V2 Findings file remains a historical published artifact; only its
  incorrect SHA-256 statement is superseded by this erratum.
- No confirmatory research, no Protected Holdout access, no Gate/Registry
  invocation, no orders.
- `STOP = ACTIVE` (`user_data/autonomous_stop.txt` untouched);
  `Research Status = PAUSED`; `can_run_confirmatory = NOT ALLOW`.
- Formal F-F03-01 closure / D9 verification is NOT claimed.

## Verification

The publication commit SHA, its direct parent, the recursive tree, and every
file in this package were fetched back from the immutable publication commit and
independently recalculated (size, SHA-256, Git blob SHA-1); the manifest and
sidecar were verified after publication. Exact commit SHAs, hashes, file counts,
and verification outcomes are reported in the coordinator's publication record
for this erratum.
