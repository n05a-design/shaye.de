import { coverAssetFor } from "./media.ts";
import { z } from "zod";

export const idSchema = z.string().regex(/^[a-z0-9-]+$/);
export const mediaIdSchema = z.string().regex(/^m-[0-9a-f]{20}$/);
export const fontIdSchema = z.string().regex(/^f-[0-9a-f]{20}$/);
export const videoIdSchema = z.string().regex(/^v-[0-9a-f]{20}$/);
export const hashSchema = z.string().regex(/^[a-f0-9]{64}$/);
export const commitSchema = z.string().regex(/^[0-9a-f]{40,64}$/);
export const stageSchema = z.enum(["raw", "normalized", "reviewed", "published"]);
export const rightsSchema = z.enum(["unknown", "restricted", "cleared"]);
export const positiveInt = z.number().int().positive();

const RIGHTS_RANK: Record<z.infer<typeof rightsSchema>, number> = {
  cleared: 0,
  unknown: 1,
  restricted: 2,
};

function checkAllowedExternalUrl(raw: string, allowedHosts: readonly string[]): boolean {
  try {
    const u = new URL(raw);
    if (u.protocol !== "https:") return false;
    return allowedHosts.includes(u.hostname);
  } catch {
    return false;
  }
}

export const allowedHttpsUrl = (hosts: readonly string[]) =>
  z.string().refine((val) => checkAllowedExternalUrl(val, hosts), {
    message: `URL must use https: and one of [${hosts.join(", ")}]`,
  });

export const emailSchema = z.string().regex(/^[^\s@]+@[^\s@]+\.[^\s@]+$/);

export const mediaUsageSchema = z.object({
  use: z.string().min(1),
  path: z.string().min(1),
  sha256: hashSchema,
  rights: rightsSchema,
  release: z.literal("HOLD"),
});

export const mediaSizeSchema = z.object({
  width: positiveInt,
  height: positiveInt,
  url: z.string().regex(/^\/media\/m-[0-9a-f]{20}-[1-9][0-9]*\.webp$/),
  sha256: hashSchema,
  bytes: positiveInt,
});

export const mediaSchema = z.object({
  id: mediaIdSchema,
  sha256: hashSchema,
  original: z.string().min(1),
  format: z.string().min(1).optional(),
  uses: z.array(z.string().min(1)).nonempty().optional(),
  aliases: z.array(z.string().min(1)).nonempty().optional(),
  usages: z.array(mediaUsageSchema).nonempty(),
  rights: rightsSchema,
  release: z.literal("HOLD"),
  sizes: z.array(mediaSizeSchema).nonempty(),
});

const requiredText = z.string().trim().min(1);
const progress = z.enum(["draft","reviewed","ready","approved","published","withdrawn"]);
const workContext = z.strictObject({
  employer: requiredText, period: requiredText, context: requiredText, role: requiredText,
  contribution: requiredText, team: requiredText.optional(), result: requiredText.optional(),
  employerEvidence: requiredText.optional(), audience: z.enum(["private","application","portfolio"]),
  editorial: progress, confidentialityChecked: z.boolean()
});
const marketing = z.strictObject({
  editorial: progress, version: requiredText, purpose: requiredText, audience: requiredText,
  role: requiredText, short: requiredText, description: requiredText,
  limitations: requiredText, materials: z.array(hashSchema), verifiedHead: commitSchema,
  screenshotVersion: requiredText, linksChecked: z.boolean(), linkEvidence: requiredText.optional()
});
export const pageSchema = z.object({
  id: idSchema,
  slug: z.string().regex(/^[a-z0-9-]+(\/[a-z0-9-]+)*$/),
  title: z.string().min(1),
  professional: workContext.optional(),
  weight: z.number().int().optional(),
  alt: z.record(mediaIdSchema, requiredText).optional(),
  tags: z.array(requiredText).optional(),
  kind: z.enum(["case", "series", "family", "post", "profile", "experiment"]),
  summary: z.string(),
  stage: stageSchema,
  rights: rightsSchema,
  images: z.array(mediaIdSchema),
  source: z.string().min(1),
});

export const variantSchema = z.object({
  id: fontIdSchema,
  parent: idSchema,
  name: z.string().min(1),
  original: z.string().min(1),
  version: z.string(),
  sha256: hashSchema,
  outputSha256: hashSchema,
  rights: rightsSchema,
  release: z.literal("HOLD"),
  codes: z.array(z.number().int().min(0).max(0x10ffff)).nonempty(),
  axes: z.record(
    z.string().length(4),
    z
      .tuple([z.number(), z.number(), z.number()])
      .refine(([lo, d, hi]) => lo <= d && d <= hi, {
        message: "Axis default must lie within [min, max]",
      }),
  ),
});

export const videoSchema = z.object({
  id: videoIdSchema,
  url: z.string().regex(/^\/media\/v-[0-9a-f]{20}\.webm$/),
  original: z.string().min(1),
  sha256: hashSchema,
  outputSha256: hashSchema,
  duration: z.number().positive(),
  codec: z.string().min(1),
  poster: mediaIdSchema,
  rights: rightsSchema,
  release: z.literal("HOLD"),
});

export const downloadSchema = z.object({
  id: idSchema,
  name: z.string().min(1),
  bytes: positiveInt,
  sha256: hashSchema,
  rights: rightsSchema,
});

export const screenshotSpecSchema = z.object({
  repo: z.string().regex(/^n05a-design\/[a-z0-9-]+$/),
  commit: commitSchema,
  path: z.string().min(1).refine((p) => !p.startsWith("/") && !p.includes("..") && !p.includes("\\")),
  blobSha: commitSchema,
  sha256: hashSchema,
});

export const projectSchema = z.object({
  marketing: marketing.optional(),
  weight: z.number().int().optional(),
  id: idSchema,
  title: z.string().min(1),
  summary: z.string().min(1),
  tech: z.array(z.string()),
  license: z.string().nullable(),
  url: allowedHttpsUrl(["github.com"]),
  docs: allowedHttpsUrl(["github.com"]).nullable(),
  release: z.array(allowedHttpsUrl(["github.com"])),
  downloads: z.array(allowedHttpsUrl(["github.com"])),
  screenshots: z.array(screenshotSpecSchema),
  head: commitSchema,
  created: z.iso.date(),
  pushed: z.iso.date(),
  status: z.string().min(1),
  checked: z.iso.date(),
});

export const catalogSchema = z.object({
  pages: z.array(pageSchema),
  media: z.record(mediaIdSchema, mediaSchema),
  variants: z.array(variantSchema),
  downloads: z.array(downloadSchema),
  videos: z.array(videoSchema),
  shots: z.record(idSchema, mediaIdSchema),
});

export const headings = {
  context: "Ausgangslage",
  challenge: "Aufgabe",
  research: "Recherche",
  strategy: "Strategie",
  idea: "Leitidee",
  direction: "Creative Direction",
  system: "Designsystem",
  execution: "Umsetzung",
  outcome: "Ergebnis",
  role: "Eigene Rolle",
  responsibility: "Verantwortung",
} as const;

export const editorialSchema = z.record(
  idSchema,
  z.object({
    label: z.string().min(1),
    originStatus: z.enum(["concept_unconfirmed", "archive_draft", "confirmed"]).default("archive_draft"),
    roleConfirmed: z.boolean().default(false),
    outcomeConfirmed: z.boolean().default(false),
    sections: z.partialRecord(z.enum(Object.keys(headings) as [keyof typeof headings, ...(keyof typeof headings)[]]), z.string().min(1)),
  }),
);

export const caseModuleSchema = z.discriminatedUnion("type", [
  z.object({ type: z.literal("cover"), asset: mediaIdSchema, crop: z.enum(["cover", "contain"]).optional(), focal: z.tuple([z.number().min(0).max(100), z.number().min(0).max(100)]).optional(), caption: z.string().optional() }),
  z.object({ type: z.literal("split"), asset: mediaIdSchema, crop: z.enum(["cover", "contain"]).optional(), focal: z.tuple([z.number().min(0).max(100), z.number().min(0).max(100)]).optional(), caption: z.string().optional() }),
  z.object({ type: z.literal("poster"), asset: mediaIdSchema, crop: z.enum(["cover", "contain"]).optional(), focal: z.tuple([z.number().min(0).max(100), z.number().min(0).max(100)]).optional(), caption: z.string().optional() }),
  z.object({ type: z.literal("overview") }),
  z.object({ type: z.literal("palette"), asset: mediaIdSchema, title: z.string().optional(), caption: z.string().optional() }),
  z.object({ type: z.literal("type"), asset: mediaIdSchema, title: z.string().optional(), caption: z.string().optional() }),
  z.object({ type: z.literal("full"), asset: mediaIdSchema, title: z.string().optional(), caption: z.string().optional() }),
  z.object({ type: z.literal("comparison"), title: z.string().optional(), assets: z.array(mediaIdSchema).min(2) }),
  z.object({ type: z.literal("grid"), title: z.string().optional(), assets: z.array(mediaIdSchema).min(1) }),
  z.object({ type: z.literal("process"), title: z.string().optional(), assets: z.array(mediaIdSchema).min(1) }),
  z.object({ type: z.literal("sketch"), title: z.string().optional(), assets: z.array(mediaIdSchema).min(1) }),
  z.object({ type: z.literal("moodboard"), title: z.string().optional(), assets: z.array(mediaIdSchema).min(1) }),
  z.object({ type: z.literal("spreads"), title: z.string().optional(), assets: z.array(mediaIdSchema).min(1) }),
  z.object({ type: z.literal("video"), title: z.string().optional(), videos: z.array(videoIdSchema).min(1) }),
  z.object({ type: z.literal("system") }),
  z.object({ type: z.literal("closing") }),
]);

export const caseLayoutSchema = z.object({
  tone: z.enum(["identity", "cobalt", "monochrome", "signal", "steel", "carbon", "surface"]),
  modules: z.array(caseModuleSchema).nonempty(),
});

export const layoutsSchema = z.record(idSchema, caseLayoutSchema);

export const studySchema = z.object({
  title: z.string().min(1),
  label: z.string().min(1),
  mode: z.enum(["buttons", "text", "image", "video", "type", "archive"]),
  asset: mediaIdSchema.optional(),
  video: videoIdSchema.optional(),
  font: fontIdSchema.optional(),
});

export const studiesSchema = z.record(idSchema, studySchema);

export const fontRequirementSchema = z.object({
  id: fontIdSchema,
  requiredAxes: z.array(z.string().length(4)),
});

export const siteSchema = z.object({
  defaultDisplayFont: fontRequirementSchema,
  labMotionFont: fontRequirementSchema,
  heroSlides: z
    .array(
      z.union([
        // Existing studio and fixture data use the original series form.
        z.strictObject({ series: idSchema, asset: mediaIdSchema, alt: requiredText }),
        z.strictObject({
          target: idSchema,
          kind: z.enum(["case", "series", "family", "post", "software"]),
          asset: mediaIdSchema,
          alt: requiredText,
          scope: z.enum(["private", "distribution"]),
        }),
      ]),
    )
    .min(1),
  curatedCases: z.array(idSchema).min(1),
  curatedFoundry: idSchema,
  systemDemo: z.object({
    caseId: idSchema,
    seriesId: idSchema,
    familyId: idSchema,
  }),
  familyConfig: z.record(
    idSchema,
    z.object({
      primaryVariant: fontIdSchema,
      pairedFamily: idSchema,
    }),
  ),
  seriesCovers: z.record(idSchema, mediaIdSchema),
  postCovers: z.record(idSchema, mediaIdSchema),
});

export const topicsSchema = z.record(idSchema, z.array(z.string().min(1)).nonempty());
export const platesSchema = z.record(idSchema, z.array(z.string().min(1)));

const factListSchema = z.array(
  z.object({
    period: z.string(),
    text: z.string(),
    evidence: z.string().min(1),
    approved: z.boolean(),
  }),
);

export const profileSchema = z.object({
  name: z.string().min(1),
  positioning: z.string().min(1),
  contact: z.object({
    email: emailSchema,
    note: z.string().min(1),
  }),
  career: factListSchema,
  education: factListSchema,
  skills: factListSchema,
  responsibilities: factListSchema,
  cv: z.null(),
  portfolio: z.null(),
});

export const captionsSchema = z.record(idSchema, z.record(mediaIdSchema, z.string().min(1)));
export const softwareFeaturesSchema = z.record(idSchema, z.array(z.string().min(1)).min(2));

export const sectionSchema = z.object({
  slug: z.string(),
  title: z.string().min(1),
  summary: z.string().min(1),
});

export type Entry = z.infer<typeof pageSchema>;
export type CaseModule = z.infer<typeof caseModuleSchema>;
export type CaseLayout = z.infer<typeof caseLayoutSchema>;
export type MediaRecord = z.infer<typeof mediaSchema>;
export type VideoRecord = z.infer<typeof videoSchema>;
export type FontVariant = z.infer<typeof variantSchema>;
export type SoftwareProject = z.infer<typeof projectSchema>;

export interface RawBundle {
  catalog: unknown;
  projects: unknown;
  editorial: unknown;
  layouts: unknown;
  journal: unknown;
  plates: unknown;
  studies: unknown;
  profile: unknown;
  captions: unknown;
  softwareFeatures: unknown;
  site: unknown;
  sections: unknown;
}

export function assertUnique(label: string, values: string[]): void {
  const seen = new Set<string>();
  for (const val of values) {
    if (seen.has(val)) {
      throw new Error(`Duplicate ${label}: ${val}`);
    }
    seen.add(val);
  }
}

export function portfolioOrder<T extends {id:string;weight?:number}>(items:T[]) {
  // Unweighted entries retain the editorial order, including manual Studio moves.
  return [...items].sort((a,b)=>(b.weight ?? 0)-(a.weight ?? 0));
}

export function softwareReady(p: SoftwareProject) {
  const m = p.marketing;
  return !!(m && ["ready","approved","published"].includes(m.editorial) && m.verifiedHead===p.head &&
    m.linksChecked && m.linkEvidence && m.version===m.screenshotVersion && p.screenshots.length &&
    p.license && m.materials.length);
}

export function validateCatalog(raw: RawBundle) {
  const db = catalogSchema.parse(raw.catalog);
  const software = z.array(projectSchema).parse(raw.projects);
  const editorial = editorialSchema.parse(raw.editorial);
  const layouts = layoutsSchema.parse(raw.layouts);
  const topics = topicsSchema.parse(raw.journal);
  const plates = platesSchema.parse(raw.plates);
  const studies = studiesSchema.parse(raw.studies);
  const profile = profileSchema.parse(raw.profile);
  const captions = captionsSchema.parse(raw.captions);
  const softwareFeatures = softwareFeaturesSchema.parse(raw.softwareFeatures);
  const site = siteSchema.parse(raw.site);
  const sections = z.array(sectionSchema).parse(raw.sections);

  const pageById = new Map(db.pages.map((p) => [p.id, p]));
  const variantById = new Map(db.variants.map((v) => [v.id, v]));
  const videoById = new Map(db.videos.map((v) => [v.id, v]));
  const group = (kind: Entry["kind"]) => db.pages.filter((x) => x.kind === kind);

  for (const p of db.pages) {
    if (p.professional && p.kind!=="case") throw new Error("Professional work requires a case");
    if (p.alt && (p.kind!=="series" || Object.keys(p.alt).some(id=>!p.images.includes(id))))
      throw new Error("Unbound series alt text");
  }
  // Hash bindings and strictest-rights invariants for media (D29, D20)
  for (const [key, value] of Object.entries(db.media)) {
    if (value.id !== key) {
      throw new Error(`Media key mismatch: ${key} != ${value.id}`);
    }
    const expectedId = "m-" + value.sha256.slice(0, 20);
    if (key !== expectedId) {
      throw new Error(`Media ID not bound to SHA-256: ${key} != ${expectedId}`);
    }
    let prevWidth = 0;
    for (const s of value.sizes) {
      if (s.width <= prevWidth) {
        throw new Error(`Media sizes not strictly ascending for ${key}`);
      }
      prevWidth = s.width;
      const expectedUrl = `/media/${key}-${s.width}.webp`;
      if (s.url !== expectedUrl) {
        throw new Error(`Media size URL mismatch for ${key}: ${s.url} != ${expectedUrl}`);
      }
    }
    let maxRank = -1;
    for (const u of value.usages) {
      if (u.sha256 !== value.sha256) {
        throw new Error(`Media usage SHA mismatch for ${key}: ${u.path}`);
      }
      maxRank = Math.max(maxRank, RIGHTS_RANK[u.rights]);
    }
    if (RIGHTS_RANK[value.rights] < maxRank) {
      throw new Error(`Media aggregate rights weaker than usage rights for ${key}`);
    }
  }

  // Font hash bindings & parent checks (D29)
  for (const v of db.variants) {
    const expectedId = "f-" + v.sha256.slice(0, 20);
    if (v.id !== expectedId) {
      throw new Error(`Font ID not bound to SHA-256: ${v.id} != ${expectedId}`);
    }
    const parent = pageById.get(v.parent);
    if (!parent || parent.kind !== "family") {
      throw new Error(`Font variant ${v.name} references invalid family ${v.parent}`);
    }
  }

  // Video hash bindings & poster checks (D29)
  for (const v of db.videos) {
    const expectedId = "v-" + v.sha256.slice(0, 20);
    if (v.id !== expectedId) {
      throw new Error(`Video ID not bound to SHA-256: ${v.id} != ${expectedId}`);
    }
    if (v.url !== `/media/${v.id}.webm`) {
      throw new Error(`Video URL mismatch for ${v.id}: ${v.url}`);
    }
    if (!db.media[v.poster]) {
      throw new Error(`Video ${v.id} references missing poster ${v.poster}`);
    }
  }

  // Required site fonts & axes (R01, D30)
  for (const [label, req] of [
    ["defaultDisplayFont", site.defaultDisplayFont],
    ["labMotionFont", site.labMotionFont],
  ] as const) {
    const variant = variantById.get(req.id);
    if (!variant) {
      throw new Error(`${label} references missing variant ${req.id}`);
    }
    for (const axis of req.requiredAxes) {
      if (!(axis in variant.axes)) {
        throw new Error(`${label} (${req.id}) missing required axis ${axis}`);
      }
    }
  }

  // Hero slides, curated cases, foundry, covers (R01, D30)
  const heroSlides = site.heroSlides.map((slide) => {
    const id = "series" in slide ? slide.series : slide.target;
    const kind = "series" in slide ? "series" : slide.kind;
    const scope = "series" in slide ? "private" : slide.scope;
    const { asset, alt } = slide;
    if (!db.media[asset]) throw new Error(`Unknown hero asset ${asset}`);
    if (kind === "software") {
      const project = software.find((p) => p.id === id);
      if (!project || db.shots[id] !== asset) throw new Error(`Invalid software slide ${id}`);
      return { id, kind, asset, alt, scope, title: project.title, slug: "projects/" + id };
    }
    const page = pageById.get(id);
    if (!page || page.kind !== kind || !page.images.includes(asset) ||
        (page.professional && (page.professional.audience !== "portfolio" ||
          page.professional.editorial === "withdrawn"))) {
      throw new Error(`Invalid hero slide ${kind}/${id}`);
    }
    return { id, kind, asset, alt, scope, title: page.title, slug: page.slug };
  });
  assertUnique("hero slides", heroSlides.map((s) => s.asset));
  const distributionSlides = heroSlides.filter((slide) => slide.scope === "distribution");
  for (const slide of distributionSlides) {
    if (db.media[slide.asset].rights === "restricted" ||
        pageById.get(slide.id)?.rights === "restricted") {
      throw new Error(`Restricted distribution slide ${slide.id}`);
    }
  }
  for (const cid of site.curatedCases) {
    const p = pageById.get(cid);
    if (!p || p.kind !== "case") {
      throw new Error(`Curated case invalid: ${cid}`);
    }
  }
  assertUnique("curatedCases", site.curatedCases);
  if (pageById.get(site.curatedFoundry)?.kind !== "family") {
    throw new Error(`Curated foundry invalid: ${site.curatedFoundry}`);
  }
  if (pageById.get(site.systemDemo.caseId)?.kind !== "case") {
    throw new Error(`System demo caseId invalid: ${site.systemDemo.caseId}`);
  }
  if (pageById.get(site.systemDemo.seriesId)?.kind !== "series") {
    throw new Error(`System demo seriesId invalid: ${site.systemDemo.seriesId}`);
  }
  if (pageById.get(site.systemDemo.familyId)?.kind !== "family") {
    throw new Error(`System demo familyId invalid: ${site.systemDemo.familyId}`);
  }
  for (const fam of group("family")) {
    const cfg = site.familyConfig[fam.id];
    if (!cfg) throw new Error(`Missing familyConfig for ${fam.id}`);
    const pv = variantById.get(cfg.primaryVariant);
    if (!pv || pv.parent !== fam.id) {
      throw new Error(`familyConfig.primaryVariant invalid for ${fam.id}: ${cfg.primaryVariant}`);
    }
    if (pageById.get(cfg.pairedFamily)?.kind !== "family" || cfg.pairedFamily === fam.id) {
      throw new Error(`familyConfig.pairedFamily invalid for ${fam.id}: ${cfg.pairedFamily}`);
    }
  }
  for (const s of group("series")) {
    const cover = site.seriesCovers[s.id];
    if (!cover || !db.media[cover] || !s.images.includes(cover)) {
      throw new Error(`seriesCovers invalid for ${s.id}: ${cover}`);
    }
  }
  for (const post of group("post")) {
    const cover = site.postCovers[post.id];
    if (!cover || !db.media[cover] || !post.images.includes(cover)) {
      throw new Error(`postCovers invalid for ${post.id}: ${cover}`);
    }
  }

  // Case study modules validation (R01, D30)
  for (const p of group("case")) {
    if (!editorial[p.id]) throw new Error(`Missing editorial entry for case ${p.id}`);
    const layout = layouts[p.id];
    if (!layout) throw new Error(`Missing layout entry for case ${p.id}`);
    const firstType = layout.modules[0].type;
    if (!["split", "poster", "cover"].includes(firstType)) {
      throw new Error(`Case ${p.id} must begin with split/poster/cover hero, got ${firstType}`);
    }
    for (const mod of layout.modules) {
      if ("asset" in mod) {
        if (!db.media[mod.asset] || !p.images.includes(mod.asset)) {
          throw new Error(`Case ${p.id} module ${mod.type} references invalid asset ${mod.asset}`);
        }
      }
      if ("assets" in mod) {
        assertUnique(`case ${p.id} module ${mod.type} assets`, mod.assets);
        for (const a of mod.assets) {
          if (!db.media[a] || !p.images.includes(a)) {
            throw new Error(`Case ${p.id} module ${mod.type} references invalid asset ${a}`);
          }
        }
      }
      if (mod.type === "video") {
        assertUnique(`case ${p.id} videos`, mod.videos);
        for (const vid of mod.videos) {
          if (!videoById.has(vid)) {
            throw new Error(`Case ${p.id} references missing video ${vid}`);
          }
        }
      }
      if (mod.type === "system" && !editorial[p.id].sections.system) {
        throw new Error(`Case ${p.id} declares system module without editorial.sections.system`);
      }
      if (mod.type === "closing" && !editorial[p.id].sections.outcome) {
        throw new Error(`Case ${p.id} declares closing module without editorial.sections.outcome`);
      }
    }
  }

  // Pages & fail-closed publication checks (D30, R09)
  for (const p of db.pages) {
    if (p.images.some((k) => !db.media[k])) {
      throw new Error(`Page ${p.id} references missing media`);
    }
    if (p.kind === "family" && !db.variants.some((v) => v.parent === p.id)) {
      throw new Error(`Family ${p.id} has no font variants`);
    }
    if (p.kind === "post") {
      if (!topics[p.slug.slice(5)]) throw new Error(`Missing journal topics for ${p.id}`);
      if (plates[p.id]?.length !== p.images.length) {
        throw new Error(`Plates length mismatch for ${p.id}`);
      }
    }
    if (p.stage === "published" && p.rights !== "cleared") {
      throw new Error(`Page ${p.id} marked published without cleared rights`);
    }
  }

  // Lab studies validation
  for (const [key, st] of Object.entries(studies)) {
    const exp = pageById.get(key);
    if (!exp || exp.kind !== "experiment") {
      throw new Error(`Study ${key} missing matching experiment page`);
    }
    if (st.asset && !db.media[st.asset]) {
      throw new Error(`Study ${key} references missing asset ${st.asset}`);
    }
    if (st.video && !videoById.has(st.video)) {
      throw new Error(`Study ${key} references missing video ${st.video}`);
    }
    if (st.font && !variantById.has(st.font)) {
      throw new Error(`Study ${key} references missing font ${st.font}`);
    }
    if (st.mode === "video" && !st.video) {
      throw new Error(`Video study ${key} requires explicit video ID`);
    }
    if (st.mode === "type" && !st.font) {
      throw new Error(`Type study ${key} requires explicit font ID`);
    }
    if (["buttons", "text", "image"].includes(st.mode) && !st.asset) {
      throw new Error(`Study ${key} (mode=${st.mode}) requires explicit asset ID`);
    }
  }

  // Software screenshots & features
  for (const x of software) {
    if (!softwareFeatures[x.id]) {
      throw new Error(`Missing software features for ${x.id}`);
    }
    if (x.screenshots.length && (!db.shots[x.id] || !db.media[db.shots[x.id]])) {
      throw new Error(`Missing shot media for software ${x.id}`);
    }
  }

  // Separate seriesPhotos and casePhotos with strict caption checks
  const photoSchema = z.object({
    id: idSchema,
    asset: mediaIdSchema,
    series: idSchema,
    caption: z.string().min(1),
  });
  const seriesPhotos = group("series").flatMap((p) =>
    p.images.map((asset) =>
      photoSchema.parse({
        id: `${p.id}-${asset}`,
        asset,
        series: p.id,
        caption: captions[p.id]?.[asset],
      }),
    ),
  );
  const casePhotos = group("case").flatMap((p) =>
    p.images.map((asset) =>
      photoSchema.parse({
        id: `${p.id}-${asset}`,
        asset,
        series: p.id,
        caption: captions[p.id]?.[asset],
      }),
    ),
  );

  // The selected section set defines the internal route and search scope.
  const includeLab = sections.some((s) => s.slug === "lab");
  const routes = [
    ...sections,
    ...software.map((x) => ({
      slug: "projects/" + x.id,
      title: x.title,
      summary: x.summary,
    })),
    ...Object.entries(studies)
      .filter(([, v]) => includeLab && v.mode !== "archive")
      .map(([key, v]) => ({
        slug: "lab/" + key,
        title: v.title,
        summary: v.label,
      })),
    ...db.pages.filter((x) => x.kind !== "experiment"),
  ];

  // Global uniqueness checks (D29)
  assertUnique("routes.slug", routes.map((x) => x.slug));
  assertUnique("pages.id", db.pages.map((x) => x.id));
  assertUnique("media.id", Object.values(db.media).map((x) => x.id));
  assertUnique("variants.id", db.variants.map((x) => x.id));
  assertUnique("videos.id", db.videos.map((x) => x.id));
  assertUnique("videos.url", db.videos.map((x) => x.url));
  assertUnique("downloads.id", db.downloads.map((x) => x.id));
  assertUnique("software.id", software.map((x) => x.id));
  assertUnique("seriesPhotos.id", seriesPhotos.map((x) => x.id));
  assertUnique("casePhotos.id", casePhotos.map((x) => x.id));

  // Discovery index + route validation (D30)
  const routeSet = new Set(routes.map((r) => r.slug));
  const discover = [
    ...db.pages
      .filter((x) => x.kind !== "profile" && (includeLab || x.kind !== "experiment"))
      .map((x) => ({
        preview: x.kind === "experiment" ? undefined : coverAssetFor(x, site, layouts),
        title: studies[x.id]?.title ?? x.title,
        slug: studies[x.id]
          ? studies[x.id].mode === "archive"
            ? "lab"
            : "lab/" + x.slug
          : x.slug,
        kind: {
          case: "Arbeit",
          series: "Fotografie",
          family: "Schrift",
          post: "Journal",
          experiment: "Lab",
          profile: "Profil",
        }[x.kind],
        tags: topics[x.slug.slice(5)] ?? [
          editorial[x.id]?.label ?? studies[x.id]?.label ?? x.title,
        ],
        summary: x.summary,
      })),
    ...software.map((x) => ({
      title: x.title,
      slug: "projects/" + x.id,
      kind: "Software",
      preview: db.shots[x.id],
      tags: x.tech,
      summary: x.summary,
    })),
  ];
  for (const d of discover) {
    if (!routeSet.has(d.slug)) {
      throw new Error(`Discovery entry references missing route: ${d.slug}`);
    }
  }

  return {
    db,
    software,
    editorial,
    layouts,
    topics,
    plates,
    studies,
    profile,
    captions,
    softwareFeatures,
    site,
    heroSlides: includeLab ? heroSlides : distributionSlides,
    sections,
    routes,
    discover,
    seriesPhotos,
    casePhotos,
    photos: [...seriesPhotos, ...casePhotos],
  };
}
