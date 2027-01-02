import { model, sources } from "../studio/domain.mjs";
import { store } from "../studio/store.mjs";
import assert from "node:assert/strict";
import fs from "node:fs";
const source = sources(true);
const raw = source.load();
const candidate = structuredClone(raw);
for (const [from, id, slug] of [
  ["oase", "projekt-test", "projekt-test"],
  ["blog-farbenlehre", "blog-test", "blog/test"],
]) {
  const page = structuredClone(raw.catalog.pages.find((p) => p.id === from));
  Object.assign(page, {
    id,
    slug,
    title: "Fixture " + id,
    source: "fixture/" + id + ".html",
  });
  candidate.catalog.pages.push(page);
  for (const key of ["editorial", "layouts", "plates", "captions"]) {
    if (raw[key][from]) candidate[key][id] = structuredClone(raw[key][from]);
  }
  if (id === "blog-test") candidate.journal.test = raw.journal.farbenlehre;
}
// Exercise registration using a reserved fixture cut. Never manufacture a font hash.
candidate.site.postCovers["blog-test"] =
  candidate.site.postCovers["blog-farbenlehre"];
const font = candidate.catalog.pages.find((p) => p.id === "opaque");
const cfg = candidate.site.familyConfig;
font.id = font.slug = "schrift-test";
font.source = "fixture/schrift-test.html";
candidate.catalog.variants.find((v) => v.parent === "opaque").parent = font.id;
cfg[font.id] = cfg.opaque;
delete cfg.opaque;
cfg.rift.pairedFamily = font.id;
const series = candidate.catalog.pages.find((p) => p.kind === "series");
const hero = candidate.site.heroSlides[0];
hero.asset = series.images[1];
hero.alt = "Fixture Motiv zwei";

font.summary = "Schriftinformation Test";
candidate.layouts["projekt-test"].modules.splice(2, 0, {
  type: "comparison",
  assets: [...series.images],
});
const editor = model({ ...source, load: () => candidate });
const db = store(editor, fs.mkdtempSync(".local/qa-studio-"));
const { revision, draft } = db.state();
assert.ok(draft.cases["projekt-test"]);
draft.cases["projekt-test"].sections.context = "Projekttext Test";
draft.cases["projekt-test"].modules[0].asset = candidate.catalog.pages.find(
  (p) => p.id === "oase",
).images[1];
draft.cases.oase.sections.context = "Bestehendes Projekt";
draft.cases["projekt-test"].modules[2].assets.reverse();
const journal = editor.expand(draft);
assert.ok(journal.journal["blog-test"]);
journal.journal["blog-test"][Object.keys(journal.journal["blog-test"])[0]] =
  "Journal Test";
const result = db.change("preview", { revision, draft: journal });
assert.equal(
  result.data.editorial["projekt-test"].sections.context,
  "Projekttext Test",
);
assert.equal(result.data.plates["blog-test"][0], "Journal Test");
assert.equal(
  result.data.layouts["projekt-test"].modules[0].asset,
  series.images[1],
);
assert.deepEqual(
  result.data.layouts["projekt-test"].modules[2].assets,
  [...series.images].reverse(),
);
assert.equal(
  result.data.editorial.oase.sections.context,
  "Bestehendes Projekt",
);
assert.equal(result.data.site.heroSlides[0].asset, series.images[1]);
assert.equal(
  result.data.catalog.pages.find((p) => p.id === font.id).summary,
  font.summary,
);
console.log(
  "PASS synthetic source registration, hero, Studio project edit, media order, asset and journal preview",
);
