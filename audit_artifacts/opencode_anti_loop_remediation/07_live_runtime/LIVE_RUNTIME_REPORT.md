# Live server-backed runtime verification — OpenCode CLI v2.2.5

This directory contains **real server-backed session evidence**, not an import,
TypeScript compilation, mocked callback, or plugin-registration-only check.

## Environment (exact)

| Item | Value |
|---|---|
| CLI executable | `C:\Users\HYBRID_Research\AppData\Local\HYBRID\toolchain\opencode\node_modules\@opencode\cli\bin\opencode.exe` |
| CLI version | `opencode v2.2.5` (verified `opencode --version`, also `ctx.app.version = 2.2.5` in plugin setup) |
| Node runtime | v24.18.0 |
| Isolated profile | `C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\v225_live` (outside `D:\ft_userdata`; no parent `.opencode/plugins`) |
| Isolated config | `v225_live\config\opencode.jsonc` — model `opencode/hy4-flash-free`, no credentials copied |
| Server command | `opencode serve --port 29001 --log-level debug --print-logs` (started via `serve.ps1`, stdout/stderr redirected) |
| Plugin SDK | `@opencode/plugin` exactly `2.2.5`, installed in the plugin's own `node_modules` (lockfile in `plugin\package-lock.json`) |
| Controlled test id | `AL-V225-LIVE-PHASE1/2/3/4A/4B-20261130` |

Nothing in the active Research config, ADMINCHIK profile, main, AC-11 RC3/RC4,
workers/watchdogs, or STOP files was modified. The isolated config was selected
with `OPENCODE_CONFIG_DIR` only; the server's runtime password was read from its
own stdout and is **redacted** in `server-stdout.log.sanitized`.

## Plugin registration (setup evidence)

`plugin-evidence-Phase1.jsonl` and later phase files show, from a real setup call:

```
hook.registered session.prompt                ok=true
hook.registered session.experimental.idle     ok=true
hook.registered session.model.request         ok=true
hook.registered tool.execute.before           ok=true
hook.registered tool.execute.after            ok=true
hook.registered permission.evaluate           ok=true
event.subscribe.started                      ok=true
plugin.setup.complete registeredHooks=6
storage.set / storage.get / storage.scan      ok=true
```

**Fact established:** `ctx.permission.hook("evaluate")` exists in the v2.2.5 host.
The earlier claim that only observational hooks exist is false for this API.

## Actual hook invocation counts (Phase 3, `plugin-evidence-Phase3.jsonl`)

| Event evidence | Fired |
|---|---|
| `hook.prompt` | 7 |
| `hook.model.request` | 13 (real model request/return) |
| `hook.tool.before` | 5 (`shell` x4, `subagent` x1) |
| `hook.tool.after` | 4 |
| `hook.permission.evaluate` | 4 |
| `permission.denied` | 1 |
| `tool.cancel.attempt` | 1 |
| `tool.input.mutated` | 1 |
| `hook.idle` | 6 |
| `control.interrupt` | 1 |
| `event` (event.subscribe) | 213 |

## A. `ctx.tool.hook("execute.before")`

Observed firing with `tool=shell`, `inputKeys=command`, real `sessionID`/`callID`
hashes. The callback receives a **mutable** `input` object.

- Input mutation: `tool.input.mutated` with `changedCommandField=true`; the
  string `AL_MUTATION_EFFECTIVE` was subsequently present in the session message
  record, so the mutation changed actual tool execution.
- Cancellation: throwing from `execute.before` produced `tool.cancel.attempt`,
  no corresponding `hook.tool.after`, and `session.tool.failed` events.
  The tool call did not execute.
- Controlled denial messaging: see permission hook below. A denial reason
  (`AL_CONTROLLED_DENY`) is visible to the agent in the session message record.

There is no declared `deny`/`effect` field on the tool-hook event itself;
rejection is achieved by throwing, or by the separate permission hook.

## B. `ctx.permission.hook("evaluate")` — enforcement test

`PermissionEvaluation.effect` and `message` are mutable in the v2.2.5 types and
were mutated at runtime:

```
hook.permission.evaluate  action=shell  effectBefore=allow  sourceType=tool
permission.denied         action=shell  effectAfter=deny    message=AL_CONTROLLED_DENY
hook.tool.after           tool=shell    status=error        hasError=true
```

The prohibited shell action did **not** complete successfully. The denial reason
`AL_CONTROLLED_DENY` was present in the session's message record (checked by
boolean marker presence only; no private prompt text was logged).

Controlled side effect / isolation checks:

- After clearing the deny rule, an independent `shell` call completed
  (`hook.tool.after status=completed`).
- Denial was restricted to `action=shell`; the unrelated `subagent` action was
  evaluated as `allow` and completed.

Behavior with a pre-existing explicit deny rule: a configured deny short-circuits
before any approval prompt (`permission.asked` was observed only for `ask`
configurations). Our test used an `allow` baseline and mutated the evaluation
to `deny`; this demonstrates the hook can **introduce** a deny. The exact
interaction when the host config already contains an explicit deny was not
separately instrumented in this run and is listed as a limitation.

## C. `ctx.session.interrupt({ sessionID, resume: false })`

A real child session was created by the `subagent` tool
(`hook.tool.before tool=subagent`, `hook.idle` on child session hash
`h_99b4a3708fbf`, child id `ses_dd3617741ffeU3erWOcFNLHjNF`).

The plugin called `ctx.session.interrupt` with that child id via the deterministic
control channel:

```
control.interrupt target=h_99b4a3708fbf resume=false result=returned
```

Afterwards the **parent** session accepted a new prompt and reached
`hook.idle` (13:22:07Z), so parent execution continued. An unrelated child was
not separately running in this specific test; child-only targeting is proven by
the parent remaining operational after a targeted child interrupt, but full
multi-child parallel isolation is not separately instrumented here.

## D. `ctx.session.hook("experimental.idle")`

- Fires after a normal completed turn: observed six times in Phase 3, including
  after a denied-tool turn (the model reported the denial, then idled).
- Child-finish: a distinct `hook.idle` was observed on the child session hash.
- After interruption: no child idle was recorded after the targeted interrupt;
  this is consistent with the SDK 2.2.5 documentation ("does not run after
  interruption, failure, or control-only work"), but was not a dedicated
  isolation test.
- The SDK types state that `experimental.idle` is **not** a pre-completion veto;
  admitted synthetic input runs in the same execution. It must not be treated
  as a veto and must not create an unbounded synthetic-prompt loop.
- `background` is an array of `shell`/`subagent`/`image` work with owning
  session ids. All observed idle events had `backgroundCount=0` (the child had
  already finished before the parent idled); the richer background case is
  documented by the SDK types rather than demonstrated in this trace.

## E. `ctx.event.subscribe(...)`

Real event types observed (213 events) include:
`session.inbox.enqueued/delivered`, `session.execution.started/succeeded`,
`session.step.started/streamed/ended`, `session.reasoning.*`, `session.text.*`,
`session.tool.input.started/ended`, `session.tool.called/failed/success/progress`,
`session.usage.updated`, `session.renamed`, `session.created`, `shell.created/exited`,
`plugin.updated`, `provider.updated`, `model.updated`, `agent.updated`, etc.

These are sufficient to **observe** tool calls, failures, and session lifecycle
for loop detection. Observation is not cancellation; enforcement uses the
permission and tool hooks described above.

## State persistence and restart

Plugin storage counter across three independent server restarts:

```
Phase 4a: storage.restart_count prior=1 next=2
Phase 4b: storage.restart_count prior=2 next=3
```

State persisted in the host storage layer across process restarts.

## Sanitization

No API keys, OAuth tokens, passwords, provider headers, full prompts, or tool
input values were written to evidence. Sessions and call ids are SHA-256
truncated hashes. Only prompt **length** and tool/input **key names** were logged.
The runtime password was redacted from the copied server logs.

## Limitations

1. The model provider was an already-authorized free model (`opencode/hy4-flash-free`);
   no credentials were copied into the isolated profile. No offline deterministic
   local model was available (no local LLM port was open).
2. Only one server password/auth scheme (`Basic opencode:<password>`) was used;
   no secrets were exposed in chat.
3. Pre-existing explicit-deny short-circuit interaction and multi-child parallel
   isolation were not separately instrumented.
4. `experimental.idle` after interruption/failure is documented by SDK types;
   our trace is consistent but not a dedicated test.
5. This proves runtime capability of v2.2.5; it does not authorize production installation.
