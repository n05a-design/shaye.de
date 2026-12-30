// Private preview has zero approved public routes/assets in 0.4.0.
// Fails closed with exit 2 unless every transitive route, asset, font, video, and link is cleared.
import fs from "node:fs";
import { spawnSync } from "node:child_process";
import path from "node:path";
import { evaluatePublicRelease } from "./public-policy.mjs";

function release(profile) {
  const run = spawnSync(process.execPath, ["scripts/python.mjs", "-B", "scripts/release_e.py", profile],
    { stdio: "inherit" });
  if (run.error) throw run.error;
  process.exit(run.status ?? 1);
}

const args = process.argv.slice(2);
if (args.length) {
  if (args.length === 1 && args[0] === "--public") release("PUBLIC");
  if (args.length === 1 && args[0] === "--synthetic") release("SYNTHETIC_ONLY");
  if (args.length === 1 && args[0] === "--private-static") release("PRIVATE_STATIC");
  console.error("BLOCKED: unknown release profile");
  process.exit(2);
}

const contentDir = path.resolve(process.env.SHAYE_CONTENT_DIR || "content");
const catalogFile = path.resolve(process.env.SHAYE_CATALOG_FILE || ".local/catalog.json");
const policy = JSON.parse(fs.readFileSync(path.join(contentDir, "publication.json"), "utf8"));

const hasFiles = Array.isArray(policy.approvedFiles) && policy.approvedFiles.length > 0;
const hasRoutes = Array.isArray(policy.approvedRoutes) && policy.approvedRoutes.length > 0;
if (!hasFiles && !hasRoutes) {
  console.error("BLOCKED: no routes or files approved. Private dist must stay local.");
  process.exitCode = 2;
} else {
  try {
    const { validateCatalog } = await import("../src/lib/schema.ts");
    const { SECTIONS } = await import("../src/lib/routes.ts");
    const read = key => JSON.parse(fs.readFileSync(path.join(contentDir,key+".json"),"utf8"));
    validateCatalog({catalog: JSON.parse(fs.readFileSync(catalogFile,"utf8")), sections:SECTIONS,
      ...Object.fromEntries(["projects","editorial","layouts","journal","plates","studies","profile","captions","site"].map(k=>[k,read(k)])),
      softwareFeatures:read("software")});
  } catch {
    console.error("BLOCKED: catalog validation failed");
    process.exit(2);
  }
  const catalog = JSON.parse(fs.readFileSync(catalogFile, "utf8"));
  const layouts = JSON.parse(fs.readFileSync(path.join(contentDir, "layouts.json"), "utf8"));
  const site = JSON.parse(fs.readFileSync(path.join(contentDir, "site.json"), "utf8"));
  const result = evaluatePublicRelease({ policy, catalog, layouts, site, routeLinks: {} });
  if (!result.allowed) {
    console.error(result.reason);
    for (const b of result.blockers.slice(0, 20)) console.error(" -", b);
    process.exitCode = result.code;
  } else {
    release("HOLD");
  }
}
