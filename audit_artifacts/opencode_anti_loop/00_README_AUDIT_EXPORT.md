# OpenCode Anti-Loop — export for independent ChatGPT audit

## Purpose

This package exports the current Anti-Loop implementation of the HYBRID 3.0 / OpenCode Research environment for independent audit by ChatGPT. It is an **export for verification only**; it is NOT permission to modify the Anti-Loop implementation.

## Repository and branch

- Repository: `Mark1l888/GITHUB` (local clone `D:\ft_userdata\GITHUB`, remote `https://github.com/Mark1l888/GITHUB.git`)
- Branch: `opencode-anti-loop-audit` (created from the current checkout; `main`, `ac11-rc3-remediation`, `ac11-rc4-remediation` and all working processes were NOT modified)
- Package path inside the branch: `audit_artifacts/opencode_anti_loop/`

## Package contents

| Path | Content |
|------|---------|
| `01_loop-guard/loop-guard.ps1` | The anti-loop detector script (516 lines, self-contained; no external modules) |
| `02_state/loop_guard_state.json` | Example state file produced by the test run (test fingerprints only; no secrets) |
| `02_state/loop_guard_state.schema.json` | JSON Schema (draft 07) of `loop_guard_state.json` |
| `03_agents_md_section/AGENTS.md.anti-loop-section.md` | The Anti-Loop section (lines 88–312) of the active global config `C:\...\HYBRID\config\AGENTS.md` |
| `04_integration/INTEGRATION_NOTES.md` | Where `loop-guard.ps1` is connected — and where it is NOT (no lifecycle hook) |
| `04_integration/run_tests.ps1` | Copy of the test runner (connection point: dot-sources loop-guard.ps1 at line 13) |
| `05_tests/run_tests.ps1` | Test sources A–F (verbatim; not replaced by summaries) |
| `05_tests/test_A_result.json` … `test_F_result.json` | Full per-test results (all pass: true) |
| `05_tests/run_tests_stdout.log` | Complete stdout of the captured test run |
| `05_tests/run_tests_stderr.log` | Complete stderr (empty) |
| `05_tests/run_tests_exitcode.txt` | Exit code (0) and timestamps |
| `05_tests/TEST_RUN_LOG.md` | Compiled test run log with timestamps, exit code, stdout, stderr, per-test summary |
| `06_environment/opencode.jsonc` | OpenCode config (model, providers, timeouts) |
| `06_environment/cli.json` | CLI config (declares opencode-background-tasks plugin) |
| `06_environment/environment_info.md` | OpenCode version, API surface, limitations |
| `07_commands/TEST_COMMANDS.md` | Commands used to run tests and produce this package |
| `08_manifest/SHA256_MANIFEST.txt` | SHA-256 of every published file |

## Critical audit finding — read first

**The existence of `loop-guard.ps1` does NOT mean OpenCode automatically calls it.**

OpenCode CLI v2.2.5 has no server-side plugin API and no accessible session-lifecycle events (see AGENTS.md section 8). `loop-guard.ps1` is a standalone PowerShell detector. Its only connection point in this environment is dot-sourcing by `run_tests.ps1` (line 9: `$GUARD = "..."; line 13: `. $GUARD`). Runtime usage is procedural per the Anti-Loop policy: the agent calls `Record-AssistantMessage`, `Record-ToolCall`, `Begin-Recovery`, `Block-Subtask`, etc. explicitly. There are no integration tests and no real runtime tests against a live OpenCode session, because no hook surface exists. See `04_integration/INTEGRATION_NOTES.md`.

## Test results summary

All six bounded tests A–F passed (exit code 0):
- A — Repeated assistant response: LOOP_SUSPECTED, one recovery, LOOP_RESOLVED
- B — Repeated tool error: 3 identical calls detected, BLOCKED_LOOP, next independent task selected
- C — Subagent cycle: repeat handoff detected, recovery with different agent/fingerprint, LOOP_RESOLVED
- D — Next task progression: Task 1 blocked (not COMPLETE), Tasks 2–3 executed
- E — Legitimate background monitoring: not flagged as loop, worker not stopped
- F — STOP: recovery after STOP rejected, status STOP_REQUESTED

## Secrets check

No secrets, passwords, API keys, service.json credentials, user tokens, or third-party data were included. `loop_guard_state.json` contains only SHA-256-based truncated fingerprints and test identifiers.

## Verification performed before commit

1. File completeness — all items listed above present
2. SHA-256 manifest regenerated over all published files
3. `git diff --check` passed (no whitespace errors)
4. Separate commit created on branch `opencode-anti-loop-audit`
5. Branch pushed without force push
