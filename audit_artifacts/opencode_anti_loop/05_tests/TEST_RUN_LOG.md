# Test run log — Anti-Loop bounded tests A–F

## Test command

```
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\ft_userdata\anti_loop_tests\run_tests.ps1"
```

Executed from `D:\ft_userdata\GITHUB` (audit export preparation machine). The runner dot-sources
`C:\Users\HYBRID_Research\AppData\Local\HYBRID\config/loop-guard/loop-guard.ps1`, removes any previous
`loop_guard_state.json` for a clean slate, runs Tests A–F, writes one `test_<LETTER>_result.json` per test,
and prints a pass summary.

## Timestamps

- START_TS: 2026-11-30T15:05:37.5538523+03:00
- END_TS:   2026-11-30T15:05:40.0507392+03:00
- Duration: ~2.5 seconds

## Exit code

`EXIT_CODE=0` (see `run_tests_exitcode.txt`).

## Stdout (complete)

```
Loop Guard loaded. State file: C:\Users\HYBRID_Research\AppData\Local\HYBRID\config\loop-guard\loop_guard_state.json
[A] -> D:\ft_userdata\anti_loop_tests\test_A_result.json
[B] -> D:\ft_userdata\anti_loop_tests\test_B_result.json
[C] -> D:\ft_userdata\anti_loop_tests\test_C_result.json
[D] -> D:\ft_userdata\anti_loop_tests\test_D_result.json
[E] -> D:\ft_userdata\anti_loop_tests\test_E_result.json
[F] -> D:\ft_userdata\anti_loop_tests\test_F_result.json

=== TEST RESULT FILES ===
A: D:\ft_userdata\anti_loop_tests\test_A_result.json
B: D:\ft_userdata\anti_loop_tests\test_B_result.json
C: D:\ft_userdata\anti_loop_tests\test_C_result.json
D: D:\ft_userdata\anti_loop_tests\test_D_result.json
E: D:\ft_userdata\anti_loop_tests\test_E_result.json
F: D:\ft_userdata\anti_loop_tests\test_F_result.json

=== PASS SUMMARY ===
Test A (Repeated assistant response): PASS=True
Test B (Repeated tool error): PASS=True
Test C (Subagent cycle): PASS=True
Test D (Next task progression): PASS=True
Test E (Legitimate background monitoring): PASS=True
Test F (STOP): PASS=True
OVERALL: ALL TESTS PASSED
```

## Stderr (complete)

Empty (0 bytes). No errors or warnings were emitted.

## Per-test results (full JSON, see `test_A_result.json` … `test_F_result.json`)

| Test | Name | pass | Key assertions |
|------|------|------|----------------|
| A | Repeated assistant response | true | turn2 unchanged_count=2, suspected=true, status=LOOP_SUSPECTED; recovery allowed, attempt=1; after progress status=LOOP_RESOLVED, resolved=true |
| B | Repeated tool error | true | call3 retry_count=3, suspected=true, status=LOOP_SUSPECTED; recovery allowed, attempt=1; blocked status=BLOCKED_LOOP, next task=test-b-task-2 |
| C | Subagent cycle | true | h2 repeat_handoff=true, suspected=true, status=LOOP_SUSPECTED; recovery allowed, attempt=1; h3 repeat_handoff=false; after progress status=LOOP_RESOLVED |
| D | Next task progression | true | task-1 status=BLOCKED_LOOP, not COMPLETE, next_independent_task=task-2; task-2 and task-3 executed |
| E | Legitimate background monitoring | true | 5 ticks recorded; loop_status=NORMAL; not blocked/stopped; last progress marker = 'worker: state changed to completed' |
| F | STOP | true | suspected before stop=true; stop status=STOP_REQUESTED; recovery after stop allowed=false; status after stop=STOP_REQUESTED |

## Test classification

- **Unit tests**: tests A–F. They call the real `loop-guard.ps1` functions directly (dot-sourced), with simulated deterministic inputs. Real code, no mocks.
- **Integration tests**: none — there is no OpenCode lifecycle/subagent hook surface to integrate with (see `04_integration/INTEGRATION_NOTES.md`).
- **Real runtime tests**: none — no live OpenCode session was involved.

## Test source

`run_tests.ps1` is exported verbatim to `05_tests/run_tests.ps1` (sources of tests A–F) and duplicated at `04_integration/run_tests.ps1` (the connection point where the guard is dot-sourced). The source is NOT replaced by a summary of results.
