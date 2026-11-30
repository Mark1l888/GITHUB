import * as fs from "fs";
const base = "C:\\Users\\HYBRID_Research\\AppData\\Local\\Temp\\opencode\\v225_live";
const evDir = base + "\\evidence";
const lines = fs.readFileSync(evDir + "\\plugin-evidence.jsonl", "utf8").trim().split("\n").map((x) => JSON.parse(x));
console.log("=== TOOL / PERMISSION / IDLE / CONTROL EVENTS ===");
for (const l of lines) {
  if (["hook.tool.before","hook.tool.after","hook.permission.evaluate","permission.denied","permission.left_unchanged","tool.cancel.attempt","tool.input.mutated","hook.idle","control.interrupt","storage.get","storage.scan"].includes(l.event)) console.log(JSON.stringify(l));
}
console.log("=== EVENT TYPES OBSERVED ===");
const types = {};
for (const l of lines) if (l.event === "event") types[l.type] = (types[l.type] || 0) + 1;
console.log(JSON.stringify(types, null, 2));
