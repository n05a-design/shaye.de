import type { CaseLayout, Entry, FontVariant } from "./schema.ts";

export function coverAssetFor(entry: Entry,
  site: { seriesCovers: Record<string, string>; postCovers: Record<string, string> },
  layouts: Record<string, CaseLayout>): string | undefined {
  if (entry.kind === "series") return site.seriesCovers[entry.id];
  if (entry.kind === "post") return site.postCovers[entry.id];
  if (entry.kind === "case") {
    const hero = layouts[entry.id]?.modules[0];
    if (hero && "asset" in hero) return hero.asset;
  }
  return entry.images[0];
}

export const AXIS_LABELS: Record<string, string> = {
  wght: "Stärke",
  wdth: "Breite",
  opsz: "Kontrast / Zwischenstreben",
  rift: "Rift",
  mono: "Monospace",
  MONO: "Monospace",
  srif: "Serifen",
  SRIF: "Serifen",
  slab: "Slab",
  SLAB: "Slab",
  futr: "Futur",
  FUTR: "Futur",
};

export function axisLabel(tag: string): string {
  return AXIS_LABELS[tag] ? `${AXIS_LABELS[tag]} (${tag})` : tag;
}

export function fontFaceRule(variant: FontVariant): string {
  const descriptors: string[] = [
    `font-family:${variant.id}`,
    `src:url(/media/${variant.id}.woff2) format("woff2")`,
    "font-display:swap",
  ];
  const wght = variant.axes.wght;
  // Only emit font-weight range when CSS-valid (1..1000). UlmerFraktur uses 0..100 as custom axis.
  if (wght && wght[0] >= 1 && wght[2] <= 1000 && wght[0] < wght[2]) {
    descriptors.push(`font-weight:${wght[0]} ${wght[2]}`);
  }
  return `@font-face{${descriptors.join(";")}}`;
}

export function fontsForRoute(params: {
  slug: string;
  item?: Entry;
  variants: FontVariant[];
  defaultDisplayFontId: string;
  labMotionFontId: string;
  familyConfig: Record<string, { primaryVariant: string; pairedFamily: string }>;
}): FontVariant[] {
  const byId = new Map(params.variants.map((v) => [v.id, v]));
  const picked = new Map<string, FontVariant>();
  const add = (id: string | undefined) => {
    if (!id) return;
    const v = byId.get(id);
    if (v) picked.set(v.id, v);
  };

  // Always include the configured display font (Rift variable).
  add(params.defaultDisplayFontId);

  if (!params.slug || params.slug === "type" || params.slug === "system") {
    for (const cfg of Object.values(params.familyConfig)) {
      add(cfg.primaryVariant);
    }
  }
  if (params.item?.kind === "family") {
    for (const v of params.variants) {
      if (v.parent === params.item.id) add(v.id);
    }
    const paired = params.familyConfig[params.item.id]?.pairedFamily;
    if (paired) add(params.familyConfig[paired]?.primaryVariant);
  }
  if (params.slug === "system") {
    add(params.familyConfig["ulmer-fraktur"]?.primaryVariant);
    for (const v of params.variants) {
      if (v.parent === "rift") add(v.id);
    }
  }
  if (params.slug.startsWith("lab/")) {
    add(params.labMotionFontId);
  }
  return [...picked.values()];
}

export function buildRouteFontCSS(params: {
  slug: string;
  item?: Entry;
  variants: FontVariant[];
  defaultDisplayFontId: string;
  labMotionFontId: string;
  familyConfig: Record<string, { primaryVariant: string; pairedFamily: string }>;
}): string {
  const used = fontsForRoute(params);
  return used.map(fontFaceRule).join("") + `:root{--rift:${params.defaultDisplayFontId},sans-serif}`;
}
