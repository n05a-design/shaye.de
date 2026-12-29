# SHAYE.DE — OWNER DESIGN REVIEW & VISUAL REFINEMENT

## 0. Auftrag, Rangfolge und Freigabegrenzen

Setze den tatsächlich aktuellen SHAYE-Entwicklungsstand auf Basis der vom Eigentümer persönlich ausgewählten **Variante E – Experimental / Immersive** fort. Der Auftrag ist eine konkrete gestalterische Qualifikation und Weiterentwicklung, keine weitere allgemeine Ideenfindung, kein Frameworkwechsel und keine Neuentwicklung neben dem bestehenden Produkt.

Das persönliche Audit vom 29.12.2026 ist die führende Quelle für die gestalterischen Präferenzen dieser Phase. Es konkretisiert und korrigiert frühere generische Designempfehlungen, ohne technische Schutzregeln, bestandene Tests oder frühere ausdrücklich bestätigte Entscheidungen aufzuheben. Die sechs positiven Punkte sind ebenso verbindlich wie die Änderungswünsche. Das Audit ist KEINE Freigabe zur öffentlichen Veröffentlichung, Lizenzänderung oder Löschung.

**Ziel:** Die gestalterische Stärke von E bewahren, typografische Qualität, redaktionelle Hierarchie und Konsistenz verbessern und konkrete Beanstandungen beheben. Leitsatz: Expressivität in der Inszenierung, Stringenz im System.

## 1. Quellen und tatsächlichen Arbeitsstand ermitteln

Der Eigentümer hat als Ablage `/OneDrive-Persönlich/Github/shaye.de/Audit` genannt. Löse den tatsächlichen Pfad lokal auf. Prüfe insbesondere den macOS-Kandidaten:

```bash
AUDIT_DIR="$HOME/Library/CloudStorage/OneDrive-Persönlich/Github/shaye.de/Audit"
test -d "$AUDIT_DIR" && printf '%s\n' "$AUDIT_DIR"
```

Falls abweichend: prüfe den angegebenen Pfad, die tatsächlich vorhandene OneDrive-Mount-Struktur und bereits dokumentierte Projektpfade. Keine Verzeichnisse aufgrund einer Vermutung neu anlegen oder umsortieren. Pfade mit Leerzeichen, typografischem Gedankenstrich und Unicode-Normalisierung korrekt behandeln; Finder-Anzeigen können gekürzt sein.

Lies vollständig:

- `2026-12-29-Audit_ Webseite–Shaye.pdf` (alle 9 Seiten, einschließlich Bildreferenzen);
- `2026-12-29-Audit_ Webseite–Shaye.zip` und darin `AuditWebseiteShaye.html` mit `images/image1.png` bis `image17.png`; falls bereits entpackt, den identischen Ordner als Quelle verwenden. Das ZIP enthält macOS-Metadaten, die keine fachliche Bedeutung haben. Entpacke bei Bedarf kontrolliert in ein privates temporäres Verzeichnis; niemals Quellen überschreiben;
- das von ChatGPT erstellte Paket `SHAYE_Owner_Design_Audit_2026-12-29` mit `01_Audit_Analyse.md`, `02_Anforderungsmatrix.csv`, `03_CODEX_Owner_Design_Review.md`, `04_Abnahmevorlage.csv`, `00_START_HIER.md` und `SHA256SUMS.txt`, sofern zusätzlich abgelegt. Prüfe das Manifest und alle 21 IDs. Die aktuelle Owner-Quelle hat bei Interpretationsunterschieden Vorrang. Der nachfolgende Auftrag ist auch ohne das Zusatzpaket ausführbar.

Die Textfassung und bebilderte Fassung enthalten dieselben 21 eigenständigen Punkte: 6 positive Gestaltungsmerkmale, 10 Präzisierungen, 5 Beanstandungen. 17 verschiedene PNG-Dateien werden 18-mal referenziert; `image1.png` wird zweimal eingesetzt. Erfinde keine zusätzlichen Eigentümeranforderungen aus den Nummerierungswiederholungen.

Untersuche außerdem die vorhandenen relevanten Audit-, Abnahme-, Designentscheidungs-, Projektstatus- und Testdokumente im Audit-Verzeichnis sowie die aktuellen Dokumente der tatsächlichen Entwicklungsbasis. Ordne ggf. PA1-/GHA1-/R03-Unterlagen nach ihrem tatsächlichen Inhalt, Gültigkeitsstand, Commit und Anwendungsbereich ein. Der Finder-Screenshot allein beweist weder Inhalt noch Aktualität der weiteren Archive. Wiederhole abgeschlossene historische Prüfungen nicht pauschal.

Ermittle, welches lokale Repository und welcher Branch den aktuellen produktiven Entwicklungsstand von Variante E enthalten. Der frühere Pfad `~/Developer/shaye-foundation/` ist ein Kandidat, kein zwingender aktueller Speicherort. In den Audit-Screenshots sind Port 4330 und „Private Vorschau 0.9.0“ erkennbar; diese identifizieren die visuelle Referenz, nicht zwingend den aktuellen HEAD. Suche anhand der aktuellen Projektunterlagen, Build-Konfiguration, Variantendefinition und vorhandenen Preview-Server. Falls Port oder Version geändert wurden, tatsächliche Werte dokumentieren. Keine Version aus historischen Berichten erfinden.

Vor Änderungen: aktiven HEAD, Branch, Dirty-State, tatsächlichen Variantenstatus, Konfiguration, geschützte Verzeichnisse, vorhandene Testbaseline und vorhandene Freigabedokumentation erfassen. Uncommittete Nutzeränderungen erhalten; keine erzwungenen Checkout-/Reset-/Clean-Operationen. Referenzstand E revisionssicher lokal sichern, Wiederherstellung verifizieren und repräsentative Vorher-Screenshots erzeugen. Keine anderen Designvarianten löschen. Arbeite im bestehenden Projekt in einer abgegrenzten lokalen Arbeitsstruktur mit nachvollziehbaren Commits. Nutze das vorhandene Versionierungssystem; vergebe keinen neuen Major-/Release-Stand eigenmächtig.

## 2. Unveränderliche gestalterische Erhaltungsziele (K01–K06)

- K01: Variable Typografie und aktive Hover-Animationen ausdrücklich erhalten; A01/A06/A07/A09 präzisieren, nicht alles abschalten.
- K02: Spannende Bildraster und asymmetrische Kompositionen in Arbeiten und Fotografie erhalten. F02 ist eine bewusst begrenzte Ausnahme für wenige Startseiten-Teaser.
- K03: Fullscreen-Inszenierungen und kreative Kompositionen erhalten. Responsive, Tastatur-/Touch-taugliche progressive Verbesserung; keine globale Scroll-Sperre oder Zwangsnavigation.
- K04: Zusammenspiel aus Beschreibungen und Projektbildern erhalten. Bei F05 Wiederholungen reduzieren, aber die inhaltliche und visuelle Dramaturgie nicht zerstören.
- K05: Übersichtliches Index-Menü und vorhandene Themenintegration erhalten; A03 löst Labelprobleme, nicht das gesamte Menü neu gestalten. Semantische Links und zugängliche Fokusreihenfolge.
- K06: Animationen und Inszenierung von „Digitale Skulptur“ sind ausdrücklich positiv bewertet. Vorher-Zustand sichern; funktionale und visuelle Regression prüfen, insbesondere Video, Fallbacks, Animationen und Reduced Motion. Nicht durch generische Komponenten ersetzen.

Erstelle je K-ID eigene Erhaltungsevidenz. Eine bestandene technische Prüfung allein belegt nicht die Bewahrung der visuellen Identität.

## 3. W1 — Typografie, variable Achsen und Lesbarkeit (A01, A04, A06, A07, A09)

### 3.1 Tatsächliches Schriftregister und Rollen

Analysiere die real verwendeten Rift- und Foundry-Fonts, Varianten, Lizenzen und tatsächlichen Achsen (z. B. `fvar`/`STAT`, gegebenenfalls statische Fontvarianten). Ermittle Achsen-Tags, Min/Max/Default, verwendete CSS-Definitionen, Gewicht/Stretch/Tracking/Line-height und Computed Styles. „Laufbreite“, „Wide“ und „Laufweite“ sind nicht automatisch dieselbe Eigenschaft. In image6.png steht „Laufweite -0.08 em“: das UI zeigt Tracking, nicht zwingend eine `wdth`-Achse. Prüfe die Implementierung, statt eine Achse oder Zahlenwerte zu erfinden.

Leite aus tatsächlichen Glyphenproben lesbare Rollen-Defaults für Fließtext, Navigation, UI, Journal, kleine Metadaten, Überschriften, Display und Foundry-Testflächen ab. Prüfe Groß- und Kleinbuchstaben, Umlaute, ß, Zahlen, typische Ligaturen sowie Begriffe wie „Frontend Magazin“, „Ausgewählte Arbeiten“, „Kontakt“, „Farbwelt“, „Typografie“ und „N05A Type Foundry“. Prüfe visuelle Kollisionen und nicht nur Bounding-Boxen. Eine einzige globale Tracking-Einstellung ist nicht der gewünschte Ansatz. Die bewusste Display-Expressivität bleibt erhalten.

### 3.2 A01 — kontrollierte Hover-Animation (PDF S. 2, image8.png)

Pro dekorativem Hover-Vorgang vorzugsweise nur eine tatsächlich vorhandene variable Achse animieren, übrige Achsen stabil lassen. Definiere zulässige Bereiche, Dauer/Easing und stabilen Ausgangs-/Endzustand. Keine künstliche geometrische Verzerrung, keine gleichzeitig konkurrierenden Animationen, keine unkontrollierten Axis-Kombinationen. Mehrere Regler innerhalb eines ausdrücklich dafür vorgesehenen Schrifttesters dürfen weiterhin unabhängige Achsen steuern; das Verbot betrifft primär die automatische dekorative Hover-Inszenierung, nicht die bewusst gewählte Schriftprobe.

Prüfe Pointer Enter/Leave, schnelle Wechsel, Tastaturfokus, Touch/Coarse Pointer, wiederholte Navigation, Font Loading, Reduced Motion und beide Themes. Keine Überlagerung, kein abgeschnittener Text und keine störende Layoutverschiebung. Bestehende Animationen nicht pauschal entfernen.

### 3.3 A06 — Schrifttester mit Mindestlaufweite/-breite (PDF S. 4–5, image6.png)

Leite sichere Untergrenzen für Tracking und ggf. echte Breitenachsen je Font/Variante ab. Erstelle nachvollziehbare Proben mit Default, empfohlener Mindestgrenze und maximal zulässigem Wert. Kein pauschales `-0.08em` oder `wdth` ohne tatsächlichen Nachweis. Die Quelle gibt keine konkrete Mindestzahl vor.

Überarbeite Slider-Min/Max/Step, Tastatursteuerung, programmatische Eingaben, Reset, sichtbare Werte und CSS so, dass die festgelegten Grenzen nicht unterschritten werden können. Prüfe den Wechsel von Fonts/Varianten und das Verhalten bei Eingaben außerhalb des Wertebereichs. Bewahre legitime experimentelle Foundry-Funktionalität, ohne dass unbrauchbare Glyphenkollisionen als Standard erscheinen.

### 3.4 A07 — Rift Wide und Versalien (PDF S. 5–6, image10.png, image1.png, image16.png, image4.png)

Der Eigentümer beschreibt, dass Wide bei Rift nur weitläufige Großbuchstaben besitzt. Verifiziere die reale Fontdatei und CSS. Vermeide diese für Fließtext ungeeignete Wide-Konfiguration in redaktionellen Beschreibungen, Journal, Profil und Navigation, wenn die Kleinbuchstaben dadurch unharmonisch wirken. Erhalte die von ihm grundsätzlich positiv bewertete selektive Wirkung in Display-Überschriften.

Erstelle zwei gleichwertige private A/B-Varianten für repräsentative Überschriften: (A) gemischte Schreibweise, (B) Versalien. Gleicher Inhalt, gleiche Komposition, gleiche Medien, gleiche Viewports und Achsengrenzen. Normale und Hover-/Fokus-Zustände vergleichen, insbesondere lange Überschriften und kleine Displays. Zeige, ob Versalien die Wide-Animation harmonisieren oder visuell überladen. Ändere nicht vor der Eigentümerauswahl sämtliche Überschriften dauerhaft in Versalien; Originaltitel und semantischer Text bleiben unverändert. Stelle den Vergleich in der internen Komponentenbibliothek und in Screenshots bereit.

### 3.5 A09 und A04 — globale Rift-Qualität und Überschriftensystem

A09 (PDF S. 7, image3.png, image11.png, image9.png): Kontakt-CTA, „Ausgewählte Arbeiten“, Profil und weitere zu eng wirkende Rift-Texte gezielt korrigieren. Tracking und tatsächliche Schriftbreiten getrennt analysieren; definiere geeignete rollenbezogene Tokens. Ziel: bessere Worterkennung ohne Verlust der charakteristischen Rift-Identität.

A04 (PDF S. 3, image15.png): Die Textnotiz nennt Journal-Einträge; die Bildreferenz zeigt tatsächlich Oase mit mitten im Wort gebrochenen Überschriften „Farbwelt“ und „Typografie“. Prüfe deshalb beide Bereiche und ähnliche Case-Study-Module. Vermeide ungewollte Wortzerlegung durch zu große Schrift oder zu schmale Spalte. Nutze passende fluide Typografie, Grid-Anpassung und normale Wortgrenzen. Kurze Titel möglichst einzeilig, bei engen realen Viewports sinnvoller Wortumbruch statt Clipping, Überlauf oder winziger Schrift. Nicht den gesamten Journal-Fließtext einzeilig erzwingen. Vollständige Artikeltitel erhalten.

## 4. W2 — Navigation, Header, Layout und Journal (A03, A05, F01, F02, F04)

### 4.1 A03 — Index-Labels (PDF S. 3, image7.png)

Das gelobte mehrspaltige Desktop-Index-Menü bleibt bestehen. „Keine zweispaltigen Inhalte“ ist anhand der Bildreferenz als Vermeidung zweizeiliger/umgebrochener Einträge auszulegen, insbesondere „N05A Type Foundry“. Entwickle kurze, verständliche Navigationslabels (z. B. „N05A“ oder „Type Foundry“ als Vorschläge), ohne Zielseiten oder vollständige Titel umzubenennen. Definiere eine prüfbare Labelbreite/-länge anhand der tatsächlichen Typografie und längsten Einträge, nicht nur eine willkürliche Zeichenanzahl. Responsiv zuerst Spaltenzahl und passende Typografie anpassen. Kein unlesbares nowrap, keine abgeschnittenen Links, keine horizontale Scrollleiste. Semantische und visuelle Reihenfolge stimmen überein; prüfe Index offen/geschlossen, Tastatur, Fokus, Touch und Zoom. Prüfe die vom Eigentümer bevorzugte Darstellung für alle Themenbereiche.

### 4.2 A05 — konsistente Header-Architektur (PDF S. 4, image12.png, image17.png)

Untersuche alle vorhandenen Seitentypen und Header-Komponenten; erstelle eine Header-Matrix mit Header-Typ, Titelrolle, Bildnutzung, Bildposition, Overlay, Höhe, Beschreibung, Kontrast, Fallback und Route. Keine zufällige per-Seite-Einzelfallentscheidung mehr.

Vorgeschlagene Regel zur privaten Erprobung: Bereichsübersichten (z. B. Fotografie) mit textbasiertem Einstieg und anschließenden Medien; Detailseiten (z. B. Architektur, geeignete Case Studies) mit bildbasiertem immersivem Hero, sofern freigegebene passende Medien vorliegen; ein definierter textbasierter Fallback. Für Journal/Type/Software bewusst geeignete gemeinsame Regeln. Erstelle zudem einen vergleichbaren Ausschnitt mit konsequenter alternativer Header-Strategie, damit der Eigentümer zwischen durchgängig textbasiertem/bildgestütztem Ansatz oder einem klaren Regelset je Seitentyp entscheiden kann. Die Quelle verlangt Stringenz, entscheidet jedoch nicht eindeutig „alle mit Bild“ oder „alle ohne Bild“. Keine flächendeckende irreversible Designfestlegung vor persönlicher Auswahl. Gemeinsame Layout-Tokens und Semantik auch während des Vergleichs einsetzen.

### 4.3 F01 — ungewollte Blitzer und Abschnittsnähte (PDF S. 8, image1.png)

Das Standbild zeigt zwischen zwei gelben Bereichen einen schwarzen Streifen; es beweist keinen zeitabhängigen FOUC. Unterscheide ungewollte statische Lücke/Naht (margin, gap, padding, Section-Hintergrund, Border, Struktur) und dynamische Farbblitzer (initiales Theme, Fonts, asynchrone Medien, Scroll-/Route-Transitions). Prüfe außerdem, ob die doppelte „Identität. Schrift. Digitales.“-Inszenierung eine bewusste dramaturgische Wiederholung oder ein redundantes Modul ist; nicht ohne Kontext löschen.

Beseitige unbeabsichtigte Zwischenflächen zwischen zusammengehörigen gleichfarbigen Abschnitten. Absichtliche Schwarz/Gelb-Kontraste und gewollte Gestaltungswechsel bleiben erhalten. Reproduziere via Kaltstart, Warmstart, Reload, Scroll, schnelle Navigation, Themewechsel und langsamere Ressourcen; verwende Filmstrip/Video/Screenshot-Vergleich. Keine Behauptung einer dynamischen Ursache ohne Evidenz.

### 4.4 F02 — Fotografie auf der Startseite (PDF S. 8–9, image2.png)

Wenige Teaser sollen auf einer gemeinsamen optischen Linie stehen. Richte auf Desktop Bildflächen und Beschriftungen konsistent aus; keine Masonry-Versätze für diese Startseiten-Vorschau. Nutze ein bewusst gewähltes gemeinsames Seitenverhältnis bzw. eine definierte Bildflächenhöhe mit motivgerechter Darstellung. Auf schmalen Viewports konsistente Reihen oder einspaltige Darstellung, kein erzwungener Desktop-Row mit Überlauf. Die eigentlichen Fotografie-Übersichten und Detailgalerien behalten expressive Raster und Bildformate gemäß K02.

### 4.5 F04 — Journal: Titel vor Bild (PDF S. 9, Textbefund)

Beruhige Journal-Übersicht und Artikelstruktur. Der Titel ist das führende redaktionelle Element, die Vorschaugrafik sekundär. Entwickle eine kompakte, gut scanbare Titel-/Metadatenliste oder ein ruhig gegliedertes Editorial-Raster; Bilder ergänzend statt konkurrierend. Artikelseiten mit nachvollziehbaren H1/H2, lesbarer Zeilenlänge, angemessener Größe und Weißraum. Keine pauschale Entfernung wichtiger Bilder, keine Erfindung fehlender Artikelinhalte. A04 berücksichtigen. Vergleich mit dem ursprünglichen Journal anhand des tatsächlichen Codes und Screenshots; die Owner-Quelle enthält für F04 keine eigene Bildreferenz. Prüfe Titelpriorität visuell und semantisch, alle vorhandenen Journal-Titel sowie Light/Dark und schmale Viewports.

## 5. W3 — Bild- und Projektqualität (A02, F03, F05)

### 5.1 A02 — Opaque (PDF S. 2, image14.png)

Motiv in der Opaque-Bildstrecke erscheint aufgrund grauen Backings/geringen Kontrasts teilweise kaum erkennbar. Prüfe Originaldatei, Alphakanal, Farbinformation, Derivat, CSS-Hintergrund, Overlay und Theme. Stelle das Motiv mit geeignetem, nachgewiesen kontrastreichem Backing dar; keine pauschale Invertierung, Abdunklung aller Bilder oder irreversible Änderung des Originals. Prüfe Galerievarianten, Lightbox und beide Themes. Belege Vorher/Nachher und tatsächliche Ursache.

### 5.2 F03 — Profilbild (PDF S. 9, image13.png)

Prüfe vollständige Bildherkunft von Original über Derivatpipeline bis Auslieferung: Originalauflösung, Seitenverhältnis, eventuelle Quellbeschneidung, object-fit/object-position, CSS-Container, tatsächlich geladenes `currentSrc`, `srcset`/`sizes`, `naturalWidth` und geräteabhängige Pixeldichte. Der Screenshot zeigt beanstandete geringe Qualität und Komposition, beweist aber nicht, ob tatsächlich ein Crop stattgefunden hat. Vergleiche mit der realen Originaldatei. Bewahre ursprünglichen Bildausschnitt bzw. bewusst abgestimmte Komposition; keine unbeabsichtigte Beschneidung, keine künstliche Hochskalierung und kein KI-Ersatzportrait. Falls eine geeignete hochauflösende Quelle fehlt, markiere BLOCKED und lege die konkreten verfügbaren Quellen bzw. erforderliche Auflösung zur Entscheidung vor. Keine unfreigegebenen Originale in den öffentlichen Export aufnehmen.

### 5.3 F05 — keine redundante Bildstrecke (PDF S. 9, Textbefund)

Untersuche alle Case Studies, Schriftpräsentationen, Projekt- und Beitragsseiten mit oberen Medienmodulen plus nachgelagerter Galerie. Vergleiche pro Seite stabile Asset-ID, Quellhash und semantische Rolle; verschiedene Derivate derselben Quelle nicht als neue Bilder zählen. Bei vollständiger Überlappung untere Galerie nicht rendern. Bei Teilüberlappung nur sinnvolle zusätzliche Medien zeigen oder eine bewusste, dokumentierte Ausnahme definieren. Keine leeren Galerieüberschriften, Tableisten, Zähler oder Lightbox-Controls rendern. Prüfe vollständige, teilweise und keine Überlappung, leere Galerien und verschiedene Derivate. Keine globalen Bildlöschungen; zulässige Wiederverwendung desselben Bildes in einem anderen Kontext (z. B. Startseiten-Teaser und Detailseite) bleibt erhalten. K04/K06 schützen. Prüfe auch redaktionell redundante Module, ohne die vom Eigentümer gelobte Text-Bild-Dramaturgie zu entfernen.

## 6. W4 — Kuration, Hero-Slider und Veröffentlichung (A10, A08)

### 6.1 A10 — disziplinübergreifender Hero-Slider (PDF S. 7–8, image5.png)

Untersuche die aktuelle kuratierte Startseiten-Sliderquelle. Nicht auf reine Fotografieserien beschränken. Lege eine datengetriebene Auswahlstruktur für tatsächlich vorhandene Arbeiten, Type Foundry, Editorial, Software/Creative Technology und Fotografie an, soweit im jeweiligen privaten/öffentlichen Scope zulässig. Verwende stabile IDs, Typ, Titel, Medienreferenz, Alt-Text/Fallback, Zielroute und Freigabestatus. Ergänze mindestens einen geeigneten vorhandenen Nicht-Fotografie-Eintrag in der privaten Vorschau. Die konkrete Auswahl kuratieren, nicht jede Kategorie zwangsweise befüllen. Neue angekündigte Projekte sind noch nicht geliefert: keine Erfindungen, keine leeren/irreführenden öffentlichen Platzhalter. Später neue Projekte über Inhaltsdaten ergänzbar, nicht über hartcodierte Sliderindizes.

Prüfe Reihenfolge, Pfeile, Tastatur, Touch, Fokus, Zähler, Linkziele, Medienladeverhalten, eventuell vorhandenen Autoplay-Zustand, Pause/Reduced Motion und No-JS-Fallback. Visuelle Identität und Fullscreen-Komposition von E erhalten.

### 6.2 A08 — Lab ist potenziell intern (PDF S. 7, Text; Index image7.png)

Beantworte die Eigentümerfrage anhand des tatsächlichen lokalen Build-/Exportpfads: Wird Lab in der später vorgesehenen öffentlichen Auslieferung aktuell enthalten? Unterscheide `dist`/private Vorschau und freigegebenen Release-Export. Dokumentiere Ist- und Soll-Zustand.

Empfehlung als sicherer vorläufiger Default: Lab als interne Produktions-/Komponentenbibliothek (einschließlich `/system/` und ggf. Varianten-/Debug-/Review-Routen) lokal erhalten; in der öffentlichen Distributionsmenge keine internen Templates, Routen, Navigation, Suchindex, Sitemap, Assets oder Querverweise darauf. Nur `display:none`, Menüfilter oder `robots.txt` sind kein Schutz. Wenn später öffentlich kuratierte Experimente erwünscht sind, getrennt als freigegebener Inhaltsbereich vorsehen. Keine öffentliche Entscheidung oder Freigabe eigenmächtig erteilen. Prüfe private positive Erreichbarkeit und öffentliche negative Export-/Routentests. Falls die tatsächliche Release-Menge weiterhin leer ist, lasse sie geschlossen und teste den Ausschluss mit synthetischen freigegebenen/gesperrten Fixtures; behaupte keine vollständige Release-Qualifikation.

## 7. Technische Architektur und dauerhafte Pflege

Erhalte die bestehende Astro-Static-first-Architektur. Jede reguläre Seite muss als eigene statische HTML-Ausgabe direkt über HTTP abrufbar bleiben; keine Umwandlung zu einer JS-only SPA. Native HTML-Links, CSS und Vanilla JS/TypeScript bevorzugen. Keine zusätzlichen Frameworks, Animationsbibliotheken, Datenbanken, CMS oder Cloud-Dienste ohne nachgewiesenen Bedarf. Keine KI-, GitHub- oder Astro-Laufzeitabhängigkeit auf dem späteren Webserver. Ein statisches, unabhängiges FTP/SFTP-Release bleibt das Ziel; veröffentliche nicht automatisch den privaten `dist`-Ordner.

Zentrale Tokens und semantische Komponenten statt lokaler CSS-Hacks. Halte Medien- und Content-Register konsistent, pfad- und hashbasierte Prüfungen erhalten. Keine bereits bestandenen R03-/späteren Prüfungen stillschweigend entfernen. Keine überflüssige Wiederholung alter Audits. Keine Änderungen an Listing Desk, Job-Profil und Musik-Scanner. Historische Originalmedien und Schriftquellen unverändert. Keine öffentlichen Pushs, produktiven Deployments, Lizenzänderungen, neuen Rechtefreigaben, Historienumschreibungen oder irreversiblen Löschungen. Keine Audit-PDF, Screenshots, private Register oder Originalmedien versehentlich in öffentliche Builds aufnehmen.

## 8. Verbindlicher Test- und Abnahmeplan

Erstelle vor Beginn eine ID-basierte Matrix aller 21 Owner-Anforderungen (K01–K06, A01–A10, F01–F05). Falls `02_Anforderungsmatrix.csv` verfügbar ist, übernimm sie unverändert als Soll und pflege eine separate Ergebnismatrix. Jede Zeile enthält Soll, Quelle, Ist vor Änderung, Implementierungsdateien, Test/Artefakt, Status und ggf. Restentscheidung. Die Prioritäten KEEP/P1/P2 sind eine Arbeitsreihenfolge, keine vom Eigentümer ausgesprochene Gewichtung.

Prüfe nach jedem thematischen Arbeitsschritt und am Ende:

- Reproduzierbaren Build, vorhandene Schema-/Typ-/Lint-/Integritätsprüfungen, interne Links/Medien, keine JavaScript-Laufzeitfehler, keine unerwarteten Layoutüberläufe und Regression der bisherigen Funktionen.
- Repräsentative Routen: Home, geöffneter Index, `/work/`, Oase, Frontend Magazin, SHAYE Design, Digitale Skulptur, Opaque, Rift, Fotografie-Übersicht und Architektur, Profil, Journal-Übersicht und Artikel, Type Foundry, Software/Projects, Lab und interne Komponentenbibliothek. tatsächliche Routen aus Code/Registry auflösen, nicht blind voraussetzen.
- Viewports mindestens 320, 375/390, 768, 1024, 1440, 1920 CSS-Pixel, soweit sinnvoll; Browser Chromium, Firefox, WebKit. Beide Themes unabhängig von Viewport prüfen; Reduced Motion normal/reduce und wichtige interaktive Zustände separat testen. 200%-Zoom bzw. geeignete Reflow-Prüfung, Touch/Pointer, Tastatur und Fokus. Automatisierte axe-Prüfungen auch in geöffnetem Index, Lightbox, interaktiven Galerien und Schrifttesterzuständen. Keine WCAG-Vollzertifizierung aus Stichproben ableiten.
- Schriftzustände Normal, Hover, Focus, schnelle Hoverwechsel, Fontwechsel/Reset; tatsächliche Fontwerte und visuelle Glyphenprüfung. Bei Versalien/Headers dieselben Vergleichsparameter und reale Medien nutzen. Schrift-/Motion-Screenshots mit Zeitbezug bei Bedarf.
- Kaltstart/Warmstart und Filmstrip für F01; Startseiten-Teaserlinien, Bildquelle und Qualität des Profils, Opaque-Kontrast, Galerie-Deduplizierung, Slider mit mehreren Disziplinen, negative öffentliche Lab-/System-Exportprüfung.
- Separate HTML-Dateien, HTTP-Aufruf ohne JavaScript (Inhalte/Navigation), statischer Release-Smoke-Test ohne Node/Astro zur Laufzeit, ausschließlich sofern ein qualifizierter Export vorliegt. Bei gesperrtem Export synthetische Fixtures und BLOCKED für die reale Freigabe. Keine Produktionsbereitstellung.

Halte die vorhandene umfassende Testmatrix aufrecht; wähle risikobasiert zusätzliche Kombinationen, ohne künstliche Testzählung. Dokumentiere ausgeführte Befehle, Browser/Versionen, Routen, Viewports, Zustände, tatsächliche Exit-Codes, negative Tests, ungeprüfte Kombinationen und Limitierungen. Automatisierte Tests, statische Evidenz und persönliche Designabnahme strikt unterscheiden.

## 9. Liefergegenstände und Eigentümerentscheidungen

Liefere den tatsächlichen fortentwickelten E-Stand mit lokalem Preview-Startbefehl und realer URL; keine neue isolierte Website als Ersatz. Erstelle in der bestehenden privaten Audit-/Review-Struktur (Pfad passend zum tatsächlichen Projekt) mindestens:

1. `OWNER_DESIGN_AUDIT_STATUS.csv` mit 21 eindeutigen IDs, Evidenz und Status PASS/PARTIAL/FAIL/UNVERIFIED/BLOCKED/N/A.
2. `CREATIVE_DIRECTION.md`: erhaltene Prinzipien, Typografie-Rollen, Motion-Regeln, Header-System, Bild-/Teaserregeln und Editorial-Hierarchie. Eigentümerentscheidung vs Empfehlung vs technische Notwendigkeit klar kennzeichnen.
3. `FONT_QUALIFICATION` als Tabelle/JSON mit tatsächlichen Fontdatei-/Variantenreferenzen, Achsen und empfohlenen Grenzen, Testproben und Ergebnis (keine proprietären Quelldateien im Review-Export).
4. `HEADER_MATRIX.csv` und `OWNER_DECISIONS.md`: Versalien A/B, Header-Regelvergleich, interne/öffentliche Lab-Strategie, Index-Kurzlabels, Hero-Kuration, Mindestlaufweiten und ggf. Profilquelle. Zeige Optionen nachvollziehbar und empfehle eine; ausstehende persönliche Freigaben nicht als PASS darstellen.
5. Vorher-/Nachher-Screenshots mit ID/Route/Viewport/Theme, insbesondere alle 17 Quellbilder abgleichen; Animationen/Blitzer ergänzend mit Filmstrip oder Video belegen. Keine fremden Referenzbilder als angebliche Projekt-Screenshots ausgeben.
6. Aktualisierte Projekt-/Komponentendokumentation, CHANGELOG, PROJECT_STATE, tatsächlich ausgeführte Testberichte und lokale Commit-Übersicht; aktuelle Version eindeutig dokumentieren.
7. Ein bereinigtes portables `SHAYE-Owner-Design-Review-Result.zip` zur unabhängigen ChatGPT-Prüfung mit relevanten Quellcode-Diffs, Statusmatrix, Screenshots, Testzusammenfassungen und Manifest. Keine Zugangsdaten, unbereinigten Audit-Rohdaten, privaten Originalmedien, proprietären Fonts oder unnötigen Abhängigkeiten. ZIP-/Manifestintegrität und Ausschlüsse prüfen.

Alle 21 Punkte bearbeiten; ausdrücklich offene Designentscheidungen als Varianten und belegte Empfehlungen vorbereiten. KEEP erst PASS, wenn die positive Eigenschaft tatsächlich erhalten ist. Technischer PASS einer Variante ist nicht die endgültige persönliche Designfreigabe. Bei tatsächlichen Blockern alle nicht blockierten Arbeiten fortsetzen. Markiere Ursache und notwendige nächste Voraussetzung. Keine neuen historischen Daten erfinden oder Arbeiten als umgesetzt melden, die nur konzipiert wurden.

**Beginne jetzt mit der Ermittlung des aktuellen E-Referenzstands, seiner lokalen Sicherung, der vollständigen Lektüre des Eigentümeraudits und der tatsächlichen Umsetzung der priorisierten Anforderungen.**
