import { build } from "astro";
import fs from "node:fs";
import path from "node:path";
import { validatePrivateAssets, verifyAssetHashes } from "./asset-guard.mjs";

process.env.ASTRO_TELEMETRY_DISABLED = "1";
const catalogPath = path.resolve(process.env.SHAYE_CATALOG_FILE || ".local/catalog.json");
const publicRoot = path.resolve(process.env.SHAYE_PUBLIC_DIR || ".local/public");
const db = JSON.parse(fs.readFileSync(catalogPath, "utf8"));
validatePrivateAssets(db, publicRoot);
verifyAssetHashes(db, publicRoot);
await build({});
