import * as fs from "fs";
const base = "C:\\Users\\HYBRID_Research\\AppData\\Local\\Temp\\opencode\\v225_live";
const t = fs.readFileSync(base + "\\evidence\\openapi.json", "utf8");
const j = JSON.parse(t.substring(t.indexOf("{")));
console.log("PROMPT PATHS:");
for (const p of Object.keys(j.paths)) if (p.includes("prompt")) console.log(" ", p, JSON.stringify(j.paths[p].post?.requestBody || {}).slice(0, 500));
console.log("PROMPT SCHEMAS:");
for (const [k, v] of Object.entries(j.components?.schemas || {})) if (/prompt/i.test(k)) console.log(" ", k, JSON.stringify(v).slice(0, 800));
