import { el, box, button, select, $, ask } from "./controls.mjs";

const types = {
  case: "Case Studies",
  series: "Fotografie",
  post: "Journal",
  family: "Type Foundry",
  software: "Software",
  profile: "Profil",
  experiment: "Lab",
};
const names = {
  overview: "Übersicht",
  home: "Startseite",
  ...types,
  history: "Versionen",
  system: "Komponenten",
};
const studies = {
  a: "Selected Work First",
  b: "Typographic Manifesto",
  c: "Photographic Signature",
};
const rights = {
  unknown: "Rechte offen",
  restricted: "Eingeschränkt",
  cleared: "Rechte geklärt",
};
const labels = {
  overview: "Projektübersicht",
  closing: "Ergebnis",
  system: "Designsystem",
  split: "Geteilter Einstieg",
  cover: "Titelbild",
  poster: "Plakat",
  video: "Video",
};
let data,
  draft,
  busy = false,
  conflict = false,
  area = "overview",
  item = null,
  undo = [],
  redo = [];
const pages = (k) => data.pages.filter((p) => p.kind === k);
const picture = (asset, alt) =>
  el("img", { src: "/thumb/" + asset, alt, loading: "lazy" });
const muted = (text) => el("small", {}, text);
const title = (text) => el("h2", {}, text);
const equal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const dirty = () => !!data && !equal(draft, data.draft);
const readOnly = () =>
  data.readonly ||
  !["overview", "case", "series", "post", "home", "history"].includes(area);
const hero = (id) => draft.cases[id].modules[0].asset;
const openPage = (k, id) => data.pages.find((p) => p.kind === k && p.id === id);
const caseName = (id) => openPage("case", id).title;

function theme() {
  const root = document.documentElement;
  const light =
    (root.dataset.theme ||
      (matchMedia("(prefers-color-scheme: light)").matches
        ? "light"
        : "dark")) === "light";
  $("theme").textContent = light ? "Dunkel" : "Hell";
  $("theme").setAttribute(
    "aria-label",
    light ? "Dunkel aktivieren" : "Hell aktivieren",
  );
  $("theme").onclick = () => {
    root.dataset.theme = light ? "dark" : "light";
    theme();
  };
}
theme();
matchMedia("(prefers-color-scheme: light)").addEventListener("change", () => {
  if (!document.documentElement.dataset.theme) theme();
});
function menu(open) {
  $("menu").setAttribute("aria-expanded", String(open));
  $("nav").classList.toggle("open", open);
}
$("menu").onclick = () => menu(!$("nav").classList.contains("open"));
document.addEventListener("keydown", (e) => {
  if (
    e.key === "Escape" &&
    !$("dialog").open &&
    $("nav").classList.contains("open")
  ) {
    menu(false);
    $("menu").focus();
  }
});
async function request(path, payload) {
  const response = await fetch(
    "/" + path,
    payload
      ? {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-Studio": data.token,
          },
          body: JSON.stringify(payload),
        }
      : { headers: { "X-Studio-Read": "1" } },
  );
  const out = await response.json();
  if (!response.ok) {
    if (out.code === "REVISION_CONFLICT") conflict = true;
    throw Object.assign(Error(out.error), {
      code: out.code,
      fields: out.fields,
      status: response.status,
    });
  }
  return out;
}
const watchBar = () =>
  $("bar").classList.toggle(
    "pinned",
    $("bar").offsetHeight < innerHeight * 0.32,
  );
new ResizeObserver(watchBar).observe($("bar"));
window.addEventListener("resize", watchBar);
function status(note) {
  const size = new TextEncoder().encode(
    JSON.stringify({
      revision: data.revision,
      draft,
      requestId: "0".repeat(36),
    }),
  ).length;
  const full = size > 262144;
  $("budget").textContent =
    (full ? "Limit überschritten · " : "") +
    size +
    " / 262144 Byte · Verlauf " +
    (data.bytes ?? 0) +
    " / 67108864 Byte · " +
    data.number +
    " / 1000 Revisionen";
  $("budget").classList.toggle("invalid", full);
  if (full && !busy && !conflict) note = "Entwurf zu groß · Text reduzieren";
  $("state").textContent =
    note ||
    (conflict
      ? "Versionskonflikt"
      : dirty()
        ? "Ungespeicherte Änderungen"
        : readOnly()
          ? "Nur Lesen"
          : "Keine Änderungen");
  $("version").textContent =
    "Revision " +
    data.number +
    " · " +
    data.revision.slice(0, 8) +
    (data.cleanupPending ? " · Restdatei prüfen" : "");
  $("undo").disabled = busy || !undo.length;
  $("redo").disabled = busy || !redo.length;
  $("discard").disabled = busy || !dirty();
  $("save").disabled = busy || full || !dirty() || conflict || readOnly();
  $("preview").disabled = full || busy || conflict;
  $("view").inert = $("nav").inert = busy;
  $("view").setAttribute("aria-busy", String(busy));
}
function exportDraft() {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify({ revision: data.revision, draft }, null, 2)], {
      type: "application/json",
    }),
  );
  el("a", {
    href: url,
    download: "SHAYE-Entwurf-" + data.revision.slice(0, 8) + ".json",
  }).click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
async function resolveConflict() {
  const choices = {};
  const get = () =>
    request("compare", { revision: data.revision, draft, choices });
  const result = await get();
  const panel = box("stack", title("Änderungen vergleichen"));
  for (const entry of result.changes) {
    const row = box("panel", el("strong", {}, entry.path));
    for (const [caption, value] of [
      ["Ausgang", entry.old],
      ["Gespeichert", entry.now],
      ["Dein Entwurf", entry.mine],
    ])
      row.append(
        box("stack", muted(caption), el("div", {}, JSON.stringify(value))),
      );
    if (entry.conflict)
      row.append(
        select(
          "Auswahl",
          [
            ["", "Bitte wählen"],
            ["current", "Gespeichert"],
            ["draft", "Dein Entwurf"],
          ],
          "",
          (key) => {
            choices[entry.path] = key;
          },
        ),
      );
    panel.append(row);
  }
  const original = JSON.stringify(draft);
  const notice = el("p", { role: "status" });
  panel.append(
    notice,
    button("Vergleich übernehmen", async () => {
      try {
        const latest = await get();
        if (
          latest.current.revision !== result.current.revision ||
          original !== JSON.stringify(draft)
        )
          return await resolveConflict();
        if (latest.conflicts.length || latest.unmapped.length) {
          notice.textContent = "Bitte alle Konflikte auflösen.";
          return;
        }
        Object.assign(data, latest.current);
        conflict = false;
        reset();
        draft = latest.merged;
        render(false);
        status(
          "Verglichen · " +
            (dirty() ? "noch nicht gespeichert" : "aktueller Stand"),
        );
      } catch (e) {
        error(e);
      }
    }),
    button("Entwurf sichern", exportDraft),
  );
  $("feedback").replaceChildren(panel);
}
function clearIssue(node) {
  node.removeAttribute("aria-invalid");
  node.removeAttribute("aria-describedby");
  $("error-" + node.id)?.remove();
}
function mark(fields) {
  let first;
  for (const { path, message } of fields) {
    const node = $(path);
    if (!node) continue;
    clearIssue(node);
    const id = "error-" + path;
    node.parentElement.after(
      el("small", { id, className: "invalid" }, message),
    );
    node.setAttribute("aria-describedby", id);
    node.setAttribute("aria-invalid", "true");
    first ??= node;
  }
  if (first) {
    first.focus();
    first.scrollIntoView({ block: "center" });
  }
}
function error(e) {
  $("feedback").replaceChildren(el("p", {}, e.message));
  if (!data) {
    $("state").textContent = "Katalog nicht verfügbar";
    return;
  }
  status();
  if (e.status === 422) {
    const fields =
      e.fields ??
      [...document.querySelectorAll("fieldset textarea")]
        .filter((n) => !n.value.trim() || n.value.length > 4096)
        .map((n) => ({
          path: n.id,
          message: "Bitte 1 bis 4096 Zeichen eingeben.",
        }));
    if (fields.length) {
      $("feedback").append(muted(fields.length + " Feldfehler"));
      mark(fields);
    }
  }
  if (conflict) {
    $("feedback").append(
      button("Vergleichen", () => resolveConflict().catch(error)),
      button("Entwurf sichern", exportDraft),
    );
  }
  status(
    conflict
      ? "Versionskonflikt"
      : e.code === "PREVIEW_BUSY"
        ? "Vorschau belegt · erneut versuchen"
        : e.code === "IO_ERROR"
          ? "Speicher nicht verfügbar"
          : "Prüfung fehlgeschlagen",
  );
}
function mutate(fn, repaint = true) {
  if (busy || readOnly()) return;
  undo.push(structuredClone(draft));
  if (undo.length > 80) undo.shift();
  redo = [];
  fn();
  if (!conflict) $("feedback").replaceChildren();
  if (repaint) render(false);
  else status();
}
function swap(from, to) {
  if (!from.length) return;
  to.push(draft);
  draft = from.pop();
  if (!conflict) $("feedback").replaceChildren();
  render(false);
}
$("undo").onclick = () => swap(undo, redo);
$("redo").onclick = () => swap(redo, undo);
function reset() {
  draft = structuredClone(data.draft);
  undo = [];
  redo = [];
  if (!conflict) $("feedback").replaceChildren();
}
$("discard").onclick = async () => {
  if (
    await ask(
      "Änderungen verwerfen?",
      "Die gespeicherte Revision bleibt erhalten.",
      "Verwerfen",
    )
  ) {
    reset();
    render(false);
  }
};
window.addEventListener("beforeunload", (event) => {
  if (dirty()) {
    event.preventDefault();
    event.returnValue = true;
  }
});
async function submit(action, target) {
  if (busy) return;
  busy = true;
  $("feedback").replaceChildren();
  status(
    action === "preview" ? "Vorschau wird gebaut …" : "Prüfen und speichern …",
  );
  try {
    const revision = data.revision;
    const requestId = crypto.randomUUID?.();
    let out;
    try {
      out = await request(
        action,
        target
          ? { revision, target, requestId }
          : { revision, draft, requestId },
      );
    } catch (e) {
      if (e.status || action === "preview" || !requestId) throw e;
      try {
        out = await request("receipt", { requestId });
      } catch {}
      if (!out || out.pending) {
        conflict = true;
        throw Error(
          "Keine Bestätigung. Vor erneutem Speichern den Stand vergleichen.",
        );
      }
    }
    busy = false;
    if (action === "preview") {
      const path =
        area === "home" || !item
          ? "#home-" + out.study
          : area === "experiment"
            ? "lab/"
            : item.slug + "/";
      const link = el(
        "a",
        { href: out.url + path, target: "_blank", rel: "noopener" },
        "Zuletzt gebaute Vorschau öffnen ↗",
      );
      $("feedback").replaceChildren(
        link,
        muted(
          "Auftrag " +
            out.job.slice(0, 8) +
            " · Ein neuer Build ersetzt diese Vorschau.",
        ),
      );
      status();
      link.focus();
    } else {
      Object.assign(data, out);
      reset();
      render(false);
      status(
        action === "restore"
          ? "Als neue Revision wiederhergestellt"
          : out.cleanupPending
            ? "Entwurf gespeichert · temporäre Datei verblieben"
            : "Entwurf gespeichert",
      );
    }
  } catch (e) {
    busy = false;
    error(e);
  }
}
$("preview").onclick = () => submit("preview");
$("save").onclick = () => submit("save");

async function go(next, page = null) {
  if (
    dirty() &&
    !(await ask(
      "Entwurf verlassen?",
      "Ungespeicherte Änderungen gehen beim Wechsel verloren.",
      "Verwerfen und wechseln",
    ))
  )
    return;
  menu(false);
  area = next;
  item = page;
  reset();
  render();
}
function overview() {
  const open = pages("case").filter((p) => p.open).length;
  const photos = pages("series").reduce((n, p) => n + p.media.length, 0);
  return box(
    "dashboard",
    button("", () => go("home"), { className: "feature" }),
    box(
      "stats",
      ...[
        [pages("case").length, "Case Studies", "case"],
        [open, "Rollen offen", "case"],
        [photos, "Fotografien", "series"],
        [data.number, "Revisionen", "history"],
      ].map(([n, label, k]) => {
        const b = button("", () => go(k));
        b.append(el("strong", {}, String(n)), label + " →");
        return b;
      }),
    ),
    box(
      "wide",
      title("Kuratierte Arbeiten"),
      ...draft.home.cases.map((id) => line(openPage("case", id), hero(id))),
    ),
  );
}
function line(page, asset) {
  const b = button("", () => go(page.kind, page), { className: "line" });
  b.append(
    ...(asset ? [picture(asset, "")] : []),
    el("strong", {}, page.title),
    muted(rights[page.rights] || page.rights || "Nur Lesen"),
    "→",
  );
  return b;
}
function list() {
  const results = box("list");
  const filter = el("input", { type: "search", placeholder: "Titel suchen" });
  function refresh() {
    const matches = pages(area).filter((p) =>
      p.title.toLowerCase().includes(filter.value.toLowerCase()),
    );
    results.replaceChildren(
      ...matches.map((p) =>
        line(p, area === "case" ? hero(p.id) : p.media?.[0]?.id),
      ),
    );
    if (!matches.length) results.textContent = "Keine Treffer.";
  }
  filter.oninput = refresh;
  refresh();
  return box("stack", el("label", {}, "Filtern", filter), results);
}
function move(array, i, delta, key) {
  mutate(() => {
    const [m] = array.splice(i, 1);
    array.splice(i + delta, 0, m);
  });
  $(key)?.focus();
}
function order(array, i, key, start = 0) {
  return box(
    "row",
    button("Nach oben", () => move(array, i, -1, key), {
      disabled: i <= start,
    }),
    button("Nach unten", () => move(array, i, 1, key), {
      disabled: i === array.length - 1,
    }),
  );
}
function home() {
  const h = draft.home;
  const available = pages("case").filter((p) => !h.cases.includes(p.id));
  const result = box(
    "stack",
    select("Private Studie", Object.entries(studies), h.study, (v) =>
      mutate(() => (h.study = v)),
    ),
    muted(
      "Die Vorschau öffnet die gewählte Studie. Die persönliche Entscheidung bleibt offen.",
    ),
    title("Auswahl und Reihenfolge"),
  );
  h.cases.forEach((id, i) => {
    const key = "work-" + id;
    result.append(
      box(
        "panel",
        el("h3", { id: key, tabIndex: -1 }, caseName(id)),
        picture(hero(id), caseName(id)),
        box(
          "row",
          order(h.cases, i, key),
          button("Entfernen", () => mutate(() => h.cases.splice(i, 1)), {
            disabled: h.cases.length === 1,
          }),
        ),
      ),
    );
  });
  if (available.length && h.cases.length < 5)
    result.append(
      select(
        "Arbeit hinzufügen",
        [["", "Auswählen …"], ...available.map((p) => [p.id, p.title])],
        "",
        (id) => {
          if (id) mutate(() => h.cases.push(id));
        },
      ),
    );
  return result;
}
function field(label, obj, key, id = "example") {
  return el(
    "label",
    {},
    label,
    el("textarea", {
      rows: 3,
      id,
      required: true,
      value: obj[key],
      oninput: (e) => {
        const node = e.target;
        mutate(() => (obj[key] = node.value), false);
        if (node.value.trim() && node.value.length <= 4096) clearIssue(node);
        else if (node.value.length > 4096)
          mark([{ path: id, message: "Maximal 4096 UTF-16-Einheiten." }]);
      },
    }),
  );
}
function editCase() {
  const c = draft.cases[item.id];
  const result = box(
    "stack",
    title("Projekttext"),
    ...Object.keys(c.sections).map((k) =>
      field(
        data.headings[k] || k,
        c.sections,
        k,
        "cases." + item.id + ".sections." + k,
      ),
    ),
    title("Module"),
    el(
      "details",
      {},
      el("summary", {}, "Modulindex · " + c.modules.length),
      box(
        "row",
        ...c.modules.map((m, i) =>
          button(
            i + 1 + " · " + (labels[data.labels[m.key]] || data.labels[m.key]),
            () => {
              $(m.key).focus();
              $(m.key).scrollIntoView({ block: "center" });
            },
          ),
        ),
      ),
    ),
  );
  c.modules.forEach((m, i) => {
    const label = data.labels[m.key];
    const panel = box(
      "panel",
      el(
        "h3",
        { id: m.key, tabIndex: -1 },
        i + 1 + " · " + (labels[label] || label),
      ),
    );
    if (["overview", "system", "closing", "video"].includes(label))
      panel.append(
        muted(
          {
            overview: "Zeigt Projekttext und Archivfassung.",
            system: "Übernimmt den Abschnitt Designsystem.",
            closing: "Das dokumentierte Ergebnis ist schreibgeschützt.",
            video: "Videos und Poster bleiben unverändert.",
          }[label],
        ),
      );
    if (i > 0) panel.append(order(c.modules, i, m.key, 1));
    else panel.append(muted("Einstieg · feste Position"));
    for (const [j, id] of (m.assets || [m.asset].filter(Boolean)).entries()) {
      const asset = item.media.find((a) => a.id === id);
      const choices = item.media.map((a) => [
        a.id,
        a.label + " · " + a.id.slice(-6),
      ]);
      panel.append(
        box(
          "asset",
          picture(id, asset.label),
          box(
            "stack",
            select(
              "Bild " + (j + 1),
              choices,
              id,
              (next) =>
                mutate(() => {
                  if (m.asset) m.asset = next;
                  else m.assets[j] = next;
                }),
              "cases." +
                item.id +
                ".modules." +
                m.key +
                (m.asset ? ".asset" : ".assets." + j),
            ),
            muted((rights[asset.rights] || asset.rights) + " · " + id),
          ),
        ),
      );
    }
    result.append(panel);
  });
  return result;
}
function series() {
  const post = area === "post",
    group = post ? "journal" : "series";
  const captions = draft[group][item.id];
  return box(
    "stack",
    post
      ? muted(
          "Kapitel im Inhaltsverzeichnis · Bildtafeln und Archivtext bleiben unverändert.",
        )
      : null,
    ...item.media.map((a, i) =>
      box(
        "panel asset",
        picture(a.id, a.label),
        box(
          "stack",
          field(
            post ? "Kapitel " + (i + 1) : "Bildunterschrift",
            captions,
            a.id,
            group + "." + item.id + "." + a.id,
          ),
          muted(rights[a.rights] + " · " + a.id),
        ),
      ),
    ),
  );
}
function history() {
  return box(
    "stack",
    ...data.history
      .slice()
      .reverse()
      .map(({ number, date, revision }) =>
        box(
          "panel",
          el("strong", {}, number ? "Revision " + number : "Ausgangsstand"),
          muted(
            date ? new Date(date).toLocaleString("de-DE") : "Originaldaten",
          ),
          number === data.number
            ? muted("Aktuell")
            : button(
                "Wiederherstellen",
                async () => {
                  if (
                    await ask(
                      "Stand wiederherstellen?",
                      "Der gewählte Stand wird als neue Revision gesichert.",
                      "Wiederherstellen",
                    )
                  )
                    submit("restore", revision);
                },
                { disabled: data.readonly },
              ),
        ),
      ),
  );
}
function render(focus = true) {
  $("nav").replaceChildren(
    ...Object.entries(names).map(([id, name]) => {
      const b = button(name, () => go(id));
      if (area === id) b.setAttribute("aria-current", "page");
      return b;
    }),
  );
  const h = el("h1", { tabIndex: -1 }, item?.title || names[area]);
  const view = $("view");
  document.title = (item?.title || names[area]) + " · SHAYE Studio";
  view.replaceChildren();
  if (item) view.append(button("← " + names[area], () => go(area)));
  view.append(h);
  if (item)
    view.append(
      muted(
        (rights[item.rights] || item.rights || "Rechte offen") +
          " · HOLD" +
          (item.open ? " · Rolle offen" : ""),
      ),
    );
  if (area === "overview") {
    const dash = overview(),
      id = draft.home.cases[0];
    dash
      .querySelector(".feature")
      .append(
        picture(hero(id), caseName(id)),
        box(
          "stack",
          muted("Startseite · " + draft.home.study.toUpperCase()),
          el("strong", {}, caseName(id)),
          "Auswahl bearbeiten →",
        ),
      );
    view.append(dash);
  } else if (area === "system") {
    view.append(
      box(
        "panel",
        title("Formular und Status"),
        muted("Nur Lesen · Rechte offen"),
        field("Beispieltext", { value: "SHAYE" }, "value"),
        button("Speichern", null, { disabled: true, className: "primary" }),
      ),
    );
    view.querySelector("textarea").readOnly = true;
    view.append(
      title("Redaktionszustände"),
      ...[
        "Ungespeicherte Änderungen",
        "Vorschau belegt · erneut versuchen",
        "Prüfung fehlgeschlagen",
        "Versionskonflikt",
        "Entwurf gespeichert",
        "Restdatei prüfen",
        "Entwurf zu groß",
        "Nur Lesen · HOLD",
      ].map((note) => box("panel", el("strong", {}, note))),
    );
    mark([{ path: "example", message: "Beispiel für einen Feldhinweis" }]);
  } else if (area === "history") view.append(history());
  else if (!item && area !== "home") view.append(list());
  else if (
    readOnly() &&
    area !== "home" &&
    !["case", "series", "post"].includes(area)
  )
    view.append(el("p", {}, item.summary || item.title));
  else {
    const fields = el(
      "fieldset",
      { disabled: data.readonly },
      area === "home" ? home() : area === "case" ? editCase() : series(),
    );
    view.append(fields);
  }
  status();
  if (focus) {
    h.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }
}
request("data")
  .then((result) => {
    data = result;
    if (data.fixture) document.documentElement.classList.add("fixture");
    $("scope").textContent =
      (data.fixture ? "Testdaten" : "Privat") + " · HOLD";
    reset();
    render(false);
  })
  .catch(error);
