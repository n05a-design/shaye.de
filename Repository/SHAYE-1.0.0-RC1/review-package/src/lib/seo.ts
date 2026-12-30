import type { Entry } from "./schema.ts";

interface SeoInput {
  slug: string;
  title: string;
  summary: string;
  origin: string;
  canonical: string;
  distribution: boolean;
  personName: string;
  email: string;
  item?: Entry;
}

/**
 * Generates honest, content-matched Schema.org JSON-LD.
 * Omitted for internal routes (/system, /lab) and preview error pages.
 */
export function buildJsonLd(input: SeoInput): Record<string, unknown>[] {
  const { slug, title, summary, origin, canonical, personName, email, item } = input;
  if (slug === "system" || slug === "lab" || slug.startsWith("lab/")) {
    return [];
  }
  const graph: Record<string, unknown>[] = [];
  const personId = `${origin}/about/#person`;
  const siteId = `${origin}/#website`;

  if (!slug) {
    graph.push({
      "@context": "https://schema.org",
      "@type": "WebSite",
      "@id": siteId,
      name: "SHAYE",
      url: `${origin}/`,
      inLanguage: "de",
      author: { "@id": personId },
      description: summary,
    });
    graph.push({
      "@context": "https://schema.org",
      "@type": "Person",
      "@id": personId,
      name: personName,
      url: `${origin}/about/`,
      email: `mailto:${email}`,
    });
    return graph;
  }

  if (slug === "about") {
    graph.push({
      "@context": "https://schema.org",
      "@type": "ProfilePage",
      url: canonical,
      name: title,
      description: summary,
      inLanguage: "de",
      mainEntity: {
        "@type": "Person",
        "@id": personId,
        name: personName,
        url: canonical,
        email: `mailto:${email}`,
      },
    });
    return graph;
  }

  if (slug === "kontakt") {
    graph.push({
      "@context": "https://schema.org",
      "@type": "ContactPage",
      url: canonical,
      name: title,
      description: summary,
      inLanguage: "de",
      mainEntity: {
        "@type": "Person",
        "@id": personId,
        name: personName,
        email: `mailto:${email}`,
      },
    });
    return graph;
  }

  if (item?.kind === "case" || item?.kind === "series" || item?.kind === "family") {
    graph.push({
      "@context": "https://schema.org",
      "@type": "CreativeWork",
      url: canonical,
      name: item.title,
      description: item.summary || summary,
      inLanguage: "de",
      author: { "@type": "Person", "@id": personId, name: personName },
    });
  } else if (item?.kind === "post") {
    graph.push({
      "@context": "https://schema.org",
      "@type": "Article",
      url: canonical,
      headline: item.title,
      description: item.summary || summary,
      inLanguage: "de",
      author: { "@type": "Person", "@id": personId, name: personName },
    });
  } else if (slug.startsWith("projects/")) {
    graph.push({
      "@context": "https://schema.org",
      "@type": "SoftwareApplication",
      url: canonical,
      name: title,
      description: summary,
      inLanguage: "de",
      author: { "@type": "Person", "@id": personId, name: personName },
    });
  } else if (["work", "fotografie", "type", "blog", "projects"].includes(slug)) {
    graph.push({
      "@context": "https://schema.org",
      "@type": "CollectionPage",
      url: canonical,
      name: title,
      description: summary,
      inLanguage: "de",
    });
  }

  if (slug) {
    graph.push({
      "@context": "https://schema.org",
      "@type": "BreadcrumbList",
      itemListElement: [
        { "@type": "ListItem", position: 1, name: "SHAYE", item: `${origin}/` },
        { "@type": "ListItem", position: 2, name: title, item: canonical },
      ],
    });
  }

  return graph;
}
