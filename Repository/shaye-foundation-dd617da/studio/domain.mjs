import { createHash } from "node:crypto";
import { z } from "zod";
import {
  validateCatalog,
  headings,
  mediaIdSchema,
  idSchema,
} from "../src/lib/schema.ts";
import { SECTIONS } from "../src/lib/routes.ts";
import { read, reject } from "./boundary.mjs";
import { verifyIntake } from "./intake-integrity.mjs";

export const digest = (value) =>
  createHash("sha256").update(JSON.stringify(value)).digest("hex");
export const files = [
  "projects",
  "editorial",
  "layouts",
  "journal",
  "plates",
  "studies",
  "profile",
  "captions",
  "software",
  "site",
];
const map = (list, fn) => Object.fromEntries(list.map(fn));
const text = z
  .string()
  .max(4096)
  .refine((s) => !!s.trim());
const block = z.strictObject({
  key: idSchema,
  asset: mediaIdSchema.optional(),
  assets: z.array(mediaIdSchema).optional(),
});
const draftSchema = z.strictObject({
  version: z.literal(1),
  cases: z.record(
    idSchema,
    z.strictObject({
      modules: z.array(block),
      sections: z.record(idSchema, text),
    }),
  ),
  series: z.record(idSchema, z.record(mediaIdSchema, text)),
  journal: z.record(idSchema, z.record(mediaIdSchema, text)).optional(),
  home: z.strictObject({
    study: z.enum(["a", "b", "c"]),
    cases: z.array(idSchema).min(1).max(5),
  }),
});
function same(a, b) {
  if (JSON.stringify([...a].sort()) !== JSON.stringify([...b].sort()))
    reject(422, "Feld oder Modul fehlt oder ist unbekannt.");
}

export function sources(fixture = false, intake = "") {
  if (intake && (fixture || !/^[a-f0-9]{64}$/.test(intake))) reject(422,"Ungültige Aufnahme.");
  const root = intake ? ".local/intake-"+intake : fixture ? "fixture" : ".local";
  const content = intake ? root+"/content" : fixture ? "fixture/content" : "content";
  const file = (key) => content + "/" + key + ".json";
  const catalog = root + "/catalog.json";
  const publicDir = root + "/public";
  // Validate the bytes used by each load, including later save/restore checks.
  const load = () => {
    const snapshot = intake ? verifyIntake(root, intake) : null;
    const get = (name) => snapshot ? JSON.parse(snapshot.get(name.replaceAll("\\", "/"))) : read(name);
    return { catalog: get(catalog), ...map(files, (k) => [k, get(file(k))]) };
  };
  return { catalog, publicDir, load };
}

export function model(source) {
  const raw = source.load();
  const base = digest(raw);
  const validate = (data) =>
    validateCatalog({
      ...data,
      softwareFeatures: data.software,
      sections: SECTIONS,
    });
  const { db } = validate(raw);
  const group = (k) => db.pages.filter((p) => p.kind === k);
  // Stable in the immutable source, independent of draft order or changed media.
  const registry = new Map();
  const cases = map(group("case"), ({ id }) => {
    const modules = raw.layouts[id].modules.map((m) => {
      const key = id + "-" + m.type + "-" + digest(m).slice(0, 16);
      if (registry.has(key)) reject(422, "Modulschlüssel doppelt.");
      registry.set(key, m);
      const { asset, assets } = m;
      return {
        key,
        ...(asset ? { asset } : {}),
        ...(assets ? { assets } : {}),
      };
    });
    const sections = Object.fromEntries(
      Object.entries(raw.editorial[id].sections).filter(
        ([k]) => !["role", "outcome"].includes(k),
      ),
    );
    return [id, { modules, sections }];
  });
  const series = map(group("series"), (p) => [
    p.id,
    map(p.images, (id) => [id, raw.captions[p.id]?.[id] || p.title]),
  ]);
  const journal = map(group("post"), (p) => {
    if (new Set(p.images).size !== p.images.length)
      reject(422, "Mehrdeutige Tafel.");
    return [p.id, map(p.images, (asset, i) => [asset, raw.plates[p.id][i]])];
  });
  // Keep the original root digest for pre-0.6.1 chains.
  const expand = (draft) => ({
    ...draft,
    journal: draft.journal ?? structuredClone(journal),
  });
  const initial = {
    version: 1,
    cases,
    series,
    home: { study: "a", cases: [...raw.site.curatedCases] },
  };
  const pages = group("case")
    .concat(
      group("series"),
      group("post"),
      group("family"),
      group("experiment"),
      group("profile"),
    )
    .map(({ id, kind, title, slug, summary, rights, images }) => ({
      id,
      kind,
      title,
      slug,
      summary,
      rights,
      status: raw.editorial[id]?.originStatus,
      open: raw.editorial[id]?.roleConfirmed === false,
      media: ["case", "series", "post"].includes(kind)
        ? images.map((asset) => ({
            id: asset,
            label: raw.captions[id]?.[asset] || title,
            rights: db.media[asset].rights,
          }))
        : [],
    }));
  for (const p of raw.projects)
    pages.push({
      kind: "software",
      id: p.id,
      title: p.title,
      summary: p.summary,
      slug: "projects/" + p.id,
      rights: p.license,
    });
  const info = {
    pages,
    headings,
    labels: map([...registry], ([key, m]) => [key, m.title || m.type]),
  };
  function apply(input) {
    const fields = [];
    const issue = (path, message = "Zuordnung prüfen.") =>
      fields.push({ path, message });
    const texts = (path, expected, values) => {
      if (
        !values ||
        Object.keys(values).some((k) => !Object.hasOwn(expected, k))
      )
        issue(path);
      for (const key of Object.keys(expected)) {
        const value = values?.[key];
        if (typeof value !== "string" || !value.trim())
          issue(path + "." + key, "Bitte Text eingeben.");
        else if (value.length > 4096)
          issue(path + "." + key, "Maximal 4096 UTF-16-Einheiten.");
      }
    };
    for (const [group, expected] of Object.entries({
      cases,
      series,
      journal,
    })) {
      if (group === "journal" && input?.journal === undefined) continue;
      const records = input?.[group];
      if (
        !records ||
        Object.keys(records).some((k) => !Object.hasOwn(expected, k))
      )
        issue(group);
      for (const [id, orig] of Object.entries(expected)) {
        const entry = records?.[id],
          path = group + "." + id;
        if (group !== "cases") {
          texts(path, orig, entry);
          continue;
        }
        texts(path + ".sections", orig.sections, entry?.sections);
        const modules = entry?.modules;
        if (
          !Array.isArray(modules) ||
          modules.length !== orig.modules.length ||
          modules[0]?.key !== orig.modules[0].key
        ) {
          issue(path + ".modules");
          continue;
        }
        const allowed = db.pages.find(
          (p) => p.kind === "case" && p.id === id,
        ).images;
        for (const m of orig.modules) {
          const edit = modules.find((v) => v?.key === m.key),
            key = path + ".modules." + m.key;
          if (!edit) {
            issue(key);
            continue;
          }
          if (m.asset && !allowed.includes(edit.asset))
            issue(key + ".asset", "Bild gehört nicht zur Arbeit.");
          if (m.assets) {
            if (
              !Array.isArray(edit.assets) ||
              edit.assets.length !== m.assets.length
            ) {
              issue(key + ".assets");
              continue;
            }
            edit.assets.forEach((v, j) => {
              if (!allowed.includes(v) || edit.assets.indexOf(v) !== j)
                issue(
                  key + ".assets." + j,
                  "Bitte ein anderes Projektbild wählen.",
                );
            });
          }
        }
      }
    }
    const ids = input?.home?.cases;
    if (
      !Array.isArray(ids) ||
      !ids.length ||
      ids.length > 5 ||
      new Set(ids).size !== ids.length ||
      ids.some((id) => typeof id !== "string" || !Object.hasOwn(cases, id))
    )
      issue("home.cases");
    if (!["a", "b", "c"].includes(input?.home?.study)) issue("home.study");
    if (fields.length)
      throw Object.assign(Error("Markierte Felder prüfen."), {
        status: 422,
        studioCode: "VALIDATION_ERROR",
        fields,
      });
    const draft = draftSchema.parse(input);
    const data = structuredClone(raw);
    for (const k of ["series", "cases"])
      same(Object.keys(initial[k]), Object.keys(draft[k]));
    for (const [id, entry] of Object.entries(draft.cases)) {
      const orig = cases[id];
      same(Object.keys(orig.sections), Object.keys(entry.sections));
      Object.assign(data.editorial[id].sections, entry.sections);
      same(
        orig.modules.map((m) => m.key),
        entry.modules.map((m) => m.key),
      );
      data.layouts[id].modules = entry.modules.map((m) => {
        const old = orig.modules.find((x) => x.key === m.key);
        same(Object.keys(old), Object.keys(m));
        if (m.assets && old.assets.length !== m.assets.length)
          reject(422, "Bildanzahl geändert.");
        const { key, ...fields } = m;
        const result = { ...registry.get(key), ...fields };
        if (m.asset && old.asset !== m.asset && result.caption)
          result.caption = raw.captions[id]?.[m.asset] || "";
        return result;
      });
    }
    for (const [id, captions] of Object.entries(draft.series)) {
      same(Object.keys(series[id]), Object.keys(captions));
      data.captions[id] = { ...data.captions[id], ...captions };
    }
    if (draft.home.cases.some((id) => !Object.hasOwn(cases, id)))
      reject(422, "Unbekannte Arbeit.");
    data.site.curatedCases = draft.home.cases;
    if (draft.journal)
      for (const p of group("post"))
        data.plates[p.id] = p.images.map((id) => draft.journal[p.id][id]);
    validate(data);
    return data;
  }
  apply(initial);
  return { initial, base, info, apply, source, expand };
}
