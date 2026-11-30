# @opencode/plugin 2.2.5 vs 2.4.3 — Anti-Loop API comparison

**Scope:** read-only type + adapter-implementation audit. No servers started, no runtime experiments, no config/production changes, no commits. Statements below describe what the shipped declarations and adapter source contain, **not verified runtime behavior** of any running CLI.

**Date:** 2026-11-30

## 1. Provenance of the audited copies

| Version | Audited package root | Evidence of pin |
|---|---|---|
| 2.2.5 | `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin` | `D:\ft_userdata\anti_loop_poc\v225_pinned\package-lock.json`: `"node_modules/@opencode/plugin": { "version": "2.2.5", "resolved": "https://registry.npmjs.org/@opencode/plugin/-/plugin-2.2.5.tgz", "integrity": "sha512-DHtmC55UM5NbtZwyayLxI/ygTMt3n+6xXYYBkOdNxmZ+rLcIbpjmeJvySqdxFmT3K7Pk/2pHsuocxhquu6sysA==" }` |
| 2.4.3 | `D:\ft_userdata\.opencode\plugins\persistent-execution\node_modules\@opencode\plugin` | `package.json` reports `2.4.3` |

Note on paths in the task statement: the pinned 2.2.5 copy is **not** under `C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\v225_pinned`; it is at `D:\ft_userdata\anti_loop_poc\v225_pinned`. There is also a separate 2.2.5 copy used for live diagnostics at `C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\v225_live\plugins\opencode-anti-loop-diag\node_modules\@opencode\plugin`. The audit uses the package-lock-pinned copy. This report is written to the task-specified output path (parent directory created by the write).

Both packages expose the same entry points: `.` → `dist/promise/index.{js,d.ts}`, `./effect` → `dist/effect/index.{js,d.ts}`, plus `./host`, `./runtime`, `./tui`, `./gui`, `./*`.

## 2. Capability matrix (both versions)

All paths below are relative to each package root.

| Capability | 2.2.5 | 2.4.3 | Loop-enforcement relevance |
|---|---|---|---|
| `ctx.permission.hook("evaluate")` | yes | yes (identical) | deny tool calls / actions |
| mutable `effect` + `message` on evaluation | yes | yes (identical) | primary deny channel |
| `ctx.permission.assert()` | yes | yes (identical) | evaluate rules programmatically |
| `ctx.tool.hook("execute.before")` | yes | yes | reject a single tool call; rewrite `input` |
| `ctx.tool.hook("execute.after")` | yes | yes | rewrite `result`/`error` only; no deny |
| `ctx.tool.transform()` add/update/remove | yes | yes | remove/neuter tools |
| `ctx.session.hook("prompt")` | yes | yes (identical) | rewrite prompt / delivery |
| `ctx.session.hook("experimental.idle")` | yes | yes (identical doc) | idle-based loop detector |
| `ctx.session.interrupt()` | yes | yes | programmatic stop |
| `ctx.event.subscribe()` | yes | yes | observe tool/session events |
| `ctx.storage` get/set/remove/scan | yes | yes (identical) | persist loop counters/state |

## 3. Exact quoted evidence

### 3.1 Hook callback return type — `dist/promise/registration.d.ts` (identical in both)

```
8: export type Hooks<Spec> = <Name extends keyof Spec>(name: Name, callback: (input: Spec[Name]) => Promise<void> | void) => Promise<Registration>;
9: export type ModelHooks<Spec> = <Name extends keyof Spec>(name: Name, callback: (input: Spec[Name]) => Promise<void> | void, options?: Spec[Name] extends {
10:    readonly model: unknown;
11:} ? ModelHookOptions : never) => Promise<Registration>;
12: export type Transform<Input> = (callback: (input: Input) => void) => Promise<Registration>;
```

`dist/promise/plugin.d.ts` (both): `setup: (context: Context) => Promise<Cleanup | void> | Cleanup | void`; `Cleanup = () => Promise<void> | void`.

Underlying Effect layer — `dist/effect/registration.d.ts` (identical in both):

```
9: export type Hooks<Spec, Failures extends Record<keyof Spec, unknown> = Record<keyof Spec, never>> = <Name extends keyof Spec>(name: Name, callback: (input: Spec[Name]) => Effect.Effect<void, Failures[Name]>) => Effect.Effect<Registration, never, Scope.Scope>;
13: export type Transform<Input> = (callback: (input: Input) => void) => Effect.Effect<Registration, never, Scope.Scope>;
```

So: **void return in the promise API** and `Effect<void, Failures[Name]>` in the Effect API, with the default failure type `never`. No hook callback can *return* a decision. Enforcement is via mutation of non-`readonly` event fields, or via throwing/failing.

### 3.2 Permission — `dist/promise/permission.d.ts` (byte-identical in 2.2.5 and 2.4.3)

```
7: export interface PermissionEvaluation {
8:     readonly sessionID: Session.ID;
9:     readonly agent?: Agent.ID;
10:    readonly action: string;
11:    readonly resources: ReadonlyArray<string>;
12:    readonly metadata?: Record<string, unknown>;
13:    readonly source?: Permission.Source;
14:    effect: Permission.Effect;
15:    message?: string;
16: }
17: export interface PermissionHooks {
18:     readonly evaluate: PermissionEvaluation;
19: }
20: export type PermissionDomain = Pick<PermissionApi, "list" | "get" | "reply"> & {
21:     readonly hook: Hooks<PermissionHooks>;
22-27: /** ... A deny rule or a rejection with feedback rejects with a `Tool.Error` ... */
28:     readonly assert: (input: typeof AssertInput.Encoded) => Promise<void>;
29: };
```

`dist/permission.d.ts` (the `AssertInput` schema) is also byte-identical. `Permission.Effect` is defined in `@opencode/schema/dist/permission.d.ts`:

```
288: export declare const Effect: Schema.Literals<readonly ["allow", "deny", "ask"]>;
289: export type Effect = typeof Effect.Type;
```

Effect-layer `dist/effect/permission.d.ts` is identical too; `assert` there is `Effect.Effect<void, Tool.Error>`, and `hook` uses the default `never` failure channel.

Adapter implementation — 2.2.5 `dist/promise/adapter.js:337`:

```js
hook: (name, callback) => register(host.permission.hook(name, (event) => Effect.promise(() => Promise.resolve(callback(event))))),
```

2.4.3 `dist/promise/adapter.js:386` is the same expression. The callback receives the same event object, so writes to `event.effect` and `event.message` are visible to the host hook; a thrown error becomes an Effect failure (untyped in the promise API).

### 3.3 Tools — `dist/promise/tool.d.ts`

2.2.5:

```
16: export interface ToolEditor {
17:     list(): readonly (Info & { readonly id: string })[];
20:     get(id: string): (Info & { readonly id: string }) | undefined;
23:     namespace(namespace: Tool.Namespace): void;
24:     add<Input extends Tool.ValueSchema<any>, Output extends Tool.ValueSchema<any> | undefined>(tool: Info<Input, Output>): void;
25:     /** Updates an existing tool; missing IDs are ignored. */
26:     update(id: string, update: (tool: Types.Mutable<Info>) => void): void;
27:     remove(id: string): void;
28: }
29: interface ToolHooks {
30:     readonly "execute.before": {
31:         tool: string;
32:         readonly sessionID: Session.ID;
33:         readonly agent: Agent.ID;
34:         readonly messageID: SessionMessage.ID;
35:         readonly id: Tool.CallID;
36:         input: unknown;
37:     };
38:     readonly "execute.after": {
39:         readonly tool: string;
... 44:         readonly input: unknown;
45:     } & ({ readonly status: "completed"; result: Tool.Result; }
49:        | { readonly status: "error"; error: Tool.Error; });
52: }
53: export interface ToolDomain {
54:     readonly transform: Transform<ToolEditor>;
55:     readonly reload: () => Promise<void>;
57:     readonly list: () => Promise<readonly (Info & { readonly id: string })[]>;
60:     readonly hook: Hooks<ToolHooks>;
61: }
```

2.4.3 keeps all of the above and adds `readonly info?: Info` and `readonly codemode: boolean` to both hook event shapes (lines 23-24 and 48-49). It also changes `ToolContext` from `Omit<Tool.Context, "progress">` to `Omit<Tool.Context, "progress" | "cancel">` and documents cooperative stop on `signal`; `Info`/`ToolEditor.add` gain `CMInput`/`CMOutput` generics for code mode. `ToolDomain.transform/hook/list/reload` are unchanged.

Effect layer — `dist/effect/tool.d.ts` **identical in both**:

```
44: export interface ToolFailures extends Record<keyof ToolHooks, unknown> {
45:     readonly "execute.before": Tool.Error;
46:     readonly "execute.after": never;
47: }
55:     readonly hook: Hooks<ToolHooks, ToolFailures>;
```

So the Effect API *typed-fails* `execute.before` with `Tool.Error`, but explicitly forbids failures in `execute.after`.

Adapter implementation — 2.2.5 `dist/promise/adapter.js:489-496`:

```js
const toolError = (error) => error instanceof Tool.Error ? error
    : new Tool.Error({ message: error instanceof Error ? error.message : String(error), error });
// Only execute.before may reject a call; a rejection fails that call alone, like an Effect hook.
const toolHook = {
    "execute.before": (run) => Effect.tryPromise({ try: run, catch: toolError }),
    "execute.after": (run) => Effect.promise(run),
};
```

2.4.3 uses `adaptToolHook` (`adapter.js:188-215`) with the same rule but clones the event into `adapted` (wrapping `info.execute`) and copies back only `tool`/`input` for `execute.before` and `result`/`error` for `execute.after`:

```js
188: // Only execute.before may reject a call; a rejection fails that call alone, like an Effect hook.
190: "execute.before": (callback) => (event) => {
191:     const adapted = { ...event, info: event.info && { ...event.info, execute: promiseExecutor(event.info.execute) } };
195:     return Effect.tryPromise({
196:         try: () => Promise.resolve(callback(adapted)).then(() => { event.tool = adapted.tool; event.input = adapted.input; }),
200:         catch: toolError,
201:     });
202: },
203: "execute.after": (callback) => (event) => { ... event.result = adapted.result; event.error = adapted.error; ... }
```

Net effect: in **both** versions a throw/rejection in `execute.before` becomes a `Tool.Error` that fails that call; `execute.after` has no Tool.Error conversion and cannot deny.

### 3.4 Sessions — `dist/promise/session.d.ts`

2.2.5:

```
171: export interface SessionHooks {
172:     readonly prompt: SessionPrompt;
173:     readonly context: SessionContext;
174:     readonly compaction: SessionCompaction;
175:     readonly generate: SessionGenerate;
176:     readonly title: SessionTitle;
177:     readonly "model.request": SessionModelRequest;
178:     readonly "http.request": SessionHttpRequest;
179:     readonly "http.response": SessionHttpResponse;
180:     readonly "experimental.ws.handshake": SessionWebSocketHandshake;
181:     readonly "experimental.ws.send": SessionWebSocketSend;
182:     readonly "experimental.ws.receive": SessionWebSocketReceive;
183:     readonly retry: SessionRetry;
184:     readonly "experimental.idle": SessionIdle;
185: }
186: export type SessionDomain = Pick<SessionApi, "list" | ... | "prompt" | ... | "synthetic" | "interrupt" | "update" | "move" | "context"> & Pick<ExperimentalSessionApi, "wait" | "instructions"> & {
187:     readonly hook: ModelHooks<SessionHooks>;
188: };
```

`SessionPrompt` (identical in both) has mutable `prompt: Types.DeepMutable<PromptInput.Prompt>`, mutable `metadata?`, mutable `delivery: SessionInbox.Delivery`, with `sessionID`/`messageID` readonly. `SessionInbox.Delivery = "steer" | "queue"` — a prompt hook can rewrite content/delivery mode but has no typed "drop" flag.

`SessionIdle` semantics — **identical text in both versions**, `session.d.ts:155-166` (2.2.5) / `180-190` (2.4.3):

```
Runs when a Session finishes model work and has no pending input, just before it goes idle.
It does not run after interruption, failure, or control-only work such as a manual compaction.
Input admitted by the hook, such as a synthetic message, runs in the same execution instead
of the Session going idle.
```

`SessionDomain` includes `"interrupt"` in **both**. Promise signature from `@opencode/client/dist/promise/client.d.ts:249`: `interrupt: (input: SessionInterruptInput, requestOptions?: OpenCode.RequestOptions) => Promise<SessionInterruptResponse>`; `@opencode/client/dist/promise/generated/types.d.ts:4344` defines `SessionInterruptInput = { readonly sessionID: string; readonly resume?: boolean | undefined; }` and `:165` `SessionInterruptResponse = { interrupted: boolean }`.

Adapter: 2.2.5 `adapter.js:453` session hook, `:465` `interrupt: adaptApiMethod(SessionEndpoints["session.interrupt"], host.session.interrupt)`. 2.4.3: `:529` session hook, `:515` interrupt. Both forward the same event reference to promise callbacks.

### 3.5 Events and storage

`dist/promise/event.d.ts` — 2.2.5:

```
3: type EventType = Exclude<OpenCodeEvent["type"], "server.connected">;
5:     readonly subscribe: <Type extends EventType = EventType>(options?: SubscribeOptions<Type>) => AsyncIterable<SelectedEvent<OpenCodeEvent, Type>>;
```

2.4.3 line 3 additionally excludes `` `experimental.space.${string}` ``; `subscribe` is otherwise identical. This is a type narrowing, not a new capability.

`dist/promise/storage.d.ts` — byte-identical in both:

```
4:     readonly get: (key: string) => Promise<Schema.Json | undefined>;
5:     readonly set: (key: string, value: Schema.Json) => Promise<void>;
6:     readonly remove: (key: string) => Promise<void>;
7:     readonly scan: (options: StorageScanOptions) => Promise<StorageScanResult>;
```

## 4. Exact differences 2.2.5 → 2.4.3 (relevant vs not)

**No difference in loop-enforcement surfaces:** permission hooks/schema, registration/Hooks/Transform, storage, session `prompt`/`experimental.idle`/`interrupt`, tool `execute.before`/`execute.after`/`transform`, `ToolFailures`, and the adapter's throw→`Tool.Error` rule are all present in 2.2.5.

**Additions/narrowings in 2.4.3 (not required for loop enforcement):**

1. `dist/promise/plugin.d.ts` Context: `experimental.generate` becomes `Omit<ExperimentalGenerateApi, "video">` (doc: "Video jobs are server-only for now."); new `experimental.automation: Pick<OpenCodeClient["experimental"]["automation"], "create" | "list" | "delete">`.
2. `dist/promise/session.d.ts`: new `SessionRequestMessage` type; `SessionRequest.messages: Array<SessionRequestMessage>` (2.2.5: `Array<Message>`); new `SessionModelResolve` interface + `"experimental.model.resolve"` hook; new `fork` hook `{ readonly sessionID: Session.ID }`; `SessionIdleBackground` gains `codemode` (`jobID`) and `video` (`path`) kinds.
3. `dist/promise/tool.d.ts`: hook events gain `readonly info?: Info` and `readonly codemode: boolean`; `ToolContext` omits `cancel` and documents cooperative stop; `Info`/`add` gain `CMInput`/`CMOutput` generics. Adapter uses the copy-back `adapted` pattern instead of passing the raw event.
4. `dist/promise/event.d.ts`: excludes `experimental.space.*` from `EventType`.
5. `dist/promise/adapter.js`: `adaptApiMethod` gains an aborted-signal short-circuit (2.4.3 lines 219-221); robustness change, not a new enforcement capability.

## 5. What the types permit vs what they do not

**Permit:**
- Mutating `PermissionEvaluation.effect` (`"allow" | "deny" | "ask"`) and `message` in an `evaluate` hook — in both versions.
- Mutating `input` and (2.2.5) `tool` in `execute.before`; throwing there to fail only that call — in both versions.
- Mutating `result` / `error` in `execute.after`; rewriting prompt content/delivery in a `prompt` hook — in both versions.
- `ctx.tool.transform()` → `remove(id)` / `update(id, ...)` to remove or neutralize tools — in both versions.
- `ctx.session.interrupt({ sessionID, resume? })` — in both versions.
- `ctx.storage` persistence and `ctx.event.subscribe()` monitoring — in both versions.
- In the Effect API: explicitly typed `Tool.Error` failure from `execute.before` (`ToolFailures`) — in both versions.

**Do not permit:**
- Returning a deny/allow verdict from any hook callback: the promise return type is `Promise<void> | void`; Effect is `Effect<void, Failures[Name]>`, default `never`.
- Typed failure from `execute.after`: `ToolFailures["execute.after"] = never`, and the promise adapter's `execute.after` path is `Effect.promise(run)` with no `Tool.Error` conversion. Denial belongs in `execute.before` (or in the permission evaluate hook / `session.interrupt`).
- Mutating `readonly` fields: all IDs (`sessionID`, `messageID`, `agent`, `call id`), `PermissionEvaluation.action/resources/metadata/source`, `execute.after.tool` and `.input`, and idle `background` are readonly.
- A typed "drop prompt" signal from `prompt` (only content and `steer`/`queue` delivery are mutable).

## 6. Verdict

**Can 2.2.5 support permission-deny enforcement?** YES at the SDK type/implementation level. `ctx.permission.hook("evaluate", cb)` exists with an identical signature to 2.4.3, and `PermissionEvaluation.effect` is a mutable `"allow" | "deny" | "ask"` with mutable `message`. The 2.2.5 promise adapter forwards the same event object to the callback, so mutation is the supported enforcement channel; throwing is also propagated as a hook failure.

**Can 2.2.5 support tool-cancel?** YES at the SDK type/implementation level. `ctx.tool.hook("execute.before", cb)` exists with mutable `input`; the 2.2.5 adapter converts a thrown/rejected callback into `Tool.Error` that fails that single call ("Only execute.before may reject a call"). Additionally `ctx.tool.transform()` supports `remove`/`update`, and `ctx.session.interrupt()` is exposed. `execute.after` can only rewrite `result`/`error`, not deny.

**Bottom line:** no Anti-Loop capability that matters for loop enforcement is gated behind 2.4.3. The 2.4.3-only additions are code-mode metadata (`info`, `codemode`), automation, model resolution/fork hooks, extra idle background kinds, an event-type narrowing, and a cancellation short-circuit in API calls. An Anti-Loop plugin can be written against the pinned 2.2.5 SDK using the same enforcement primitives as 2.4.3.

**Limit of this audit:** whether the installed v2.2.5 CLI host actually dispatches and honors these hooks at runtime is not established here; this report asserts only the contents of the declared types and the shipped adapter code. Earlier project notes record a runtime PoC performed with the 2.4.3 SDK; that fact is not itself a 2.2.5 runtime claim.

## 7. Evidence file index (absolute)

2.2.5 (pinned):
- `D:\ft_userdata\anti_loop_poc\v225_pinned\package-lock.json`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\promise\plugin.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\promise\permission.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\permission.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\promise\session.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\promise\tool.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\promise\registration.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\promise\event.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\promise\storage.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\effect\{permission,registration,tool,session}.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\plugin\dist\promise\adapter.js`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\schema\dist\permission.d.ts`
- `D:\ft_userdata\anti_loop_poc\v225_pinned\node_modules\@opencode\client\dist\promise\client.d.ts`, `...\promise\generated\types.d.ts`

2.4.3: same relative paths under `D:\ft_userdata\.opencode\plugins\persistent-execution\node_modules\@opencode\plugin\dist\...`
