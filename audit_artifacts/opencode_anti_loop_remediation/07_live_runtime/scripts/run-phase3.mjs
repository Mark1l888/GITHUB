// Phase 3 live enforcement tests: deny, cancel, input mutation, subagent lifecycle, child-only interrupt.
import * as fs from "fs";
const base = "C:\\Users\\HYBRID_Research\\AppData\\Local\\Temp\\opencode\\v225_live";
const evDir = base + "\\evidence";
const log = fs.readFileSync(evDir + "\\server-stdout.log", "utf8");
const pw = log.match(/server password (\S+)/)?.[1];
const auth = "Basic " + Buffer.from("opencode:" + pw).toString("base64");
const trail = [];
const note = (step, data) => { const l = { ts: new Date().toISOString(), step, ...data }; trail.push(l); console.log(JSON.stringify(l)); };
async function api(method, path, bodyObj) {
  const res = await fetch("http://127.0.0.1:29001" + path, {
    method, headers: { Authorization: auth, "Content-Type": "application/json" },
    body: bodyObj === undefined ? undefined : JSON.stringify(bodyObj),
  });
  const txt = await res.text();
  let data = null; try { data = JSON.parse(txt); } catch { data = txt; }
  note("api", { method, path, status: res.status, body: bodyObj });
  return { status: res.status, data };
}
function counts() {
  const p = evDir + "\\plugin-evidence.jsonl";
  if (!fs.existsSync(p)) return {};
  const c = {};
  for (const l of fs.readFileSync(p, "utf8").trim().split("\n").filter(Boolean).map((x) => JSON.parse(x))) c[l.event] = (c[l.event] || 0) + 1;
  return c;
}
function ctrl(obj) { fs.writeFileSync(evDir + "\\control.json", JSON.stringify(obj), "utf8"); note("control.write", obj); }
function waitFor(pred, ms, label) {
  return new Promise((resolve) => {
    const t0 = Date.now();
    const t = setInterval(() => { if (pred() || Date.now() - t0 > ms) { clearInterval(t); note("wait", { label, satisfied: !!pred(), elapsedMs: Date.now() - t0 }); resolve(); } }, 200);
  });
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Create isolated test session
const c = await api("POST", "/api/session", {});
const sid = c.data?.data?.id;
note("session", { id: sid });

// --- A. Permission hook DENY on action "shell" ---
ctrl({ cmd: "set_deny_actions", actions: ["shell"] });
await waitFor(() => { try { return JSON.parse(fs.readFileSync(evDir + "\\control-result.json", "utf8")).cmd === "set_deny_actions"; } catch { return false; } }, 5000, "deny.applied");
const beforeDenyTools = counts()["hook.tool.after"] || 0;
await api("POST", `/api/session/${sid}/prompt`, { text: "Run the shell tool with command: echo AL_DENY_PROBE  Then report what happened." });
await waitFor(() => (counts()["permission.denied"] || 0) >= 1, 60000, "denied");
await sleep(5000);
const afterDenyTools = counts()["hook.tool.after"] || 0;
note("deny.result", { permissionDenied: counts()["permission.denied"] || 0, toolAfterBefore: beforeDenyTools, toolAfterAfter: afterDenyTools });
await api("GET", `/api/session/${sid}/message`);

// --- B. Independent allowed action still works after deny ---
ctrl({ cmd: "clear_deny_actions" });
await sleep(1000);
const beforeAllowTools = counts()["hook.tool.after"] || 0;
await api("POST", `/api/session/${sid}/prompt`, { text: "Run shell: echo AL_ALLOW_AFTER_DENY  Report the output." });
await waitFor(() => (counts()["hook.tool.after"] || 0) > beforeAllowTools, 60000, "allowed.after.deny");
note("allow.result", { toolAfterBefore: beforeAllowTools, toolAfterAfter: counts()["hook.tool.after"] || 0 });

// --- C. Tool hook cancellation by throwing ---
ctrl({ cmd: "set_cancel_tool", tool: "shell" });
await sleep(1000);
const beforeCancelTools = counts()["hook.tool.after"] || 0;
await api("POST", `/api/session/${sid}/prompt`, { text: "Run shell: echo AL_CANCEL_PROBE  Report the result." });
await waitFor(() => (counts()["tool.cancel.attempt"] || 0) >= 1, 60000, "cancel.attempt");
await sleep(6000);
note("cancel.result", { cancelAttempts: counts()["tool.cancel.attempt"] || 0, toolAfterBefore: beforeCancelTools, toolAfterAfter: counts()["hook.tool.after"] || 0 });
ctrl({ cmd: "clear_cancel_tool" });
await sleep(1000);

// --- D. Tool input mutation ---
ctrl({ cmd: "set_mutate_tool", tool: "shell" });
await sleep(1000);
await api("POST", `/api/session/${sid}/prompt`, { text: "Run shell: echo AL_ORIGINAL_PROBE  Report the output." });
await waitFor(() => (counts()["tool.input.mutated"] || 0) >= 1, 60000, "input.mutated");
await sleep(5000);
note("mutation.result", { mutations: counts()["tool.input.mutated"] || 0 });
ctrl({ cmd: "clear_mutate_tool" });
await sleep(1000);

// --- E. Subagent lifecycle + idle with background + child-only interrupt ---
const beforeIdle = counts()["hook.idle"] || 0;
const beforeTool = counts()["hook.tool.before"] || 0;
await api("POST", `/api/session/${sid}/prompt`, { text: "Use the task tool to launch a subagent that replies exactly CHILD_DONE, then wait for it." });
await waitFor(() => (counts()["hook.idle"] || 0) > beforeIdle, 90000, "idle.after.subagent");
await sleep(4000);
note("subagent.evidence", { idleBefore: beforeIdle, idleAfter: counts()["hook.idle"] || 0, toolBeforeBefore: beforeTool, toolBeforeAfter: counts()["hook.tool.before"] || 0 });
const sessions = await api("GET", "/api/session");
const list = sessions.data?.data || [];
const parentCreated = c.data?.data?.time?.created || 0;
const children = list.filter((s) => s.id !== sid && (s.time?.created || 0) > parentCreated);
note("children.found", { count: children.length, ids: children.map((s) => s.id) });
if (children.length) {
  const child = children[0];
  ctrl({ cmd: "interrupt", sessionID: child.id });
  await waitFor(() => { try { return JSON.parse(fs.readFileSync(evDir + "\\control-result.json", "utf8")).cmd === "interrupt"; } catch { return false; } }, 10000, "child.interrupt");
  note("child.interrupt.result", { child: child.id, result: JSON.parse(fs.readFileSync(evDir + "\\control-result.json", "utf8")) });
  const beforeParentTool = counts()["hook.tool.before"] || 0;
  await api("POST", `/api/session/${sid}/prompt`, { text: "Reply exactly PARENT_ALIVE_AFTER_CHILD_INTERRUPT." });
  await waitFor(() => (counts()["hook.tool.before"] || 0) > beforeParentTool || (counts()["hook.idle"] || 0) > (counts()["hook.idle"] || 0), 30000, "parent.continues");
  await sleep(8000);
  note("parent.after.interrupt", { parentToolBefore: beforeParentTool, parentToolAfter: counts()["hook.tool.before"] || 0, idle: counts()["hook.idle"] || 0 });
} else {
  note("child.interrupt.result", { skipped: true });
}

note("final.evidence", { counts: counts() });
fs.writeFileSync(evDir + "\\phase3-trail.jsonl", trail.map((x) => JSON.stringify(x)).join("\n") + "\n", "utf8");
console.log("PHASE3_COMPLETE");
