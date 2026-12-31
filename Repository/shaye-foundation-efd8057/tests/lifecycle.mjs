import assert from "node:assert/strict";
import fs from "node:fs";
import net from "node:net";
import { once } from "node:events";
import { setTimeout as delay } from "node:timers/promises";
import { preview } from "../studio/preview.mjs";
const parent = process.cwd();
fs.mkdirSync(".local", { recursive: true });
const tmp = fs.mkdtempSync(".local/lifecycle-");
const listen = async (port) => {
  const s = net.createServer();
  s.listen(port, "127.0.0.1");
  await once(s, "listening");
  return s;
};
const reserved = await listen(0);
const { port } = reserved.address();
const input = {
  data: new Proxy({}, { get: () => ({}) }),
  draft: { home: { study: "a" } },
};
const alive = (pid) => {
  try {
    process.kill(pid, 0);
    return true;
  } catch {
    return false;
  }
};
try {
  process.chdir(tmp);
  fs.mkdirSync(".local");
  fs.mkdirSync("scripts");
  const build = (source) => fs.writeFileSync("scripts/build.mjs", source);
  build("");
  fs.writeFileSync(
    "scripts/serve.mjs",
    `import net from 'node:net'; net.createServer().listen(+process.env.SHAYE_PREVIEW_PORT,'127.0.0.1',()=>console.log('ready'))`,
  );
  const p = preview({}, port);
  await assert.rejects(p.build(input), { studioCode: "PREVIEW_PORT" });
  assert.ok(reserved.listening);
  reserved.close();
  await once(reserved, "close");
  const first = await p.build(input);
  const old = p.report().serving;
  build("process.exit(1)");
  await assert.rejects(p.build(input), { studioCode: "PREVIEW_FAILED" });
  assert(alive(old));
  build("");
  const second = await p.build(input);
  assert.notEqual(first.job, second.job);
  assert(!alive(old));
  const pid = p.report().serving;
  build("process.on('SIGTERM',()=>{});setInterval(()=>{},1000)");
  const job = p.build(input);
  const runner = p.report().runner;
  await delay(150);
  assert(alive(runner));
  await p.stop();
  await assert.rejects(job, { studioCode: "PREVIEW_CANCELLED" });
  assert(!alive(runner) && !alive(pid));
  const t = preview({}, port, { timeout: 150 });
  await assert.rejects(t.build(input), { studioCode: "PREVIEW_TIMEOUT" });
  await t.stop();
  assert.deepEqual(fs.readdirSync(".local"), []);
  (await listen(port)).close();
  console.log(
    "PASS collision, busy shutdown, timeout, PID exit, previous preview, rapid replacement, folder and port cleanup",
  );
} finally {
  process.chdir(parent);
  if (reserved.listening) reserved.close();
}
