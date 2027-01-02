import fs from "node:fs";
import assert from "node:assert/strict";
for (const path of fs.readdirSync("dist", { recursive: true })) {
  assert(!path.startsWith("studio/"));
  if (!/\.(css|js|html)$/.test(path)) continue;
  const text = fs.readFileSync("dist/" + path, "utf8");
  assert(
    !/--studio-|x-studio-read|studio-private|\/thumb\/m-|studio-root/i.test(
      text,
    ),
    path,
  );
}
console.log("PASS dist excludes studio assets and API markers");
