import fs from "node:fs";
import assert from "node:assert/strict";
import { model, sources } from "../studio/domain.mjs";
import { pin, archive, transfer } from "../studio/generations.mjs";
import { compare } from "../studio/merge.mjs";
const m = model(sources(true));
fs.mkdirSync(".local", { recursive: true });
const root = fs.mkdtempSync(".local/generation07-");
pin(root, m);
const repo = archive(root).repo;
const old = repo.state();
old.draft.home.study = "b";
const saved = repo.change("save", old);
const { fingerprint: confirm } = transfer(root, m);
for (const phase of ["mkdir", "pin", "commit", "confirmation"]) {
  const dest = root + "-" + phase;
  const run = (fn) => transfer(root, m, { confirm }, dest, fn);
  assert.throws(
    () =>
      run((p) => {
        if (p === phase) throw Error("interrupt");
      }),
    /interrupt/,
  );
  assert.equal(fs.existsSync(dest), phase === "confirmation");
  if (phase !== "confirmation") run();
  const receipt = JSON.parse(fs.readFileSync(dest + "/adoption.json"));
  assert.equal(receipt.fingerprint, confirm);
  assert.equal(
    archive(dest).repo.snapshot(receipt.revision).draft.home.study,
    "b",
  );
  assert.throws(() => run(), { status: 409 });
  assert.equal(repo.state().revision, saved.revision);
}
const key = m.initial.cases.oase.modules[0].key;
for (const options of [
  { choices: { "home.study": "current" } },
  { choices: { "home.typo": "draft" } },
  { mapping: { obsolete: key } },
  { mapping: { [key]: key } },
  { mapping: { [key]: "missing" } },
  { mapping: [] },
]) {
  assert.throws(() => compare(m.initial, m.initial, saved.draft, options), {
    status: 422,
  });
}
console.log(
  "PASS 4 interruption points, receipt, retry, no replacement, 6 stale or malformed choices",
);
