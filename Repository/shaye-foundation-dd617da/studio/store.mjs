import { join } from "node:path";
import fs from "node:fs";
import { randomUUID } from "node:crypto";
import { checked, read, reject } from "./boundary.mjs";
import { digest } from "./domain.mjs";

// Each immutable revision contains the entire overlay. Linking a synced file
// without replacement is the sole commit point, also across Node processes.
export function store(model, root, beforeLink = () => {}) {
  const { base, initial, apply, source } = model;
  const file = (n) => root + "/" + n + ".json";
  const stale = () =>
    reject(
      409,
      "Stand geändert. Entwurf sichern und vergleichen.",
      "REVISION_CONFLICT",
    );
  function revisionAt(n) {
    const path = file(n);
    const stat = fs.lstatSync(path, { bigint: true });
    // A crash between publishing the link and unlinking the pending name
    // leaves two names for the same synced file. Never follow an arbitrary link.
    if (
      stat.isFile() &&
      stat.nlink === 2n &&
      fs.realpathSync(path) === join(fs.realpathSync(root), n + ".json")
    ) {
      for (const entry of fs.readdirSync(root)) {
        if (!/^[a-f0-9-]{36}\.pending$/.test(entry)) continue;
        const pending = fs.lstatSync(root + "/" + entry, {
          bigint: true,
          throwIfNoEntry: false,
        });
        if (
          pending?.isFile() &&
          pending.dev === stat.dev &&
          pending.ino === stat.ino
        )
          return JSON.parse(fs.readFileSync(path, "utf8"));
      }
    }
    return read(path);
  }
  function state(until) {
    checked(root, true);
    if (digest(source.load()) !== base) stale();
    let draft = structuredClone(initial),
      revision = digest({ base, initial }),
      number = 0;
    const history = [{ number, revision, date: null }];
    const entries = fs
      .readdirSync(root)
      .filter((n) => /^[0-9]+\.json$/.test(n));
    let bytes = 0;
    for (let n = 1; n <= (until ?? entries.length); n++) {
      bytes += fs.lstatSync(file(n)).size;
      let row;
      try {
        row = revisionAt(n);
      } catch (e) {
        if (e instanceof SyntaxError)
          reject(500, "Revision nicht lesbar.", "IO_ERROR");
        throw e;
      }
      if (row?.base !== base) stale();
      if (
        row.parent !== revision ||
        !row.record ||
        row.number !== n ||
        digest(row.record) !== row.checksum
      )
        reject(500, "Verlauf beschädigt.", "IO_ERROR");
      draft = row.record.draft;
      revision = digest(row);
      number = n;
      history.push({
        number,
        revision,
        date: row.record.date,
        requestId: row.record.requestId,
      });
    }
    apply(draft);
    return {
      draft,
      revision,
      number,
      history,
      bytes,
      cleanupPending: fs.readdirSync(root).some((n) => n.endsWith(".pending")),
    };
  }
  function change(action, payload) {
    if (!["save", "preview", "restore"].includes(action))
      reject(405, "Unbekannte Aktion.");
    const current = state();
    if (payload.revision !== current.revision) stale();
    const restore = action === "restore";
    const target =
      restore && current.history.find((h) => h.revision === payload.target);
    if (restore && !target) reject(422, "Unbekannte Revision.");
    const draft = restore
      ? target.number
        ? revisionAt(target.number).record.draft
        : initial
      : payload.draft;
    const data = apply(draft);
    if (action === "preview") return { data, draft };
    const number = current.number + 1;
    const record = {
      date: new Date().toISOString(),
      draft: structuredClone(draft),
      ...(payload.requestId ? { requestId: payload.requestId } : {}),
    };
    if (
      payload.requestId &&
      current.history.some((h) => h.requestId === payload.requestId)
    )
      stale();
    const row = {
      parent: current.revision,
      base,
      number,
      record,
      checksum: digest(record),
    };
    const bytes = current.bytes + Buffer.byteLength(JSON.stringify(row));
    if (bytes > 64 * 1024 * 1024 || number > 1000)
      reject(
        507,
        "Versionsbudget erreicht. Bitte sichern und neue Generation anlegen.",
        "HISTORY_LIMIT",
      );
    const tmp = root + "/" + randomUUID() + ".pending";
    checked(root, true);
    let cleanupPending = false;
    const fd = fs.openSync(tmp, "wx", 0o600);
    try {
      try {
        fs.writeFileSync(fd, JSON.stringify(row));
        fs.fsyncSync(fd);
      } finally {
        fs.closeSync(fd);
      }
      beforeLink();
      if (state().revision !== current.revision) stale();
      checked(tmp);
      fs.linkSync(tmp, file(number));
    } catch (e) {
      if (e.code === "EEXIST") stale();
      throw e;
    } finally {
      try {
        checked(root, true);
        fs.unlinkSync(tmp);
      } catch {
        cleanupPending = true;
      }
    }
    // Acknowledge this transaction, not whichever revision is latest now.
    const revision = digest(row);
    return {
      draft: record.draft,
      revision,
      number,
      bytes,
      history: [
        ...current.history,
        { number, revision, date: record.date, requestId: record.requestId },
      ],
      cleanupPending: cleanupPending || current.cleanupPending,
    };
  }
  function snapshot(revision) {
    const row = state().history.find((h) => h.revision === revision);
    if (!row) reject(422, "Unbekannte Revision.");
    const saved = state(row.number);
    if (saved.revision !== revision) stale();
    return saved;
  }
  return { state: () => state(), change, snapshot };
}
