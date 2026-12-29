export interface DiscoverItem {
  title: string;
  slug: string;
  kind: string;
  tags: string[];
  summary: string;
}

export function discoverCategories(items: DiscoverItem[]): string[] {
  return [...new Set(items.map((x) => x.kind))];
}
