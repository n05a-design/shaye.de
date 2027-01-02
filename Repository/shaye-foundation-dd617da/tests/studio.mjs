import "./boundary-studio.mjs";
import { model, sources, digest } from "../studio/domain.mjs";
import { store } from "../studio/store.mjs";
import fs from "node:fs";
import assert from "node:assert/strict";
import { isDeepStrictEqual } from "node:util";

fs.mkdirSync(".local", { recursive: true });
for (const fixture of [true, false]) {
  if (!fixture && !fs.existsSync(".local/catalog.json")) continue;
  const source = sources(fixture);
  const raw = source.load();
  const copy = structuredClone(raw);
  const m = model({ ...source, load: () => copy });
  const dir = fs.mkdtempSync(".local/test-revisions-");
  const db = store(m, dir);
  const { revision, draft } = db.state();
  assert.ok(isDeepStrictEqual(m.apply(draft), raw));
  const other = store(m, dir);
  const captions = draft.series.architektur;
  draft.cases.oase.sections.context = "Geprüfter Test";
  captions[Object.keys(captions)[0]] = "Neue Beschreibung";
  draft.home.study = "b";
  draft.home.cases.reverse();
  const command = { draft, revision };
  assert.equal(
    db.change("preview", command).data.editorial.oase.sections.context,
    "Geprüfter Test",
  );
  for (const mutate of [
    (d) => (d.version = 9),
    (d) => (d.home.path = "../x"),
    (d) => (d.rights = "cleared"),
    (d) => (d.cases.oase.sections.role = "x"),
    (d) => d.cases.oase.modules.reverse(),
    (d) => (d.cases.oase.modules[0].asset = "m-" + "0".repeat(20)),
    (d) => (d.cases.oase.sections.context = " "),
    (d) => (d.cases.oase.modules[1].key = d.cases.oase.modules[0].key),
  ]) {
    const bad = structuredClone(draft);
    mutate(bad);
    assert.throws(() => db.change("save", { revision, draft: bad }));
  }
  assert.deepEqual(fs.readdirSync(dir), []);
  assert.throws(
    () =>
      store(m, dir, () => {
        throw Error("interrupted");
      }).change("save", command),
    /interrupted/,
  );
  fs.writeFileSync(dir + "/orphan.pending", "{");
  assert.equal(other.state().revision, revision);
  const saved = db.change("save", command);
  // Simulate process loss immediately after linkSync.
  fs.linkSync(
    dir + "/1.json",
    dir + "/00000000-0000-0000-0000-000000000000.pending",
  );
  assert.deepEqual(other.state().draft, draft);
  assert.throws(() => other.change("save", command), { status: 409 });
  const reverted = other.change("restore", {
    revision: saved.revision,
    target: revision,
  });
  assert.deepEqual(reverted.draft, m.initial);
  assert.notEqual(reverted.revision, revision);
  assert.equal(digest(raw), digest(source.load()));
  copy.site.curatedCases.push("external");
  assert.throws(() => db.state(), { status: 409 });
  copy.site.curatedCases.pop();
  fs.symlinkSync("1.json", dir + "/3.json");
  assert.throws(() => db.state(), { status: 403 });
  console.log(
    "PASS",
    fixture ? "fixture" : "private copy",
    "roundtrip, rejection, conflict, interrupted commit, restore, symlink",
  );
}
