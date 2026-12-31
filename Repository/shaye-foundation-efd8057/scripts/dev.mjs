import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { validatePrivateAssets, verifyAssetHashes } from "./asset-guard.mjs";

process.env.ASTRO_TELEMETRY_DISABLED = "1";
const catalogPath = path.resolve(process.env.SHAYE_CATALOG_FILE || ".local/catalog.json");
const publicRoot = path.resolve(process.env.SHAYE_PUBLIC_DIR || ".local/public");
const db = JSON.parse(fs.readFileSync(catalogPath, "utf8"));
validatePrivateAssets(db, publicRoot);
verifyAssetHashes(db, publicRoot);

const astroBin = path.resolve(
  "node_modules",
  ".bin",
  process.platform === "win32" ? "astro.cmd" : "astro",
);
const child = spawn(astroBin, ["dev", "--host", "127.0.0.1"], {
  stdio: "inherit",
});
child.on("exit", (code) => process.exit(code ?? 0));
