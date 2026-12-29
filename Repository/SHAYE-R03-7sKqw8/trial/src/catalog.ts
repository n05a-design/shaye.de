import { projection } from "./render.ts";
import fs from "node:fs";
import path from "node:path";
import { validateCatalog, headings, type Entry } from "./lib/schema.ts";
import { portfolioSections, SECTIONS, PRIMARY_NAV_SLUGS, FOOTER_NAV_SLUGS, link, activeSectionFor } from "./lib/routes.ts";
import { buildRouteFontCSS, axisLabel } from "./lib/media.ts";
import { discoverCategories } from "./lib/discovery.ts";

export const distributionOrigin = projection.origin;
const contentDir = projection.distribution ? path.resolve("content") : path.resolve(process.env.SHAYE_CONTENT_DIR || "content");
const catalogFile = projection.distribution ? path.resolve("catalog.json") : path.resolve(process.env.SHAYE_CATALOG_FILE || ".local/catalog.json");

function readJson(filePath: string): unknown {
  return JSON.parse(fs.readFileSync(filePath, "utf8"));
}

const profileData = readJson(path.join(contentDir, "profile.json"));
const validated = validateCatalog({
  catalog: readJson(catalogFile),
  projects: readJson(path.join(contentDir, "projects.json")),
  editorial: readJson(path.join(contentDir, "editorial.json")),
  layouts: readJson(path.join(contentDir, "layouts.json")),
  journal: readJson(path.join(contentDir, "journal.json")),
  plates: readJson(path.join(contentDir, "plates.json")),
  studies: readJson(path.join(contentDir, "studies.json")),
  profile: profileData,
  captions: readJson(path.join(contentDir, "captions.json")),
  softwareFeatures: readJson(path.join(contentDir, "software.json")),
  site: readJson(path.join(contentDir, "site.json")),
  sections: projection.distribution ? portfolioSections((profileData as { name: string }).name) : SECTIONS,
});

export const {
  db,
  software,
  editorial,
  layouts,
  topics,
  plates,
  studies: lab,
  profile,
  captions,
  softwareFeatures,
  site,
  heroSlides,
  sections,
  routes,
  discover,
  seriesPhotos,
  casePhotos,
  photos,
} = validated;

export { headings, link, activeSectionFor, PRIMARY_NAV_SLUGS, FOOTER_NAV_SLUGS, buildRouteFontCSS, axisLabel, discoverCategories };
export type { Entry };

export const group = (kind: Entry["kind"]) => db.pages.filter((x) => x.kind === kind);
export const entry = (key: string): Entry => {
  const found = db.pages.find((x) => x.id === key);
  if (!found) throw new Error(`Unknown page ID: ${key}`);
  return found;
};
export const captionFor = (pageId: string, assetId: string): string | undefined =>
  captions[pageId]?.[assetId];
export const videoById = (vid: string) => {
  const found = db.videos.find((v) => v.id === vid);
  if (!found) throw new Error(`Unknown video ID: ${vid}`);
  return found;
};
export const variantById = (fid: string) => {
  const found = db.variants.find((v) => v.id === fid);
  if (!found) throw new Error(`Unknown variant ID: ${fid}`);
  return found;
};
export const primaryNav = PRIMARY_NAV_SLUGS.flatMap((slug) => sections.filter((s) => s.slug === slug));
export const footerNav = FOOTER_NAV_SLUGS.filter(s => !projection.distribution || s !== "system").map((s) => sections.find((x) => x.slug === s)!);
