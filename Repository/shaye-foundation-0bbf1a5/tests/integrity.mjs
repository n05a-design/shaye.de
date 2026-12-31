import fs from "node:fs";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { randomUUID } from "node:crypto";
import assert from "node:assert/strict";
import { store } from "../studio/store.mjs";
import { model, sources, digest } from "../studio/domain.mjs";
import { pin, archive, transfer } from "../studio/generations.mjs";
import { compare } from "../studio/merge.mjs";

const m = model(sources(true));
if (process.argv[2] === "worker") {
  const db = store(m, process.argv[3]);
  const { revision, draft } = db.state();
  draft.home.study = process.argv[4];
  process.send("ready");
  process.once("message", () => {
    try {
      db.change("save", { revision, draft });
      process.exit(0);
    } catch (e) {
      process.exit(e.status === 409 ? 2 : 1);
    }
  });
} else {
  fs.mkdirSync(".local", { recursive: true });
  const root = fs.mkdtempSync(".local/integrity-");
  const db = store(m, root);
  for (const [path, mutate] of [
    [
      "cases.oase.sections.context",
      (d) => (d.cases.oase.sections.context = " ".repeat(4097)),
    ],
    [
      "cases.oase.modules." + m.initial.cases.oase.modules[0].key + ".asset",
      (d) => (d.cases.oase.modules[0].asset = "denied"),
    ],
    ["home.cases", (d) => (d.home.cases = ["denied"])],
    ["journal", (d) => (d.journal.denied = {})],
  ]) {
    const draft = m.expand(structuredClone(m.initial));
    mutate(draft);
    assert.throws(
      () => m.apply(draft),
      (e) =>
        e.fields?.some((x) => x.path === path) &&
        !JSON.stringify(e.fields).includes("denied"),
    );
  }
  console.log("PASS typed errors, IDs and media paths");
  const cmd = db.state();
  const workers = ["b", "c"].map((k) =>
    spawn(process.execPath, [process.argv[1], "worker", root, k], {
      stdio: ["ignore", "inherit", "inherit", "ipc"],
    }),
  );
  await Promise.all(workers.map((p) => once(p, "message")));
  const exits = workers.map((p) => once(p, "exit"));
  workers.forEach((p) => p.send("save"));
  assert.deepEqual((await Promise.all(exits)).map((x) => x[0]).sort(), [0, 2]);
  assert.equal(db.state().number, 1);
  console.log("PASS two processes, one commit");
  const fault = (name, fn) => {
    const saved = fs[name];
    try {
      fs[name] = () => {
        throw Object.assign(Error("disk"), { code: "ENOSPC" });
      };
      fn();
    } finally {
      fs[name] = saved;
    }
  };
  const latest = db.state();
  const open = fs.openSync;
  try {
    fs.openSync = (file, ...args) => {
      if (String(file).endsWith(".pending"))
        throw Object.assign(Error(), { code: "EROFS" });
      return open(file, ...args);
    };
    assert.throws(() => db.change("save", latest), { code: "EROFS" });
  } finally {
    fs.openSync = open;
  }
  fault("writeFileSync", () =>
    assert.throws(() => db.change("save", latest), { code: "ENOSPC" }),
  );
  assert.equal(db.state().revision, latest.revision);
  fault("unlinkSync", () =>
    assert.equal(db.change("save", latest).cleanupPending, true),
  );
  assert.equal(db.state().number, 2);
  const dir = fs.mkdtempSync(".local/rebase-");
  pin(dir, m);
  const repo = store(m, dir);
  const edit = repo.state();
  edit.draft.cases.oase.sections.context = "Eigener Stand";
  edit.draft.home.study = "c";
  const own = repo.change("save", edit);
  const raw = m.source.load();
  raw.editorial.oase.sections.context = "Geänderte Basis";
  raw.captions.architektur[Object.keys(raw.captions.architektur)[0]] = "Neu";
  const next = model({ load: () => raw });
  const plan = transfer(dir, next);
  assert.deepEqual(plan.conflicts, ["cases.oase.sections.context"]);
  const choices = { [plan.conflicts[0]]: "draft" };
  const resolved = transfer(dir, next, { choices });
  const target = dir + "-next";
  assert.throws(() =>
    transfer(dir, next, { choices, confirm: plan.fingerprint }, target),
  );
  const result = transfer(
    dir,
    next,
    { choices, confirm: resolved.fingerprint },
    target,
  );
  assert.equal(result.draft.home.study, "c");
  assert.equal(result.draft.cases.oase.sections.context, "Eigener Stand");
  assert.equal(Object.values(result.draft.series.architektur)[0], "Neu");
  assert.deepEqual(archive(dir).repo.snapshot(own.revision).draft, edit.draft);
  const gen = archive(target).repo;
  assert.equal(
    gen.change("restore", {
      revision: result.revision,
      target: result.history[0].revision,
    }).draft.cases.oase.sections.context,
    "Geänderte Basis",
  );
  const changed = structuredClone(raw);
  changed.layouts.oase.modules[0].asset = Object.keys(raw.captions.oase)[1];
  const newer = model({ load: () => changed });
  assert.ok(transfer(dir, newer).unmapped.length);
  assert.equal(
    transfer(dir, newer, {
      choices,
      mapping: {
        [m.initial.cases.oase.modules[0].key]:
          newer.initial.cases.oase.modules[0].key,
      },
    }).unmapped.length,
    0,
  );
  assert.equal(repo.state().revision, own.revision);
  console.log(
    "PASS disk faults, rebase choices, stable IDs, mapping, generation, export and restore",
  );
  const tiny = {
    base: digest({}),
    initial: { n: 0 },
    source: { load: () => ({}) },
    apply: (x) => x,
  };
  const bulk = store(tiny, fs.mkdtempSync(".local/growth-"));
  let head = bulk.state();
  for (let n = 1; n <= 60; n++)
    head = bulk.change("save", { revision: head.revision, draft: { n } });
  assert.equal(head.number, 60);
  console.log("PASS 60 snapshots, bytes", head.bytes);
  fs.writeFileSync(dir + "/2.json", "{");
  assert.throws(() => repo.state());
  console.log("PASS damaged history blocked");
}
