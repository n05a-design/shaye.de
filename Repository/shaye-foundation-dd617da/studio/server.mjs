import { recoveryLocked } from "./recovery.mjs";
import { location, pin } from "./generations.mjs";
import { compare } from "./merge.mjs";
import http from "node:http";
import fs from "node:fs";
import { z } from "zod";
import { gate, checked, reject } from "./boundary.mjs";
import { model, sources } from "./domain.mjs";
import { store } from "./store.mjs";
import { preview } from "./preview.mjs";
import { hashSchema } from "../src/lib/schema.ts";

const fixture = process.argv.includes("--fixture");
const intake = process.env.SHAYE_INTAKE || "";
if (intake && (fixture || process.env.STUDIO_GENERATION || process.argv.includes("--test") || !/^[a-f0-9]{64}$/.test(intake))) throw Error("Ungültige Aufnahme.");
const isolated = fixture || process.argv.includes("--test");
const locked = () => !isolated && recoveryLocked();
const readonly = process.argv.includes("--readonly") || locked();
const port = Number(process.env.STUDIO_PORT || (fixture ? 4346 : 4336));
if (!Number.isInteger(port) || port < 1024 || port > 65534)
  throw Error("Invalid port");
const folder = fixture ? "studio-fixture" : "studio-private";
const dir = intake ? ".local/studio-intake-"+intake : process.argv.includes("--test")
  ? ".local/" + folder + "-" + port
  : location(fixture, process.env.STUDIO_GENERATION);
if (
  process.env.STUDIO_GENERATION &&
  !process.argv.includes("--test") &&
  !fs.existsSync(dir + "/1.json")
)
  throw Error("Generation fehlt oder unvollständig.");
for (const d of [".local", dir]) {
  if (!fs.existsSync(d)) {
    if (locked()) throw Error("Wiederherstellung offen. Studio-Verzeichnis fehlt.");
    fs.mkdirSync(d, { mode: 0o700 });
  }
  checked(d, true);
}
const data = model(sources(fixture,intake));
const repo = store(data, dir, () => pin(dir, data));
const view = (row) => ({ ...row, draft: data.expand(row.draft) });
const session = gate(port);
const render = preview(data.source, port + 1);
const writes = new Set(["/save", "/restore"]);
const body = z.strictObject({
  revision: hashSchema,
  requestId: z.uuid().optional(),
  draft: z.object({}).passthrough(),
});
const restore = z.strictObject({
  requestId: z.uuid().optional(),
  revision: hashSchema,
  target: hashSchema,
});
const assets = new Map(
  Object.entries(data.source.load().catalog.media).map(([id, m]) => [
    "/thumb/" + id,
    data.source.publicDir + m.sizes[0].url,
  ]),
);
const ui = new Map([
  ["/", ["studio/index.html", "text/html"]],
  [
    "/display.woff2",
    [
      data.source.publicDir +
        "/media/" +
        data.source.load().site.defaultDisplayFont.id +
        ".woff2",
      "font/woff2",
    ],
  ],
  ["/tokens.css", ["design/studio.tokens.css", "text/css"]],
  ["/studio.css", ["studio/studio.css", "text/css"]],
  ["/app.mjs", ["studio/app.mjs", "text/javascript"]],
  ["/controls.mjs", ["studio/controls.mjs", "text/javascript"]],
]);
const server = http.createServer(
  { requestTimeout: 12000 },
  async (req, res) => {
    res.setHeader("Cache-Control", "no-store");
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.setHeader("Referrer-Policy", "no-referrer");
    res.setHeader("Cross-Origin-Resource-Policy", "same-origin");
    res.setHeader(
      "Content-Security-Policy",
      "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'none'",
    );
    const json = (out, status = 200) =>
      res
        .writeHead(status, { "Content-Type": "application/json" })
        .end(JSON.stringify(out));
    try {
      const input = await session.handle(req);
      const path = req.url;
      if (req.method === "GET") {
        if (path === "/data" && req.headers["x-studio-read"] === "1")
          return json({
            ...view(repo.state()),
            ...data.info,
            token: session.token,
            readonly,
            fixture,
          });
        if (assets.has(path)) {
          const bytes = fs.readFileSync(checked(assets.get(path)));
          return res
            .writeHead(200, { "Content-Type": "image/webp" })
            .end(bytes);
        }
        if (ui.has(path)) {
          const [file, type] = ui.get(path);
          const bytes = fs.readFileSync(checked(file));
          return res
            .writeHead(200, { "Content-Type": type + "; charset=utf-8" })
            .end(bytes);
        }
      } else if (path === "/compare") {
        const { revision, draft, choices } = body
          .extend({
            choices: z.record(z.string(), z.enum(["draft", "current"])),
          })
          .parse(input);
        if (!draft.journal) reject(422, "Editor aktualisieren.");
        data.apply(draft);
        const current = view(repo.state());
        const expand = (v) => data.expand?.(v) ?? v;
        const result = compare(
          expand(repo.snapshot(revision).draft),
          expand(current.draft),
          expand(draft),
          { choices },
        );
        if (!result.conflicts.length && !result.unmapped.length)
          data.apply(result.merged);
        return json({ ...result, current });
      } else if (path === "/receipt") {
        const { requestId } = z
          .strictObject({ requestId: z.uuid() })
          .parse(input);
        const row = repo.state().history.find((h) => h.requestId === requestId);
        return json(
          row ? view(repo.snapshot(row.revision)) : { pending: true },
        );
      } else if (writes.has(path) || path === "/preview") {
        if (writes.has(path) && (readonly || locked())) reject(403, "Nur Lesen.");
        const payload = (path === "/restore" ? restore : body).parse(input);
        if (path !== "/restore" && !payload.draft.journal)
          reject(422, "Editor aktualisieren.");
        const result = repo.change(path.slice(1), payload);
        return json(
          path === "/preview" ? await render.build(result) : view(result),
        );
      }
      reject(404, "Unbekannte Route.");
    } catch (e) {
      const code =
        e.status || (e instanceof z.ZodError ? 422 : e.code ? 500 : 422);
      json(
        {
          code:
            e.studioCode ||
            (code === 422
              ? "VALIDATION_ERROR"
              : code === 413
                ? "PAYLOAD_LIMIT"
                : code >= 500
                  ? "IO_ERROR"
                  : "REQUEST_ERROR"),
          fields: e.fields,
          error: e.status
            ? e.message
            : code === 422
              ? "Entwurf ungültig. Text, Reihenfolge und Bildzuordnung prüfen."
              : "Datei oder Vorschau nicht verfügbar.",
        },
        code,
      );
    }
  },
);
server.listen(port, "127.0.0.1", () =>
  console.log("SHAYE · http://127.0.0.1:" + port + "/"),
);
for (const signal of ["SIGINT", "SIGTERM"])
  process.once(signal, async () => {
    const finished = new Promise((resolve) => server.close(resolve));
    await render.stop();
    server.closeAllConnections();
    await finished;
  });
