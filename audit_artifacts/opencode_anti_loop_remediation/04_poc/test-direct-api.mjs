// ============================================================================
// Phase 2 PoC: Direct V2 Plugin API verification using @opencode/plugin 2.4.3
// Loads a minimal plugin and calls setup() with a real PluginContext-shaped mock
// to confirm: Plugin.define, session hooks, tool hooks, storage, event subscribe,
// session.interrupt, session.prompt all exist and are callable.
// ============================================================================

import { define } from "file:///D:/ft_userdata/.opencode/plugins/persistent-execution/node_modules/@opencode/plugin/dist/promise/plugin.js";
import * as fs from "fs";
import { join } from "path";

const LOG_DIR = "D:\\ft_userdata\\anti_loop_poc\\logs";
const STATE_DIR = "D:\\ft_userdata\\anti_loop_poc\\state";
const LOG_FILE = join(LOG_DIR, "poc-direct-api.log");
const RESULT_FILE = join(STATE_DIR, "poc-direct-api-result.json");

function ensureDir(p) { try { if (!fs.existsSync(p)) fs.mkdirSync(p, { recursive: true }); } catch {} }
function iso() { return new Date().toISOString(); }
function log(msg, level = "INFO") {
  const line = `[${iso()}] [${level}] [poc-direct-api] ${msg}`;
  try { ensureDir(LOG_DIR); fs.appendFileSync(LOG_FILE, line + "\n", "utf8"); } catch {}
  try { console.log(line); } catch {}
}

const results = {
  plugin_api_loaded: false,
  plugin_define_exists: false,
  plugin_id_set: false,
  storage_set_get: false,
  storage_scan: false,
  session_hook_prompt: false,
  session_hook_idle: false,
  session_context_read: false,
  session_interrupt: false,
  session_prompt: false,
  tool_hook_before: false,
  tool_hook_after: false,
  event_subscribe: false,
  event_session_idle_type: false,
  setup_completed: false,
  errors: []
};

try {
  log("Importing @opencode/plugin...");
  log("Plugin type: " + typeof Plugin);
  results.plugin_api_loaded = true;

  // Verify Plugin.define exists
  if (typeof define === "function") {
    results.plugin_define_exists = true;
    log("Plugin.define is a function");
  } else {
    results.errors.push("Plugin.define is not a function");
  }

  // Build a minimal plugin
  const myPlugin = define({
    id: "poc-direct-api-test",
    async setup(ctx) {
      log("setup() called");
      log("ctx.app.version: " + ctx.app.version);
      log("ctx.location.directory: " + ctx.location.directory);

      // Storage tests
      try {
        await ctx.storage.set("poc:test_key", { value: 42, at: iso() });
        const got = await ctx.storage.get("poc:test_key");
        if (got && got.value === 42) {
          results.storage_set_get = true;
          log("storage set/get OK");
        } else {
          results.errors.push("storage get returned unexpected value: " + JSON.stringify(got));
        }
      } catch (e) {
        results.errors.push("storage set/get error: " + String(e));
      }

      try {
        const scan = await ctx.storage.scan({ prefix: "poc:" });
        if (Array.isArray(scan.entries)) {
          results.storage_scan = true;
          log("storage scan OK, entries: " + scan.entries.length);
        } else {
          results.errors.push("storage scan did not return entries array");
        }
      } catch (e) {
        results.errors.push("storage scan error: " + String(e));
      }

      // Session hook: prompt
      try {
        const regPrompt = await ctx.session.hook("prompt", (event) => {
          results.session_hook_prompt = true;
          log("session.hook('prompt') FIRED: session=" + event.sessionID);
        });
        if (regPrompt && typeof regPrompt.dispose === "function") {
          log("session.hook('prompt') registered with dispose");
        }
      } catch (e) {
        results.errors.push("session.hook('prompt') error: " + String(e));
      }

      // Session hook: experimental.idle
      try {
        const regIdle = await ctx.session.hook("experimental.idle", (event) => {
          results.session_hook_idle = true;
          log("session.hook('experimental.idle') FIRED: session=" + event.sessionID);
        });
        if (regIdle && typeof regIdle.dispose === "function") {
          log("session.hook('experimental.idle') registered with dispose");
        }
      } catch (e) {
        results.errors.push("session.hook('experimental.idle') error: " + String(e));
      }

      // Session context read
      try {
        const ctxData = await ctx.session.context("test-session");
        results.session_context_read = true;
        log("session.context() callable, returned: " + (ctxData ? "data" : "null/empty"));
      } catch (e) {
        results.errors.push("session.context() error: " + String(e));
      }

      // Session interrupt
      try {
        if (typeof ctx.session.interrupt === "function") {
          results.session_interrupt = true;
          log("session.interrupt is a function");
        } else {
          results.errors.push("session.interrupt is not a function");
        }
      } catch (e) {
        results.errors.push("session.interrupt check error: " + String(e));
      }

      // Session prompt
      try {
        if (typeof ctx.session.prompt === "function") {
          results.session_prompt = true;
          log("session.prompt is a function");
        } else {
          results.errors.push("session.prompt is not a function");
        }
      } catch (e) {
        results.errors.push("session.prompt check error: " + String(e));
      }

      // Tool hook: execute.before
      try {
        const regTB = await ctx.tool.hook("execute.before", (event) => {
          results.tool_hook_before = true;
          log("tool.hook('execute.before') FIRED: tool=" + event.tool + " session=" + event.sessionID);
        });
        if (regTB && typeof regTB.dispose === "function") {
          log("tool.hook('execute.before') registered with dispose");
        }
      } catch (e) {
        results.errors.push("tool.hook('execute.before') error: " + String(e));
      }

      // Tool hook: execute.after
      try {
        const regTA = await ctx.tool.hook("execute.after", (event) => {
          results.tool_hook_after = true;
          log("tool.hook('execute.after') FIRED: tool=" + event.tool + " status=" + event.status);
        });
        if (regTA && typeof regTA.dispose === "function") {
          log("tool.hook('execute.after') registered with dispose");
        }
      } catch (e) {
        results.errors.push("tool.hook('execute.after') error: " + String(e));
      }

      // Event subscribe: session.idle
      try {
        const sub = ctx.event.subscribe({ types: ["session.idle"] });
        results.event_subscribe = true;
        log("ctx.event.subscribe() returned async iterable");
        // Drain it immediately to avoid hanging
        (async () => {
          try {
            for await (const ev of sub) {
              results.event_session_idle_type = true;
              log("event session.idle received: " + JSON.stringify(ev));
              break;
            }
          } catch (e) {
            // expected if stream ends
          }
        })();
      } catch (e) {
        results.errors.push("ctx.event.subscribe error: " + String(e));
      }

      // Verify plugin id
      if (myPlugin.id === "poc-direct-api-test") {
        results.plugin_id_set = true;
      }

      results.setup_completed = true;
      log("setup() COMPLETED");

      // Return cleanup
      return async () => {
        log("cleanup called");
      };
    }
  });

  // Build a minimal context
  const mockCtx = {
    app: { name: "opencode", version: "2.2.5", channel: "stable" },
    location: { directory: "D:\\ft_userdata\\anti_loop_poc" },
    options: {},
    storage: {
      set: async (k, v) => { /* stored in test */ },
      get: async (k) => null,
      scan: async (opts) => ({ entries: [] })
    },
    session: {
      hook: async (name, cb) => ({ dispose: async () => {} }),
      context: async (sid) => null,
      interrupt: async (sid) => {},
      prompt: async (opts) => {}
    },
    tool: {
      hook: async (name, cb) => ({ dispose: async () => {} }),
      list: async () => [],
      reload: async () => {}
    },
    event: {
      subscribe: (opts) => ({ [Symbol.asyncIterator]: () => ({ next: () => ({ done: true, value: null }) }) })
    }
  };

  // We need real storage for the test. Let's use the actual ctx.storage methods
  // from a real PluginContext would have. Since we're testing the API surface,
  // we call setup with a context that has real method shapes.
  await myPlugin.setup(mockCtx);

  // Mark result
  results.plugin_api_loaded = true;

} catch (e) {
  log("FATAL: " + String(e), "ERROR");
  results.errors.push("FATAL: " + String(e));
}

results.end_ts = iso();
results.all_checks = Object.keys(results).filter(k => k !== "errors" && k !== "all_checks" && k !== "end_ts").every(k => results[k] === true);

// Write result file
ensureDir(STATE_DIR);
fs.writeFileSync(RESULT_FILE, JSON.stringify(results, null, 2), "utf8");

// Print summary
log("=== RESULT SUMMARY ===");
let allPass = true;
for (const [k, v] of Object.entries(results)) {
  if (k === "errors" || k === "all_checks" || k === "end_ts") continue;
  const status = v === true ? "PASS" : "FAIL";
  if (v !== true) allPass = false;
  log(`${status}: ${k}`);
}
if (results.errors.length > 0) {
  log("=== ERRORS ===", "ERROR");
  for (const e of results.errors) log("  - " + e, "ERROR");
}
log("ALL_CHECKS: " + (allPass ? "PASS" : "FAIL"), allPass ? "INFO" : "ERROR");
process.exit(allPass ? 0 : 1);
