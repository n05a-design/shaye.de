import { recoveryLocked } from "../studio/recovery.mjs";
import fs from "node:fs";
import { checked, read } from "../studio/boundary.mjs";
import { model, sources } from "../studio/domain.mjs";
import { location, pin, archive, transfer } from "../studio/generations.mjs";
import { store } from "../studio/store.mjs";
const [action, from = "main", target, confirmation] = process.argv.slice(2);
const fixture = process.env.STUDIO_FIXTURE === "1";
if (!fixture && ["pin", "adopt"].includes(action) && recoveryLocked())
  throw Error("Wiederherstellung offen. Private Änderungen gesperrt.");
const dir = location(fixture, from === "main" ? "" : from);
checked(dir, true);
const output = (value) => console.log(JSON.stringify(value, null, 2));
if (action === "receipt") {
  const receipt = read(dir + "/adoption.json");
  archive(dir).repo.snapshot(receipt.revision);
  output(receipt);
} else if (action === "pin") {
  const m = model(sources(fixture));
  store(m, dir).state();
  pin(dir, m);
  output({ base: m.base });
} else if (action === "export" || action === "list") {
  const { repo } = archive(dir);
  output(
    action === "list"
      ? repo.state().history
      : target
        ? repo.snapshot(target)
        : repo.state(),
  );
} else if (action === "backup") {
  const { repo } = archive(dir);
  const state = repo.state();
  const folder = fs.mkdtempSync(".local/backup-");
  for (const name of [
    "basis.json",
    ...state.history.slice(1).map((h) => h.number + ".json"),
  ])
    fs.writeFileSync(
      folder + "/" + name,
      JSON.stringify(read(dir + "/" + name)),
      { flag: "wx", mode: 0o600 },
    );
  if (archive(folder).repo.state().revision !== state.revision)
    throw Error("Backup unvollständig");
  output({ folder, revision: state.revision });
} else if (action === "compare" || action === "adopt") {
  const next = model(sources(fixture));
  const config = fs.existsSync(dir + "/selection.json")
    ? read(dir + "/selection.json")
    : {};
  if (
    !config ||
    Object.getPrototypeOf(config) !== Object.prototype ||
    Object.keys(config).some(
      (k) => !["revision", "choices", "mapping"].includes(k),
    ) ||
    ("revision" in config && !/^[a-f0-9]{64}$/.test(config.revision))
  )
    throw Error("Ungültige selection.json");
  if (action === "adopt" && (!target || !confirmation))
    throw Error("Ziel und Vergleichskennung erforderlich.");
  const result = transfer(
    dir,
    next,
    { ...config, confirm: confirmation },
    action === "adopt" ? location(fixture, target) : null,
  );
  output(action === "adopt" ? { revision: result.revision } : result);
} else throw Error("pin | list | export | backup | compare | adopt | receipt");
