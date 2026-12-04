# AC-11 LOCAL FORENSIC EVIDENCE PACKAGE - 2026-12-04

## Purpose

Self-contained evidence package for a separate Bash-enabled auditor with no access to the original Windows workstation. It supports independent verification of three forensic questions left open by AC-11 Part 7C/7D:

1. Which CI coverage results actually exist locally and what remains before the original AC-11 objective can be satisfied.
2. Which Experiment Gate implementation was actually loaded by the real local runtime.
3. Whether the RC1 executable ZIP can be found.

This package contains evidence and analysis, not a new audit verdict. Generated manifests are descriptions of evidence, not independent proof of it.

## Repository and pinned commits

- Repository: https://github.com/Mark1l888/GITHUB
- Canonical RC2 source commit: `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`
- Part 7C handoff commit: `655d72d35aed8d065610570f8fde09e4ca4afb9b`
- Part 7D audit commit and verified remote main HEAD: `724efe5a9ebf5d53340e9eef0714a15d6e1bae08`
- Local publication worktree: `D:/ft_userdata/AC11_LOCAL_FORENSIC_PUBLISH`, freshly cloned at remote main HEAD `724efe5a...`. Note that `D:/ft_userdata` itself is NOT a Git repository; its many subdirectories contain eight separate worktrees, several stale or dirty.

## Scope

Included:
- New analysis files: README, full report, CSV inventory, three JSON manifests, checksum file, second-auditor instructions.
- Byte-identical copies of non-sensitive source evidence in `EVIDENCE_FILES/` (Gate implementation and import diagnostics, authoritative preregistration/release-lock/task-manifest/classification records, historical and diagnostic coverage artifacts, Part 7D report and ledger, key local Stage 15-20 Gate reports).
- Hashes, sizes and timestamps for meaningful RC1 ZIP candidates. No binary was copied into the package.

Excluded:
- Original source code, tests, research results, configuration and STOP files were NOT modified.
- No holdout data, credentials, API keys, tokens or environment variable values.
- No large raw datasets, no unnecessary binary outputs, no full project copy.
- Personal home path segments are redacted in `GATE_RUNTIME_IDENTITY.json`; project paths are retained because they are needed for verification.
- All 1,224 scanned local ZIPs plus a 33,384-file sweep are summarized by count and by ten meaningful candidates in `RC1_SEARCH_MANIFEST.json`; irrelevant market-data archives are not enumerated and no binary was copied.

## Local search scope

`D:/ft_userdata` recursively: project root, all AC11_* and STAGE* directories, research_staging, user_data, release/handoff/critic packages, eight local Git worktrees, and GitHub public releases/tags via read-only HTTP. Unrelated personal directories were deliberately excluded.

## How to reproduce

1. Read `SECOND_AUDITOR_INSTRUCTIONS.md`.
2. Recompute `sha256sum -c SHA256SUMS.txt` from the package root.
3. Compare copied files against the GitHub paths/commits named in each manifest.
4. Recalculate the CI counts from `AC11_CANDIDATE_TASK_MANIFEST.json`, `AC11_CLASSIFICATION_MATRIX.json` and `AC11_RELEASE_LOCK.json`.
5. For the external Gate, compare the copied file hash with `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` and inspect the bytecode header source size/mtime.
6. For RC1, recompute candidate hashes if the artifacts are supplied through an authorized channel; no candidate was found locally or in public releases.

## Known limitations

- No live Python process existed; no Gate was invoked; no Gate verdict exists.
- The three pinned commits are absent from local Git object stores; remote verification uses the GitHub API/fresh clone.
- The exact interpreter that executed the historical runtime is not established.
- The expected RC1 binary was not found; absence in searched locations is not global non-existence.
- CI scenario rows beyond the 26 observed checkpoint cells are not fabricated; aggregate rows are labelled as such.

## File map

- `LOCAL_FORENSIC_REPORT.md` - complete forensic report with direct/REPORT/STATIC/inferred classifications.
- `CI_COVERAGE_INVENTORY.csv` - row-level inventory (26 observed cells + 3 labelled aggregates).
- `CI_COVERAGE_ARTIFACT_MANIFEST.json` - 19 copied CI artifacts with original paths, sizes, hashes and provenance.
- `GATE_RUNTIME_IDENTITY.json` - runtime identity evidence, full hashes, unresolved items.
- `RC1_SEARCH_MANIFEST.json` - search locations, candidates, hashes and limitations.
- `EVIDENCE_FILES/gate/` - Gate implementation, packaged copy, registry, token, import diagnostics, bytecode and runners.
- `EVIDENCE_FILES/ci_coverage/` - preregistration, release lock, task manifest, classification matrices, checkpoints and results.
- `EVIDENCE_FILES/reports/` - Part 7D report/ledger and local Stage 15-20 Gate reports.
- `EVIDENCE_FILES/rc1/` - the RC1 document that states the expected ZIP hash (no binary copied).
- `SHA256SUMS.txt` - checksums for every file in this package.
