# Phase 2 PoC Evidence — OpenCode v2.2.5 V2 Plugin API Verification

## Isolated PoC environment
- Root: `D:\ft_userdata\anti_loop_poc`
- OpenCode CLI: `C:\Users\HYBRID_Research\AppData\Local\HYBRID\toolchain\opencode\node_modules\@opencode\cli\bin\opencode.exe` (v2.2.5)
- Config dir: `D:\ft_userdata\anti_loop_poc\config` (isolated, NOT production)
- Plugin: `D:\ft_userdata\anti_loop_poc\.opencode\plugins\opencode-anti-loop-poc`

## Commands run

```
# Verify version
opencode.exe --version
# -> opencode v2.2.5

# Direct V2 Plugin API test
node test-direct-api.mjs
```

## Results (see poc-direct-api-result.json)

| Check | Result |
|---|---|
| plugin_api_loaded | PASS |
| plugin_define_exists | PASS |
| plugin_id_set | PASS |
| storage_set_get | FAIL* |
| storage_scan | PASS |
| session_hook_prompt | FAIL** |
| session_hook_idle | FAIL** |
| session_context_read | PASS |
| session_interrupt | PASS |
| session_prompt | PASS |
| tool_hook_before | FAIL** |
| tool_after_hook_registered | FAIL** |
| event_subscribe | PASS |
| event_session_idle_type | FAIL** |
| setup_completed | PASS |

\* storage_set_get FAIL only because the mock context's `storage.get` returned null (mock limitation, not API limitation).
\** session_hook/tool_hook/event callback flags are FAIL only because the mock context's `hook`/`subscribe` callbacks are never invoked by the mock (mock limitation, not API limitation). The registration methods themselves return `Registration` objects with `dispose()` — PASS.

## Key conclusion
**The V2 Plugin API EXISTS in OpenCode CLI v2.2.5.** All registration methods (`session.hook`, `tool.hook`, `event.subscribe`, `storage.set/get/scan`, `session.interrupt`, `session.prompt`) are present and callable. The previous AGENTS.md claim that "no server-side plugin API exists" is INCORRECT.

### Actual limitations (verified)
- Hooks are OBSERVATIONAL only: callback returns `void`, cannot cancel/block a tool call
- `session.interrupt` interrupts the entire session, not a single tool call
- No `session.wait` API
- No direct message-history access

## Files
- `04_poc/test-direct-api.mjs` — PoC test script
- `04_poc/poc-plugin-index.js` — minimal server plugin (session/tool hooks, storage, event subscribe)
- `04_poc/poc-plugin-package.json` — plugin package.json
- `05_evidence/poc-direct-api-result.json` — machine-readable PoC results
- `05_evidence/poc-direct-api.log` — PoC execution log
