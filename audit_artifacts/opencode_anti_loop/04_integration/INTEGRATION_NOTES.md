# Integration notes — how loop-guard.ps1 is connected to OpenCode

## ⚠️ KEY FINDING FOR THE AUDIT: there is NO automatic lifecycle hook

The file `loop-guard.ps1` EXISTS and is a functional anti-loop detector, but **its mere existence does NOT prove that OpenCode automatically calls it**. OpenCode CLI v2.2.5 is a compiled binary with no server-side plugin API for agent/subagent loop interception (see `config/AGENTS.md`, section 8 "Программная защита", and `06_environment/environment_info.md`). Consequently:

- There are NO `session.idle`, `session.step.*`, `session.tool.*`, `session.text.*` events wired to `loop-guard.ps1`.
- There are NO `ctx.session.interrupt` / `ctx.session.wait` calls.
- There is NO persistent plugin storage integration.
- The continuation supervisor (`D:\ft_userdata\opencode_continuation_supervisor.ps1`) does NOT reference `loop-guard.ps1` (verified by grep: zero matches).
- The project `D:\ft_userdata\AGENTS.md` does NOT reference `loop-guard.ps1` (verified by grep: zero matches).
- The GITHUB repository (`D:\ft_userdata\GITHUB`) contains NO code referencing `loop-guard.ps1`, `loop_guard`, `Record-AssistantMessage`, `Record-ToolCall`, `Record-SubagentHandoff`, `Begin-Recovery`, or `Block-Subtask` (verified by grep: zero matches).

## Where loop-guard.ps1 IS connected (the only connection points in this environment)

| # | Location | Line(s) | What happens |
|---|----------|---------|--------------|
| 1 | `D:\ft_userdata\anti_loop_tests\run_tests.ps1` (exported to `04_integration/run_tests.ps1` and `05_tests/run_tests.ps1`) | 9, 13 | `$GUARD = "C:\Users\HYBRID_Research\AppData\Local\HYBRID\config/loop-guard/loop-guard.ps1"` then `. $GUARD` — the script is **dot-sourced**, exposing its functions (`Record-AssistantMessage`, `Record-ToolCall`, `Record-Error`, `Record-Progress`, `Begin-Recovery`, `Record-SubagentHandoff`, `Remove-ChildSession`, `Block-Subtask`, `Request-Stop`, `Get-State`) to the test runner. |
| 2 | Same file | 40, 42, 45, 48 (Test A); 81-85, 87, 90, 92 (Test B); 127-129, 131, 133, 134 (Test C); 171-173, 175 (Test D); 228 (Test E); 256-257, 261, 264, 267 (Test F) | Tests call the exported functions directly, with real implementations, **no mocks**. |

## Runtime usage (policy, not code)

Per the Anti-Loop policy (section 10 "Интеграция с Automatic Continuation"), the agent is expected to call the guard functions explicitly at each continuation turn: record assistant messages, tool calls, errors, progress; run `Begin-Recovery` exactly once from `LOOP_SUSPECTED`; block subtasks and move to the next independent task on `BLOCKED_LOOP`. This is a **manual/procedural integration**, not an automatic runtime hook.

## What CANNOT be claimed from this export

- Automatic invocation of `loop-guard.ps1` by OpenCode on every turn — NOT implemented, NOT possible with the current CLI (no plugin API).
- Automatic interruption of a looping agent turn — NOT implemented; the agent (or continuation supervisor) must act on the guard's output.
- Integration with OpenCode subagent lifecycle events — NOT implemented; subagent handoffs are recorded manually via `Record-SubagentHandoff`.

## Classification of the tests in this package

- **Unit tests** (tests A–F in `run_tests.ps1`): they dot-source the real `loop-guard.ps1` and exercise its public functions directly with deterministic inputs. No OpenCode CLI, no live session, no mocks — real code, real functions, simulated turn sequences.
- **Integration tests**: NONE exist in this package. There is no integration with OpenCode lifecycle/subagent runtime to test (no hook surface exists).
- **Real runtime tests**: NONE exist in this package. No test was run against a live OpenCode session; doing so is impossible to automate through a hook that does not exist.
