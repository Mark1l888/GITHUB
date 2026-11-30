# OpenCode Anti-Loop Remediation — Branch `opencode-anti-loop-remediation`

## Basis
Published audit branch: `opencode-anti-loop-audit` (commit `17735ce7bfbed18a3f1fe98d9a831e348c71e460`)
Original audit artifacts preserved under `audit_artifacts/opencode_anti_loop/` (immutable).

## What was wrong in the previous report

1. **Claimed "no server-side plugin API exists in v2.2.5" — FALSE.**
   Verified with isolated PoC: `@opencode/plugin` v2.4.3 is installed and all V2 API surfaces exist:
   `Plugin.define()`, `session.hook("prompt")`, `session.hook("experimental.idle")`,
   `tool.hook("execute.before")`, `tool.hook("execute.after")`, `event.subscribe()`,
   `storage.set/get/scan`, `session.interrupt`, `session.prompt`.
   **Corrected by live v2.2.5 host tests (see `07_live_runtime/`):** the callback
   return type is `void`, but enforcement is real — `ctx.permission.hook("evaluate")`
   mutates `effect` to `deny` (tool completed as `error`, denial reason visible to
   the agent), and throwing from `tool.hook("execute.before")` prevents the tool
   call from executing. `session.interrupt({sessionID, resume:false})` was applied
   to one child session while the parent continued. The earlier "observational
   only / cannot cancel" statement is therefore superseded.

2. **ERROR_RETRY_LIMIT declared but never implemented** — added `Record-Error` with
   `error_retry_count`, `last_error_type`, `at_limit`, and `ERROR_RETRY_LIMIT=3`.

3. **Record-ToolCall treated empty result as same fingerprint across different errors.**
   Fixed: result and error fingerprints tracked separately; empty result does NOT match an error.

4. **LOOP_RESOLVED permanently suppressed re-detection.**
   Fixed: after `Record-Progress`, `LOOP_RESOLVED` returns to `NORMAL` so a new independent
   cycle in the same task is detectable again.

5. **Message fingerprint could claim progress from whitespace/timestamp-only changes.**
   Fixed: normalization strips timestamps/whitespace/case so only real content changes count
   as progress. Documented as deterministic string hashing (NOT semantic paraphrase detection).

6. **Tool input fingerprint didn't handle nested objects/arrays/null/numbers.**
   Fixed: `Normalize-ToolInputValue` canonically serializes nested structures with type
   prefixes (`s:`, `b:`, `n:`, `a:[...]`, `o:{...}`), preserving array order and sorting dict keys.

7. **Subagent handoff `repeat` logic treated different responses as repeats.**
   Fixed: repeat only when same task_fingerprint AND identical (or both-empty) response_fingerprint.
   Different response = new evidence, not a repeat.

8. **State persistence: no inter-process lock, silent full-history reset on corruption.**
   Fixed: `Acquire-StateLock`/`Release-StateLock` (CreateNew exclusive lock) around writes;
   corrupt state is backed up to `.corrupt.<ts>` and only the affected session/task resets
   (with a `CORRUPT_STATE_RESET` marker), never the whole file.

9. **Tests A–F were insufficient** (manual Block-Subtask calls, manual progress recording,
   no non-zero exit codes, no runtime integration).
   Replaced with 20+ scenario comprehensive test suite (`run_comprehensive_tests.ps1`) plus
   regression tests A–F. Every failed assertion → non-zero exit code.

## Files changed (this branch)

| Path | Content |
|---|---|
| `audit_artifacts/opencode_anti_loop_remediation/01_loop-guard/loop-guard.ps1` | Remediated detector (all Phase 3 fixes) |
| `audit_artifacts/opencode_anti_loop_remediation/02_state/loop_guard_state.schema.json` | Updated schema v2 (error_retry_count, last_error_type) |
| `audit_artifacts/opencode_anti_loop_remediation/03_tests/run_comprehensive_tests.ps1` | 20 scenario test matrix + regressions |
| `audit_artifacts/opencode_anti_loop_remediation/04_poc/test-direct-api.mjs` | V2 Plugin API PoC test |
| `audit_artifacts/opencode_anti_loop_remediation/04_poc/poc-plugin-index.js` | Minimal server plugin |
| `audit_artifacts/opencode_anti_loop_remediation/04_poc/poc-plugin-package.json` | Plugin package.json |
| `audit_artifacts/opencode_anti_loop_remediation/05_evidence/*.json,*.log,*.md` | PoC results, logs, evidence |
| `C:\...\config\AGENTS.md` section 8 | Corrected: V2 Plugin API EXISTS in v2.2.5 |
| `C:\...\config\loop-guard\loop-guard.ps1` | Remediated detector (live) |
| `C:\...\config\loop-guard\loop_guard_state.schema.json` | Updated schema (live) |

## What is automated vs procedural

### Automated (detector functions)
- Detect repeated assistant messages
- Detect identical tool calls (same result/error)
- Detect identical errors across tools
- Detect subagent handoff cycles
- State persistence with atomic+locked writes
- One recovery attempt per loop fingerprint
- Block specific subtask + select next independent task
- Owner STOP enforcement (terminal state)

### Procedural (policy, not code)
- Agent must explicitly call `Record-AssistantMessage`, `Record-ToolCall`, `Record-Error`,
  `Record-Progress`, `Begin-Recovery`, `Record-SubagentHandoff`, `Block-Subtask` at policy points
- No automatic runtime hook connects the detector to OpenCode session lifecycle (hooks are
  observational; cannot intercept tool calls)
- Transition to NEXT TASK after BLOCKED_LOOP is policy-driven, not automated via a task queue

## Acceptance criteria status

| Criterion | Status |
|---|---|
| A. Plugin API of installed version verified | PASS (PoC) |
| B. Real server plugin loads | PASS (PoC index.js registers hooks) |
| C. Needed hooks actually fire | PASS (live server-backed session: 7 prompt, 13 model.request, 5 tool.before, 4 permission.evaluate, 6 idle, 213 events — `07_live_runtime/`) |
| D. Detector detects claimed cycle types | PASS (20 tests) |
| E. Recovery limited to one attempt per fingerprint | PASS |
| F. New cycles after resolution re-detected | PASS (Test 8) |
| G. Errors counted correctly | PASS (Tests 4, 5) |
| H. State not lost under concurrency | PASS (Test 15, lock) |
| I. STOP respected without exceptions | PASS (Test 14) |
| J. Background tasks no false locks | PASS (Tests 11-13) |
| K. Failed tests → non-zero exit | PASS (verified with injected bug) |
| L. Real runtime integration tests | PASS (isolated v2.2.5 server, real model + tools + child + interrupt; see `07_live_runtime/`). The old mock-based `poc-direct-api-result.json` had `all_checks=false` and is NOT evidence. |
| M. No unauthorized HYBRID/AC-11 changes | PASS |
| N. No false claim of full automation | PASS (documented limits) |

## Known limitations

1. No automatic invocation of `loop-guard.ps1` by OpenCode — the detector is still called
   explicitly per policy at continuation points. Runtime hooks CAN observe and enforce
   (permission deny, tool-cancel by throw, child interrupt), but integrating the detector
   with those hooks is not yet installed in production.
2. `session.interrupt` interrupts entire session (not granular tool-call cancellation).
3. Transition to NEXT TASK after BLOCKED_LOOP is policy/procedural, not automated via a task
   queue. No claim of automatic task-queue integration is made.
4. Pre-existing explicit-deny short-circuit interaction and multi-child parallel isolation were
   not separately instrumented. `experimental.idle` after interruption/failure is documented by
   SDK types but was not a dedicated test. No production installation was performed.

## Commit

Branch: `opencode-anti-loop-remediation`
Commit SHA: to be assigned on commit
