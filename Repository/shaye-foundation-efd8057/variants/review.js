(async () => {
  const get = (id) => document.getElementById(id);
  const palette = get("farben");
  const signal = document.createElement("div");
  signal.className = "token-card";
  signal.innerHTML =
    '<i data-swatch="signal" style="background:var(--signal)"></i><strong>SHAYE</strong><small>Signalgelb <code>--signal</code></small>';
  palette.querySelector(".token-grid").append(signal);
  const scale = document.createElement("div");
  scale.className = "rv-scale";
  scale.innerHTML =
    '<span style="--measure:var(--edge)">Seitenrand</span><span style="--measure:var(--gap)">Rasterabstand</span>';
  palette.append(scale);
  for (const row of get("familien").querySelectorAll(".line[data-family]")) {
    row.style.setProperty(
      "--sample-family",
      row.querySelector("span").style.fontFamily,
    );
  }
  const grid = document.querySelector(".reacceptance-grid");
  const template = grid.firstElementChild.cloneNode(true);
  const notice = get("rv-reference");
  const route = get("rv-route");
  const width = get("rv-width");
  const frame = document.querySelector(".rv-scroll iframe");
  let ref = { commit: "Studie", version: "1.0.0-RC1", origin: location.origin };
  if (location.hostname === "127.0.0.1" && location.port === "4397") {
    try {
      const response = await fetch("/proof/reference.json");
      if (!response.ok) throw Error();
      ref = await response.json();
      notice.textContent =
        ref.version + " · " + ref.commit.slice(0, 12) + " · privat · HOLD";
    } catch {
      notice.textContent = "Referenz fehlt. Nur Studienansicht verfügbar.";
    }
  }
  function proofLink(file, label) {
    const link = document.createElement("a");
    link.href = "/proof/" + encodeURIComponent(file);
    link.target = "_blank";
    link.rel = "noopener";
    link.textContent = label;
    return link;
  }
  if (ref.matrix) {
    const theme = get("matrix-theme");
    const role = get("matrix-role");
    const rows = get("matrix-rows");
    const groups = [...new Set(ref.matrix.map(row => row.group))];
    for (const group of groups) role.add(new Option(group, group));
    function compare() {
      rows.replaceChildren();
      for (const group of groups) {
        if (role.value && role.value !== group) continue;
        const heading = document.createElement("h3");
        heading.textContent = group;
        rows.append(heading);
        for (const row of ref.matrix.filter(r => r.group === group)) {
          const block = document.createElement("div");
          block.className = "matrix-row";
          const title = document.createElement("a");
          title.textContent = row.name + " ↗";
          title.href = ref.origin + row.route;
          title.target = "_blank";
          title.rel = "noopener";
          const strip = document.createElement("div");
          strip.className = "matrix-strip";
          for (const [label, file] of Object.entries(row[theme.value])) {
            const link = proofLink(file, label);
            const image = new Image();
            image.loading = "lazy";
            if (ref.dimensions?.[file]) {
              [image.width, image.height] = ref.dimensions[file];
            }
            image.alt = row.name + " · " + label;
            image.src = link.href;
            link.append(image);
            strip.append(link);
          }
          block.append(title, strip);
          rows.append(block);
        }
      }
    }
    theme.onchange = role.onchange = compare;
    compare();
  }
  get("website").href = ref.origin;
  function show() {
    frame.src = get("rv-open").href = ref.origin + route.value;
  }
  route.onchange = show;
  width.onchange = () => {
    frame.style.width = width.value ? width.value + "px" : "";
  };
  show();

  const key = "shaye-review-" + ref.commit;
  const tools = document.createElement("div");
  tools.className = "rv-tools";
  tools.innerHTML =
    '<button type="button">Punkt ergänzen</button><button type="button">Protokoll sichern ↓</button><output aria-live="polite"></output>';
  grid.before(tools);
  const feedback = tools.querySelector("output");
  let data = {};
  let writable = true;
  try {
    data = JSON.parse(localStorage.getItem(key) || "{}");
    if (!data || typeof data !== "object" || Array.isArray(data)) throw Error();
  } catch {
    writable = false;
    data = {};
  }
  function report() {
    const open = Object.values(data).filter((x) => x.status === "OFFEN").length;
    feedback.textContent =
      open +
      " von " +
      grid.children.length +
      " offen · " +
      (writable
        ? "lokal im Browser"
        : "Speicherung blockiert, bitte exportieren");
  }
  function save() {
    if (writable) {
      try {
        localStorage.setItem(key, JSON.stringify(data));
      } catch {
        writable = false;
      }
    }
    report();
  }
  function prepare(card, id, extra = false) {
    const link = card.querySelector(".reacceptance-actions a");
    const title = card.querySelector("h3");
    const select = card.querySelector("select");
    const badge = card.querySelector(".reacceptance-badge");
    const item = (data[id] ||= {
      punkt: extra ? "" : title.textContent,
      seite: extra ? route.value : link.getAttribute("href"),
      status: "OFFEN",
      datum: "",
      wunsch: "",
      screenshot: "",
    });
    card.dataset.finding = id;
    card.querySelector("code").textContent = id;
    select.dataset.reacceptStatus = id;
    select.setAttribute("aria-label", "Status für " + id);
    for (const option of select.options)
      option.textContent = option.value.toUpperCase();
    select.value = item.status.toLowerCase();
    badge.textContent = item.status;
    function page() {
      const path = item.seite.startsWith("/") ? item.seite : "/" + item.seite;
      link.href =
        (path.startsWith("/system/") ? location.origin : ref.origin) + path;
      link.target = "_blank";
      link.rel = "noopener";
    }
    page();
    function field(name, label, type = "text") {
      const wrapper = document.createElement("label");
      wrapper.textContent = label;
      const input = document.createElement(
        type === "textarea" ? type : "input",
      );
      if (type !== "textarea") input.type = type;
      input.value = item[name];
      input.oninput = () => {
        item[name] = input.value;
        if (name === "seite") page();
      };
      wrapper.append(input);
      card.append(wrapper);
      return input;
    }
    if (extra) {
      title.textContent = "Weitere Beobachtung";
      card.querySelector("p").remove();
      field("punkt", "Prüfpunkt");
      field("seite", "Seitenpfad ab /");
    } else if (ref.belege?.[id]) {
      const proof = document.createElement("div");
      proof.className = "rv-proof";
      for (const [label, file] of Object.entries(ref.belege[id])) {
        const a = document.createElement("a");
        a.href = "/proof/" + encodeURIComponent(file);
        a.textContent = label + " ↗";
        a.target = "_blank";
        a.rel = "noopener";
        proof.append(a);
      }
      card.querySelector(".reacceptance-actions").before(proof);
    }
    const date = field("datum", "Prüfdatum", "date");
    field("wunsch", "Korrekturwunsch", "textarea");
    field("screenshot", "Screenshot / Referenz");
    card.oninput = (event) => {
      item.status = badge.textContent = select.value.toUpperCase();
      if (!date.value && event.target !== date) {
        const today = new Date();
        item.datum = date.value = new Date(
          +today - today.getTimezoneOffset() * 60000,
        )
          .toISOString()
          .slice(0, 10);
      }
      save();
    };
  }
  for (const card of grid.children) prepare(card, card.dataset.finding);
  function add(id) {
    const card = template.cloneNode(true);
    prepare(card, id, true);
    grid.append(card);
    return card;
  }
  for (const id of Object.keys(data)) if (/^NEU-\d+$/.test(id)) add(id);
  tools.children[0].onclick = () => {
    const card = add("NEU-" + (grid.querySelectorAll('[data-finding^="NEU-"]').length + 1));
    save();
    card.querySelector("input").focus();
  };
  tools.children[1].onclick = () => {
    const punkte = Array.from(grid.children, (card) => {
      const id = card.dataset.finding;
      return {
        id,
        ...data[id],
        link: card.querySelector(".reacceptance-actions a").href,
      };
    });
    const blob = new Blob(
      [
        JSON.stringify(
          { version: ref.version, commit: ref.commit, punkte },
          null,
          2,
        ),
      ],
      { type: "application/json" },
    );
    const download = document.createElement("a");
    download.href = URL.createObjectURL(blob);
    download.download =
      "SHAYE-Nachabnahme-" + ref.commit.slice(0, 12) + ".json";
    download.click();
    setTimeout(() => URL.revokeObjectURL(download.href), 10000);
  };
  report();
})();
