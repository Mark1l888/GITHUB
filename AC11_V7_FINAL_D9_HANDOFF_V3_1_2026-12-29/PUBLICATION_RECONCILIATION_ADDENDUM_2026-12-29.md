# AC-11 V7 V3.1 Publication Reconciliation Addendum

**Date:** Tue Dec 29 2026  
**Repository:** Mark1l888/GITHUB  
**Branch:** main  
**Handoff directory:** `AC11_V7_FINAL_D9_HANDOFF_V3_1_2026-12-29/`  
**Publication commit:** `8d31c2bdf0affae690e9ff79792fc8db8f01f66f`  
**Publication commit URL:** https://github.com/Mark1l888/GITHUB/commit/8d31c2bdf0affae690e9ff79792fc8db8f01f66f  

---

## 1. Purpose

This addendum corrects the publication-state documentation for the AC-11 V7 V3.1 Final D9 Handoff and provides a complete SHA-256 checksum inventory of the actual GitHub handoff directory.

It is supplemental only. No existing file in the handoff directory was overwritten, deleted, renamed, or modified. No Candidate or Evidence bytes were rebuilt. No existing GitHub commit was force-pushed, reset, rebased, or amended. This commit contains additions only.

---

## 2. Publication-state correction

The `FINAL_D9_HANDOFF_README.md` was originally prepared **before publication**. It therefore contained statements that are no longer accurate after publication:

- "Nothing is published to GitHub." — superseded. The V3.1 Candidate and Evidence ZIP were subsequently published to GitHub.
- "The V3.1 Candidate is NOT copied into this handoff; it is referenced by identity and SHA-256." — superseded. The Candidate is now available as a published sibling artifact in the same GitHub directory.

This addendum supersedes the previous publication-state sentence. The README itself is left unchanged (no existing file was modified).

After publication:
- The V3.1 Candidate ZIP and its `.sha256` sidecar are published as sibling artifacts in the same GitHub directory.
- The V3.1 Evidence ZIP and its `.sha256` sidecar are published as sibling artifacts in the same GitHub directory.
- Both are available as files in the same GitHub directory as the other handoff deliverables.

---

## 3. Candidate and Evidence identities

The V3.1 Candidate is referenced by identity/SHA-256 inside the Evidence package and is also published separately as a sibling artifact.

| Artifact | Identity (SHA-256) |
|---|---|
| V3.1 Candidate ZIP | `b7243ff8f740eb33203739981bde848c696cc15221210f78ccd09495da7320ac` |
| V3.1 Evidence ZIP | `0f0cbf4d93c806c42baaf6ca188c720fea00a6175404c51c206925e34d5907e3` |

Neither ZIP was rebuilt. Neither sidecar was changed.

---

## 4. Evidence sidecar encoding note

The existing Evidence `.sha256` sidecar (`AC11_V3_1_EVIDENCE_2026-12-29.zip.sha256`) is encoded as **UTF-8 with BOM** (byte order mark `EF BB BF`). Readers that strip or do not expect a leading BOM should account for this when parsing the sidecar. The sidecar was not overwritten; the BOM is preserved as published.

---

## 5. V2 files

The existing V2 directory (`AC11_V7_TARGETED_REMEDIATION_V2_2026-12-28/`) and its files remained unchanged by this publication and by this addendum.

---

## 6. Verdict

This addendum does **not** claim D9 VERIFIED. It does not claim AC-11 governance closure or permission to run confirmatory research. Governance settings (STOP, Research Status, `can_run_confirmatory`, G-02, H-09, owner approval) are preserved.

---

## 7. Checksum inventory

A complete checksum inventory of the actual GitHub handoff directory is provided in `FINAL_GITHUB_TREE_SHA256SUMS_2026-12-29.txt`. It lists the SHA-256 of every file in the directory excluding itself, including all 12 pre-existing files, this addendum, and the publication report. It does not list `verify_output.txt` (not a top-level file in the published directory) and does not use Git blob SHAs as a substitute for SHA-256 of file bytes.
