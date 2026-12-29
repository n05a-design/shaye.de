import fs from "node:fs";
import { randomUUID } from "node:crypto";
import { checked, read, reject } from "./boundary.mjs";
import { digest, model } from "./domain.mjs";
import { compare } from "./merge.mjs";
import { store } from "./store.mjs";

export function location(fixture, name = "") {
  if (name && !/^[a-z0-9][a-z0-9-]{0,47}$/.test(name))
    reject(422, "Ungültige Generation.");
  return (
    ".local/studio-" +
    (fixture ? "fixture" : "private") +
    (name ? "-gen-" + name : "")
  );
}

// Keep exact inputs for future validation of an old lineage, outside the web root.
export function pin(dir, m) {
  checked(dir, true);
  const path = dir + "/basis.json";
  if (!fs.existsSync(path)) {
    const raw = m.source.load();
    if (digest(raw) !== m.base)
      reject(409, "Basis geändert.", "REVISION_CONFLICT");
    if (fs.existsSync(dir + "/1.json") && read(dir + "/1.json").base !== m.base)
      reject(409, "Alte Basis erforderlich.", "REVISION_CONFLICT");
    const tmp = dir + "/" + randomUUID() + ".basis";
    fs.writeFileSync(tmp, JSON.stringify(raw), {
      mode: 0o600,
      flag: "wx",
      flush: true,
    });
    try {
      fs.linkSync(tmp, path);
    } catch (e) {
      if (e.code !== "EEXIST") throw e;
    } finally {
      fs.unlinkSync(tmp);
    }
  }
  if (digest(read(path)) !== m.base)
    reject(409, "Basis geändert. Generation vergleichen.", "REVISION_CONFLICT");
}

export function archive(dir) {
  checked(dir, true);
  const raw = read(dir + "/basis.json");
  const previous = model({ load: () => raw });
  return { previous, repo: store(previous, dir) };
}

export function transfer(
  dir,
  next,
  { revision, choices, mapping, confirm } = {},
  destination,
  checkpoint = () => {},
) {
  const { previous, repo } = archive(dir);
  const selected = revision ? repo.snapshot(revision) : repo.state();
  const old = previous.expand?.(previous.initial) ?? previous.initial;
  const current = next.expand?.(next.initial) ?? next.initial;
  const mine = previous.expand?.(selected.draft) ?? selected.draft;
  const diff = compare(old, current, mine, { choices, mapping });
  const fingerprint = digest([
    previous.base,
    next.base,
    selected.revision,
    diff,
  ]);
  const plan = { revision: selected.revision, fingerprint, ...diff };
  if (diff.unmapped.length || diff.conflicts.length) {
    if (destination) reject(422, "Offene Zuordnungen oder Konflikte.");
    return plan;
  }
  next.apply(diff.merged);
  if (destination) {
    if (confirm !== fingerprint) reject(409, "Vergleich erneut bestätigen.");
    if (digest(next.source.load()) !== next.base)
      reject(409, "Neue Basis veraltet.");
    const guard = () => {
      if (fs.lstatSync(destination, { throwIfNoEntry: false }))
        reject(409, "Ziel belegt. Revision mit list oder export prüfen.");
    };
    guard();
    const stage = fs.mkdtempSync(destination + ".stage-");
    checkpoint("mkdir");
    pin(stage, next);
    checkpoint("pin");
    const db = store(next, stage);
    const saved = db.change("save", {
      revision: db.state().revision,
      draft: diff.merged,
    });
    checkpoint("commit");
    if (
      archive(stage).repo.state().revision !== saved.revision ||
      digest(next.source.load()) !== next.base
    )
      reject(409, "Generation prüfen.");
    fs.writeFileSync(
      stage + "/adoption.json",
      JSON.stringify({ fingerprint, revision: saved.revision }),
      { flag: "wx", mode: 0o600, flush: true },
    );
    guard();
    fs.renameSync(stage, destination);
    checkpoint("confirmation");
    return saved;
  }
  return plan;
}
