# Environment and API information

## OpenCode CLI

- Version: **opencode v2.2.5** (`opencode --output` confirmed via `opencode --version`)
- CLI executable resolved via wrapper: `C:\Users\HYBRID_Research\AppData\Local\HYBRID\toolchain\opencode\opencode.ps1` -> `node_modules/@opencode/cli/bin/opencode.exe`
- Model configured in `opencode.jsonc`: `nvidia/nemotron-3.5-super-vl-120b-a12b` (Nemotron 3.5 Super VL 120B A12B, context limit 1,000,000, output 65,536; capabilities: tools=true, input text+image, output text)
- Timeouts in `opencode.jsonc`: commandTimeoutMs 600000, requestTimeoutMs 600000

## Runtime

- OS: Windows (win32), Windows PowerShell 5.1.26100.9818
- Working directory: `D:\ft_userdata`
- Active global config directory: `C:\Users\HYBRID_Research\AppData\Local\HYBRID\config` (env `OPENCODE_CONFIG_DIR` / `OPENCODE_CONFIG` confirmed)

## Configuration files exported

- `06_environment/opencode.jsonc` — OpenCode user config (model, providers, timeouts)
- `06_environment/cli.json` — declares plugin `opencode-background-tasks`; note: per AGENTS.md section 8 there is no server-side plugin API for loop interception in the installed CLI; the loop-guard is an autonomous PowerShell detector, not a plugin hook.

## API surface available to loop-guard (limitations, from AGENTS.md section 8)

The installed OpenCode CLI v2.2.5 is a compiled binary. The following do NOT exist / are NOT accessible:
- server plugin API for automatic loop interruption
- plugin directory (`~/.opencode` absent)
- session lifecycle events: `session.idle`, `session.step.*`, `session.tool.*`, `session.text.*`
- methods `ctx.session.interrupt` / `ctx.session.wait`
- message-history reading
- persistent plugin storage

Consequence: `loop-guard.ps1` cannot be registered as an automatic lifecycle hook. It is invoked explicitly (dot-sourced) by tests and, per policy, by the agent at continuation points. See `04_integration/INTEGRATION_NOTES.md`.

## Files NOT exported (and why)

- None required for this audit are withheld. All published files contain no secrets, API keys, credentials, service.json contents, or user tokens. `loop_guard_state.json` contains only test-run fingerprints (SHA-256 truncated hashes) and test session/task ids; no real user data.
