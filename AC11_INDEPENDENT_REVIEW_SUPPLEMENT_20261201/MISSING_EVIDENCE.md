# MISSING EVIDENCE — AC-11 Independent Review Supplement

This file lists evidence that was expected per the supplement requirements but could not be obtained. Absence of a file is NOT replaced by an assumption about its content. No files were reconstructed.

---

## 1. Expected files NOT FOUND

| Expected file | Searched locations | Reason / Notes | Evidence group |
|---|---|---|---|
| `AC11_AUDIT_CELL_RESULTS.csv` | `D:\ft_userdata\research_staging\**` (recursive), `D:\ft_userdata\AC11_REVIEW_HANDOFF\**`, `D:\ft_userdata\GITHUB\**` | No file matching this name found anywhere in the workspace. Cell-level results exist only inside the JSON results and checkpoint. | Group 1 — Variant A raw results |
| Row-level reconstruction CSV | `D:\ft_userdata\research_staging\**` (recursive, `*reconstruction*`, `*reconstruct*`), `D:\ft_userdata\**` | Files containing "reconstruction" found are unrelated (AB closure source reconstruction, not AC-11 cell-level row data). No AC-11 row-level reconstruction CSV exists. | Group 1 — Variant A raw results |
| Runtime source manifest (separate provenance file) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\**`, `D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\**` | `AC11_SOURCE_MANIFEST_SHA256.json` exists (source code manifest) but no separate runtime import provenance manifest file was found. The `import_provenance_manifest()` function exists in `ac11_runner_common.py` but no generated output file was located. | Group 1 — Variant A raw results |
| Full task manifest (separate file) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\**`, `D:\ft_userdata\AC11_CI_COVERAGE_STAGING\**` | No standalone task manifest file found. The 275-task manifest is embedded inside `ci_coverage_confirm_A_resume_checkpoint.json` (completed_tasks array). | Group 1 / Group 4 |
| Full execution log for 304-task confirmatory run | `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\results\confirmatory_run.log` | Found (3,615 bytes) but truncated — shows tasks 1-26 of 304 only. Full 304-task log not available. | Group 4 |

---

## 2. Evidence that could not be verified

| Item | Why not verifiable | Evidence group |
|---|---|---|
| STOP file content at Variant A run start (2026-11-29T23:06:25Z) | STOP file LastWriteTime is 2026-11-30 16:26:36 (after run completion at 13:23:51Z). Current content is "STOP". Supervision log claims "CLEAR_DIAGNOSTIC_ONLY" during run but records STOP SHA-256 `61178bce...` which matches the hash of "STOP" — internal contradiction in the log itself. No historical snapshot of STOP file content at run start exists. | Group 2 — STOP/runtime contradiction |
| Historical STOP file changes before Nov 30 | No file version history, git tracking of STOP file, or timestamped backup of STOP file content before Nov 30 exists. | Group 2 — STOP/runtime contradiction |
| AC-11-CI-DIAGNOSTIC trial records in trials.jsonl | No entries in `trials.jsonl` reference `AC-11-CI-DIAGNOSTIC`. No blocked attempts in `blocked_attempts.jsonl` reference it either. Hypothesis exists in registry but no trial linkage. | Group 7 — Hypothesis Registry |
| 304-task original matrix (standalone file) | The computation matrix document describes the structure but no standalone 304-task manifest file exists. The 304 count comes from the confirmatory execution log which is truncated. | Group 4 — 275/304 reconciliation |
| Exclusion reasons for 29 missing tasks | Cannot be derived from count difference (304−275=29) alone. Task-level comparison between 304-task matrix and 275-task Variant A manifest needed, but 304-task manifest is not available as a standalone file. | Group 4 — 275/304 reconciliation |
| β₁=0.10 explicit exploratory/report-only declaration | Preregistration mentions β₁∈{0.10,0.20,0.40} for positive controls but does not explicitly label β₁=0.10 as "exploratory/report-only" vs "claim-bearing". No code-level separation between diagnostic/report-only and claim-bearing tasks found. | Group 6 — β₁=0.10 boundary |

---

## 3. Items intentionally NOT included

| Item | Reason |
|---|---|
| Reconstructed JSON, checkpoint, or logs | Per instructions: "Если первичные JSON, checkpoint или logs отсутствуют, не реконструируй их по итоговому отчёту. Зафиксируй отсутствие." |
| Derived summaries presented as primary evidence | All files in this supplement are byte-for-byte copies of originals. No derived or reconstructed files are included. |
| Test fixtures as Registry evidence | Per instructions: "Тестовая фикстура не является доказательством реального Registry state." Only the persisted `hypotheses.jsonl` is used. |

---

## 4. Verification status summary

| Evidence group | Files found | Files missing | Status |
|---|---|---|---|
| Group 1 — Variant A raw results | 6 files present | AC11_AUDIT_CELL_RESULTS.csv, row-level reconstruction CSV, runtime source manifest, standalone task manifest | PARTIALLY VERIFIED |
| Group 2 — STOP/runtime contradiction | STOP file, runner source, supervision log | Historical STOP content at run start | CONTRADICTION (hash vs log claim) |
| Group 3 — Validation A/B per-DGP | 84 per-DGP JSON + manifests + aggregates + historical dgp_ac.py | None | VERIFIED |
| Group 4 — 275/304 reconciliation | Checkpoint (275 tasks), confirmatory log (304, truncated), computation matrix | Standalone 304-task manifest, exclusion reasons | PARTIALLY VERIFIED |
| Group 5 — RC4 canonical manifest | Source manifest, release lock, RC4 canonical sources, historical copies | None | PARTIALLY VERIFIED (RC4 manifest consistent but no cross-release reconciliation) |
| Group 6 — β₁=0.10 boundary | Preregistration, experiment gate | Explicit exploratory/report-only declaration for β₁=0.10 | NOT VERIFIED (boundary not enforced in code) |
| Group 7 — Hypothesis Registry | hypotheses.jsonl with AC-11-CI-DIAGNOSTIC entry, registry module | Trial records linking hypothesis to Run ID | PARTIALLY VERIFIED |
