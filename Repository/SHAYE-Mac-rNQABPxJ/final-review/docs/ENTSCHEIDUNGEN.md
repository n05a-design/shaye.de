# Offene Eigentümerentscheidungen

Stand und Prüfergebnisse führen PROJECT_STATE.md und docs/FINDINGS-0.9.0.csv. R09, D32 und E36 bleiben teilweise offen. Die frühere pauschale P1-Aussage aus 0.4.0 ist überholt. A bleibt ein technischer Vorschlag. B und C sowie DE/EN bleiben zur Wahl.

## Verbindlicher Nachtrag zum Delta vom 27.12.2026

O02/O03 · Bewerbung, berufliche Positionierung und Verbreitung eigener Arbeiten haben Vorrang. A/B/C und alle bisherigen Arbeiten erhalten. Keine endgültige Auswahl oder Reihenfolge erforderlich. Der Eigentümer bestätigt später den exakten Launch-Snapshot.

O06 · Die gemeinsame Eigentümererklärung belegt im privaten Workflow den nachgewiesenen ursprünglichen Eigenbestand an Bildern, Schriften und allgemeinen Inhalten. Verwendungen derselben Quelle behalten ihren Bezug. Geänderte Quellen und neuer Umfang erfordern erneute Prüfung. Personen, Fremdanteile, Software, Downloads, restricted und HOLD separat behandeln. Ebner-Arbeiten aus fünf Jahren nur mit belegtem Eigenanteil, Vertraulichkeitsprüfung und Nutzungsgrundlage. Keine Rechtseinräumung durch diese Zuordnung.

O01 und O04–O07 bleiben im Übrigen bestehen. Die folgenden älteren Auswahl- und Einzelabfragen gelten nur, soweit sie diesem Nachtrag entsprechen.

## Owner-Entscheidungen R09 und R10 · 27.12.2026

Quelle ist die ausdrückliche Antwort im Arbeitsauftrag zu 0.9.0. R10 bestätigt erneut ausschließlich O01. Alle zwölf Arbeiten bleiben Zielumfang, unabhängig von O03. Die Registereinträge bleiben gesperrt.

| ID | Status | Aussage und Folge |
|---|---|---|
| O01 | ENTSCHEIDUNG | Gesamtes Portfolio als Zielumfang. Keine pauschale Rechte- oder Routenfreigabe. Interne Studien, Studio und System bleiben ausgeschlossen. |
| O02 | OPEN | Home A/B/C noch offen. A nur technischer Ausgangspunkt. |
| O03 | OPEN | Drei bis fünf Hauptarbeiten noch offen. Kuratierung im Katalog vorläufig. |
| O04 | BLOCKED | Belege für Profil, Kontakt und Rechtstexte werden separat nachgereicht. |
| O05 | BLOCKED | Hostangaben werden separat nachgereicht. Keine Berechtigung für Serverzugriffe. |
| O06 | OPEN | Medien, Schriften, Software, Downloads, Journal und persönliche Aussagen pro Nutzung belegen. |
| O07 | BLOCKED | Reale RC-Ausgabe, Staging, privates Remote und Produktion brauchen getrennte ausdrückliche Entscheidungen. |

Lokale Fassung über python scripts/owner09.py erstellen. .local/Owner-Decision-Center.html zeigt das private Register. Der JSON-Export ist nur eine Arbeitsnotiz. Jede spätere Entscheidung braucht useId, subjectId, Route, Rolle, Inhalts- und Quellhash, Rechteinhaber, Beleg, Datum, Entscheidenden, Bedingungen, Geltungsbereich und Widerrufsregel. Änderungen am Inhalt machen die Zuordnung ungültig.

## 1. Visuelle Ausrichtung & Kuratierung (`R12`, `R13`, `D33`)

| Entscheidung | Optionen | Evidenz |
|---|---|---|
| Bevorzugte Hero-Variante für Oase | `cover` (Fläche) · `split` (Doppelseite, aktueller Vorschlag `tone-cobalt`) · `poster` (Plakat) | `/system/` (alle 3 Varianten mit identischem Material), `screens/chromium-1440-system.png` |
| Erstauswahl Home / Bewerbung (3–5 Arbeiten) | Aktueller Vorschlag: Oase, State of the Unknown, SHAYE Design, Frontend Magazin (+ optional Rift) | `/`, `/work/`, `content/site.json` |
| Dramaturgie je Projekt | Oase (`cobalt`/`split`), State of the Unknown (`monochrome`/`cover`), Frontend Magazin (`signal`/`poster` + `spreads`), SHAYE Design (`identity`/`cover`) bestätigen oder anpassen | `content/layouts.json`, Screenshots 1440 Dark/Light, 768 Light, 320 Dark |
| Berufsbezeichnung / Positionierung | Aktuell sachlich ohne erfundenen Titel („Visuelle Identität, Schrift & digitale Produkte“) | `content/profile.json`, `HomeView.astro` |

## 2. Case Studies — Rollen, Kontext & Nachweise (`R13`)

Alle zwölf Fallstudien führen `roleConfirmed: false` und `outcomeConfirmed: false`. Zu bestätigen je Projekt (Priorität: die 4–5 kuratierten Arbeiten zuerst):
- **Oase**: War es ein Team- oder Einzelprojekt? Eigener Anteil, Tests, aktueller Prototyp-Status?
- **State of the Unknown**: Freies Konzept oder produzierte Edition? Nachweise für Textilien/Materialien?
- **Frontend Magazin**: Welche Beiträge, Illustrationen und Satzarbeiten stammen von dir?
- **SHAYE Design**: Einsatzzeitraum und finale Fassung der Wortmarke?
- Übrige 8 Arbeiten (`alarmstufe-brot`, `digitale-skulptur`, `jennifer-subke`, `kinderbuch`, `logos`, `poster-und-prints`, `shaye`, `walk-on`): Auftrag vs. freies Konzept, Wettbewerbslogos, Namensnennungsfreigaben, Druck vs. Mock-up.

## 3. Journal & Styleguide (`R14`)

- **Styleguide**: Die fünf verlinkten Tafeln `styleguide8.webp` bis `styleguide12.webp` fehlen im historischen Bestand. Entscheiden: nachliefern, als Lücke archivieren oder redaktionell neu verfassen?
- **Infografiken (Branding, Marketing, Design Thinking, Farbenlehre, Hierarchie, Balance)**: Text innerhalb der Bilder soll für Barrierefreiheit transkribiert werden — Originale als Grundlage freigeben?

## 4. Rechte, Schriften, Fotos & Downloads (`R18`, `D20`)

- **N05A / SHAYE Fonts & `.rar`-Demos**: Nutzungsumfang je Datei und Variante (Demo-Bedingungen vom 26.05.2021). Aktuell alle `HOLD`/`restricted`.
- **70 Serienfotos**: Bestätigung von Urheberschaft, Serienzuordnung (inkl. 5 ergänzter Bilder) und Personenrechten / Einwilligungen (insb. `portrait`, `streetart`).
- **Software-Screenshots**: Zwei versionierte GitHub-Bilder (`glide-to-do`, `chess-and-chains`) sind per `repo+commit+path+blobSha` eingebunden; für `steps` und `keyless` fehlen bestätigte UI-Screenshots.

## 5. Profil, Rechtstexte & URL-/Host-Routing (`R10`, `R18`, `D34`)

- **Profil / CV / Bewerbungsportfolio**: Welche Einträge in `content/profile.json` (`career`, `education`, `skills`, `responsibilities`) werden mit welchem Nachweis freigegeben? `cv` und `portfolio` bleiben `null`.
- **Rechtstexte**: Getrenntes **Impressum** und **Datenschutzerklärung** für einen künftigen öffentlichen Betrieb bereitstellen (keine ungeprüften Alttexte fortschreiben).
- **16 einzeln klassifizierte Alt-URLs**: Freigabe pro Gruppe in `.local/url_matrix.csv` (6 Blog-Aliase als `301`-Kandidaten, 3 technische Endpunkte, 3 eingestellte/offene Pfade als `410` oder Neuplanung, 4 fehlerhafte Alt-Links als `410`).
- **14 Hosts**: Insbesondere `m.shaye.de` (17 Kurzlinks), `blog.shaye.de` (8), `fonts.n05a.de` (2), `moodboard.shaye.de` (2), `store.shaye.de` (Schutzgrenze!).

## Datenvorlage für `content/profile.json`

| Angabe | Benötigte Felder |
|---|---|
| Kurzprofil | Name, belegte Tätigkeit, gewünschte Ausrichtung und freigegebener Text |
| Werdegang / Ausbildung | `period`, `text`, `evidence`, `approved: true` |
| Werkzeuge / Verantwortung | `period`, `text`, `evidence`, `approved: true` |
| Kontakt & Dokumente | Bestätigte Adresse; PDF-Dateien erst nach separater Implementierung und Freigabe |
