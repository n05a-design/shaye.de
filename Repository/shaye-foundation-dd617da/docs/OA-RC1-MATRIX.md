# SHAYE V1.0.0-RC1 · Vollständige Anforderungsmatrix

## Design Freeze · 31.12.2026 · Persönliche Designfreigabe PASS · Veröffentlichung HOLD

**Abschließende persönliche optische Nachabnahme bestanden (31.12.2026).** Sämtliche Gestaltungsbereiche einschließlich VR4 sowie `DF-01` bis `DF-04` sind vollständig persönlich abgenommen (`PASS` / `ACCEPTED`). Produkt `d9d371d`, Regressionstests `5245820`, vorheriger Dokumentationsstand `09dc9fd`, versiegelter privater Abnahmestand `/Users/shaye/SHAYE-DF-01-04/` (`SHA256SUMS` `19f9ca396adb9b683e5f6b12170821f750ea728dbed36daf25d88731864e8c06`, Manifest `60c8be4177b17649858991228e023ee23639143d216329d67a82020483e46aa1`, Content-Snapshot `9a9736b986d445e9959040be2a61be6ec97a25e362d070947734516b7d192106`). DF-01 bis DF-03 übernehmen die technischen Nachweise von `753bdff` und `bf59147`. Das Raster wurde zusätzlich bei offenem Index geprüft. [Entscheidungsregister](ENTSCHEIDUNGEN.md) · [Gestaltungsvertrag](DESIGN_RICHTLINIEN.md) · [Content Completion](CONTENT_COMPLETION.md).

| ID | Änderung | Nachweis | Umsetzung | Technik | Sichtprüfung | Persönlich |
|---|---|---|---|---|---|---|
| DF-01 | Schriftproben ohne Linie, Begleittext mit Linie | 9 Produktlinks und 4 private Proben in beiden Themes, Tastatur und Maus | PASS | PASS | PASS | PASS (ACCEPTED) |
| DF-02 | Große Fotomarke mit gleichfarbiger Kontur | Drei Fotomotive, Eckmarke als Kontrolle, Rückweg und Zwischenbilder, Konturprüfung | PASS | PASS | PASS | PASS (ACCEPTED) |
| DF-03 | Ruheposition am Raster, Kontraktion nach rechts | 44 Routen, Pixelvergleich der Startseite bei 17 Breiten in drei Engines, Gegenprobe mit 4em | PASS | PASS | PASS | PASS (ACCEPTED) |
| DF-04 | Stabile Header-Zeile und Theme-Wechsel bei offenem Index | 308 Zustandsfolgen, davon 144 mit Theme-Wechsel, Markeninteraktion und Escape. Gegenproben horizontal und vertikal | PASS | PASS | PASS | PASS (ACCEPTED) |

### Verbleibende Nachweisgrenzen & Freigabesperren (`HOLD`)

Die persönliche gestalterische Freigabe (`PASS`) ersetzt keine vollständige technische, rechtliche oder produktive Abnahme. Weiterhin offen bzw. separat zu qualifizieren:
- **Technische Nachweisgrenzen:** physische Mobilgeräte, native Safari-/iOS-/Android-Läufe, klassische (nicht überlagerte) Betriebssystem-Scrollleisten, manuelle Screenreader-Prüfung (VoiceOver/NVDA), externe Browser-Erweiterungen (Auto-Darkening), reale Feld-Messwerte (Core Web Vitals).
- **Veröffentlichungssperren (`HOLD`):** inhaltliche Vollständigkeit ([Content Completion](CONTENT_COMPLETION.md)), redaktionelle Freigabe, Medien- und Nutzungsrechte (`273` Medien / `10` Fonts / `7` Videos `unknown`, `7` Downloads `restricted`, `0` Einträge in `content/publication.json`), Rechtstexte (Impressum & Datenschutz), E-Mail-Zustellbarkeit (`mailme@shaye.de`), SEO und Indexierung, Produktionshosting (Alfahosting / SFTP), Alt-URL-/Host-Entscheidungen sowie die explizite Release-Autorisierung.

Sämtliche nachfolgenden historischen Tabellen und Befunde (`Audit III`, `Visual Review III`, `33` ursprüngliche Bewertungskriterien, `29` ODA-Anforderungen, `62` Abschnitte sowie `docs/OA-RC1-MATRIX.csv`) bleiben **unveränderte historische Prüfprotokolle** ihres jeweiligen Prüftags. Für die aktuelle persönliche Gestaltungsentscheidung gilt ausschließlich der Eintrag vom 31.12.2026.

## Historie · Audit III · private Nachabnahme · HOLD

[14 Prüfstellen](http://127.0.0.1:4377/system/#audit-iii) · [Vergleich nach Rollen](http://127.0.0.1:4377/system/#konsistenz) · [Website](http://127.0.0.1:4376/). Die Bildnummern beziehen sich auf den HTML-Export Audit-03. 02, 03 und 05 nutzen die benachbarten Originalbilder, die den jeweiligen Befund zeigen. 10 und 16 waren leer.

| ID | Bild | Befund und Korrektur | Übergreifende Probe | Umsetzung | Technik | Sichtprüfung | Persönlich |
|---|---|---|---|---|---|---|---|
| A3-01 | 5, 12 | Bühne startet breit, beide Pfeile verengen die Marke | Breite 50 → 0 → 50, Zwischenbilder, umgekehrte Negativkontrolle | PASS | PASS | PASS | UNVERIFIED |
| A3-02 | 5 | Marke verengt sich nach rechts | 44 Header in drei Breiten, rechte Kante und Nachbarn | PASS | PASS | PASS | UNVERIFIED |
| A3-03 | 7 | Beide englischen Doppelungen entfernt | Einstieg ohne leere Überschrift, Alle Arbeiten und Auswahl erreichbar | PASS | PASS | PASS | UNVERIFIED |
| A3-04 | 12 | Regelmäßige Rift-Displays bei 450 | Acht Schriftbilder mit A und K, Konturen und Animationen | PASS | PASS | PASS | UNVERIFIED |
| A3-05 | 5, 7 | Streetart und Profil reagieren sichtbar | Textlinks auf Bild, Papier, Gelb und im Lesetext | PASS | PASS | PASS | UNVERIFIED |
| A3-06 | 7, 14, 8 | Beide primären Aktionen wechseln ihre Fläche | Foundry, Kontakt, Profil, sekundäre Aktionen | PASS | PASS | PASS | UNVERIFIED |
| A3-07 | 9 | Schrift. mit Futur 0 → 100, Breite 0 | Fixe übrige Achsen, Touch und Rückkehr | PASS | PASS | PASS | UNVERIFIED |
| A3-08 | 4 | Suchkarten proportional gefüllt | 30 Bilder, zwei Textkarten, 61 Vorschaubilder je Theme inklusive Archiv | PASS | PASS | PASS | UNVERIFIED |
| A3-09 | 13 | Standard und Vollbild | 26 Galerien, Modus 1 und 0, Dialog und Sprungziele | PASS | PASS | PASS | UNVERIFIED |
| A3-10 | — | Leer | — | N/A | N/A | N/A | N/A |
| A3-11 | 6 | Wide für Seiten und Abschnitte | H1–H3, Karten, Schriftproben und alle zwölf Projektköpfe | PASS | PASS | PASS | UNVERIFIED |
| A3-12 | 16 | Journal als Link im Biografietext | Kein zweiter Listeneintrag, Satz noch Arbeitsfassung | PASS | PASS | PASS | UNVERIFIED |
| A3-13 | 11 | Name und Profil bilden ein Ziel | Zwölf Projektabschlüsse, je eine Kontaktbühne | PASS | PASS | PASS | UNVERIFIED |
| A3-14 | 2, 10, 15, 3 | Initiale, Aktionsfarbe und Linie | Treffer, Titel, Name, Arbeitsfeld, Artikel, Software und Kategorien | PASS | PASS | PASS | UNVERIFIED |
| A3-15 | 17, 1 | Lesebeginn nach Schrift testen wie bei Oase | Alle erfassten Absätze, Listen und Zitate links, fünf Lesebeispiele | PASS | PASS | PASS | UNVERIFIED |
| A3-16 | — | Leer | — | N/A | N/A | N/A | N/A |

Sichtprüfung bezeichnet die technische Bildsichtung ausgewählter tatsächlicher Zustände pro Rolle. Die Routenabdeckung der Messungen ist breiter als die persönliche Bildsichtung. Native Geräte und Freigabe bleiben offen. Frühere Tabellen dokumentieren den jeweiligen historischen Stand.

## Visual Review III · Delta zum geprüften Freeze

**Teilabnahme aus Visual Review II** · PASS für die bisher persönlich geprüfte Gestaltung außerhalb der 13 Beanstandungen. Frühere Matrix und Protokolle bleiben historisch erhalten. Alle hier veränderten Rollen samt sichtbaren Auswirkungen sind persönlich UNVERIFIED. Publikation BLOCKED (HOLD). Rechte und Inhalte sind separat zu entscheiden.

[Private Nachabnahme](http://127.0.0.1:4365/system/#visual-review-iii) · Produkt 5f57730, Variante E. Die Bildnummer bezeichnet das Original im zweiten HTML-Export. 01/02 und 11/12 teilen sich je ein Bild. „Bild“ bewertet die technische Sichtprüfung der gerenderten Zustände. Persönliche Freigabe erteilt ausschließlich der Eigentümer.

| ID | Auditbild | Änderung und Prüfung | Umsetzung | Technik | Bild | Persönlich |
|---|---:|---|---|---|---|---|
| VR2-01 | 5 | Slider bewegt die echte Breite 0–36 bei unveränderter Ruhekomposition | PASS | PASS | PASS | UNVERIFIED |
| VR2-02 | 5 | Header 30/600/0.01em, Hover 50, beim Drücken 0, Rückkehr 30 | PASS | PASS | PASS | UNVERIFIED |
| VR2-03 | 3 | Schrift. mit Futur 100, Gewicht und Mono der Nachbarn beibehalten | PASS | PASS | PASS | UNVERIFIED |
| VR2-04 | 2 | Tester und Systemprobe mit ganzzahligen Achsen, Reset, Einheiten und Tastatur | PASS | PASS | PASS | UNVERIFIED |
| VR2-05 | 11 | Startseite und Softwareverweis in Downloads mit semantischen Bereichszielen | PASS | PASS | PASS | UNVERIFIED |
| VR2-06 | 7 | Fotografie ohne sichtbaren Zwischenabsatz, Metadaten und Ziele erhalten | PASS | PASS | PASS | UNVERIFIED |
| VR2-07 | 1 | 30 zugeordnete Vorschauen, zwei typografische Fallbacks, Filter und URL | PASS | PASS | PASS | UNVERIFIED |
| VR2-08 | 8 | 26 Galerien, Masonry und Editorial, Bildfolge und Lightbox | PASS | PASS | PASS | UNVERIFIED |
| VR2-09 | 9 | Journal unter Arbeitsfelder, Porträt und Profilkopf erhalten | PASS | PASS | PASS | UNVERIFIED |
| VR2-10 | 6 | Persönliche Journal-Arbeitsfassung in Übersicht und Metadaten | PASS | PASS | PASS | UNVERIFIED |
| VR2-11 | 10 | Gesamter Name mit Breite 0–90, Profilhinweis bleibt separat | PASS | PASS | PASS | UNVERIFIED |
| VR2-12 | 10 | Kontaktwort mit Mono 0–100 in 700 ms, Pfeil separat | PASS | PASS | PASS | UNVERIFIED |
| VR2-13 | 4 | E-Mail mit Mono 0–100, Farben und Theme-Trennung erhalten | PASS | PASS | PASS | UNVERIFIED |

Die Vergleichspaare 01–13 stehen unter proof im privaten Ordner. Unveränderte Kontrollen 14–19 zeigen ruhende Bildbühne, Profilkopf, Identität., Digitales., Oase-Einstieg und ruhende Kontaktseite. Für 05 bleiben Kontexttitel wie „Über mich“, „Arbeitsfelder“, „Ergebnis“, „Weitersehen“, Gruppen im Journal sowie Selbstziele ohne neue Links. Die Verweise im Profil führen bereits direkt zu ihren Bereichen. Für 06 bleiben Orientierung, individuelle Einleitungen und SEO erhalten. Für 07 fehlen registrierte Softwarebilder von STEPS und Keyless. Für 08 bleiben Einzelkompositionen der Arbeiten und private historische Studien unabhängig. Kein Modus wird gespeichert.

### Reproduktion

Gegen getrennte lokale Webroots mit der Projektumgebung ausführen. BASE ist der Produktursprung, SYSTEM die private Vorschau, ALT und NEU sind versiegelte Ordner. OUT ist ein neuer privater Prüfpfad außerhalb von Git. Python ohne -O. FontTools, Pillow, Playwright und für die Positionierung hb-shape verwenden. Originalschriften unverändert lassen.

```sh
python tests/vr2_header.py "$NEU" "$BASE" > "$OUT/header.json"
python tests/vr2_font.py "$NEU/site-private" > "$OUT/font.json"
python tests/vr2_motion.py "$BASE" "$OUT/motion"
python tests/vr2_product.py "$ALT" "$NEU" "$BASE" "$SYSTEM"
python tests/vr2_capture.py "$ALT_BASE" vorher "$OUT/vergleich"
python tests/vr2_capture.py "$BASE" nachher "$OUT/vergleich"
SHAYE_RESULTS="$OUT/browser" python tests/verify_rc1.py
SHAYE_BASELINE="$ALT/site-private" SHAYE_RC1="$NEU" SHAYE_RESULTS="$OUT/revision" python tests/adversarial_audit.py
```

## Historische Matrix der ersten Revision

**Ergänzung zur Abnahmereferenz a0f94cf.** §24 und die Schriftrollen prüft tests/verify_rc1.py --contracts-only. §56 nutzt variants/review.js für die persönliche Bewertung mit Datum, Notizen, Bildverweis, Ergänzungen und JSON-Export. Die statische 404 wird in variants/build.py ohne JSON-LD abgeleitet und durch scripts/synthetic10.py abgesichert. Quellregistrierung und Entwurfsänderung siehe tests/maintenance.mjs, Fotoaufnahme und Neustart tests/intake_studio10.py. Die folgenden Statusangaben dokumentieren den damaligen Stand.

Getrennte Erfassung aller drei Prüfmengen (nicht vermischt!):
1. **23 persönliche Auditbefunde (`OA-RC1-01` – `OA-RC1-23`) + Systemanforderungen** → siehe auch [OA-RC1-MATRIX.csv](OA-RC1-MATRIX.csv) und [RC1-CLOSURE-AUDIT.md](RC1-CLOSURE-AUDIT.md)
2. **33 ursprüngliche Bewertungskriterien** der persönlichen Abnahme
3. **29 historische ODA-R03-Anforderungen** (`K01–K06`, `A01–A10`, `F01–F05`, `N01–N08`)

*Statuskonvention:* `PASS` (umgesetzt & technisch nachgewiesen) · `PARTIAL` · `FAIL` · `UNVERIFIED` · `BLOCKED` · `N/A`. Persönliche Freigabe (`OPEN`) und Veröffentlichungsstatus (`HOLD`) sind strikt getrennt.

---

## 1. Status der 33 ursprünglichen Bewertungskriterien

| # | Bereich | Kriterium | Technischer Status | Persönliche Abnahme |
|---|---|---|---|---|
| 1 | Creative Direction | Gesamteindruck und gestalterische Identität | PASS (RC1) | OPEN |
| 2 | Creative Direction | Typografie und Rift-Schriftgestaltung | PASS (RC1: `K`-Fix, `futr`, Ligatur) | OPEN |
| 3 | Creative Direction | Abstände, Raster und Proportionen | PASS (RC1) | OPEN |
| 4 | Creative Direction | Header-Systematik („Text vor Bild“) | PASS (RC1) | OPEN |
| 5 | Creative Direction | Index-Navigation (`N05A`, ohne Profil-Outline) | PASS (RC1) | OPEN |
| 6 | Creative Direction | Versalien und Schreibweise (Gemischter Satz) | PASS (RC1) | OPEN |
| 7 | Creative Direction | Animationen und Übergänge | PASS (RC1) | OPEN |
| 8 | Creative Direction | Dark und Light Theme (`only light`/`only dark`) | PASS (lokal); Browser-Extensions extern | OPEN |
| 9 | Startseite & Arbeiten | Hero-Slider und Motivwahl | PARTIAL (neue Projekte fehlen) | OPEN |
| 10 | Startseite & Arbeiten | Startseitenkomposition | PARTIAL (weitere Projekte folgen) | OPEN |
| 11 | Startseite & Arbeiten | Projektübersicht | PASS (RC1) | OPEN |
| 12 | Startseite & Arbeiten | Individuelle Case Studies | PASS (RC1) | OPEN |
| 13 | Startseite & Arbeiten | Projekt-Sprungziele (109 Anker) | PASS (109/109 V0.9.4-Anker geprüft & 0 Duplikate) | OPEN |
| 14 | Fotografie & Typografie | Fotografische Serien und Bildauswahl | PASS (Technik; `5 Serien` entfernt) | OPEN |
| 15 | Fotografie & Typografie | Galerien und Lightbox (Masonry Standard) | PASS (RC1) | OPEN |
| 16 | Fotografie & Typografie | N05A Type Foundry | PASS (RC1) | OPEN |
| 17 | Fotografie & Typografie | Schriftfamilienseiten | PASS (RC1: Opaque lesbar, Filled) | OPEN |
| 18 | Fotografie & Typografie | Interaktiver Schrifttester | PASS (RC1: SE-Rift, opsz fix, max 1.4) | OPEN |
| 19 | Fotografie & Typografie | Font-Ladeverhalten | PARTIAL (Preload + Fallback; `F01/N06`) | OPEN |
| 20 | Inhalte | Persönliches Profil und Profilbild | PASS (Layout); größere Bildquelle offen | OPEN |
| 21 | Inhalte | Softwareprojekte | PASS (RC1: Wide-Hover) | OPEN |
| 22 | Inhalte | Journal | PASS (Technik; 9 Archivtexte offen) | OPEN |
| 23 | Inhalte | Kontaktinformationen (neue Bühne) | PASS (UI); Mail-Zustellbarkeit offen | OPEN |
| 24 | Inhalte | Downloads (7 Archive gesperrt) | BLOCKED (Rechte offen) | OPEN |
| 25 | Inhalte | Impressum und Datenschutz | BLOCKED (Rechtstexte offen) | OPEN |
| 26 | Funktionalität & Geräte | Desktop-Darstellung | PASS (Chromium/Firefox/WebKit) | OPEN |
| 27 | Funktionalität & Geräte | Mobile Darstellung | PASS (Emulation 320/390); echte Geräte offen | OPEN |
| 28 | Funktionalität & Geräte | Touch-Bedienung | PASS (Emulation); echte Geräte offen | OPEN |
| 29 | Funktionalität & Geräte | Tastaturbedienung | PASS (RC1) | OPEN |
| 30 | Funktionalität & Geräte | Suche und Filter | PASS (RC1) | OPEN |
| 31 | Funktionalität & Geräte | Videowiedergabe | PASS (macOS lokal); echte Geräte offen | OPEN |
| 32 | Funktionalität & Geräte | Digitale Skulptur | PASS (unverändert erhalten) | OPEN |
| 33 | Funktionalität & Geräte | SHAYE Studio und Inhaltspflege | PASS (Basis erhalten) | OPEN |

---

## 2. Aktualisierter Status der 29 historischen ODA-Anforderungen

- **K01–K06:** `PASS` (K01 durch `futr`, Manifest-Achsen und First-Letter-Wide weiter gestärkt; K02/K03/K04/K05/K06 erhalten; native Geräte für K06 offen).
- **A01:** `PASS` (einachsige Übergänge im sicheres `wght`/`wdth`-Raum).
- **A02:** `PASS` (Opaque-Träger erhalten; Link-Lesbarkeit in `Foundry.astro` zusätzlich durch OA-RC1-06 korrigiert).
- **A03:** `PASS` (N05A vom Eigentümer bestätigt und übernommen).
- **A04:** `PASS` (Wortgrenzen erhalten).
- **A05:** `PASS` („Text vor Bild“ vom Eigentümer bestätigt und auf bildgestützten Übersichten/Serien vereinheitlicht).
- **A06:** `PASS` (RC1: Rift-Tester auf SE-Rift-Variable begrenzt, wirkungslose `rift`-Achse ausgeblendet, Zeilenhöhe 0.9–1.4, `font-optical-sizing: none`, Hinweis unter Kasten). *Hinweis:* extreme gleichzeitige Achsenkombinationen bleiben eine Eigenschaft der Originalschrift (nicht eigenmächtig verändert).
- **A07–A10:** `PASS` (A08/A09 weiter verbessert durch `K`-Fix & `dlig`-Ligatur).
- **F01:** `PARTIAL` (schwarzer Zwischenstreifen bleibt behoben; `font-display: swap` + metrisch angepasster Fallback erhalten; kurze Ersatzschrift bei Kaltstart auf langsamen Leitungen bleibt architekturbedingt).
- **F02:** `PASS`.
- **F03:** `PARTIAL` (voller Profilausschnitt erhalten, Layoutachsen in OA-RC1-21 behoben; höher aufgelöste Originaldatei bleibt Eigentümer-Input).
- **F04–F05:** `PASS`.
- **N01–N05, N07–N08:** `PASS` (N01 E-Pipeline läuft stabil für `PRIVATE_STATIC` und `SYNTHETIC_PUBLIC_TEST`).
- **N06:** `PARTIAL` (Preload + metrischer Fallback aktiv; reale Felddaten erst nach Go-Live).

---

## 3. Vollständige Abdeckung aller 62 Abschnitte des RC1-Master-Prompts

| # | Abschnitt (Master-Prompt) | Umsetzung / Nachweis | Impl. | Nachweis | Freigabe |
|---|---|---|---|---|---|
| 1 | Auftrag und Entwicklungsziel | Variante E weiterentwickelt, Produktfokus, keine Plattform-Neuentwicklung, HOLD | `PASS` | `PASS` | `OPEN` |
| 2 | Verbindliche Auditquellen | Lokale Auditablage & Google-Doc-Befunde ausgewertet; OA-RC1-01..23 zugeordnet | `PASS` | `PASS` | `OPEN` |
| 3 | Tatsächlicher Entwicklungsstand | Git-Stand, `f2e8f11`, V0.9.4-Referenz `/Users/shaye/SHAYE-094-iIKNHM/` unverändert gesichert | `PASS` | `PASS` | `OPEN` |
| 4 | Verbindliche Creative Direction | Variante E erhalten („Expressivität in der Inszenierung. Stringenz im System.“) | `PASS` | `PASS` | `OPEN` |
| 5 | Verbindliche neue Eigentümerentscheidungen | Alle 13 Entscheidungen in `ENTSCHEIDUNGEN.md`, `CREATIVE_DIRECTION.md`, System & UI übernommen | `PASS` | `PASS` | `OPEN` |
| 6 | Systematische Designanalyse vor Umsetzung | Ursachenanalyse (SE-Rift-Master, CSS-Kaskade, optische Faktoren) vor Korrektur | `PASS` | `PASS` | `OPEN` |
| 7 | OA-RC1-01 – Hero-Studien und Entscheidungsvorlagen | `cover` / `split` / `poster` visuell getrennt in `/system/#hero-studien` | `PASS` | `PASS` | `OPEN` |
| 8 | OA-RC1-02 – Optische Harmonisierung der Schriftfamilien | `--optical-display` / `--optical-label` je `data-family` | `PASS` | `PASS` | `OPEN` |
| 9 | OA-RC1-03 – Ulmer-Fraktur-Darstellungsfehler | Statischer `UlmerFraktur-Filled` für Vorschauen, variable Originalschrift erhalten | `PASS` | `PASS` | `OPEN` |
| 10 | OA-RC1-04 – Rift-Futur-Interaktion auf der Startseite | `futr: 100` via Hover, Fokus und Touch-Schalter (`Futur 100`) | `PASS` | `PASS` | `OPEN` |
| 11 | OA-RC1-05 – Variable Typography Showcase | Mehr Weißraum, `wght`/`wdth`/`mono`, Links konsolidiert (`Alle Schriftfamilien →`, `Rift ausprobieren →`) | `PASS` | `PASS` | `OPEN` |
| 12 | OA-RC1-06 – Lesbarkeit „Im Zusammenspiel mit Opaque“ | Lesbare Grundschrift für Linkkontext in `Foundry.astro` | `PASS` | `PASS` | `OPEN` |
| 13 | OA-RC1-07 – Konsolidierung des Rift-Schrifttesters | Nur SE-Rift-Variable, `rift`-Regler aus, Zeilenhöhe max `1.4`, Hinweis unter Tester | `PASS` | `PASS` | `OPEN` |
| 14 | OA-RC1-08 – Masonry als Standard-Medienraster | `data-mode="1"` Standard + Multi-Column-CSS + synthetischer Neustrecken-Test | `PASS` | `PASS` | `OPEN` |
| 15 | OA-RC1-09 – Index-Kurzbezeichnung N05A | Sichtbar `N05A`, `aria-label="N05A Type Foundry"` | `PASS` | `PASS` | `OPEN` |
| 16 | OA-RC1-10 – Header-Systematik „Text vor Bild“ | Einheitlich auf bildgestützten Seiten; 44-Routen-Inventar in `RC1-CLOSURE-AUDIT.md` | `PASS` | `PASS` | `OPEN` |
| 17 | OA-RC1-11 – Gemischter Satz und einheitliche Linkgestaltung | Gemischter Satz + konsistenter Rollenvertrag | `PASS` | `PASS` | `OPEN` |
| 18 | OA-RC1-12 – Fehlerhafte Kontakt-Typografie | Sicheres `(wght <= 450, wdth)` / `(wght > 450, wdth = 0)` Profil systemweit | `PASS` | `PASS` | `OPEN` |
| 19 | OA-RC1-13 – Proportionale flächenfüllende Bildskalierung | Hero `cover`; Oase `< 55rem` `contain` (`#324755`); Profilbild unbeschnitten | `PASS` | `PASS` | `OPEN` |
| 20 | OA-RC1-14 – Underline-System und Index-Outline | Einheitlicher Offset `0.15em`/`0.16em`; `about`-`border-inline-start` entfernt | `PASS` | `PASS` | `OPEN` |
| 21 | OA-RC1-15 – Ulmer Fraktur in Schriftfamilienübersichten | `UlmerFraktur-Filled` + `--optical-display 0.78` / `--optical-label 0.86` | `PASS` | `PASS` | `OPEN` |
| 22 | OA-RC1-16 – Ligatur in „Schriftfamilien“ | `.type-ligatures` (`liga 1, dlig 1`) gezielt aktiviert | `PASS` | `PASS` | `OPEN` |
| 23 | OA-RC1-17 – Ulmer-Fraktur-Achsen und Zwischenstreben | `font-optical-sizing: none` im Tester + klare Achsenbeschriftung (`opsz`) | `PASS` | `PASS` | `OPEN` |
| 24 | OA-RC1-18 – Einheitliche First-Letter-Wide-Animation | `.flw-wrap` + `.flw-cap` (`wdth 0 → 90`) auf allen großen Textlinks | `PASS` | `PASS` | `OPEN` |
| 25 | OA-RC1-19 – Reduktion unnötiger Serienangaben | „5 Serien“ visuell verborgen (`.sr-only`) | `PASS` | `PASS` | `OPEN` |
| 26 | OA-RC1-20 – Kontextbezogene Medienbezeichnungen | Datenbasiert *Fotografien* / *Aufnahmen* / *Abbildungen* (Singular/Plural) | `PASS` | `PASS` | `OPEN` |
| 27 | OA-RC1-21 – Ganzheitliche Korrektur des Profillayouts | 2-Spalten-Raster, `.flw-wrap` ohne Flex-Split, Abstände, Responsive | `PASS` | `PASS` | `OPEN` |
| 28 | OA-RC1-22 – Typografischer Fehler bei Oase | „App-Konzept“ mit gleichem Fix wie `OA-RC1-12` korrigiert | `PASS` | `PASS` | `OPEN` |
| 29 | OA-RC1-23 – Neugestaltung der Kontaktseite | Minimalistische Bühne, `mailme@shaye.de`-Pill, Gelb-Hover ohne Theme-Leak, keine Footer-CTA | `PASS` | `PASS` | `OPEN` |
| 30 | Variable Typography System | FontTools-Masteranalyse + `0` unsichere Zonen + Zwischenzustand-Check (`9` Pfade) | `PASS` | `PASS` | `OPEN` |
| 31 | Systemweite Interaktionsqualität | Hover/Fokus/Touch/Reduced Motion in Chromium, Firefox, WebKit geprüft | `PASS` | `PASS` | `OPEN` |
| 32 | Dark und Light Theme – Browserkonflikte | `only light`/`only dark` in Meta & CSS; natives OS/Browser-Verhalten emuliert (Extensions extern) | `PASS` | `PARTIAL` | `OPEN` |
| 33 | Responsive Design und Mobile First Qualification | `320px`, `390px`, `768px`, `1440px`, `844×390` Landscape; reale Mobilgeräte offen | `PASS` | `PARTIAL` | `OPEN` |
| 34 | Weiterentwicklung des Inhalts- und Komponentensystems | Erweiterbarkeit durch synthetischen Neustrecken-Test (`REV-RC1-07`) belegt | `PASS` | `PASS` | `OPEN` |
| 35 | SHAYE Studio und praktische Inhaltspflege | `npm run test:studio` (`studio.mjs`, `integrity.mjs`, `lifecycle.mjs`, `probe_merge.mjs`, `generations07.mjs`) | `PASS` | `PASS` | `OPEN` |
| 36 | Verbindliches Hosting-Ziel | Alfahosting + FileZilla (SFTP) in `ENTSCHEIDUNGEN.md` & `HOSTING-ALFAHOSTING.md` | `PASS` | `PASS` | `OPEN` |
| 37 | Produktionsfähige Hosting-Dateien | `docs/hosting/alfahosting.htaccess.template` vorbereitet (nicht live aktiviert) | `PASS` | `PASS` | `OPEN` |
| 38 | HTTPS und bestehende Produktionsumgebung | Live-TLS-1.3-Check auf `https://shaye.de` (`HTTP/2 200`, Let's Encrypt) | `PASS` | `PASS` | `OPEN` |
| 39 | Historische URL-Kompatibilität | `109/109` Case-Anker erhalten + historische Redirect-Regeln in `.htaccess`-Vorlage | `PASS` | `PASS` | `OPEN` |
| 40 | SEO-Qualifikation für 2027 | `src/lib/seo.ts`, `44` JSON-LD-Blöcke (`0` Parse-Fehler), Canonicals, Sitemap | `PASS` | `PASS` | `OPEN` |
| 41 | Auffindbarkeit für KI-Suchsysteme | `robots.txt` (`Googlebot`/`Bingbot`/`OAI-SearchBot` Allow; `GPTBot`/`Google-Extended`/`CCBot` Disallow) + `SEO-UND-KI-AUFFINDBARKEIT.md` | `PASS` | `PASS` | `OPEN` |
| 42 | Performance und Core Web Vitals | Loopback-Ladezeiten `11.6–59.5 ms`, `size-adjust: 92.7%`; echte Felddaten erst nach Go-Live | `PASS` | `PARTIAL` | `OPEN` |
| 43 | Umgang mit noch offenen Nutzungsrechten | `7` Download-Archive & fehlende Rechte bleiben fail-closed gesperrt | `PASS` | `PASS` | `BLOCKED` |
| 44 | Vereinfachung der persönlichen Release-Freigabe | Fail-closed Release-Pipeline + synthetische Freigaben + `HOLD` erhalten | `PASS` | `PASS` | `OPEN` |
| 45 | Deployment und verständlicher Rollback | FileZilla-Upload- & Rollback-Anleitung in `HOSTING-ALFAHOSTING.md`; `deploy_fixture.py` PASS | `PASS` | `PASS` | `OPEN` |
| 46 | Öffentliche GitHub-Ablage und Datenschutz | Keine Geheimnisse/Originalmedien im Review-ZIP; GitHub unberührt gelassen | `PASS` | `PASS` | `OPEN` |
| 47 | Verbindliche Anforderungsmatrix | `OA-RC1-MATRIX.csv` + `OA-RC1-MATRIX.md` (alle 23 Befunde, 33 Kriterien, 29 ODA, 62 Abschnitte) | `PASS` | `PASS` | `OPEN` |
| 48 | Vollständigkeit der 33 ursprünglichen Bewertungskriterien | Alle 33 Kriterien in Abschnitt 1 dieser Matrix separat bewertet | `PASS` | `PASS` | `OPEN` |
| 49 | Visuelle Vorher-Nachher-Prüfung | `cmp-00` bis `cmp-99` (V0.9.4 vs RC1) in `evidence/` erzeugt & geprüft | `PASS` | `PASS` | `OPEN` |
| 50 | Visuelle und typografische Extremfallprüfung | `320px`, lange Wörter (`Tim von Trostorff`), `fontTools` 5-Stufen-Test, `44/44` Overflow `0` | `PASS` | `PASS` | `OPEN` |
| 51 | Accessibility und Interaktionsregressionen | `axe-core` `0` Verstöße über `44×2 = 88` Läufe; manueller Screenreader `UNVERIFIED` | `PASS` | `PARTIAL` | `OPEN` |
| 52 | Funktionale Regression | `npm test`, `npm run probes`, `verify_rc1.py` (`72/72`), `109×2` dynamische Anker | `PASS` | `PASS` | `OPEN` |
| 53 | Browser- und Geräte-Matrix | Chromium `161.0.8219.4`, Firefox `162.0.1`, WebKit `27.2` (`44/44` Routen); reale Mobilgeräte offen | `PASS` | `PARTIAL` | `OPEN` |
| 54 | Release- und Sicherheitsregression | `release` (Exit `2`), `--public` (Exit `2`), `--synthetic` (`0`), `test_public_release.py`, `release_atomic.py`, `indexing_policy.py` | `PASS` | `PASS` | `OPEN` |
| 55 | Überarbeiteter Design-Vergleichsbereich | `/system/#vergleich` & `#hero-studien` aktualisiert | `PASS` | `PASS` | `OPEN` |
| 56 | Persönliche Nachabnahme | `/system/#nachabnahme` mit allen 23 Befunden & funktionierenden Links auf Port `4365` | `PASS` | `PASS` | `OPEN` |
| 57 | Eigentümerfragen verständlich beantworten | Alle 17 Fragen beantwortet in `docs/RC1-EIGENTUEMER-ANTWORTEN.md` | `PASS` | `PASS` | `OPEN` |
| 58 | Liefergegenstände | Alle 5 Archive/Prüfsummendateien unter `/Users/shaye/SHAYE-1.0.0-RC1/` erzeugt & verifiziert | `PASS` | `PASS` | `OPEN` |
| 59 | Entwicklungs- und Release-Governance | `AGENTS.md`, `.agents/skills` == `.claude/skills`, `package.json` `0.9.4`, lokale Commits | `PASS` | `PASS` | `OPEN` |
| 60 | Verbindliche ganzheitliche Abschlussrevision | Unabhängige Revision (`REV-RC1-01`–`12`, `adversarial_audit.py` `22/22`, `rc1-handover-evidence.json`) | `PASS` | `PASS` | `OPEN` |
| 61 | Verbindliche RC1-Abschlusskriterien | Technisch erfüllt (`PASS`); persönliche Freigabe `OPEN`; reale Veröffentlichung `HOLD` | `PASS` | `PASS` | `OPEN` |
| 62 | Verbindlicher Abschlussbericht | `RC1-CLOSURE-AUDIT.md` + konsolidierter 19-Punkte-Bericht & Final Evidence Handover | `PASS` | `PASS` | `OPEN` |
