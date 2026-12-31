# Abnahme 0.4.0 — Interaction & Quality Foundations · 26.12.2026

**Lokaler technischer Stand bestanden.** Persönliche Designabnahme, redaktionelle Freigabe, Rechtefreigabe und produktives Deployment bleiben bewusst offen. Basis: `development` bei `bdbfd40` (gesichert unter `/Users/shaye/Developer/QA/SHAYE-0.3.0-backup/`). Keine Änderungen am historischen Repository (`e9b377e...`), am Audit V1.2.0 oder an geschützten Anwendungen. Kein Remote eingerichtet.

## Werkzeug- & Browser-Versionen

| Komponente | Version |
|---|---|
| OS | `macOS-27.3.1-arm64-arm-64bit` |
| Node.js / npm | `v26.15.1` / `11.21.3` |
| Python | `3.12.16` |
| Astro / Zod / TypeScript / axe-core | `7.5.3` / `4.6.7` / `6.0.3` / `4.14.1` |
| Chromium / Firefox / WebKit (Playwright) | `161.0.8219.4` / `162.0.1` / `27.2` |

## Tatsächlich ausgeführte Prüfungen

| Prüfung | Ergebnis |
|---|---|
| R02-Paketintegrität | Beide `SHA256SUMS.txt` in `SHAYE_Review_V0.3.0_R02` 100 % OK (`.local/r02_sha256_verify.log`). |
| Synthetischer Fixture-Build (`npm run build:fixture`) | `21` Seiten in `253 ms` ohne private SHAYE-Daten; `test_schema.mjs` gegen Fixture `16/16 PASS`. |
| Sauberer Reimport (`R02`) | `scripts/import.py` in frisches Temp-Verzeichnis ohne Netzabruf: **606/606** Dateien bytegleich (`.local/reimport_check.json`). |
| `npm run check` | `0` Fehler, `0` Warnungen, `0` Hinweise (`26` Dateien). |
| Doppelter deterministischer Build | `660` Dateien (`51` HTML-Seiten), `identicalSecondBuild: true` (`.local/build_manifest.json`). |
| `node tests/test_schema.mjs` | `17/17 PASS` (Hash-Bindung, Case-Module, Achsen, Rechte, URI/Host-Checks). |
| `node tests/test_asset_guard.mjs` | `16/16 PASS` (14 synthetische Fälle + realer Katalog & `.local/public` Inventar/Hashes). |
| `node tests/test_release_policy.mjs` | `9/9 PASS` (reale Sperre Exit `2` + 8 synthetische transitive Positiv-/Negativtests). |
| `python -O tests/test_import.py` | `13/13 PASS` (`D19`, `D20`, `D21`, `D31`, `R02` Cache-Heilung & Reimport). |
| `python -O tests/test_preview.py` | `14/14 PASS` (13 synthetische Cases + realer `206` Range-Request gegen `dist/`). |
| `python -O tests/test_refs.py` | `16/16 PASS` (HTML-Attribute, Cross-Page-Fragmente, CSS-`url(...)`, `python -O`-Negativtest). |
| `python -O tests/test_review_privacy.py` | `11/11 PASS` (POSIX/`/home`/`~/Developer`/Windows/E-Mail, CSV-`?`/`#`-Erhalt, Formel-Schutz, Regex-Integrität). |
| `npm test` + `python -O tests/verify.py` | `PASS` (51 Routen, HTML+CSS-Refs, alle Medien-SHA-256, 7 stumme Videos, `expectations.json`, 263 URL-Zeilen). |
| `npm run nojs` (Chromium 375 px, JS aus) | `51/51` Routen HTTP `200`, H1/Nav sichtbar, 0 Überlauf, `5` private Pfade HTTP `404`. |
| `npm run browser` (Smoke + entkoppelte Matrix) | **51/51** Chromium-Smoke, **234/234** Matrix (Chromium/Firefox/WebKit × Dark/Light × Reduced/No-Pref × 320/768/1440), **65/65** Feature-Checks (inkl. 390/1024/1920, 200%-Zoom-Simulation, Open-Dialog- & Open-Menu-`axe`, Video-Seek in allen 3 Engines). |
| `npm audit --audit-level=low` | `0` Schwachstellen. |
| `gitleaks dir dist --redact=100 --no-banner` | Exit `0`, keine Befunde (`23 MB` gescannt). |
| `npm run release` | Exit `2`, `release/` leer. |

> [!NOTE]
> **Hinweis zum Preview-Port:** Auf `127.0.0.1:4327` lief während des Testlaufs bereits ein älterer Prozess ohne Range-Support. Die Verifikation startete `scripts/serve.mjs` auf einem eigenen freien Loopback-Port mit expliziter `206 Partial Content`-/Header-Vorabprüfung (dieser ältere Prozess wurde nicht beendet).

## Video-Seek-Ergebnisse (`R06`)

- **Chromium**: `ok: True`, `duration: 4.671 s`, `currentTime: 1.5 s`, `10` HTTP-`206`-Antworten.
- **Firefox**: `ok: True`, `duration: 4.671 s`, `currentTime: 1.5 s`, `7` HTTP-`206`-Antworten.
- **WebKit**: `ok: True`, `duration: 4.671 s`, `currentTime: 1.5 s`, `0` HTTP-`206`-Antworten (WebKit lud das lokale 3-MB-WebM komplett mit `200` und suchte fehlerfrei auf `1.5 s`).
- Alle 7 Videos auf `/digitale-skulptur/` meldeten positive Dauer (`2.34 s` bis `4.67 s`) und genau einen stummen Videostream (`vp8`/`vp9`).

## Lokale Lab-Performance-Baseline (`R16`, Kaltcache 1440×900)

*Ausschließlich lokale Loopback-Lab-Messung in Chromium — keine Field-Daten (INP/CWV).*

| Route | Requests | Gesamt (Bytes) | Medien (Bytes) | Fonts | Lab-LCP (ms) | Lab-CLS |
|---|---:|---:|---:|---:|---:|---:|
| `/` | 12 | 328 328 | 296 010 | 4 | 72 | 0.0245 |
| `/work/` | 12 | 280 165 | 246 968 | 1 | 36 | 0.0057 |
| `/oase/` | 8 | 261 484 | 225 472 | 1 | 36 | 0.0069 |
| `/frontend-magazin/` | 8 | 276 739 | 241 522 | 1 | 36 | 0.0070 |
| `/state-of-the-x/` | 10 | 386 453 | 348 566 | 1 | 40 | 0.0076 |
| `/shaye-design/` | 10 | 197 990 | 158 742 | 1 | 40 | 0.0261 |
| `/architektur/` | 15 | 949 318 | 913 856 | 1 | 44 | 0.0424 |
| `/rift/` | 10 | 801 635 | 752 688 | 2 | 44 | 0.0089 |
| `/suche/` | 4 | 143 167 | 97 608 | 1 | 28 | 0.0766 |
| `/blog/farbenlehre/` | 12 | 304 822 | 268 586 | 1 | 40 | 0.0055 |
| `/projects/glide-to-do/` | 5 | 204 574 | 176 048 | 1 | 52 | 0.0225 |
| `/digitale-skulptur/` | 24 | 544 760 | 509 896 | 1 | 48 | 0.0261 |

## Visuelle Stichprobe & Nachbesserung

Geprüft wurden u. a. `home`, `oase`, `state-of-the-x`, `frontend-magazin`, `shaye-design`, `rift`, `system`, `suche`, `architektur-dialog` und `home-menu-open`. Die Projekte heben sich nun klar voneinander ab (`Oase` cobalt/split, `State of the Unknown` monochrome/cover, `Frontend Magazin` signal/poster + `spreads`, `Rift` Typografie-First). Bei der Durchsicht von `/system/` fiel auf, dass die drei Hero-Demo-Varianten `tone-cobalt` erbten und `loading="lazy"` auf dem ersten Demo-Bild zeigten; dies wurde in `src/components/Case.astro` korrigiert (`demo` ohne `tone-*`, `eager`), doppelt neu gebaut (`660` Dateien identisch) und die `/system/`-Screenshots aktualisiert.

## Status aller 34 Befunde (R01–R18 + D19–D34)

Vollständige maschinenlesbare Tabelle mit `evidence_path`, `test_id`, `overlap` und `deviation`: [FINDINGS-0.4.0.csv](FINDINGS-0.4.0.csv).

- **PASS**: `26` (alle `20/20` P1-Befunde: `R01–R09`, `D19`, `D20`, `D22–D26`, `D28–D30`, `D32`; sowie `6` P2-Befunde: `R11`, `R15`, `R17`, `D21`, `D27`, `D31`)
- **PARTIAL**: `5` (`R10`, `R12`, `R16`, `D33`, `D34`)
- **DEFERRED**: `3` (`R13`, `R14`, `R18` — warten auf Eigentümerentscheidungen)

## Tatsächliche Prüfgrenzen

- Keine reale Safari-, Windows-, Screenreader-, vollständige manuelle WCAG-, Field-Performance- oder Hosting-Abnahme.
- In `full_page=True`-Screenshots von langen Seiten erscheinen einzelne `loading="lazy"`-Bilder unterhalb des ersten Viewports grau, weil beim Screenshot ab `y=0` nicht vorgescrollt wurde.
- Öffentliche Freigaben bleiben bei `0`. Alle offenen redaktionellen, rechtlichen und gestalterischen Entscheidungen liegen gebündelt in `docs/ENTSCHEIDUNGEN.md`.
