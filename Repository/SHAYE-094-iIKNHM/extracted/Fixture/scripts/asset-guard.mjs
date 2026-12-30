// Exact private asset inventory & hash guard (D22, D32).
// validatePrivateAssets() validates relative paths, file types, and directory boundaries.
// verifyAssetHashes() validates SHA-256 hashes and HOLD status separately.
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";

const imagePattern = /^\/media\/m-[0-9a-f]{20}-[1-9][0-9]*\.webp$/;
const videoPattern = /^\/media\/v-[0-9a-f]{20}\.webm$/;
const fontPattern = /^f-[0-9a-f]{20}$/;
const shaPattern = /^[0-9a-f]{64}$/;

export function collectExpectedAssets(db) {
  const expected = new Map(); // relative path "media/..." -> { sha256, release, kind }
  const add = (url, pattern, meta) => {
    if (typeof url !== "string" || !pattern.test(url)) {
      throw new Error("Invalid asset URL: " + url);
    }
    const relative = url.slice(1);
    if (expected.has(relative)) {
      throw new Error("Duplicate asset path: " + relative);
    }
    expected.set(relative, meta);
  };
  for (const media of Object.values(db.media)) {
    for (const size of media.sizes) {
      add(size.url, imagePattern, {
        sha256: size.sha256,
        release: media.release,
        kind: "image",
      });
    }
  }
  for (const video of db.videos) {
    add(video.url, videoPattern, {
      sha256: video.outputSha256,
      release: video.release,
      kind: "video",
    });
  }
  for (const font of db.variants) {
    if (!fontPattern.test(font.id)) {
      throw new Error("Invalid font ID: " + font.id);
    }
    add("/media/" + font.id + ".woff2", /^\/media\/f-[0-9a-f]{20}\.woff2$/, {
      sha256: font.outputSha256 ?? font.sha256,
      release: font.release,
      kind: "font",
    });
  }
  return expected;
}

export function validatePrivateAssets(db, publicRoot) {
  const expected = new Set(collectExpectedAssets(db).keys());
  const root = path.resolve(publicRoot);
  const rootStat = fs.lstatSync(root);
  if (rootStat.isSymbolicLink() || !rootStat.isDirectory()) {
    throw new Error("Invalid public root: " + publicRoot);
  }
  for (const entry of fs.readdirSync(root)) {
    if (entry !== "media") {
      throw new Error("Unexpected root entry: " + entry);
    }
  }
  const mediaDir = path.join(root, "media");
  const mediaStat = fs.lstatSync(mediaDir);
  if (mediaStat.isSymbolicLink() || !mediaStat.isDirectory()) {
    throw new Error("Invalid media directory: " + mediaDir);
  }
  for (const file of fs.readdirSync(mediaDir)) {
    const rel = "media/" + file;
    const st = fs.lstatSync(path.join(mediaDir, file));
    if (!st.isFile() || st.isSymbolicLink() || !expected.delete(rel)) {
      throw new Error("Unexpected media: " + rel);
    }
  }
  if (expected.size) {
    throw new Error("Missing media: " + [...expected].join(", "));
  }
  return true;
}

export function verifyAssetHashes(db, publicRoot) {
  const expected = collectExpectedAssets(db);
  const root = path.resolve(publicRoot);
  for (const [rel, meta] of expected.entries()) {
    if (meta.release !== "HOLD") {
      throw new Error(`Unexpected non-HOLD private asset: ${rel} (${meta.release})`);
    }
    if (typeof meta.sha256 !== "string" || !shaPattern.test(meta.sha256)) {
      throw new Error(`Missing or invalid expected SHA-256 for ${rel}`);
    }
    const full = path.join(root, rel);
    const data = fs.readFileSync(full);
    const actual = crypto.createHash("sha256").update(data).digest("hex");
    if (actual !== meta.sha256) {
      throw new Error(`Asset hash mismatch for ${rel}: ${actual} != ${meta.sha256}`);
    }
  }
  return true;
}
