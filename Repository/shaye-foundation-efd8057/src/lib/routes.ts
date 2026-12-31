export const SECTIONS = [
  {
    slug: "",
    title: "Home",
    summary: "Gestaltung, Fotografie und kreative Technologie von Tim von Trostorff.",
  },
  {
    slug: "work",
    title: "Arbeiten",
    summary: "Projekte zwischen visueller Identität und digitalem Produkt.",
  },
  {
    slug: "blog",
    title: "Journal",
    summary: "Gedanken zu Design, Typografie und gestalterischen Fragestellungen.",
  },
  {
    slug: "type",
    title: "N05A Type Foundry",
    summary: "Vier Schriftfamilien zum Ausprobieren.",
  },
  {
    slug: "fotografie",
    title: "Fotografie",
    summary: "Fotografische Serien.",
  },
  {
    slug: "projects",
    title: "Software",
    summary: "Persönliche Softwareprojekte und ihre Repositories.",
  },
  {
    slug: "lab",
    title: "Lab",
    summary: "Studien zu Schrift, Navigation und Bildflächen.",
  },
  {
    slug: "about",
    title: "Profil",
    summary: "Tim von Trostorff · Gestaltung und Fotografie.",
  },
  {
    slug: "kontakt",
    title: "Kontakt",
    summary: "Direkter Kontakt zu Tim von Trostorff.",
  },
  {
    slug: "suche",
    title: "Suche",
    summary: "Arbeiten und Themen entdecken.",
  },
  {
    slug: "downloads",
    title: "Downloads",
    summary: "Schriftdemos und Software-Releases.",
  },
  {
    slug: "recht",
    title: "Rechtliches",
    summary: "Quellen, Nutzungsrechte und rechtliche Hinweise.",
  },
  {
    slug: "system",
    title: "Designsystem",
    summary: "Komponenten und Zustände der privaten Vorschau.",
  },
];

// Primary nav order matches visual order (R04: Suche last in both DOM and layout).
export const PRIMARY_NAV_SLUGS = [
  "work",
  "fotografie",
  "type",
  "projects",
  "blog",
  "lab",
  "about",
  "kontakt",
  "suche",
] as const;

export const FOOTER_NAV_SLUGS = ["downloads", "recht", "system"] as const;

export const link = (slug: string): string => (slug ? `/${slug}/` : "/");

export type NavKind = "case" | "series" | "family" | "post" | "profile" | "experiment" | undefined;

export function activeSectionFor(slug: string, kind: NavKind): string | null {
  if (!slug) return "";
  if (PRIMARY_NAV_SLUGS.includes(slug as (typeof PRIMARY_NAV_SLUGS)[number])) {
    return slug;
  }
  if (kind === "case") return "work";
  if (kind === "series") return "fotografie";
  if (kind === "family") return "type";
  if (kind === "post" || slug.startsWith("blog/")) return "blog";
  if (slug.startsWith("projects/")) return "projects";
  if (slug.startsWith("lab/")) return "lab";
  if (kind === "profile") return "about";
  return null;
}

export function portfolioSections(name: string) {
  return SECTIONS.filter(s => s.slug !== "system" && s.slug !== "lab").map(s => ({
    ...s, summary: s.summary.replaceAll("Tim von Trostorff", () => name),
  }));
}
