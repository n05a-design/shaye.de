import fs from "node:fs";
import path from "node:path";
import { defineConfig } from "astro/config";
import { validatePrivateAssets, verifyAssetHashes } from "./scripts/asset-guard.mjs";

function runPrivateGuard() {
  const catalogPath = path.resolve(process.env.SHAYE_CATALOG_FILE || ".local/catalog.json");
  const publicRoot = path.resolve(process.env.SHAYE_PUBLIC_DIR || ".local/public");
  const db = JSON.parse(fs.readFileSync(catalogPath, "utf8"));
  validatePrivateAssets(db, publicRoot);
  verifyAssetHashes(db, publicRoot);
}

const shayePrivateGuard = {
  name: "shaye-private-guard",
  hooks: {
    "astro:server:start": () => runPrivateGuard(),
    "astro:build:start": () => runPrivateGuard(),
  },
};

export default defineConfig({
  output: "static",
  publicDir: process.env.SHAYE_PUBLIC_DIR || "./.local/public",
  outDir: process.env.SHAYE_OUT_DIR || "./dist",
  server: { host: "127.0.0.1" },
  devToolbar: { enabled: false },
  integrations: [shayePrivateGuard],
});
