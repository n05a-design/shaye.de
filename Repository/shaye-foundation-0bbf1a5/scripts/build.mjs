import { build } from "astro";

// shayePrivateGuard in astro.config.mjs runs validatePrivateAssets + verifyAssetHashes at astro:build:start.
process.env.ASTRO_TELEMETRY_DISABLED = "1";
await build({});
