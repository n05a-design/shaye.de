// Transitive fail-closed public release policy evaluator (R09, D32).
// Evaluates whether a proposed public allowlist is fully cleared across all transitive dependencies.
// Does NOT modify files or approve rights; private dist/ is never a release input.

const FORBIDDEN_EXT = /\.(rar|ttf|otf|glyphs|zip|tar|gz|log|csv|sqlite|db|env|key|pem)$/i;
const FORBIDDEN_SEGMENT = /(^|\/)(\.local|\.git|audit|review|screens|lab|system|variants|studio|node_modules|listing-tool|listing-desk|job-profil|musik-scanner|music-deals-scanner|auktionshaus|misa|store|dev|mail|wordpress)(\/|$)/i;
const RIGHTS_RANK = { cleared: 0, unknown: 1, restricted: 2 };

export function evaluatePublicRelease(input) {
  try {
    return simulateCase(input);
  } catch (error) {
    if (!(error instanceof TypeError)) throw error;
    return {allowed:false, code:2, reason:"Invalid dependency graph", blockers:["graph:malformed"]};
  }
}

function simulateCase({ policy, catalog, layouts, site, routeLinks }) {
  const blockers = [];

  if (!policy || typeof policy !== "object") {
    return { allowed: false, code: 2, reason: "Invalid publication policy object", blockers: ["policy:invalid"] };
  }

  const approvedFiles = Array.isArray(policy.approvedFiles) ? policy.approvedFiles : null;
  const approvedRoutes = Array.isArray(policy.approvedRoutes) ? policy.approvedRoutes : [];
  const approvedAssets = Array.isArray(policy.approvedAssets) ? policy.approvedAssets : [];

  if (approvedFiles === null) {
    return { allowed: false, code: 2, reason: "policy.approvedFiles must be an array", blockers: ["policy:approvedFiles"] };
  }

  if (approvedFiles.length === 0 && approvedRoutes.length === 0) {
    return {
      allowed: false,
      code: 2,
      reason: "BLOCKED: no routes or files approved. Private dist must stay local.",
      blockers: [],
    };
  }

  // Legacy approvedFiles alone cannot authorize a public export without route + transitive asset proofs.
  if (approvedFiles.length > 0 && approvedRoutes.length === 0) {
    return {
      allowed: false,
      code: 2,
      reason: "BLOCKED: approvedFiles requires explicit approvedRoutes and approvedAssets graph",
      blockers: ["policy:missing-route-allowlist"],
    };
  }

  // Only a closed, single-page model is simulatable. No rendered export graph exists.
  const slugSafe = value => typeof value === "string" &&
    (value === "" || /^[a-z0-9-]+(?:\/[a-z0-9-]+)*$/.test(value)) && !FORBIDDEN_SEGMENT.test(value);
  const files = new Set(approvedRoutes.map(r => (r ? r + "/" : "") + "index.html"));
  if (!catalog || !layouts || !site || !routeLinks || !Array.isArray(policy.approvedAssets) ||
      !approvedRoutes.every(slugSafe) || approvedRoutes.length !== files.size ||
      approvedFiles.length !== files.size || new Set(approvedFiles).size !== files.size ||
      approvedFiles.some(f => !files.has(f))) blockers.push("policy:invalid-path-or-graph");
  if (approvedRoutes.length !== 1 || catalog?.pages?.length !== 1 ||
      Object.keys(site ?? {}).some(key => key !== "defaultDisplayFont") ||
      catalog?.pages?.[0]?.kind !== "case" ||
      Object.keys(catalog ?? {}).some(key => !["pages","media","variants","videos"].includes(key)))
    blockers.push("graph:rendered-output-unverified");
  if (!catalog || !layouts || !site || !routeLinks || !approvedRoutes.every(slugSafe))
    return {allowed:false, code:2, blockers, reason:"Incomplete graph or invalid route"};

  // Closed vocabulary prevents unmodelled links, page furniture and output
  // dependencies from silently entering the positive synthetic control.
  const only = (obj, keys) => obj && typeof obj === "object" && !Array.isArray(obj) &&
    Object.keys(obj).every(k => keys.includes(k));
  const [model] = catalog.pages;
  if (!model.slug || !only(model, ["id","slug","kind","stage","rights","images"]) ||
      !Array.isArray(model.images) || !Array.isArray(catalog.variants) || !Array.isArray(catalog.videos) ||
      !only(catalog.media, Object.keys(catalog.media)) ||
      !only(policy, ["version","approvedFiles","approvedAssets","approvedRoutes"]) ||
      !only(routeLinks, [model.slug]) || !only(layouts, [model.id]) ||
      !only(site, ["defaultDisplayFont"]) ||
      ("defaultDisplayFont" in site && !site.defaultDisplayFont?.id) ||
      (Object.hasOwn(layouts,model.id) && (!only(layouts[model.id],["modules"]) ||
        !layouts[model.id].modules.every(m => m.type === "video" && Array.isArray(m.videos) &&
          m.videos.length && only(m,["type","videos"])))))
    blockers.push("graph:outside-synthetic-scope");

  const used = new Set();
  const assetApprovalMap = new Map();
  for (const entry of approvedAssets) {
    if (!entry || typeof entry.id !== "string" || typeof entry.sha256 !== "string") {
      blockers.push("policy:malformed-approved-asset");
      continue;
    }
    if (entry.rights !== "cleared") {
      blockers.push(`asset:${entry.id}:not-cleared-in-policy`);
    }
    if (assetApprovalMap.has(entry.id) || !/^[a-f0-9]{64}$/.test(entry.sha256) ||
        !Array.isArray(entry.routes) || entry.routes.length !== 1 || entry.routes[0] !== approvedRoutes[0])
      blockers.push("policy:ambiguous-asset");
    assetApprovalMap.set(entry.id, entry);
  }

  const pageBySlug = new Map((catalog.pages ?? []).map((p) => [p.slug, p]));
  const mediaById = catalog.media ?? {};
  const videoById = new Map((catalog.videos ?? []).map((v) => [v.id, v]));
  const variantById = new Map((catalog.variants ?? []).map((v) => [v.id, v]));
  const approvedRouteSet = new Set(approvedRoutes);

  const checkAssetApproved = (assetId, expectedSha, kind, routeSlug) => {
    used.add(assetId);
    const approval = assetApprovalMap.get(assetId);
    if (!approval) {
      blockers.push(`route:${routeSlug}:${kind}:${assetId}:missing-policy-approval`);
      return;
    }
    if (approval.sha256 !== expectedSha) {
      blockers.push(`route:${routeSlug}:${kind}:${assetId}:sha256-mismatch`);
    }
    if (Array.isArray(approval.routes) && !approval.routes.includes(routeSlug)) {
      blockers.push(`route:${routeSlug}:${kind}:${assetId}:route-not-authorized`);
    }
  };

  for (const rawFile of approvedFiles) {
    if (FORBIDDEN_EXT.test(rawFile) || FORBIDDEN_SEGMENT.test(rawFile)) {
      blockers.push(`file:${rawFile}:forbidden-path-or-extension`);
    }
  }

  for (const slug of approvedRoutes) {
    if (FORBIDDEN_SEGMENT.test(slug)) {
      blockers.push(`route:${slug}:forbidden-segment`);
      continue;
    }
    const page = pageBySlug.get(slug);
    if (!page) {
      blockers.push(`route:${slug}:missing-in-catalog`);
      continue;
    }
    if (page.stage !== "published") {
      blockers.push(`route:${slug}:stage-${page.stage}`);
    }
    if (page.rights !== "cleared") {
      blockers.push(`route:${slug}:rights-${page.rights}`);
    }

    if (!Object.hasOwn(routeLinks, slug) || !Array.isArray(routeLinks[slug])) {
      blockers.push("graph:missing-route-links");
      continue;
    }
    const mediaRefs = new Set(page.images ?? []);
    if (!slug) for (const slide of site.heroSlides ?? []) mediaRefs.add(slide.asset);
    const videoRefs = new Set();
    const fontRefs = new Set();

    if (site?.defaultDisplayFont?.id) {
      fontRefs.add(site.defaultDisplayFont.id);
    }

    const layout = layouts[page.id];
    if (layout?.modules) {
      for (const mod of layout.modules) {
        if (mod.asset) mediaRefs.add(mod.asset);
        if (mod.assets) for (const a of mod.assets) mediaRefs.add(a);
        if (mod.videos) for (const v of mod.videos) videoRefs.add(v);
      }
    }

    if (page.kind === "family") {
      for (const v of catalog.variants ?? []) {
        if (v.parent === page.id) fontRefs.add(v.id);
      }
    }

    for (const vid of videoRefs) {
      const video = videoById.get(vid);
      if (!video) {
        blockers.push(`route:${slug}:video:${vid}:missing`);
        continue;
      }
      if (video.rights !== "cleared") {
        blockers.push(`route:${slug}:video:${vid}:rights-${video.rights}`);
      }
      if (video.poster) mediaRefs.add(video.poster);
      checkAssetApproved(vid, video.outputSha256 ?? video.sha256, "video", slug);
    }

    for (const mid of mediaRefs) {
      const m = mediaById[mid];
      if (!m) {
        blockers.push(`route:${slug}:media:${mid}:missing`);
        continue;
      }
      if (m.id !== mid || mid !== 'm-' + m.sha256.slice(0,20) ||
          m.usages?.some(use => Object.hasOwn(use,'sha256') && use.sha256 !== m.sha256))
        blockers.push('media:invalid-id-or-use-digest');
      if (m.rights !== "cleared") {
        blockers.push(`route:${slug}:media:${mid}:rights-${m.rights}`);
      }
      // Also check per-use rights for this specific route/page.
      const routeUsages = (m.usages ?? []).filter((u) => u.use === slug || u.use === page.id);
      if (!routeUsages.length) blockers.push("media:missing-use");
      for (const u of routeUsages) {
        if ((RIGHTS_RANK[u.rights] ?? 2) > RIGHTS_RANK.cleared) {
          blockers.push(`route:${slug}:media:${mid}:usage-rights-${u.rights}`);
        }
      }
      if (FORBIDDEN_EXT.test(m.original ?? "") || FORBIDDEN_SEGMENT.test(m.original ?? "")) {
        blockers.push(`route:${slug}:media:${mid}:forbidden-source`);
      }
      checkAssetApproved(mid, m.sha256, "media", slug);
    }

    for (const fid of fontRefs) {
      const f = variantById.get(fid);
      if (!f) {
        blockers.push(`route:${slug}:font:${fid}:missing`);
        continue;
      }
      if (f.rights !== "cleared") {
        blockers.push(`route:${slug}:font:${fid}:rights-${f.rights}`);
      }
      checkAssetApproved(fid, f.outputSha256 ?? f.sha256, "font", slug);
    }

    for (const target of routeLinks[slug] ?? []) {
      const normalized = target.replace(/^\/+|\/+$/g, "");
      if (target !== (normalized ? "/" + normalized + "/" : "/") || !approvedRouteSet.has(normalized)) {
        blockers.push(`route:${slug}:link-to-unapproved:${normalized}`);
      }
    }
  }

  const assets = [...Object.keys(mediaById), ...videoById.keys(), ...variantById.keys()];
  if (assets.length !== new Set(assets).size || videoById.size !== catalog.videos.length ||
      variantById.size !== catalog.variants.length || assets.some(id => !used.has(id)) ||
      [...assetApprovalMap.keys()].some(id => !used.has(id)))
    blockers.push("graph:unused-or-duplicate-dependency");

  if (blockers.length > 0) {
    return {
      allowed: false,
      code: 2,
      reason: `BLOCKED: ${blockers.length} transitive release blocker(s) found`,
      blockers: [...new Set(blockers)],
    };
  }

  return {
    allowed: true,
    code: 0,
    reason: "Synthetic case only. Rendered graph unverified. Export blocked.",
    blockers: [],
  };
}
