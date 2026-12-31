# SHAYE V1.0.0-RC1 · Performance-, Codequalitäts- & Build-Vertrag

**Q01–Q33 · Design Freeze ACCEPTED · Veröffentlichung HOLD.** Für den aktuellen Stand gelten das private Prüfregister und die folgenden Korrekturen. Die Tabellen in Abschnitt 2 bleiben historische Messwerte. Die frühere Gesamtbewertung PASS ist aufgehoben.

### Aktueller Prüfvertrag

- Der Lauf erfasst alle 44 regulären Routen und die 404-Seite. Desktop und Mobilgerät werden jeweils mit frischem Kontext sowie nach einer separaten Aufwärm-Navigation geprüft. Auf Netzwerkruhe folgen weitere 550 ms. Dies ist ein definiertes Beobachtungsfenster ohne Scrollen. Es umfasst keine späteren Nutzereingaben.
- Die Messung trennt Navigation und Ressourcen, Browserwerte für transferSize, encodedBodySize und decodedBodySize sowie CDP-Nachweise für Netzwerkantworten, Cache-Treffer, Service Worker und Revalidierungen. Die Browserwerte sind keine Paketmitschnitte. CLS verwendet das größte Sitzungsfenster unter fünf Sekunden mit Abständen unter einer Sekunde. Die Summe der über 50 ms hinausgehenden Long-Task-Zeiten ist eine eigene Diagnose. Lighthouse-TBT stammt ausschließlich aus dem Lighthouse-Bericht. Gezielte rAF-Proben ersetzen keine INP-Felddaten.
- Die vollständige Matrix läuft ohne Drosselung. Für sieben Kernrouten gibt es zusätzlich gedrosselte Labormessungen und lokale Lighthouse-Läufe pro Geräteprofil. Browser, Testprofil, Commit, Snapshot und Ausgabebytes bleiben getrennt nachweisbar.
- Der Archivstand 435e7899 und der spätere lokale Performance-Ordner sind verschiedene Quellen. Im kurzen historischen Suchfenster war die Überschrift das LCP-Element vor der Optimierung, danach ein Bild. 124.415 und 196.243 sind kodierte Körperbytes. Bei der wiederholten Desktop-Messung mit 10 Mibit/s und 40 ms Latenz wurden nach Netzwerkruhe in beiden Fassungen die sichtbaren Bilder berücksichtigt. Die Medianwerte lagen bei 400 ms für den Freeze und 252 ms für die neue Ausgabe. Die sichtbaren Bilder behalten deshalb ihre Priorisierung.
- Der Benchmark-Server ist auf Loopback begrenzt. Die Apache-Vorlage setzt einen isolierten DocumentRoot voraus und vergibt ohne exakt geprüfte Dateiliste kein immutable. Reales Hosting bleibt ungeprüft.

### Aufruf

Eine private lokale Vorschau mit npm run build bereitstellen. Die Projektumgebung benötigt die festgelegten Python-Pakete, FFprobe, Ruff, Gitleaks, die Playwright-Browser und eine lokale Lighthouse-CLI mit gesetztem CHROME_PATH. Für das Python-Audit zusätzlich pip-audit in den PATH aufnehmen. Mit npm run qa:full starten. Ein unvollständiges Register, ein Prozessabbruch oder ein Rückgabecode ungleich null sperrt eine positive Gesamtbewertung. Kein QA-Ergebnis erteilt eine Veröffentlichungsfreigabe.

## 1. Historische Messmethodik & Umgebungsabgrenzung

Alle Vorher-Nachher-Messungen wurden mit demselben Messwerkzeug (`tests/perf_qualify.py`) auf identischer Hardware durchgeführt:
- **Testumgebung:** `macOS 27.3.1` (`Darwin 27.3.1 arm64`), `Apple M2` (8 Kerne), `8 GiB RAM`, `Node v26.15.1`, `npm 11.21.3`, `Python 3.12.16`, `Astro 7.5.3`, `Playwright 1.66.1` (Chromium, Firefox, WebKit).
- **Wiederholungen:** `5` Messläufe je Referenzfall; ausgewiesen werden **Median**, Minimum, Maximum und Interquartilsabstand (`IQR`), keine selektierten Bestwerte.
- **Zwei getrennte Serverprofile:**
  1. **Lokaler Vorschau-Server (`scripts/serve_rc1.py`):** unkomprimiert, `Cache-Control: no-store`, Range `206`.
  2. **Hosting-naher statischer Server (Loopback):** Brotli (`br`)/Gzip-Kompression, `Vary: Accept-Encoding`, `ETag` + `If-None-Match` (`304`), `Last-Modified`, differenziertes `Cache-Control`, Range `206`/`416`, `404.html`.
- **Client-Profile:**
  - **Desktop:** `1440×900`, DPR `1`, `10 Mbps` / `40 ms` RTT, `1×` CPU (Cold & Warm Cache).
  - **Mobile Emulation:** `390×844`, DPR `2`, Slow 4G (`1.6 Mbps` / `150 ms` RTT), `4×` CPU (Cold & Warm Cache).
- **Nachweisgrenzen:**
  - **Lighthouse CLI:** `NOT_RUN / UNVERIFIED` (lokal nicht installiert).
  - **Reale Core Web Vitals (`75.` Perzentil):** Erst nach autorisiertem Livegang im Feld messbar; lokale Laborwerte (`LCP`, `CLS`, `TBT`) sind Diagnosegrößen und ersetzen keine Felddaten.
  - **Alfahosting-Tarif:** Die `.htaccess`-Vorlage (`docs/hosting/alfahosting.htaccess.template`) war als Vorlage vorbereitet; reale Apache-Module auf Alfahosting bleiben bis zum autorisierten Hostingtest `UNVERIFIED`.

---

## 2. Repräsentative Performance-Profile & Vorher-Nachher-Referenzwerte

Referenzstand vor Optimierung: `/Users/shaye/SHAYE-DF-01-04/site-private/` (`3e4cbcb` / `d9d371d`).  
Qualifizierter optimierter Stand: `/Users/shaye/SHAYE-Perf-RC1/site-private/`.

| Kennzahl | Baseline | Optimierter Stand | Differenz |
|---|---|---|---|
| **Gesamte statische Ausgabe** (`655` → `656` Dateien) | `25.309.776 B` | `23.484.800 B` | **`-1.824.976 B` (`-7,21 %`)** |
| **HTML gesamt (45 Dateien, roh)** | `2.402.570 B` | `542.761 B` | **`-1.859.809 B` (`-77,41 %`)** |
| **HTML gesamt (gzip)** | `565.321 B` | `146.379 B` | **`-418.942 B` (`-74,11 %`)** |
| **HTML gesamt (brotli)** | `481.596 B` | `118.281 B` | **`-363.315 B` (`-75,44 %`)** |
| **Inline `<style>` über 45 HTMLs** | `1.873.038 B` | `11.203 B` | **`-1.861.835 B` (`-99,40 %`)** |
| **Externes CSS (roh / gzip)** | `34.617 B` / `8.336 B` | `69.273 B` / `15.942 B` | `+34.656 B` / `+7.606 B` (einmalig, `immutable` gecacht) |
| **Externes JS (roh / gzip)** | `9.978 B` / `3.413 B` | `10.155 B` | `+177 B` (Reflow- & Cache-Bereinigung) |
| **Cold Astro Build** | `1,563 s` | `1,425 s` | **`-0,138 s` (`-8,8 %`)** |
| **Warm Astro Build** | `0,925 s` | `0,868 s` | **`-0,057 s` (`-6,2 %`)** |
| **`PRIVATE_STATIC` Gesamtbuild** | `4,325 s` | `3,838 s` | **`-0,487 s` (`-11,3 %`)** |
| **Synthetischer Medienimport (Cold+Warm)** | `0,396 s` | `0,323 s` | **`-0,073 s`** |
| **Mobile Cold `/suche/` LCP** (Median, 5 Läufe) | `1492 ms` | `864 ms` | **`-628 ms` (`-42,1 %`)** |

**Mobile Cold CWV-Übersicht (optimiert, Median über 5 Läufe):**
- `/` (`home`): LCP `1800 ms`, CLS `0,05`, Long-Task-Überschuss `66 ms`, kodierter Body `338.772 B`
- `/oase/` (`case`): LCP `732 ms`, CLS `0,00`, Long-Task-Überschuss `82 ms`, kodierter Body `169.773 B`
- `/suche/`: LCP `864 ms`, CLS `0,00`, Long-Task-Überschuss `35 ms`, kodierter Body `433.007 B`
- `/architektur/` (`series`): LCP `1824 ms`, CLS `0,00`, Long-Task-Überschuss `33 ms`, kodierter Body `577.945 B`
- `/rift/` (`family`): LCP `616 ms`, CLS `0,00`, Long-Task-Überschuss `65 ms`, kodierter Body `120.226 B`
- `/digitale-skulptur/` (`case` + Video): LCP `2136 ms`, CLS `0,00`, Long-Task-Überschuss `0 ms`, `0` Video-Requests beim Laden
- `/kontakt/`: LCP `592 ms`, CLS `0,00`, Long-Task-Überschuss `10 ms`, kodierter Body `117.390 B`

*(Hinweis zur Cache-Architektur: Durch das Externalisieren des minifizierten E-Kompositions-CSS nach `/_astro/composition.<hash>.css` sinken die HTML-Bytes um über `74 %` gzip und die Gesamt-Distribution um `1,82 MB`; bei der allerersten Kaltanfrage entsteht ein zusätzlicher `immutable`-cachebarer CSS-Request von `~7,6 KB` gzip, der ab dem zweiten Seitenaufruf vollständig aus dem Browser-Cache bedient wird.)*

---

## 3. Verbindliche Performance Budgets (`tests/perf_budgets.json`)

Geprüft durch `tests/test_perf_budget.py` gegen Manifest, Dateimenge und Referenzen. PRIVATE_STATIC erfordert HOLD. PUBLIC erfordert eine unabhängig verifizierte aktive Freigabe und darf keinen HOLD-Hinweis zeigen.

- **Global:** `0 B` Inline-`style.composition`, mindestens `1` externe `composition.*.css` (`<= 40.000 B` roh, `<= 10.000 B` gzip), `_astro/*.js <= 15.000 B`, `0` doppelte DOM-IDs, `preload="none"` an allen `<video>`-Elementen, `HOLD`-Footer-Marker im privaten Profil, Basis-CSS zusammen höchstens 40.000 B.
- **Seitentypen (HTML roh / gzip / Inline-Style / `fetchpriority="high"`):**
  - `home`: `<= 18.000 B` / `<= 5.000 B` / `<= 1.000 B` / exakt `1`
  - `case`: `<= 20.000 B` / `<= 6.000 B` / `<= 500 B` / exakt `1`
  - `series`: `<= 22.000 B` / `<= 5.500 B` / `<= 500 B` / exakt `1`
  - `family`: `<= 35.000 B` / `<= 8.000 B` / `<= 1.200 B` / `<= 1`
  - `post`: `<= 20.000 B` / `<= 6.000 B` / `<= 500 B` / `<= 1`
  - `suche`: `<= 40.000 B` / `<= 10.000 B` / `<= 500 B` / exakt `1`
  - `standard`: `<= 20.000 B` / `<= 5.500 B` / `<= 1.000 B` / `<= 1`
  - `error` (`404.html`): `<= 8.000 B` / `<= 3.000 B` / `<= 700 B` / `0`

---

## 4. Build-, Cache-, Reproduzierbarkeits- und Fehlerverträge

1. **Reproduzierbarkeit:** Zwei echte private Builds prüfen jeweils alle 656 Dateien und das Manifest. Separat erzeugen synthetische Builds aus unterschiedlichen Verzeichnispfaden (`repro-alpha-*` vs. `repro-beta-longer-*`) byte- und hash-identische statische Ausgaben (`28/28` Dateien, `0` Abweichungen).
2. **Inkrementelle Äquivalenz:** Isolierte Text-, Token- und Komponentenänderungen erzeugen deterministisch identische Ergebnisse wie ein sauberer Neubuild.
3. **Cache-Integrität (`scripts/import.py`):** Hash-basierte Eingangsvalidierung (`IMAGE_PIPELINE_HASH`, `VIDEO_PIPELINE_HASH`, `FONT_PIPELINE_HASH`); geänderte Eingangsbytes erzeugen neue IDs/Derivate; beschädigte `cache.json`-Dateien werden sicher verworfen und sauber neu aufgebaut.
4. **Atomarität & Fehlerfälle:** `PENDING`-Marker, atomarer Hardlink-Commit (`manifest.json`), Exit-Code `2` für gesperrte Release-Modi, Fail-closed-Ablehnung fehlender/fehlerhafter JSON-, Schema-, Medien- und Pin-Eingaben (`tests/release_atomic.py`, `tests/test_public_release.py`).
5. **Skalierbarkeit:** Ein Fall, eine Serie und ein Beitrag werden je Faktor 1, 2, 5 und 10 vervielfacht. Die 15 festen Routen bleiben erhalten. Die Läufe prüfen 18, 21, 30 und 45 Routen mit geteilten synthetischen Medien. Ausgewiesen sind Projektion, Renderzeit, Graphprüfung, Bytes sowie getrennte RSS-Spitzen von Python und Kindprozessen. Die Messung erlaubt keine Extrapolation auf gleichzeitiges Medienwachstum.

---

## 5. Bewusst nicht umgesetzte Optimierungsoptionen (Design-Freeze-Schutz)

1. **`v-2d5e5018939622c7bee3.webm` (`3.121.496 B`, `5.346 kbps` VP8, `4,67 s`):** Deutlich höhere Bitrate als die 6 übrigen Videos (`530–582 kbps`). Durch `preload="none"` entstehen **`0` Bytes Transfer beim Seitenaufruf**. Eine verlustbehaftete Neukodierung des Originalstreams unterbleibt ohne ausdrückliche Eigentümerfreigabe.
2. **Flächendeckende AVIF-Neukodierung:** Im isolierten Kompressionsvergleich (`avifenc q60`) sank die SSIM auf der Typografie-Tafel `m-f5f7d35b68b39866ce12-1000.webp` auf **`0,9426`** (Risiko feiner Schriftartefakte). Bestehende WebP-q88-Derivate bleiben unverändert.
3. **Font-Subsetting:** Ausgeschlossen, um Originalschriften, variable Achsen, Ligaturen (`dlig`) und den Schrifttester vollständig zu erhalten.

---

## 6. Vorgehen bei Regressionen

```sh
npm run check && npm run build && npm test && npm run probes
.local/venv/bin/python -B tests/test_perf_budget.py /Pfad/zur/Distribution
.local/venv/bin/python -B tests/perf_qualify.py --site /Pfad/zur/Distribution --out /tmp/perf.json --runs 5
```

Bei Budget- oder Pixel-Regressionen gegen `/Users/shaye/SHAYE-DF-01-04/site-private/` die auslösende Änderung isolieren oder vor jeder Anpassung von `tests/perf_budgets.json` fachlich begründen.
