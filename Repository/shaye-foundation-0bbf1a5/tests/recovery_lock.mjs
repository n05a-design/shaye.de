import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { resolve, join } from "node:path";
import { recoveryLocked } from "../studio/recovery.mjs";

const root = process.cwd();
const work = mkdtempSync(join(tmpdir(), "shaye-lock-"));
try {
  process.chdir(work);
  mkdirSync(".local/studio-private", { recursive: true });
  assert.equal(recoveryLocked(), false);
  writeFileSync(".local/studio-recovery.lock", "");
  assert.equal(recoveryLocked(), true);
  for (const action of ["pin", "adopt"]) {
    const result = spawnSync(process.execPath, [resolve(root, "scripts/editorial.mjs"), action], {
      env: { ...process.env, STUDIO_FIXTURE: "0" }, encoding: "utf8",
    });
    assert.notEqual(result.status, 0);
    assert.match(result.stderr, /Private Änderungen gesperrt/);
  }
  assert.deepEqual(readdirSync(".local/studio-private"), []);
  console.log("PASS private pin and adopt blocked before writes");
} finally {
  process.chdir(root);
  rmSync(work, { recursive: true, force: true });
}
