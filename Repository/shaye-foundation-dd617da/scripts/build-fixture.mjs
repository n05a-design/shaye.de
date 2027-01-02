// Cross-platform synthetic fixture builder (no private SHAYE files required).
import { spawnSync } from "node:child_process";

const env = {
  ...process.env,
  SHAYE_CATALOG_FILE: "fixture/catalog.json",
  SHAYE_CONTENT_DIR: "fixture/content",
  SHAYE_PUBLIC_DIR: "fixture/public",
  SHAYE_OUT_DIR: process.env.SHAYE_FIXTURE_OUT || "dist-fixture",
  ASTRO_TELEMETRY_DISABLED: "1",
};

const run = spawnSync(process.execPath, ["scripts/build.mjs"], { env, stdio: "inherit" });
if (run.error) throw run.error;
process.exitCode = run.status ?? 1;
