import {readFileSync} from "node:fs";
import {fontsForRoute} from "../src/lib/media.ts";
import {validateCatalog} from "../src/lib/schema.ts";
import {portfolioSections, PRIMARY_NAV_SLUGS, FOOTER_NAV_SLUGS} from "../src/lib/routes.ts";
const {db, content} = JSON.parse(readFileSync(0, "utf8"));
const sections = portfolioSections(content.profile.name);
const {routes,discover,heroSlides} = validateCatalog({...content, catalog:db, softwareFeatures:content.software, sections});
const nav = slugs => slugs.flatMap(slug=>sections.filter(s=>s.slug===slug));
const site=content.site;
const fonts = Object.fromEntries(routes.map(({slug})=>[slug,fontsForRoute({
  slug, item:db.pages.find(x=>x.slug===slug), variants:db.variants,
  defaultDisplayFontId:site.defaultDisplayFont.id, labMotionFontId:site.labMotionFont.id,
  familyConfig:site.familyConfig
}).map(f=>f.id)]));
process.stdout.write(JSON.stringify({fonts,sections,routes,discover,heroSlides,header:nav(PRIMARY_NAV_SLUGS),footer:nav(FOOTER_NAV_SLUGS)}));
