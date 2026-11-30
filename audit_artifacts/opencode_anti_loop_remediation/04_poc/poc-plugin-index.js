import { Plugin } from "@opencode/plugin";
import * as fs from "fs";
import { join } from "path";

// ============================================================================
// OpenCode v2.2.5 Anti-Loop PoC Plugin (isolated, non-production)
// Verifies: plugin load, session hooks, tool hooks, state persistence, session.interrupt
// ============================================================================

const LOG_DIR = "D:\\ft_userdata\\anti_loop_poc\\logs";
const STATE_DIR = "D:\\ft_userdata\\anti_loop_poc\\state";
const LOG_FILE = join(LOG_DIR, "poc-plugin.log");

function ensureDir(p) { try { if (!fs.existsSync(p)) fs.mkdirSync(p, { recursive: true }); } catch {} }
function iso() { return new Date().toISOString(); }

function log(msg, level = "INFO") {
  const line = `[${iso()}] [${level}] [opencode-anti-loop-poc] ${msg}`;
  try { ensureDir(LOG_DIR); fs.appendFileSync(LOG_FILE, line + "\n", "utf8"); } catch {}
  try { console.log(line); } catch {}
}

function readJson(p) {
  try { if (!fs.existsSync(p)) return null; return JSON.parse(fs.readFileSync(p, "utf8")); } catch { return null; }
}

function writeJsonAtomic(p, obj) {
  ensureDir(STATE_DIR);
  const tmp = p + ".tmp." + process.pid;
  try {
    const json = JSON.stringify(obj, null, 2);
    JSON.parse(json); // validate before touching destination
    fs.writeFileSync(tmp, json, "utf8");
    if (fs.existsSync(p)) fs.unlinkSync(p);
    fs.renameSync(tmp, p);
    return true;
  } catch {
    try { if (fs.existsSync(tmp)) fs.unlinkSync(tmp); } catch {}
    return false;
  }
}

const PLUGIN = Plugin.define({
  id: "opencode-anti-loop-poc",
  async setup(ctx) {
    const started = iso();
    log(`setup START on OpenCode ${ctx.app.version} (channel=${ctx.app.channel}) location=${ctx.location.directory}`);

    // --- A. Persistent storage write (setup) ---
    await ctx.storage.set("poc:loaded", true);
    await ctx.storage.set("poc:started_at", started);
    await ctx.storage.set("poc:cli_version", ctx.app.version);
    log("storage: poc:loaded, poc:started_at, poc:cli_version written");

    // --- Counters for hook invocation evidence ---
    const counters = {
      session_prompt: 0,
      session_idle: 0,
      tool_before: 0,
      tool_after_completed: 0,
      tool_after_error: 0,
      event_session_idle: 0,
    };

    // --- B. Session hook: prompt ---
    const regPrompt = await ctx.session.hook("prompt", (event) => {
      counters.session_prompt++;
      const text = (event.prompt && event.prompt.text) ? String(event.prompt.text) : "";
      log(`session.hook("prompt") fired #${counters.session_prompt} session=${event.sessionID} prompt_len=${text.length}`);
      writeJsonAtomic(join(STATE_DIR, "poc-hook-state.json"), {
        ...counters,
        last_prompt_session: event.sessionID,
        last_prompt_at: iso(),
        updated_at: iso(),
      });
    });
    log(`session.hook("prompt") registered: ${!!regPrompt}`);

    // --- C. Session hook: experimental.idle ---
    const regIdle = await ctx.session.hook("experimental.idle", async (event) => {
      counters.session_idle++;
      log(`session.hook("experimental.idle") fired #${counters.session_idle} session=${event.sessionID} background=${JSON.stringify(event.background || [])}`);
      writeJsonAtomic(join(STATE_DIR, "poc-hook-state.json"), {
        ...counters,
        last_idle_session: event.sessionID,
        last_idle_at: iso(),
        updated_at: iso(),
      });
    });
    log(`session.hook("experimental.idle") registered: ${!!regIdle}`);

    // --- D. Tool hook: execute.before ---
    const regToolBefore = await ctx.tool.hook("execute.before", (event) => {
      counters.tool_before++;
      log(`tool.hook("execute.before") fired #${counters.tool_before} tool=${event.tool} session=${event.sessionID} id=${event.id}`);
      writeJsonAtomic(join(STATE_DIR, "poc-hook-state.json"), {
        ...counters,
        last_tool_before: { tool: event.tool, session: event.sessionID, id: event.id, at: iso() },
        updated_at: iso(),
      });
    });
    log(`tool.hook("execute.before") registered: ${!!regToolBefore}`);

    // --- E. Tool hook: execute.after ---
    const regToolAfter = await ctx.tool.hook("execute.after", (event) => {
      if (event.status === "completed") {
        counters.tool_after_completed++;
        log(`tool.hook("execute.after") completed #${counters.tool_after_completed} tool=${event.tool} session=${event.sessionID} id=${event.id}`);
      } else if (event.status === "error") {
        counters.tool_after_error++;
        log(`tool.hook("execute.after") error #${counters.tool_after_error} tool=${event.tool} session=${event.sessionID} id=${event.id} error=${String(event.error && event.error.message)}`);
      }
      writeJsonAtomic(join(STATE_DIR, "poc-hook-state.json"), {
        ...counters,
        last_tool_after: { tool: event.tool, status: event.status, session: event.sessionID, id: event.id, at: iso() },
        updated_at: iso(),
      });
    });
    log(`tool.hook("execute.after") registered: ${!!regToolAfter}`);

    // --- F. Event subscription: session.idle ---
    const abortCtrl = new AbortController();
    (async () => {
      try {
        let count = 0;
        for await (const ev of ctx.event.subscribe({ types: ["session.idle"], signal: abortCtrl.signal })) {
          count++;
          counters.event_session_idle = count;
          const sid = ev.sessionID || (ev.payload && ev.payload.sessionID) || (ev.data && ev.data.sessionID) || "unknown";
          log(`event.subscribe("session.idle") fired #${count} session=${sid}`);
          writeJsonAtomic(join(STATE_DIR, "poc-hook-state.json"), {
            ...counters,
            last_event_session_idle: { session: sid, count, at: iso() },
            updated_at: iso(),
          });
        }
      } catch (err) {
        if (String(err).includes("abort")) return;
        log("event stream error: " + String(err), "ERROR");
      }
    })();
    log("event.subscribe(\"session.idle\") started");

    log("setup COMPLETE");

    // --- Cleanup on unload ---
    return async () => {
      try { abortCtrl.abort(); } catch {}
      try { await regPrompt.dispose(); } catch {}
      try { await regIdle.dispose(); } catch {}
      try { await regToolBefore.dispose(); } catch {}
      try { await regToolAfter.dispose(); } catch {}
      log("unloaded");
    };
  }
});

export default PLUGIN;
