# F-F03-01 Publication Report — GitHub Additive Publication

## Publication metadata
- Publication date: 2026-12-30
- Repository: https://github.com/Mark1l888/GITHUB
- Branch: main
- Parent commit (HEAD before this commit): 37a1486cec1c438c23be08f0f7b1ed2e0ce1885d
- Verified origin/main before fast-forward: 37a1486cec1c438c23be08f0f7b1ed2e0ce1885d (matches independently checked commit)
- Commit type: normal fast-forward commit (additive-only; no force-push, reset, rebase, or amend)
- Published folder: F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-30/

## Source package (local, verified before publishing)
- ZIP: D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29.zip
- ZIP size: 993882 bytes
- ZIP SHA-256: 4d0a3495fdd3c2894d2d613acf9acdf0ecb8da6ac6bb6a6db051126ec3456dab
- ZIP entries: 195 (all CRC checks passed via Expand-Archive extraction)

## Published files (additive only; no existing files modified/deleted/renamed/overwritten)

| File | Size (bytes) | SHA-256 | Role |
|------|-------------|---------|------|
| F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29.zip | 993882 | 4d0a3495fdd3c2894d2d613acf9acdf0ecb8da6ac6bb6a6db051126ec3456dab | Existing evidence ZIP (unchanged) |
| F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29.zip.sha256 | 117 | (sidecar) | Detached SHA-256 sidecar for the ZIP |
| F-F03-01_POST_AUDIT_EVIDENCE_REMEDIATION_REPORT.md | 7656 | — | Final Markdown report |
| SHA256_MANIFEST.txt | 24612 | — | Full SHA-256 manifest of package contents |
| ZIP_MANIFEST.json | 42250 | — | Per-entry ZIP manifest (path, size, CRC32, SHA-256) |
| standalone_README.md | 5901 | — | Standalone package README |
| FULL_TEST_RAW_LOG.txt | 136174 | — | Machine-readable full-suite pytest raw log (regression results) |
| JUNIT_XML.xml | 83581 | — | Machine-readable JUnit XML (regression results) |
| TEST_NODE_INVENTORY.json | 140549 | — | Machine-readable test node inventory (regression results) |
| F03_PUBLICATION_REPORT_2026-12-30.md | — | — | This publication report |

## Regression results available so far (included as machine-readable evidence)

- FULL_TEST_RAW_LOG.txt: full pytest stdout/stderr (baseline extraction): 661 collected, 658 passed, 3 skipped, 0 failed
- JUNIT_XML.xml: JUnit XML for the same run (no <failure> elements; 3 skipped v16 contract tests due to --package-profile=ac11)
- TEST_NODE_INVENTORY.json: per-node inventory
- NOTE: The post-audit remediation claim (661 collected, 636 passed, 25 failed) is NOT independently evidenced by a post-audit run log inside the package. The 25 failures must be reproduced and compared against an unchanged V3.2 baseline (see regression investigation).

## Governance invariants preserved (unchanged)
- STOP = ACTIVE
- Research Status = PAUSED
- can_run_confirmatory = NOT ALLOW
- G-02 = BLOCKED BY OWNER
- H-09 = BLOCKED BY OWNER
- owner_approval = false

## Verification checklist
- [x] Local ZIP SHA-256 independently recomputed: matches reported 4d0a3495...56dab
- [x] Local ZIP size independently confirmed: 993882 bytes
- [x] ZIP extracted successfully: 195 files, all CRCs valid
- [x] origin/main fetched and verified: 37a1486cec1c438c23be08f0f7b1ed2e0ce1885d
- [x] Local main fast-forwarded to origin/main (no rewrite of history)
- [x] New folder F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-30/ does not overwrite any existing path
- [ ] After push: fetch back each published file and compare SHA-256 against local (pending)

## Direct links (to be filled in after push)
- Repository: https://github.com/Mark1l888/GITHUB
- Folder: https://github.com/Mark1l888/GITHUB/tree/main/F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-30
- Commit: https://github.com/Mark1l888/GITHUB/commit/<new-sha>
