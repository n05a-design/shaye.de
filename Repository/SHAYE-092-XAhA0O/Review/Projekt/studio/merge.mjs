import { isDeepStrictEqual as equal } from "node:util";
import { reject } from "./boundary.mjs";

// Arrays represent ordered editorial choices, not positional field identities.
export function compare(
  oldBase,
  current,
  draft,
  { choices = {}, mapping = {} } = {},
) {
  const changes = [],
    conflicts = [],
    unmapped = [];
  const usedChoices = new Set(),
    usedMappings = new Set();
  function invalid(group, key) {
    const index = Object.keys(group === "choices" ? choices : mapping).indexOf(
      key,
    );
    const safe = /^[a-z0-9.-]{1,160}$/i.test(key) ? key : "#" + index;
    reject(
      422,
      group +
        "." +
        safe +
        " – unbekannte, widersprüchliche oder veraltete Auswahl.",
      "VALIDATION_ERROR",
    );
  }
  for (const value of [choices, mapping])
    if (!value || Object.getPrototypeOf(value) !== Object.prototype)
      reject(422, "Auswahlobjekt erwartet.");
  const merged = structuredClone(current);
  function decide(path, old, now, mine) {
    if (equal(old, mine) && equal(old, now)) return now;
    const conflict = !equal(old, mine) && !equal(old, now) && !equal(now, mine);
    const pick = Object.hasOwn(choices, path) ? choices[path] : null;
    if (Object.hasOwn(choices, path)) {
      if (!conflict || !["current", "draft"].includes(pick))
        invalid("choices", path);
      usedChoices.add(path);
    }
    if (conflict && !pick) conflicts.push(path);
    changes.push({ path, old, now, mine, conflict });
    return (pick ? pick === "draft" : equal(old, now)) ? mine : now;
  }
  function fields(path, old, now, mine, result) {
    for (const key of Object.keys(old)) {
      const id = path + "." + key;
      if (!Object.hasOwn(now, key)) {
        if (!equal(old[key], mine[key])) {
          if (choices[id] === "current") usedChoices.add(id);
          else unmapped.push(id);
        }
        continue;
      }
      result[key] = decide(id, old[key], now[key], mine[key]);
    }
  }
  fields("home", oldBase.home, current.home, draft.home, merged.home);
  for (const group of ["series", "journal"]) {
    for (const [id, old] of Object.entries(oldBase[group] || {}))
      fields(
        group + "." + id,
        old,
        current[group]?.[id] || {},
        draft[group]?.[id] || old,
        merged[group]?.[id] || {},
      );
  }
  for (const [id, old] of Object.entries(oldBase.cases)) {
    const mine = draft.cases[id],
      now = current.cases[id],
      result = merged.cases[id];
    if (!now) {
      if (!equal(old, mine)) {
        if (choices["cases." + id] === "current")
          usedChoices.add("cases." + id);
        else unmapped.push("cases." + id);
      }
      continue;
    }
    fields(
      "cases." + id + ".sections",
      old.sections,
      now.sections,
      mine.sections,
      result.sections,
    );
    const key = (m) => mapping[m.key] ?? m.key;
    const mapped = old.modules.map(key);
    const live = now.modules.map((m) => m.key);
    for (const m of old.modules) {
      if (!Object.hasOwn(mapping, m.key)) continue;
      if (
        live.includes(m.key) ||
        !live.includes(mapping[m.key]) ||
        mapped.filter((k) => k === mapping[m.key]).length !== 1
      )
        invalid("mapping", m.key);
      usedMappings.add(m.key);
    }
    const prefix = "cases." + id + ".modules";
    if (
      new Set(mapped).size !== mapped.length ||
      mapped.some((k) => !live.includes(k))
    ) {
      unmapped.push({
        path: prefix,
        previous: old.modules.map((m) => m.key),
        current: live,
      });
      continue;
    }
    for (const mod of old.modules) {
      const target = result.modules.find((m) => m.key === key(mod));
      const edit = mine.modules.find((m) => m.key === mod.key);
      for (const prop of ["asset", "assets"]) {
        if (!(prop in mod)) continue;
        if (!(prop in target)) {
          unmapped.push(prefix + "." + mod.key);
          continue;
        }
        target[prop] = decide(
          prefix + "." + target.key + "." + prop,
          mod[prop],
          target[prop],
          edit[prop],
        );
      }
    }
    const order = decide(
      prefix + ".order",
      mapped,
      live,
      mine.modules.map(key),
    );
    if (order.length !== live.length) unmapped.push(prefix + ".order");
    else
      result.modules = order.map((k) =>
        result.modules.find((m) => m.key === k),
      );
  }
  for (const key of Object.keys(choices))
    if (!usedChoices.has(key)) invalid("choices", key);
  for (const key of Object.keys(mapping))
    if (!usedMappings.has(key)) invalid("mapping", key);
  return { merged, changes, conflicts, unmapped };
}
