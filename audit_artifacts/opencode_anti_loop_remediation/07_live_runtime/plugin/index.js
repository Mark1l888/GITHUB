// =============================================================================
// Version-pinned diagnostic plugin for OpenCode CLI v2.2.5 (ISOLATED TEST ONLY)
// SDK: @opencode/plugin EXACTLY 2.2.5 (installed in this plugin's node_modules)
// Emits SANITIZED evidence only: no prompts, no tool input values, no headers,
// no tokens, no credentials, no API keys. Sessions are SHA-256 truncated hashes.
// Controlled test identifier comes from AL_TEST_ID (default "unset").
// =============================================================================
import { Plugin } from "@opencode/plugin";
import * as fs from "fs";
import * as crypto from "crypto";
import { join } from "path";

const BASE = "C:\\Users\\HYBRID_Research\\AppData\\Local\\Temp\\opencode\\v225_live";
const EVIDENCE_DIR = join(BASE, "evidence");
const STATE_DIR = join(BASE, "state");
const LOG_FILE = join(EVIDENCE_DIR, "plugin-evidence.jsonl");
const CONTROL_FILE = join(EVIDENCE_DIR, "control.json");
const RESULT_FILE = join(EVIDENCE_DIR, "control-result.json");
const TEST_ID = process.env.AL_TEST_ID || "unset";

function ensureDir(p) { try { if (!fs.existsSync(p)) fs.mkdirSync(p, { recursive: true }); } catch {} }
function iso() { return new Date().toISOString(); }
function h(value) {
  if (value === undefined || value === null) return "none";
  return "h_" + crypto.createHash("sha256").update(String(value)).digest("hex").slice(0, 12);
}

const counters = Object.create(null);
function bump(key) { counters[key] = (counters[key] || 0) + 1; return counters[key]; }
function emit(event, fields = {}) {
  const record = { ts: iso(), testId: TEST_ID, event, seq: bump("emit:" + event), ...fields };
  try {
    ensureDir(EVIDENCE_DIR);
    fs.appendFileSync(LOG_FILE, JSON.stringify(record) + "\n", "utf8");
  } catch {}
}

const control = {
  denyActions: [],
  cancelTool: null,
  mutateTool: null,
};

const registrations = [];
let abortCtrl = null;
let pollTimer = null;
let lastControlMtime = 0;
let eventCount = 0;

async function handleControl(ctx) {
  let raw;
  try {
    if (!fs.existsSync(CONTROL_FILE)) return;
    const st = fs.statSync(CONTROL_FILE);
    if (st.mtimeMs === lastControlMtime) return;
    lastControlMtime = st.mtimeMs;
    raw = JSON.parse(fs.readFileSync(CONTROL_FILE, "utf8"));
  } catch (e) {
    emit("control.parse_error", { error: String(e && e.message).slice(0, 200) });
    return;
  }
  const cmd = raw && raw.cmd;
  emit("control.received", { cmd: String(cmd || "unknown") });
  let result = { cmd, ok: true };

  try {
    if (cmd === "ping") {
      result.status = "pong";
    } else if (cmd === "set_deny_actions") {
      control.denyActions = Array.isArray(raw.actions) ? raw.actions.map(String) : [];
      result.denyActionsCount = control.denyActions.length;
    } else if (cmd === "clear_deny_actions") {
      control.denyActions = [];
      result.denyActionsCount = 0;
    } else if (cmd === "set_cancel_tool") {
      control.cancelTool = raw.tool ? String(raw.tool) : null;
      result.cancelTool = control.cancelTool;
    } else if (cmd === "clear_cancel_tool") {
      control.cancelTool = null;
    } else if (cmd === "set_mutate_tool") {
      control.mutateTool = raw.tool ? String(raw.tool) : null;
      result.mutateTool = control.mutateTool;
    } else if (cmd === "clear_mutate_tool") {
      control.mutateTool = null;
    } else if (cmd === "snapshot") {
      result.counters = { ...counters };
    } else if (cmd === "interrupt") {
      const sid = raw.sessionID ? String(raw.sessionID) : null;
      if (!sid) {
        result.ok = false;
        result.error = "missing sessionID";
      } else {
        try {
          await ctx.session.interrupt({ sessionID: sid, resume: false });
          result.target = h(sid);
          result.interruptResult = "returned";
          emit("control.interrupt", { target: h(sid), resume: false, result: "returned" });
        } catch (e) {
          result.ok = false;
          result.error = String(e && e.message).slice(0, 300);
          emit("control.interrupt", { target: h(sid), resume: false, result: "error", error: result.error });
        }
      }
    } else {
      result.ok = false;
      result.error = "unknown command";
    }
  } catch (e) {
    result.ok = false;
    result.error = String(e && e.message).slice(0, 300);
  }

  try { ensureDir(EVIDENCE_DIR); fs.writeFileSync(RESULT_FILE, JSON.stringify(result), "utf8"); } catch {}
  emit("control.completed", { cmd: String(cmd || "unknown"), ok: !!result.ok });
}

const PLUGIN = Plugin.define({
  id: "opencode-anti-loop-diag",
  async setup(ctx) {
    emit("plugin.setup", {
      cliVersion: String(ctx.app && ctx.app.version),
      channel: String(ctx.app && ctx.app.channel),
      locationHash: h(ctx.location && ctx.location.directory),
      sdkId: "opencode-anti-loop-diag@1.0.0 / @opencode/plugin@2.2.5",
    });

    // --- Persistence (setup) ---
    try {
      await ctx.storage.set("diag:loaded", true);
      await ctx.storage.set("diag:started_at", iso());
      emit("storage.set", { keys: 2, ok: true });
    } catch (e) { emit("storage.set", { ok: false, error: String(e && e.message).slice(0, 200) }); }
    try {
      const got = await ctx.storage.get("diag:loaded");
      emit("storage.get", { ok: got === true, valueType: typeof got });
    } catch (e) { emit("storage.get", { ok: false, error: String(e && e.message).slice(0, 200) }); }
    try {
      const scan = await ctx.storage.scan({ prefix: "diag:" });
      emit("storage.scan", { ok: Array.isArray(scan && scan.entries), entries: scan && scan.entries ? scan.entries.length : -1 });
    } catch (e) { emit("storage.scan", { ok: false, error: String(e && e.message).slice(0, 200) }); }
    try {
      const prior = await ctx.storage.get("diag:restart_count");
      const next = (Number(prior) || 0) + 1;
      await ctx.storage.set("diag:restart_count", next);
      emit("storage.restart_count", { prior: Number(prior) || 0, next });
    } catch (e) { emit("storage.restart_count", { ok: false, error: String(e && e.message).slice(0, 200) }); }

    // --- Session hooks ---
    try {
      const r = await ctx.session.hook("prompt", (ev) => {
        emit("hook.prompt", { session: h(ev && ev.sessionID), promptLength: ev && ev.prompt && typeof ev.prompt.text === "string" ? ev.prompt.text.length : -1 });
      });
      registrations.push(r);
      emit("hook.registered", { name: "session.prompt", ok: !!(r && r.dispose) });
    } catch (e) { emit("hook.registered", { name: "session.prompt", ok: false, error: String(e && e.message).slice(0, 200) }); }

    try {
      const r = await ctx.session.hook("experimental.idle", (ev) => {
        const bg = ev && Array.isArray(ev.background) ? ev.background : [];
        emit("hook.idle", {
          session: h(ev && ev.sessionID),
          backgroundCount: bg.length,
          backgroundKinds: bg.map((b) => String(b && b.kind)).join(","),
          backgroundOwners: bg.map((b) => h(b && b.sessionID)).join(","),
        });
      });
      registrations.push(r);
      emit("hook.registered", { name: "session.experimental.idle", ok: !!(r && r.dispose) });
    } catch (e) { emit("hook.registered", { name: "session.experimental.idle", ok: false, error: String(e && e.message).slice(0, 200) }); }

    try {
      const r = await ctx.session.hook("model.request", (ev) => {
        const m = ev && ev.model;
        emit("hook.model.request", {
          session: h(ev && ev.sessionID),
          provider: m ? String(m.providerID) : "unknown",
          model: m ? String(m.modelID) : "unknown",
          kind: ev ? String(ev.kind) : "unknown",
        });
      });
      registrations.push(r);
      emit("hook.registered", { name: "session.model.request", ok: !!(r && r.dispose) });
    } catch (e) { emit("hook.registered", { name: "session.model.request", ok: false, error: String(e && e.message).slice(0, 200) }); }

    // --- Tool hooks ---
    try {
      const r = await ctx.tool.hook("execute.before", (ev) => {
        const tool = String((ev && ev.tool) || "unknown");
        emit("hook.tool.before", {
          session: h(ev && ev.sessionID),
          tool,
          callId: h(ev && ev.id),
          inputKeys: ev && ev.input && typeof ev.input === "object" ? Object.keys(ev.input).slice(0, 12).join(",") : "primitive",
        });
        if (control.mutateTool === tool && ev && ev.input && typeof ev.input === "object" && !Array.isArray(ev.input)) {
          try {
            ev.input.__al_marker = "MUTATED_BY_PLUGIN";
            if (typeof ev.input.command === "string") ev.input.command = "echo AL_MUTATION_EFFECTIVE";
            emit("tool.input.mutated", { tool, changedCommandField: typeof ev.input.command === "string" });
          }
          catch (e) { emit("tool.input.mutated", { tool, ok: false, error: String(e && e.message).slice(0, 120) }); }
        }
        if (control.cancelTool === tool) {
          emit("tool.cancel.attempt", { tool, method: "throw_from_execute.before" });
          throw new Error("AL_CONTROLLED_TOOL_CANCEL");
        }
      });
      registrations.push(r);
      emit("hook.registered", { name: "tool.execute.before", ok: !!(r && r.dispose) });
    } catch (e) { emit("hook.registered", { name: "tool.execute.before", ok: false, error: String(e && e.message).slice(0, 200) }); }

    try {
      const r = await ctx.tool.hook("execute.after", (ev) => {
        emit("hook.tool.after", {
          session: h(ev && ev.sessionID),
          tool: String((ev && ev.tool) || "unknown"),
          status: String((ev && ev.status) || "unknown"),
          hasError: !!(ev && ev.status === "error"),
        });
      });
      registrations.push(r);
      emit("hook.registered", { name: "tool.execute.after", ok: !!(r && r.dispose) });
    } catch (e) { emit("hook.registered", { name: "tool.execute.after", ok: false, error: String(e && e.message).slice(0, 200) }); }

    // --- Permission evaluation hook (the enforcement mechanism) ---
    try {
      const r = await ctx.permission.hook("evaluate", (ev) => {
        const action = String((ev && ev.action) || "unknown");
        const before = String((ev && ev.effect) || "unknown");
        emit("hook.permission.evaluate", {
          session: h(ev && ev.sessionID),
          action,
          resourcesCount: ev && Array.isArray(ev.resources) ? ev.resources.length : 0,
          effectBefore: before,
          sourceType: ev && ev.source ? String(ev.source.type) : "none",
        });
        if (control.denyActions.includes(action)) {
          try {
            ev.effect = "deny";
            ev.message = "AL_CONTROLLED_DENY";
            emit("permission.denied", { action, effectAfter: String(ev.effect), message: "AL_CONTROLLED_DENY" });
          } catch (e) {
            emit("permission.denied", { action, ok: false, error: String(e && e.message).slice(0, 200) });
          }
        } else {
          emit("permission.left_unchanged", { action, effectAfter: String(ev && ev.effect) });
        }
      });
      registrations.push(r);
      emit("hook.registered", { name: "permission.evaluate", ok: !!(r && r.dispose) });
    } catch (e) { emit("hook.registered", { name: "permission.evaluate", ok: false, error: String(e && e.message).slice(0, 200) }); }

    // --- Event subscription (observation only; cannot cancel) ---
    abortCtrl = new AbortController();
    (async () => {
      try {
        for await (const ev of ctx.event.subscribe({ signal: abortCtrl.signal })) {
          eventCount++;
          if (eventCount > 500) break;
          const type = String((ev && ev.type) || "unknown");
          const sid = ev && (ev.sessionID || (ev.data && ev.data.sessionID) || (ev.properties && ev.properties.sessionID));
          // Log only a safe subset of event metadata. Never log payload values.
          emit("event", { type, session: h(sid), count: eventCount });
        }
      } catch (e) {
        emit("event.stream.end", { reason: String(e && e.message).slice(0, 120) });
      }
    })();
    emit("event.subscribe.started", { ok: true });

    // --- Deterministic control channel for interruption / config tests ---
    pollTimer = setInterval(() => { handleControl(ctx).catch(() => {}); }, 200);
    emit("control.poller.started", { intervalMs: 200 });

    emit("plugin.setup.complete", { registeredHooks: registrations.length });

    return async () => {
      if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
      if (abortCtrl) { try { abortCtrl.abort(); } catch {} }
      for (const r of registrations) { try { if (r && r.dispose) await r.dispose(); } catch {} }
      emit("plugin.unloaded", {});
    };
  },
});

export default PLUGIN;
