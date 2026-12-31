import assert from "node:assert/strict";
import crypto from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { validatePrivateAssets, verifyAssetHashes } from "../scripts/asset-guard.mjs";

const sha = (buf) => crypto.createHash("sha256").update(buf).digest("hex");

const folder = fs.mkdtempSync(path.join(os.tmpdir(), "shaye-guard-"));
const root = path.join(folder, "public");
const media = path.join(root, "media");
const name = "m-" + "a".repeat(20) + "-16.webp";
const payload = Buffer.from("fixture-webp-bytes");
const db = {
  media: {
    x: {
      release: "HOLD",
      sizes: [{ url: "/media/" + name, sha256: sha(payload) }],
    },
  },
  videos: [],
  variants: [],
};

let passed = 0;
function test(label, fn) {
  fn();
  passed++;
  console.log("PASS " + label);
}

try {
  fs.mkdirSync(media, { recursive: true });
  fs.writeFileSync(path.join(media, name), payload);

  test("valid inventory", () => assert.equal(validatePrivateAssets(db, root), true));
  test("valid hashes", () => assert.equal(verifyAssetHashes(db, root), true));

  test("duplicate URL", () =>
    assert.throws(() => validatePrivateAssets({ ...db, media: { x: db.media.x, y: db.media.x } }, root)));
  test("malformed URL", () =>
    assert.throws(() =>
      validatePrivateAssets({ ...db, media: { x: { release: "HOLD", sizes: [{ url: "/other/" + name }] } } }, root),
    ));

  fs.writeFileSync(path.join(root, name), "wrong");
  test("extra root file", () => assert.throws(() => validatePrivateAssets(db, root)));
  fs.unlinkSync(path.join(root, name));

  fs.renameSync(path.join(media, name), path.join(root, name));
  test("wrong root placement", () => assert.throws(() => validatePrivateAssets(db, root)));
  fs.renameSync(path.join(root, name), path.join(media, name));

  fs.writeFileSync(path.join(media, "extra.webp"), "fixture");
  test("extra media", () => assert.throws(() => validatePrivateAssets(db, root)));
  fs.unlinkSync(path.join(media, "extra.webp"));

  // Hash tamper test (same filename, valid location, different bytes)
  fs.writeFileSync(path.join(media, name), "tampered-bytes");
  test("hash mismatch rejected", () => assert.throws(() => verifyAssetHashes(db, root)));
  fs.writeFileSync(path.join(media, name), payload);

  // Non-HOLD release flag rejected
  test("non-HOLD private asset rejected", () =>
    assert.throws(() =>
      verifyAssetHashes({ ...db, media: { x: { ...db.media.x, release: "approved" } } }, root),
    ));

  fs.unlinkSync(path.join(media, name));
  test("missing file", () => assert.throws(() => validatePrivateAssets(db, root)));

  fs.mkdirSync(path.join(media, name));
  test("directory posing as asset", () => assert.throws(() => validatePrivateAssets(db, root)));
  fs.rmdirSync(path.join(media, name));

  fs.writeFileSync(path.join(folder, "outside"), "fixture");
  fs.symlinkSync(path.join(folder, "outside"), path.join(media, name));
  test("file symlink", () => assert.throws(() => validatePrivateAssets(db, root)));
  fs.unlinkSync(path.join(media, name));

  fs.rmdirSync(media);
  fs.mkdirSync(path.join(folder, "elsewhere"));
  fs.writeFileSync(path.join(folder, "elsewhere", name), payload);
  fs.symlinkSync(path.join(folder, "elsewhere"), media);
  test("media directory symlink", () => assert.throws(() => validatePrivateAssets(db, root)));
  fs.unlinkSync(media);

  fs.rmdirSync(root);
  fs.symlinkSync(path.join(folder, "elsewhere"), root);
  test("public root symlink", () => assert.throws(() => validatePrivateAssets(db, root)));

  // Real catalog & .local/public check
  if (fs.existsSync(".local/catalog.json") && fs.existsSync(".local/public")) {
    const realDb = JSON.parse(fs.readFileSync(".local/catalog.json", "utf8"));
    test("real catalog inventory", () => assert.equal(validatePrivateAssets(realDb, ".local/public"), true));
    test("real catalog hashes", () => assert.equal(verifyAssetHashes(realDb, ".local/public"), true));
  }

  console.log(`${passed}/${passed} asset guard tests passed`);
} finally {
  fs.rmSync(folder, { recursive: true, force: true });
}
