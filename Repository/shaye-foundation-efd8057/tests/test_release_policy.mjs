import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import { evaluatePublicRelease } from "../scripts/public-policy.mjs";

let passed = 0;
function test(label, fn) {
  fn();
  passed++;
  console.log("PASS " + label);
}

const shaA = "a".repeat(64);
const shaF = "f".repeat(64);
const shaV = "b".repeat(64);
const idA = "m-" + shaA.slice(0, 20);
const idF = "f-" + shaF.slice(0, 20);
const idV = "v-" + shaV.slice(0, 20);

function makeSynthetic() {
  return {
    policy: {
      version: "0.4.0",
      approvedRoutes: ["demo"],
      approvedAssets: [
        { id: idA, sha256: shaA, rights: "cleared", routes: ["demo"] },
        { id: idF, sha256: shaF, rights: "cleared", routes: ["demo"] },
        { id: idV, sha256: shaV, rights: "cleared", routes: ["demo"] },
      ],
      approvedFiles: ["demo/index.html"],
    },
    catalog: {
      pages: [
        {
          id: "demo",
          slug: "demo",
          kind: "case",
          stage: "published",
          rights: "cleared",
          images: [idA],
        },
      ],
      media: {
        [idA]: {
          id: idA,
          sha256: shaA,
          original: "demo/hero.webp",
          rights: "cleared",
          usages: [{ use: "demo", path: "demo/hero.webp", sha256: shaA, rights: "cleared", release: "HOLD" }],
        },
      },
      variants: [{ id: idF, sha256: shaF, outputSha256: shaF, rights: "cleared", parent: "rift" }],
      videos: [{ id: idV, sha256: shaV, outputSha256: shaV, poster: idA, rights: "cleared" }],
    },
    layouts: { demo: { modules: [{ type: "video", videos: [idV] }] } },
    site: { defaultDisplayFont: { id: idF } },
    routeLinks: { demo: ["/demo/"] },
  };
}

// Real publication policy must remain empty and exit 2
test("real publication.json is empty and scripts/release.mjs exits 2", () => {
  const realPolicy = JSON.parse(fs.readFileSync("content/publication.json", "utf8"));
  assert.deepEqual(realPolicy.approvedRoutes, []);
  assert.deepEqual(realPolicy.approvedAssets, []);
  assert.deepEqual(realPolicy.approvedFiles, []);
  const res = spawnSync(process.execPath, ["scripts/release.mjs"], { encoding: "utf8" });
  assert.equal(res.status, 2);
});

test("synthetic fully-cleared single route passes dry-run", () => {
  const out = evaluatePublicRelease(makeSynthetic());
  assert.equal(out.allowed, true);
  assert.equal(out.code, 0);
  assert.equal(out.blockers.length, 0);
});

test("legacy approvedFiles without approvedRoutes fails closed", () => {
  const fx = makeSynthetic();
  fx.policy.approvedRoutes = [];
  const out = evaluatePublicRelease(fx);
  assert.equal(out.allowed, false);
  assert.equal(out.code, 2);
});

test("missing asset approval in policy fails closed", () => {
  const fx = makeSynthetic();
  fx.policy.approvedAssets = fx.policy.approvedAssets.filter((x) => x.id !== idA);
  const out = evaluatePublicRelease(fx);
  assert.equal(out.allowed, false);
  assert(out.blockers.some((b) => b.includes(idA)));
});

test("restricted per-use right for route fails closed", () => {
  const fx = makeSynthetic();
  fx.catalog.media[idA].usages.push({
    use: "demo",
    path: "demo/alias.webp",
    sha256: shaA,
    rights: "restricted",
    release: "HOLD",
  });
  const out = evaluatePublicRelease(fx);
  assert.equal(out.allowed, false);
  assert(out.blockers.some((b) => b.includes("usage-rights-restricted")));
});

test("uncleared font dependency fails closed", () => {
  const fx = makeSynthetic();
  fx.catalog.variants[0].rights = "unknown";
  const out = evaluatePublicRelease(fx);
  assert.equal(out.allowed, false);
  assert(out.blockers.some((b) => b.includes(idF)));
});

test("forbidden .rar download in approvedFiles fails closed", () => {
  const fx = makeSynthetic();
  fx.policy.approvedFiles.push("downloads/demo.rar");
  const out = evaluatePublicRelease(fx);
  assert.equal(out.allowed, false);
  assert(out.blockers.some((b) => b.includes("forbidden-path-or-extension")));
});

test("link to unapproved route fails closed", () => {
  const fx = makeSynthetic();
  fx.routeLinks.demo.push("/private-draft/");
  const out = evaluatePublicRelease(fx);
  assert.equal(out.allowed, false);
  assert(out.blockers.some((b) => b.includes("link-to-unapproved:private-draft")));
});

test("asset SHA-256 mismatch fails closed", () => {
  const fx = makeSynthetic();
  fx.policy.approvedAssets[0].sha256 = "0".repeat(64);
  const out = evaluatePublicRelease(fx);
  assert.equal(out.allowed, false);
  assert(out.blockers.some((b) => b.includes("sha256-mismatch")));
});

console.log(`${passed}/${passed} public release policy tests passed`);
