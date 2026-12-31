# SHAYE V1.0.0-RC1 · Unabhängige Abschlussrevision (`REV-RC1-01` bis `REV-RC1-12`)

**Status:** Technisch geprüft (`HOLD` für reale Veröffentlichung; persönliche Produktabnahme `OPEN`).  
**Referenzstand:** V0.9.4 (`/Users/shaye/SHAYE-094-iIKNHM/site-private`, `f2e8f11`)  
**Private Vorschau:** `http://127.0.0.1:4364/` (isoliertes statisches Webroot ohne Fallbacks)  
**Nachabnahme & Vergleich:** `http://127.0.0.1:4365/system/#nachabnahme` & `#vergleich`

---

## 1. Externe Revisionsbefunde (`REV-RC1-01` bis `REV-RC1-12`)

| ID | Bereich | Prüfumfang & Ergebnis | Status (Technik / Nachweis) |
|---|---|---|---|
| `REV-RC1-01` | Browser-Testabdeckung | `44/44` reguläre private Routen (`99` Seitenaufrufe je Engine inkl. Desktop 1440×900, Mobile 390×844, 320×568, Touch, `JS=false`, `prefers-reduced-motion`) in Chromium `161.0.8219.4`, Firefox `162.0.1` und WebKit `27.2`: `0` Page-Errors, `0` Console-Errors, `0` HTTP-Fehler, `0` horizontale Überläufe. Echte physische Mobilgeräte bleiben `UNVERIFIED` (Emulation). | PASS (Emulation) |
| `REV-RC1-02` | 109 Projekt-Sprungziele | Expliziter `109/109`-Abgleich aller `#tafel-*`-IDs auf den 12 Case-Study-Routen gegen V0.9.4 (`missing_in_rc1: []`, `duplicate_ids: []`), zusätzlich Anker-Auflösung `/architektur/#tafel-3` mit `JS=true` und `JS=false` in allen 3 Engines bestätigt. | PASS |
| `REV-RC1-03` | Header-Systematik (44 Routen) | Vollständiges Inventar der 44 Routen (s. Abschnitt 2): Bildgestützte Seiten nutzen einheitlich „Text vor Bild“ (`.hero`, `.lead` mit Scrim, `.billboard`), reine Textseiten bleiben ohne künstliches Headerbild, `/kontakt/` ist begründete Minimal-Bühne (`OA-RC1-23`). `/about/` = redaktionelles Profil, `/tim/` = fotografisches Profil. | PASS |
| `REV-RC1-04` | Echte First-Letter-Wide-Animation | `variants/build.py` (`wrap_first_letter`) kapselt ausschließlich den ersten sichtbaren Buchstaben in `<span class="flw-wrap"><span class="flw-cap">X</span>…</span>` (verhindert Flex-Spaltung in `.line` und erhält exakten Accessible Name). `w0=16 → wMid=27–28 → wEnd=28` in Chromium/Firefox/WebKit; `64.8px` auf `/oase/` `.signature`, `60.48px` auf `/suche/` `.finder > a strong`. | PASS |
| `REV-RC1-05` | SE-Rift-Interpolationsfehler | FontTools-Beweis an `f-0a37f7b438c7484c5d35.woff2`: `gvar` besitzt für `K` `(400,0)`, `(400,50)`, `(400,100)`, `(900,0)`, `(900,100)` — kein Master `(900,50)` (`yMax=795`, +17,78 %). Alle `(wght > 450, 0 < wdth < 100)`-Zonen aus `src/styles/*` und `variants/E.css` entfernt (`CHECK DONE, exit: 0`). `mono=100` senkt Versalhöhe linear von `675` auf `625` (beabsichtigt). | PASS |
| `REV-RC1-06` | Optische Schriftgrößen | Rollendifferenzierte Skalierung `--optical-display` / `--optical-label` (`rift: 1/1`, `opaque: 1.02/1.16`, `frontend: 1/1.02`, `ulmer-fraktur: 0.78/0.86`) in `identity.css` und `variants/E.css`. | PASS |
| `REV-RC1-07` | Masonry als Standard | `data-mode="1"` Standard in `Gallery.astro`, `variants/E.css` Multi-Column-Layout + Fallback; isolierter Test mit neu angelegter synthetischer Serie bestätigt Standard `data-mode="1"`, Lightbox- und Fokusreihenfolge. | PASS |
| `REV-RC1-08` | Medien-Fit-Vertrag | Hero-Slides `object-fit: cover`; Oase-Case auf schmalen Viewports `< 55rem` (`320`, `390`, `768`) mit `object-fit: contain` auf `#324755` (`100%` Sichtbarkeit ohne App-Beschnitt), Desktop (`1440`, `1920`) `cover`; Profilbild vollständig unbeschnitten. | PASS |
| `REV-RC1-09` | Theme-Konflikt-Prüfung | `meta[name=color-scheme]` + CSS `color-scheme: only light` / `only dark` halten explizite Seitenwahl gegen gegenteiliges OS-Theme nach Reload stabil (`rgb(243, 242, 237)` / `rgb(14, 14, 16)`). Externe Browser-Extensions bleiben unbeeinflussbar; Kontakt-Hover leakt nicht. | PASS (Browser-Theme) |
| `REV-RC1-10` | Vollständige Liefergegenstände | Alle 5 Artefakte unter `/Users/shaye/SHAYE-1.0.0-RC1/` erzeugt und mit `SHA256SUMS.txt` sowie 100%-Dateiparität in `REVIEW-ALLOWLIST.sha256` ohne private/geheime Dateien verifiziert. | PASS |
| `REV-RC1-11` | Isolierte statische Distribution | `/Users/shaye/SHAYE-1.0.0-RC1/site-private` läuft auf Port `4364` komplett ohne Fallback; `tests/private_static.py` bestätigt `655` Dateien, `44` Routen, `9` Fehlerantworten, `7` Byte-Ranges. | PASS |
| `REV-RC1-12` | Systemübergreifende Anforderungen | Hosting (`docs/HOSTING-ALFAHOSTING.md`, `.htaccess`-Vorlage), SEO/JSON-LD (`44` Blöcke, `0` Fehler) + KI-Suche (`robots.txt`), Fail-closed Release-Guards (`HOLD`), Studio-Kompatibilität und Bestandsschutz verifiziert. | PASS |

---

## 2. Vollständige Header-Inventarisierung (`REV-RC1-03`, 44 Routen)

- **Hero-Stage (Text vor Bild):** `/` (`home`)
- **Intro + Billboard (Text vor Bild):** `/work/`, `/fotografie/`, `/architektur/`, `/landschaft/`, `/portrait/`, `/streetart/`, `/tierfotografie/`, `/tim/`
- **Lead-Stage (Text vor Bild / Case Studies mit Scrim):** `/alarmstufe-brot/`, `/digitale-skulptur/`, `/frontend-magazin/`, `/jennifer-subke/`, `/kinderbuch/`, `/logos/`, `/oase/`, `/poster-und-prints/`, `/shaye/`, `/shaye-design/`, `/state-of-the-x/`, `/walk-on/`
- **Profile-Intro (ungeschnittenes Bild + Text):** `/about/`
- **Minimalistische Kontakt-Bühne (Ausnahme OA-RC1-23):** `/kontakt/`
- **Text-Intro (bewusst ohne Headerbild):** `/blog/`, `/blog/balance/`, `/blog/branding/`, `/blog/design-thinking/`, `/blog/farbenlehre/`, `/blog/hierarchie/`, `/blog/marketing/`, `/blog/styleguide/`, `/downloads/`, `/frontend/`, `/opaque/`, `/projects/`, `/projects/chess-and-chains/`, `/projects/glide-to-do/`, `/projects/keyless/`, `/projects/steps/`, `/recht/`, `/rift/`, `/suche/`, `/type/`, `/ulmer-fraktur/`

---

## 3. Accessibility, Labor-Performance, Kontakt, SEO & Bestandsschutz

- **Accessibility (Sektion 22):** `axe-core` meldet `0` Verstöße auf `12` repräsentativen geänderten Routen in Dark & Light (`24` Läufe). Hinweis: Automatisierte Prüfung ersetzt keinen manuellen Screenreader-Test (`UNVERIFIED` für VoiceOver/NVDA).
- **Labor-Performance (Sektion 22):** Lokale Ladezeiten über Loopback `11.6 ms` (`/kontakt/`) bis `59.5 ms` (`/`); `font-display: swap` mit metrisch angepasster Ersatzschrift (`size-adjust: 92.7%`). Echte Felddaten erst nach Go-Live messbar.
- **Kontaktseite (Sektion 19):** Geprüft über `320×568`, `844×390` Landscape, `390×844`, `1440×900`, Fokus-Eintritt (`rgb(254, 219, 67)` auf gesamtem Viewport), Fokus-Verlust, Reduced Motion, Navigation zur Startseite (`rgb(14, 14, 16)`) und Browser-Zurück (`rgb(14, 14, 16)`). Mail-Zustellbarkeit bleibt Eigentümer-Bestätigung.
- **Bestandsschutz (Sektion 25):** `/Users/shaye/SHAYE-094-iIKNHM/`, `.local/` Originalmedien und Originalschriften sowie geschützte Nachbar-Apps (`Listing Desk`, `Job-Profil`, `Musik-Scanner`) blieben unverändert. `package.json` Version bleibt `0.9.4`.

---

## 4. Final Evidence Handover (Präzisierte Nachweise)

- **Identität & Versionszuordnung:** `package.json` bleibt bewusst auf `0.9.4` (keine Versionsanhebung vor Eigentümer-Freigabe). Der Release-Candidate trägt die Produktbezeichnung **SHAYE V1.0.0-RC1** auf Branch `development`. Alle Web-Artefakte (`site-private`, `site-synthetic-public`, `preview` auf Ports `4364`/`4365`) sowie `verify_rc1.py` (`72/72 PASS`), `adversarial_audit.py` (`22/22 PASS`) und `rc1-handover-evidence.json` entstammen dem Code-Stand `27812d1` (anschließender reiner Doku-Commit ändert 0 Bytes an `src/`, `variants/`, `content/` oder den statischen Ausgaben).
- **109/109 Projekt-Sprungziele (dynamisch JS & No-JS):** In `evidence/rc1-handover-evidence.json` wurden nicht nur alle `109/109` `#tafel-*`-IDs statisch gegen V0.9.4 abgeglichen (`missing_in_rc1: []`, `duplicate_ids: []`), sondern **alle 109 konkreten URL+Fragment-Ziele** auf den 12 Case-Routes einzeln in Chromium mit `java_script_enabled=True` (`109/109 PASS`) und `java_script_enabled=False` (`109/109 PASS`, `0` Fehler) geladen und auf Sichtbarkeit geprüft.
- **Dynamische Zwischenzustände variabler Schriftanimationen:** `fontTools` (`instantiateVariableFont`) prüfte 5 Interpolationsschritte (`t = 0.0, 0.25, 0.5, 0.75, 1.0`) über alle 9 aktiven Variante-E-Animationspfade auf `f-0a37f7b438c7484c5d35.woff2` (`0` Überschwinger-Anomalien über `yMax > 700` bei `A–Z`); zusätzlich bestätigte Chromium-Sampling bei ~110 ms Mittenübergang (`flw_steps`, `manifest_weight/width/mono`, `callout_futr`, `contact_pill`) `0` Zwischenframes in `(wght > 450, 0 < wdth < 100)`.
- **Browserseitiger Dark-Mode-Konflikt:** Der ursprüngliche Konflikt durch Drittanbieter-Erweiterungen bzw. natives macOS-Chrome/Safari-Auto-Darkening wurde lokal unter Playwright-Emulation (`color_scheme` dark/light) **nicht als nativer Browserfehler reproduziert**, sondern als technisch plausible Gegenmaßnahme (`meta[name=color-scheme]` + `only light`/`only dark` hält explizite Seitenwahl gegen gegenteiliges OS-Theme nach Reload) verifiziert. Browser-Extensions bleiben extern unbeeinflussbar.
- **Accessibility-Abdeckung:** `axe-core` lief über **alle `44/44` regulären privaten Routen** in `dark` und `light` (`88` Läufe, `0` Verstöße in `evidence/rc1-handover-evidence.json`). Manuelle Screenreader-Tests (VoiceOver/NVDA) sowie Tests auf physischen Mobilgeräten bleiben `UNVERIFIED`.
- **62-Abschnitte-Abdeckung:** Vollständig dokumentiert in [OA-RC1-MATRIX.md](OA-RC1-MATRIX.md#3-vollst%C3%A4ndige-abdeckung-aller-62-abschnitte-des-rc1-master-prompts).
