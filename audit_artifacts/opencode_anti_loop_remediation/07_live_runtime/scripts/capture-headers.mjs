import * as http from "http";
import * as fs from "fs";
const out = "C:\\Users\\HYBRID_Research\\AppData\\Local\\Temp\\opencode\\v225_live\\evidence\\captured-headers.txt";
const srv = http.createServer((req, res) => {
  const lines = [`${req.method} ${req.url}`, JSON.stringify(req.headers, null, 2), "---"];
  fs.appendFileSync(out, lines.join("\n") + "\n", "utf8");
  res.writeHead(200, { "Content-Type": "application/json" });
  res.end("[]");
});
srv.listen(29002, "127.0.0.1", () => console.log("capture listening 29002"));
