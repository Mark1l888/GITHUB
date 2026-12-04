# SECOND AUDITOR INSTRUCTIONS

Do not repeat the full Part 7C-7D audit. Verify only the three open questions using this package.

## 0. First checks (Bash)

From the package root:

```
sha256sum -c SHA256SUMS.txt
```

Every line must report OK. Any mismatch invalidates the package. The checksum file covers copied evidence and newly generated files alike.

Read in this order:
1. `README.md`
2. `LOCAL_FORENSIC_REPORT.md` sections 1 and 6
3. `CI_COVERAGE_INVENTORY.csv`
4. `CI_COVERAGE_ARTIFACT_MANIFEST.json`
5. `GATE_RUNTIME_IDENTITY.json`
6. `RC1_SEARCH_MANIFEST.json`

## 1. Repository commits to compare

Use read-only GitHub operations:

```
git ls-remote https://github.com/Mark1l888/GITHUB refs/heads/main
```

Expected `724efe5a9ebf5d53340e9eef0714a15d6e1bae08`.

Compare individual files at raw URLs:
- RC2 source commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`
- Part 7C branch/commit `655d72d35aed8d065610570f8fde09e4ca4afb9b` (`audit-handoff/ac11-part7-2026-12-04`)
- Part 7D report and ledger at `724efe5a...`: `AC11_PART7D_EVIDENCE_CONSISTENCY_REPORT.md`, `AC11_PART7D_CANONICAL_EVIDENCE_LEDGER.json` (byte-identical copies are in `EVIDENCE_FILES/reports/`).

The three commits are NOT in any local object store on the originating machine; remote comparison is the intended path.

## 2. CI coverage checks to reproduce

Files: `EVIDENCE_FILES/ci_coverage/*`.

1. Parse `AC11_RELEASE_LOCK.json`: confirm `task_count = 278`.
2. Parse `AC11_CANDIDATE_TASK_MANIFEST.json`: count `task_key` entries (213) and confirm its status is CANDIDATE / NOT APPROVED / NOT CANONICAL.
3. Parse `AC11_CLASSIFICATION_MATRIX.json`: verify the 213 / 360 / 111 / 108 classification reported in the README/report.
4. Read `AC11_COMPUTATION_MATRIX.md`: verify 304 per series is described as historical (26/304, b=7, consumed seed), not frozen RC2.
5. Parse `confirm_A_26_tasks_checkpoint.json`: confirm exactly 26 DGP x method entries at AC-N1..AC-N4, beta1=0.0, seed 2026112703, b=7 method name `subsampling_studentized_b7`. These are the only individually identifiable existing cells; all lack canonical provenance.
6. Parse `rc4_diagnostic_variant_A_result_275.json` and its checkpoint: confirm 275/275, `code_version v1.4.1-rc4`, `base_seed 5449285038804078282`, `execution_mode diagnostic`. This is a different protocol and is not reusable.
7. Confirm that no file in the package contains a frozen-seed confirmatory result (Series A 555774268 / Series B 2026112704).
8. Verify the CSV: 26 observed rows + 3 labelled aggregate rows. Do not expand the aggregates into invented scenario IDs.

Expected conclusion: 0 creditable CI coverage cells; authoritative requirement 278 per series (556 total) or 213 per series claim-bearing (426 total); owner decision on the denominator still required.

## 3. Runtime identity checks

Files: `EVIDENCE_FILES/gate/*`, `GATE_RUNTIME_IDENTITY.json`.

Can be verified from the package:
- `sha256sum EVIDENCE_FILES/gate/experiment_gate.external.py` must equal `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`.
- The packaged copy must equal `84312022F25BE588B9927AD76BCCE95A8C93AE0A391EEAB0746908619EA61CFD` and is therefore a different implementation.
- The runner sources show `spec_from_file_location("ac11_experiment_gate", ...)` and the resolved path.
- `check_imports_out.txt` / `check_imports_out2.txt` record that path historically.
- The `.pyc` header records source size 66292 and source mtime 1796242574, matching the copied source; this proves a CPython 3.12 import of this exact file version.

Cannot be verified from the package:
- Live `sys.modules` content or process identity (no active runtime existed).
- Which of the two Python 3.12.10 venvs executed the runner.
- A module/package semantic version (none is declared).
- Any actual Gate verdict: none exists. Any BLOCK claim is a static prediction only.

Do not invoke the Gate. Do not run the application. Do not modify any process.

## 4. RC1 checks

Files: `RC1_SEARCH_MANIFEST.json`.

Reproducible from the package:
- Verify the expected hash string in `EVIDENCE_FILES/rc1/AC11_CRITICAL_REMEDIATION_REPORT.RC1_claim.md` line 164.
- Verify the ten recorded candidate paths/sizes/hashes if those artifacts are available to you. In particular, the file named `AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1.zip` hashes to `E1E56BC936A49985DDBF03027E7C33A263DAF663153DA0CED30D6E27E3492029`, NOT the expected value: FOUND BUT HASH MISMATCH. No binary was copied into this package.
- Query `https://api.github.com/repos/Mark1l888/GITHUB/releases` (empty list) and `git ls-remote --tags` (no tags).
- Confirm that no matching binary is included in this package.

Not reproducible from the package:
- Recomputing the expected RC1 hash requires the original ZIP supplied through an authorized channel.
- Private storage, owner machines and email attachments were outside scope.

Do not execute or extract any archive.

## 5. Claims that remain blocked

- Owner governance authorization (can_run_confirmatory, critic signoff) - not requested and not performed.
- Acceptance of AC-11: no confirmatory computation exists.
- Actual historical Gate verdict: nonexistent.
- RC1 binary identity: artifact unavailable.
- Historical runtime interpreter identity: log evidence unavailable.

Your verification result should classify each of the three questions as RESOLVED, PARTIALLY RESOLVED, BLOCKED or NOT FOUND IN SEARCHED LOCATIONS, and should state which evidence was independently recomputed versus merely reviewed.
