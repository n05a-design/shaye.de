import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { verifyAssetHashes } from "./asset-guard.mjs";

const expectations = JSON.parse(fs.readFileSync("tests/expectations.json", "utf8"));
const db = JSON.parse(fs.readFileSync(".local/catalog.json", "utf8"));
const distRoot = path.resolve("dist");
const files = fs
  .readdirSync(distRoot, { recursive: true })
  .map((f) => f.replaceAll("\\", "/"));

for (const f of files) {
  const full = path.join(distRoot, f);
  const s = fs.lstatSync(full);
  assert(!s.isSymbolicLink(), `Symlink forbidden in dist: ${f}`);
  const segments = f.split("/");
  for (const prot of expectations.protectedPaths) {
    assert(!segments.includes(prot), `Protected path segment leaked into dist: ${f}`);
  }
  if (s.isFile()) {
    assert(
      /^(?:[a-z0-9-]+\/)*index\.html$|^sitemap\.xml$|^robots\.txt$|^media\/(?:m-[a-f0-9]{20}-[1-9][0-9]*\.webp|f-[a-f0-9]{20}\.woff2|v-[a-f0-9]{20}\.webm)$|^_astro\/[\w.-]+\.(?:css|js)$/.test(
        f,
      ),
      `Unexpected file in dist: ${f}`,
    );
  }
}

assert.equal(
  files.filter((f) => f.endsWith(".html")).length,
  expectations.htmlRoutes,
  "HTML route count mismatch",
);

// Verify all media bytes copied into dist match the catalog SHA-256 values.
verifyAssetHashes(db, distRoot);

for (const model of [
  ...db.pages,
  ...Object.values(db.media),
  ...db.variants,
  ...db.videos,
  ...db.downloads,
]) {
  assert(
    model.release !== "approved" && model.stage !== "published",
    `Unexpected approved/published item in private catalog: ${model.id ?? model.name}`,
  );
}

const releaseRun = spawnSync(process.execPath, ["scripts/release.mjs"], { encoding: "utf8" });
assert.equal(releaseRun.status, 2, `Expected release gate exit 2, got ${releaseRun.status}`);
assert(!fs.existsSync("release") || !fs.readdirSync("release").length, "release/ must remain empty");

console.log(
  `PASS private output inventory (${expectations.htmlRoutes} routes), media hashes, protected paths, and negative release test`,
);
