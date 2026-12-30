// Theme sync with validated localStorage and OS prefers-color-scheme listener (D26).
const theme = document.querySelector<HTMLButtonElement>("#theme");
const lightMedia = matchMedia("(prefers-color-scheme: light)");
const readStoredTheme = (): "light" | "dark" | null => {
  try {
    const val = localStorage.getItem("shaye-theme");
    return val === "light" || val === "dark" ? val : null;
  } catch {
    return null;
  }
};
const isLight = () => {
  const stored = document.documentElement.dataset.theme;
  if (stored === "light" || stored === "dark") return stored === "light";
  return lightMedia.matches;
};
function syncSwatches() {
  document.querySelectorAll<HTMLElement>("[data-swatch]").forEach((sample) => {
    const value = sample.parentElement?.querySelector("code");
    if (!value) return;
    const rgb = getComputedStyle(sample).backgroundColor;
    const channels = rgb.match(/^rgb\((\d+), (\d+), (\d+)\)$/);
    value.textContent = channels
      ? "#" + channels.slice(1).map(n => Number(n).toString(16).padStart(2, "0")).join("")
      : rgb;
  });
}
const syncTheme = () => {
  syncSwatches();
  const stored = document.documentElement.dataset.theme;
  const schemeMeta = document.querySelector<HTMLMetaElement>('meta[name="color-scheme"]');
  if (schemeMeta) {
    schemeMeta.content =
      stored === "light" ? "only light" : stored === "dark" ? "only dark" : "dark light";
  }
  if (!theme) return;
  const light = isLight();
  theme.setAttribute("aria-pressed", String(light));
  theme.setAttribute("aria-label", light ? "Dunkles Design aktivieren" : "Helles Design aktivieren");
};
if (theme) {
  const initialStored = readStoredTheme();
  if (initialStored) document.documentElement.dataset.theme = initialStored;
  theme.hidden = false;
  syncTheme();
  theme.onclick = () => {
    const next = isLight() ? "dark" : "light";
    document.documentElement.dataset.theme = next;
    syncTheme();
    try {
      localStorage.setItem("shaye-theme", next);
    } catch {}
  };
  const onSystemSchemeChange = () => {
    if (!document.documentElement.dataset.theme) syncTheme();
  };
  if (typeof lightMedia.addEventListener === "function") {
    lightMedia.addEventListener("change", onSystemSchemeChange);
  }
}

// Home hero slide switcher (instance-safe).
document.querySelectorAll<HTMLElement>(".hero").forEach((hero) => {
  const slides = [...hero.querySelectorAll<HTMLElement>(".slide")];
  if (slides.length <= 1) return;
  let index = 0;
  const count = hero.querySelector<HTMLOutputElement>("[data-slide-count]");
  hero.querySelectorAll<HTMLButtonElement>("[data-slide]").forEach((b) => {
    if (b.parentElement) b.parentElement.hidden = false;
    b.onclick = () => {
      index = (index + Number(b.dataset.slide) + slides.length) % slides.length;
      slides.forEach((s, i) => (s.hidden = i !== index));
      if (count) count.value = `${index + 1} / ${slides.length}`;
    };
  });
});

// Stable ID-based filter groups (D28: independent of DOM card ordering).
document.querySelectorAll<HTMLElement>("[data-filter-group]").forEach((group) => {
  const controls = group.querySelector<HTMLElement>(".filters");
  const buttons = [...group.querySelectorAll<HTMLButtonElement>("[data-filter]")];
  const cards = () => [...group.querySelectorAll<HTMLElement>("[data-series]")];
  const status = group.querySelector<HTMLOutputElement>("[data-filter-status]");
  if (!buttons.length || !controls) return;
  controls.hidden = false;
  const apply = (selected: string) => {
    buttons.forEach((btn) => btn.setAttribute("aria-pressed", String(btn.dataset.filter === selected)));
    let shown = 0;
    for (const card of cards()) {
      const match = selected === "all" || card.dataset.series === selected;
      card.hidden = !match;
      if (match) shown++;
    }
    if (status) status.textContent = shown === 1 ? "1 Serie" : `${shown} Serien`;
  };
  buttons.forEach((btn) => {
    btn.onclick = () => apply(btn.dataset.filter || "all");
  });
  apply("all");
});

// Instance-scoped gallery & lightbox with synchronized activeAssetId (R03).
const initGalleryWidget = (widget: HTMLElement) => {
  const gallery = widget.querySelector<HTMLElement>(".gallery");
  if (!gallery) return;
  const figures = [...gallery.querySelectorAll<HTMLElement>("figure[data-asset]")];
  if (!figures.length) return;

  const modesBar = widget.querySelector<HTMLElement>(".modes");
  const modeButtons = [...widget.querySelectorAll<HTMLButtonElement>("button[data-mode]")];
  const singleBar = widget.querySelector<HTMLElement>(".single");
  const singleStatus = widget.querySelector<HTMLElement>("[data-single-status]");
  const dialog = widget.querySelector<HTMLDialogElement>("dialog");

  let activeAssetId = figures[0].dataset.asset!;
  let currentMode = "1";

  const indexOfAsset = (assetId: string) => {
    const idx = figures.findIndex((f) => f.dataset.asset === assetId);
    return idx >= 0 ? idx : 0;
  };

  const renderGallery = () => {
    const activeIndex = indexOfAsset(activeAssetId);
    const isSingle = currentMode === "4";
    if (singleBar) {
      singleBar.hidden = !isSingle;
      singleBar.querySelectorAll<HTMLButtonElement>("button").forEach((btn) => {
        btn.disabled = figures.length <= 1;
      });
    }
    if (singleStatus) {
      singleStatus.textContent = `${activeIndex + 1} / ${figures.length}`;
    }
    figures.forEach((f, i) => {
      f.hidden = isSingle && i !== activeIndex;
    });
  };

  const setMode = (mode: string) => {
    currentMode = mode;
    gallery.dataset.mode = mode;
    modeButtons.forEach((btn) => btn.setAttribute("aria-pressed", String(btn.dataset.mode === mode)));
    renderGallery();
  };

  if (modesBar && modeButtons.length) {
    modesBar.hidden = false;
    modeButtons.forEach((btn) => {
      btn.onclick = () => setMode(btn.dataset.mode || "0");
    });
  }

  if (singleBar) {
    singleBar.querySelectorAll<HTMLButtonElement>("button[data-move]").forEach((btn) => {
      btn.onclick = () => {
        if (figures.length <= 1) return;
        const nextIdx =
          (indexOfAsset(activeAssetId) + Number(btn.dataset.move) + figures.length) % figures.length;
        activeAssetId = figures[nextIdx].dataset.asset!;
        renderGallery();
      };
    });
  }

  // Handle both initial hash (#tafel-N) and dynamic hashchange.
  const revealAnchor = () => {
    const hash = location.hash;
    if (!hash || hash === "#") return;
    const targetId = hash.slice(1);
    const target = widget.querySelector<HTMLElement>(`#${CSS.escape(targetId)}`);
    if (!target || !target.dataset.asset) return;
    activeAssetId = target.dataset.asset;
    setMode("1");
    target.scrollIntoView();
  };
  window.addEventListener("hashchange", revealAnchor);
  if (location.hash.startsWith("#tafel-")) revealAnchor();
  else setMode("1");

  // Synchronized modal dialog per gallery instance.
  if (dialog && typeof dialog.showModal === "function") {
    const links = figures
      .map((f) => f.querySelector<HTMLAnchorElement>("a"))
      .filter((a): a is HTMLAnchorElement => a !== null);
    const img = dialog.querySelector<HTMLImageElement>("img");
    const status = dialog.querySelector<HTMLElement>("span");
    const stepButtons = [...dialog.querySelectorAll<HTMLButtonElement>("[data-step]")];
    const closeBtn = dialog.querySelector<HTMLButtonElement>("[data-close]");

    const showInDialog = (idx: number) => {
      if (!links.length || !img) return;
      const safe = (idx + links.length) % links.length;
      const linkEl = links[safe];
      const fig = linkEl.closest<HTMLElement>("figure[data-asset]");
      if (fig?.dataset.asset) activeAssetId = fig.dataset.asset;
      const thumb = linkEl.querySelector("img");
      if (thumb?.dataset.canvas) img.dataset.canvas = thumb.dataset.canvas;
      else delete img.dataset.canvas;
      img.src = linkEl.href;
      img.alt = thumb?.alt || "";
      if (status) {
        status.textContent = `${safe + 1} / ${links.length} · ${img.alt}`;
      }
      stepButtons.forEach((b) => {
        b.disabled = links.length <= 1;
      });
    };

    links.forEach((a, i) => {
      a.onclick = (e) => {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button !== 0) return;
        e.preventDefault();
        showInDialog(i);
        dialog.showModal();
      };
    });

    dialog.onclose = () => {
      // Documented contract (R03): sync single-image view to last viewed dialog asset
      // and return focus deterministically to its visible trigger link.
      renderGallery();
      const idx = indexOfAsset(activeAssetId);
      const targetLink = figures[idx]?.querySelector<HTMLAnchorElement>("a");
      targetLink?.focus();
    };
    if (closeBtn) closeBtn.onclick = () => dialog.close();
    stepButtons.forEach((b) => {
      b.onclick = () => showInDialog(indexOfAsset(activeAssetId) + Number(b.dataset.step));
    });
    dialog.onkeydown = (e) => {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        showInDialog(indexOfAsset(activeAssetId) + (e.key === "ArrowRight" ? 1 : -1));
      }
    };
  }
};

document.querySelectorAll<HTMLElement>(".gallery-widget").forEach(initGalleryWidget);
// Fallback compatibility if a standalone .gallery exists without wrapper (e.g., synthetic fixtures).
document.querySelectorAll<HTMLElement>(".gallery").forEach((g) => {
  if (!g.closest(".gallery-widget") && g.parentElement) {
    initGalleryWidget(g.parentElement);
  }
});

// Font tester with human-readable axis labels and complete reset (R05).
document.querySelectorAll<HTMLFormElement>(".tester").forEach((f) => {
  const area = f.querySelector<HTMLTextAreaElement>("textarea");
  const select = f.querySelector<HTMLSelectElement>("select");
  const axes = f.querySelector<HTMLElement>(".axes");
  const controls = f.querySelector<HTMLElement>(".controls");
  if (!area || !select || !axes || !controls) return;
  const defaultText = area.dataset.defaultText ?? area.defaultValue;
  controls.hidden = false;

  const apply = () => {
    const sizeEl = f.elements.namedItem("size") as HTMLInputElement;
    const trackingEl = f.elements.namedItem("tracking") as HTMLInputElement;
    const leadingEl = f.elements.namedItem("leading") as HTMLInputElement;
    area.style.fontFamily = select.value;
    area.style.fontSize = sizeEl.value + "px";
    const minimum = Number(trackingEl.defaultValue);
    trackingEl.valueAsNumber = Math.max(minimum, Math.min(0.2, trackingEl.valueAsNumber));
    area.style.letterSpacing = trackingEl.value + "em";
    area.style.lineHeight = leadingEl.value;
    area.style.fontOpticalSizing = "none";
    const settings = [...axes.querySelectorAll<HTMLInputElement>("input")]
      .map((i) => `"${i.name}" ${i.value}`)
      .join(",");
    area.style.fontVariationSettings = settings || "normal";
    f.querySelectorAll<HTMLInputElement>("input").forEach((i) => {
      const out = i.parentElement?.querySelector("output");
      if (out) out.textContent = i.value;
    });
  };

  const buildAxes = () => {
    axes.replaceChildren();
    const opt = select.selectedOptions[0];
    if (!opt) return;
    const rawAxes: Record<string, number[]> = JSON.parse(opt.dataset.axes || "{}");
    const rawLabels: Record<string, string> = JSON.parse(opt.dataset.axisLabels || "{}");
    const hiddenAxes = new Set(
      (opt.dataset.hiddenAxes || "").split(",").map((s) => s.trim()).filter(Boolean),
    );
    for (const [tag, [min, value, max]] of Object.entries(rawAxes)) {
      if (hiddenAxes.has(tag)) continue;
      const label = document.createElement("label");
      const out = document.createElement("output");
      const input = document.createElement("input");
      label.textContent = `${rawLabels[tag] || tag} `;
      Object.assign(input, {
        type: "range",
        name: tag,
        min,
        max,
        step: "any",
        value,
      });
      input.setAttribute("aria-label", rawLabels[tag] || tag);
      out.textContent = String(value);
      label.append(out, input);
      axes.append(label);
    }
    apply();
  };

  select.onchange = buildAxes;
  f.oninput = apply;
  f.onreset = () => {
    setTimeout(() => {
      area.value = defaultText;
      buildAxes();
    });
  };
  buildAxes();
});

// Lab motion controls (R05: Replay, Pause/Resume, Reset; honors prefers-reduced-motion).
document.querySelectorAll<HTMLElement>("[data-motion-widget]").forEach((widget) => {
  const target = widget.querySelector<HTMLElement>(".motion");
  const controls = widget.querySelector<HTMLElement>(".motion-controls");
  const status = widget.querySelector<HTMLOutputElement>("[data-motion-status]");
  const playBtn = widget.querySelector<HTMLButtonElement>("[data-motion-action='play']");
  const pauseBtn = widget.querySelector<HTMLButtonElement>("[data-motion-action='pause']");
  const resetBtn = widget.querySelector<HTMLButtonElement>("[data-motion-action='reset']");
  if (!target || !controls) return;

  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let paused = false;

  const updateMotionStatus = () => {
    if (!status) return;
    if (reduced.matches) {
      status.textContent = "Reduzierte Bewegung aktiv (statische Ansicht).";
    } else if (paused) {
      status.textContent = "Animation pausiert.";
    } else {
      status.textContent = "Animation bereit.";
    }
  };

  controls.hidden = false;
  if (pauseBtn) {
    pauseBtn.onclick = () => {
      if (reduced.matches) {
        updateMotionStatus();
        return;
      }
      paused = !paused;
      target.style.animationPlayState = paused ? "paused" : "running";
      pauseBtn.setAttribute("aria-pressed", String(paused));
      pauseBtn.textContent = paused ? "Fortsetzen" : "Pause";
      updateMotionStatus();
    };
  }
  if (playBtn) {
    playBtn.onclick = () => {
      if (reduced.matches) {
        updateMotionStatus();
        return;
      }
      paused = false;
      target.style.animationPlayState = "running";
      if (pauseBtn) {
        pauseBtn.setAttribute("aria-pressed", "false");
        pauseBtn.textContent = "Pause";
      }
      target.classList.remove("motion");
      void target.offsetWidth;
      target.classList.add("motion");
      if (status) status.textContent = "Animation neu gestartet.";
    };
  }
  if (resetBtn) {
    resetBtn.onclick = () => {
      paused = false;
      target.style.animation = "none";
      target.style.animationPlayState = "running";
      if (pauseBtn) {
        pauseBtn.setAttribute("aria-pressed", "false");
        pauseBtn.textContent = "Pause";
      }
      void target.offsetWidth;
      target.style.animation = "";
      updateMotionStatus();
    };
  }
  if (typeof reduced.addEventListener === "function") {
    reduced.addEventListener("change", updateMotionStatus);
  }
  updateMotionStatus();
});

// Mobile menu toggle with Escape focus return (R04).
const menu = document.querySelector<HTMLButtonElement>("#menu");
if (menu) {
  menu.hidden = false;
  menu.onclick = () =>
    menu.setAttribute("aria-expanded", String(menu.getAttribute("aria-expanded") !== "true"));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
      menu.setAttribute("aria-expanded", "false");
      menu.focus();
    }
  });
}

// Search with deep-link preservation of unrelated query params & hash + Back/Forward history (D27).
const finder = document.querySelector<HTMLElement>(".finder");
if (finder) {
  const input = finder.querySelector<HTMLInputElement>("input");
  const category = finder.querySelector<HTMLSelectElement>("select");
  const resetBtn = finder.querySelector<HTMLButtonElement>("button");
  const output = finder.querySelector<HTMLOutputElement>("output");
  const emptyState = finder.querySelector<HTMLElement>("[data-empty]");
  if (input && category && output) {
    input.closest<HTMLElement>(".row")!.hidden = false;
    const validKinds = new Set([...category.options].map((o) => o.value));
    const normalize = (text: string) =>
      text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
    const links = [...finder.querySelectorAll<HTMLAnchorElement>("a[data-kind]")].map((a) => ({
      a,
      text: normalize(`${a.innerText} ${a.dataset.summary || ""}`),
    }));

    const syncFromUrl = () => {
      const url = new URL(location.href);
      input.value = url.searchParams.get("q") || "";
      const rawKind = url.searchParams.get("kind") || "";
      category.value = validKinds.has(rawKind) ? rawKind : "";
    };

    const applyFilter = (historyMode: "none" | "replace" | "push") => {
      const trimmed = input.value.trim();
      const words = trimmed ? normalize(trimmed).split(/\s+/) : [];
      let count = 0;
      for (const { a, text } of links) {
        const matchKind = !category.value || a.dataset.kind === category.value;
        const matchWords = words.every((w) => text.includes(w));
        a.hidden = !matchKind || !matchWords;
        if (!a.hidden) count++;
      }
      output.textContent = count === 1 ? "1 Treffer" : `${count} Treffer`;
      if (emptyState) emptyState.hidden = count !== 0;

      if (historyMode !== "none") {
        const nextUrl = new URL(location.href);
        if (input.value) nextUrl.searchParams.set("q", input.value);
        else nextUrl.searchParams.delete("q");
        if (category.value) nextUrl.searchParams.set("kind", category.value);
        else nextUrl.searchParams.delete("kind");
        const nextHref = nextUrl.pathname + nextUrl.search + nextUrl.hash;
        if (nextHref !== location.pathname + location.search + location.hash) {
          if (historyMode === "push") history.pushState(null, "", nextHref);
          else history.replaceState(null, "", nextHref);
        }
      }
    };

    syncFromUrl();
    applyFilter("none");
    input.oninput = () => applyFilter("replace");
    category.onchange = () => applyFilter("push");
    if (resetBtn) {
      resetBtn.onclick = () => {
        input.value = "";
        category.value = "";
        applyFilter("push");
        input.focus();
      };
    }
    window.addEventListener("popstate", () => {
      syncFromUrl();
      applyFilter("none");
    });
  }
}

// CSS selects the study without scripting. Expose the same location to assistive technology.
const studies = document.querySelectorAll<HTMLAnchorElement>(".edition nav a");
if (studies.length) {
  const syncStudy = () => {
    const current = [...studies].find(a => a.hash === location.hash) ?? studies[0];
    studies.forEach(a => a === current ? a.setAttribute("aria-current","location") : a.removeAttribute("aria-current"));
  };
  syncStudy();
  window.addEventListener("hashchange",syncStudy);
}

// OA-RC1-04: Touch/keyboard toggle for Rift Futur-100 homepage showcase.
document.querySelectorAll<HTMLElement>("[data-rift-futr]").forEach((wrap) => {
  const toggle = wrap.querySelector<HTMLButtonElement>("[data-rift-futr-toggle]");
  if (!toggle) return;
  toggle.onclick = () => {
    const active = wrap.dataset.futrActive !== "true";
    if (active) wrap.dataset.futrActive = "true";
    else delete wrap.dataset.futrActive;
    toggle.setAttribute("aria-pressed", String(active));
  };
});

// OA-RC1-05: Touch/click toggle for kinetic manifest words without trapping focus.
document.querySelectorAll<HTMLElement>(".manifest-word").forEach((word) => {
  word.addEventListener("click", () => {
    const active = word.dataset.active !== "true";
    if (active) word.dataset.active = "true";
    else delete word.dataset.active;
  });
  word.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      const active = word.dataset.active !== "true";
      if (active) word.dataset.active = "true";
      else delete word.dataset.active;
    }
  });
});

// OA-RC1-23: Scoped contact stage hover/focus reaction (never mutates global theme or localStorage).
if (document.body.dataset.page === "kontakt") {
  const pill = document.querySelector<HTMLAnchorElement>(".contact-pill");
  const setActive = (on: boolean) => {
    if (on) document.body.dataset.contactActive = "true";
    else delete document.body.dataset.contactActive;
  };
  if (pill) {
    pill.addEventListener("pointerenter", () => setActive(true));
    pill.addEventListener("pointerleave", () => setActive(false));
    pill.addEventListener("focus", () => setActive(true));
    pill.addEventListener("blur", () => setActive(false));
  }
  window.addEventListener("pagehide", () => setActive(false));
}
