import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { validateCatalog } from "../src/lib/schema.ts";
import { SECTIONS } from "../src/lib/routes.ts";

const isFixture = Boolean(process.env.SHAYE_CATALOG_FILE);
const contentDir = path.resolve(process.env.SHAYE_CONTENT_DIR || "content");
const catalogFile = path.resolve(process.env.SHAYE_CATALOG_FILE || ".local/catalog.json");
const loadJson = (file) => JSON.parse(fs.readFileSync(file, "utf8"));

function loadBundle() {
  return {
    catalog: loadJson(catalogFile),
    projects: loadJson(path.join(contentDir, "projects.json")),
    editorial: loadJson(path.join(contentDir, "editorial.json")),
    layouts: loadJson(path.join(contentDir, "layouts.json")),
    journal: loadJson(path.join(contentDir, "journal.json")),
    plates: loadJson(path.join(contentDir, "plates.json")),
    studies: loadJson(path.join(contentDir, "studies.json")),
    profile: loadJson(path.join(contentDir, "profile.json")),
    captions: loadJson(path.join(contentDir, "captions.json")),
    softwareFeatures: loadJson(path.join(contentDir, "software.json")),
    site: loadJson(path.join(contentDir, "site.json")),
    sections: SECTIONS,
  };
}

const clone = (x) => structuredClone(x);
let passed = 0;

function pass(label, fn) {
  fn();
  passed++;
  console.log("PASS " + label);
}

function fails(label, mutate) {
  const b = clone(base);
  mutate(b);
  assert.throws(() => validateCatalog(b), label);
  passed++;
  console.log("PASS " + label);
}

const base = loadBundle();

pass(isFixture ? "fixture catalog validates cleanly" : "real catalog validates cleanly", () => {
  const res = validateCatalog(clone(base));
  if (!isFixture) {
    assert.equal(res.routes.length, 51);
    assert.equal(res.db.videos.length, 7);
    assert.equal(res.db.variants.length, 10);
    assert.equal(res.seriesPhotos.length, 70);
  } else {
    assert(res.routes.length >= 10);
    assert(res.db.videos.length >= 1);
    assert(res.db.variants.length >= 2);
  }
});

fails("ODA hero rejects an internal target", b => {
  const slide = b.site.heroSlides[0];
  b.site.heroSlides[0] = {kind:"experiment", target:"variable-font", asset:slide.asset, alt:slide.alt, scope:"private"};
});
fails("ODA hero rejects a mismatched asset", b => {
  const slide = b.site.heroSlides[0];
  b.site.heroSlides[0] = {kind:"case", target:b.site.curatedCases[0], asset:slide.asset, alt:slide.alt, scope:"private"};
});
fails("ODA hero rejects a public scope", b => {
  const slide = b.site.heroSlides[0];
  b.site.heroSlides[0] = {kind:"series", target:slide.series, asset:slide.asset, alt:slide.alt, scope:"public"};
});

fails("E40 focal point outside viewport", b => {
  Object.values(b.layouts)[0].modules[0].focal = [101, 50];
});
fails("E40 unknown image fit", b => {
  Object.values(b.layouts)[0].modules[0].crop = "stretch";
});

fails("R01 invalid case module asset ID rejected", (b) => {
  const caseKey = Object.keys(b.layouts)[0];
  b.layouts[caseKey].modules[0].asset = "m-00000000000000000000";
});

fails("R01 missing video ID in case module rejected", (b) => {
  const caseKey = Object.keys(b.layouts).find((k) =>
    b.layouts[k].modules.some((m) => m.type === "video"),
  );
  b.layouts[caseKey].modules.find((m) => m.type === "video").videos.push("v-00000000000000000000");
});

fails("R01 non-hero first module rejected", (b) => {
  const caseKey = Object.keys(b.layouts)[0];
  b.layouts[caseKey].modules = [{ type: "overview" }, ...b.layouts[caseKey].modules];
});

fails("R01 duplicate assets in same module rejected", (b) => {
  const multi = Object.values(b.layouts)
    .flatMap((l) => l.modules)
    .find((m) => Array.isArray(m.assets) && m.assets.length >= 1);
  if (multi) {
    multi.assets.push(multi.assets[0]);
  } else {
    const firstHero = Object.values(b.layouts)[0].modules[0];
    Object.values(b.layouts)[0].modules.push({ type: "grid", assets: [firstHero.asset, firstHero.asset] });
  }
});

fails("R01 missing required axis on default display font rejected", (b) => {
  b.site.defaultDisplayFont.requiredAxes.push("NOPE");
});

fails("D29 font ID not bound to SHA-256 rejected", (b) => {
  b.catalog.variants[0].id = "f-00000000000000000000";
});

fails("D29 media ID not bound to SHA-256 rejected", (b) => {
  const firstKey = Object.keys(b.catalog.media)[0];
  b.catalog.media[firstKey].sha256 = "f".repeat(64);
});

fails("D29 duplicate download ID rejected", (b) => {
  b.catalog.downloads.push(clone(b.catalog.downloads[0]));
});

fails("D29 duplicate route slug rejected", (b) => {
  b.sections.push({ slug: "work", title: "Dup", summary: "Dup" });
});

if (Object.values(base.catalog.media).some((x) => x.sizes.length >= 2)) {
  fails("D29 unsorted media sizes rejected", (b) => {
    const m = Object.values(b.catalog.media).find((x) => x.sizes.length >= 2);
    m.sizes.reverse();
  });
}

fails("D29 video URL mismatch rejected", (b) => {
  b.catalog.videos[0].url = "/media/v-11111111111111111111.webm";
});

fails("D29 aggregate rights weaker than usage rights rejected", (b) => {
  const m = Object.values(b.catalog.media)[0];
  m.usages[0].rights = "restricted";
  m.rights = "cleared";
});

fails("D30 javascript: URL in software rejected", (b) => {
  b.projects[0].url = "javascript:alert(1)";
});

fails("D30 disallowed external host in software rejected", (b) => {
  b.projects[0].url = "https://evil.example/repo";
});

fails("D30 published page without cleared rights rejected", (b) => {
  b.catalog.pages[0].stage = "published";
  b.catalog.pages[0].rights = "unknown";
});

fails("D30 closing module without outcome text rejected", (b) => {
  const noOutcome = Object.keys(b.layouts).find((k) => !b.editorial[k]?.sections?.outcome);
  if (noOutcome) {
    b.layouts[noOutcome].modules.push({ type: "closing" });
  } else {
    const firstKey = Object.keys(b.layouts)[0];
    delete b.editorial[firstKey].sections.outcome;
  }
});

console.log(`${passed}/${passed} schema validation tests passed`);
