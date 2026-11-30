// Usage: node api-call.mjs METHOD /api/path [bodyJsonFile]
import * as fs from "fs";
const [method, path, bodyFile] = process.argv.slice(2);
const base = "C:\\Users\\HYBRID_Research\\AppData\\Local\\Temp\\opencode\\v225_live";
const log = fs.readFileSync(base + "\\evidence\\server-stdout.log", "utf8");
const m = log.match(/server password (\S+)/);
if (!m) { console.error("NO_PASSWORD"); process.exit(2); }
const auth = "Basic " + Buffer.from("opencode:" + m[1]).toString("base64");
const headers = { Authorization: auth, "Content-Type": "application/json" };
const body = bodyFile ? fs.readFileSync(bodyFile, "utf8") : undefined;
const res = await fetch("http://127.0.0.1:29001" + path, { method, headers, body });
const txt = await res.text();
console.log("HTTP_STATUS=" + res.status);
console.log(txt);
if (!res.ok) process.exit(1);
