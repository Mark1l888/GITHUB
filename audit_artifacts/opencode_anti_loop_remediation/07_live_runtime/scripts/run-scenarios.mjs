// Live server-backed scenario driver for OpenCode v2.2.5 anti-loop plugin tests.
// Logs exact commands, timestamps, HTTP statuses and sanitized evidence counts.
import * as fs from "fs";
const base = "C:\\Users\\HYBRID_Research\\AppData\\Local\\Temp\\opencode\\v225_live";
const evDir = base + "\\evidence";
const log = fs.readFileSync(evDir + "\\server-stdout.log", "utf8");
const pw = log.match(/server password (\S+)/)?.[1];
if (!pw) { console.error("NO_PASSWORD"); process.exit(2); }
const auth = "Basic " + Buffer.from("opencode:" + pw).toString("base64");
const trail = [];
function stamp() { return new Date().toISOString(); }
function note(step, data) {
  const line = { ts: stamp(), step, ...data };
  trail.push(line);
  console.log(JSON.stringify(line));
}
async function api(method, path, bodyObj) {
  const headers = { Authorization: auth, "Content-Type": "application/json" };
  const res = await fetch("http://127.0.0.1:29001" + path, {
    method, headers, body: bodyObj === undefined ? undefined : JSON.stringify(bodyObj),
  });
  const txt = await res.text();
  let data = null;
  try { data = JSON.parse(txt); } catch { data = txt; }
  note("api", { method, path, status: res.status, body: bodyObj });
  return { status: res.status, data };
}
function evidenceCounts() {
  const p = evDir + "\\plugin-evidence.jsonl";
  if (!fs.existsSync(p)) return {};
  const lines = fs.readFileSync(p, "utf8").trim().split("\n").filter(Boolean).map((l) => JSON.parse(l));
  const c = {};
  for (const l of lines) c[l.event] = (c[l.event] || 0) + 1;
  return c;
}
function writeControl(obj) {
  fs.writeFileSync(evDir + "\\control.json", JSON.stringify(obj), "utf8");
  note("control.write", obj);
}
function waitFor(predicate, maxMs, label) {
  return new Promise((resolve) => {
    const start = Date.now();
    const t = setInterval(() => {
      if (predicate() || Date.now() - start > maxMs) {
        clearInterval(t);
        note("wait", { label, satisfied: predicate(), elapsedMs: Date.now() - start });
        resolve();
      }
    }, 250);
  });
}

// 1. Create parent session
const created = await api("POST", "/api/session", {});
const parentID = created.data?.data?.id;
note("parent.session", { id: parentID });

// 2. Trigger a real tool call
await api("POST", `/api/session/${parentID}/prompt`, { text: "Use the bash tool to run: echo AL_PROBE_OK  Then tell me the exact output." });
await waitFor(() => (evidenceCounts()["hook.tool.after"] || 0) >= 1, 60000, "tool.after");
note("phase1.evidence", { counts: evidenceCounts() });

// 3. Enable plugin-side deny for bash, then trigger another bash call
writeControl({ cmd: "set_deny_actions", actions: ["bash"] });
await waitFor(() => fs.existsSync(evDir + "\\control-result.json") && JSON.parse(fs.readFileSync(evDir + "\\control-result.json", "utf8")).cmd === "set_deny_actions", 5000, "deny.applied");
const beforeDeny = evidenceCounts()["hook.tool.after"] || 0;
await api("POST", `/api/session/${parentID}/prompt`, { text: "Now run the bash tool again: echo AL_SHOULD_BE_DENIED" });
await waitFor(() => (evidenceCounts()["permission.denied"] || 0) >= 1, 60000, "permission.denied");
await new Promise((r) => setTimeout(r, 3000));
note("phase2.evidence", { counts: evidenceCounts(), toolAfterBefore: beforeDeny });

// 4. Clear deny; verify independent tool calls still work
writeControl({ cmd: "clear_deny_actions" });
await new Promise((r) => setTimeout(r, 1000));
await api("POST", `/api/session/${parentID}/prompt`, { text: "Run bash: echo AL_AFTER_DENY_OK  Reply with the output." });
await waitFor(() => (evidenceCounts()["hook.tool.after"] || 0) >= beforeDeny + 1, 60000, "tool.after.after-deny");
note("phase3.evidence", { counts: evidenceCounts() });

// 5. Tool input mutation test
writeControl({ cmd: "set_mutate_tool", tool: "bash" });
await new Promise((r) => setTimeout(r, 1000));
await api("POST", `/api/session/${parentID}/prompt`, { text: "Run bash: echo AL_MUTATE_PROBE" });
await waitFor(() => (evidenceCounts()["tool.input.mutated"] || 0) >= 1, 60000, "input.mutated");
writeControl({ cmd: "clear_mutate_tool" });
note("phase4.evidence", { counts: evidenceCounts() });

// 6. Spawn a subagent / child session
await api("POST", `/api/session/${parentID}/prompt`, { text: "Use the task tool to launch a subagent whose job is to reply with exactly CHILD_DONE. Wait for it." });
await waitFor(() => (evidenceCounts()["hook.idle"] || 0) >= 1, 90000, "idle.after-child");
const sessions = await api("GET", "/api/session");
note("sessions.list", { sessions: sessions.data?.data?.map?.((s) => ({ id: s.id, created: s.time?.created })) });
note("phase5.evidence", { counts: evidenceCounts() });

// 7. Child-only interruption via plugin control channel (uses real child id from session list)
const list = sessions.data?.data || [];
const child = list.find((s) => s.id !== parentID && s.time?.created >= (created.data?.data?.time?.created || 0));
if (child) {
  writeControl({ cmd: "interrupt", sessionID: child.id });
  await waitFor(() => fs.existsSync(evDir + "\\control-result.json") && JSON.parse(fs.readFileSync(evDir + "\\control-result.json", "utf8")).cmd === "interrupt", 10000, "child.interrupt.result");
  note("child.interrupt", { childID: child.id, result: JSON.parse(fs.readFileSync(evDir + "\\control-result.json", "utf8")) });
} else {
  note("child.interrupt", { skipped: "no child session found" });
}

// 8. Parent continuation after child interruption
await api("POST", `/api/session/${parentID}/prompt`, { text: "Reply with exactly PARENT_STILL_ALIVE after the child interruption." });
await new Promise((r) => setTimeout(r, 12000));
note("phase6.evidence", { counts: evidenceCounts() });

fs.writeFileSync(evDir + "\\scenario-trail.jsonl", trail.map((x) => JSON.stringify(x)).join("\n") + "\n", "utf8");
console.log("SCENARIOS_COMPLETE");
