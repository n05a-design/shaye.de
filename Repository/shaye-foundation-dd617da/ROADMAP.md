# Roadmap · KI-gestütztes Living Portfolio

## Aktuelle Phase · Content Completion · HOLD

Der nächste Meilenstein ist **Content Completion** auf Basis des verbindlich eingefrorenen Designsystems (`d9d371d`, `5245820`, `~/SHAYE-DF-01-04/`). Schwerpunkte: weitere kreative Arbeiten, individuelle Case Studies, fotografische Serien, Schriftfamilien und Schriftproben, Softwareprojekte, Journal-Beiträge, redaktionelle Qualität, Medienzuordnung und Vollständigkeit der vorhandenen Inhalte. Das separat entwickelte [SHAYE Content Desk V2.5.2](docs/CONTENT_DESK.md) (`168/168` synthetisch `PASS`, macOS-Host-Qualifikation `17/17 PASS`, Praxisabnahme `1/6` abgeschlossen, `V3.0` zurückgestellt) bereitet künftig strukturierte Inhalte vor und bleibt hier unverändert. **Keine** neue CMS-, Backend- oder Runtime-Architektur. [Schnittstellen und priorisierte Bestandsaufnahme](docs/CONTENT_COMPLETION.md). Veröffentlichung bleibt **`HOLD`**.

## Abgeschlossen · Performance-, Codequalitäts- & Build-Qualifikation (31.12.2026 · PASS)

Die technische Ausgangsbasis für **Content Completion** ist ohne visuelle Abweichung (`0,0 %` Pixeldifferenz in `32/32` Vergleichen gegen `~/SHAYE-DF-01-04/`) qualifiziert: externalisiertes/minifiziertes E-Kompositions-CSS, bereinigte Galerie-/Review-CSS, korrigierte LCP-Priorisierung & `sizes`, reflow-freies `client.ts`, gestraffter Build (`scripts/build.mjs`, `scripts/private_static.py`), korrigierte `.htaccess`-Vorlage sowie dauerhafte Budgets (`tests/perf_budgets.json`, `tests/test_perf_budget.py`). Siehe [Performance-Vertrag](docs/PERFORMANCE_VERTRAG.md). Veröffentlichung bleibt **`HOLD`**.

## Abgeschlossen · Gestaltungs- und Konsolidierungsphase · Design Freeze PASS (31.12.2026)

Die bisherigen Design- und Konsolidierungsmeilensteine (Variante E, RC1 Closure Audit, Visual Review II–IV, Audit III sowie `DF-01` bis `DF-04`) sind mit der persönlichen Eigentümerentscheidung vom 31.12.2026 abgeschlossen (**Persönliche Designfreigabe: `PASS` / `ACCEPTED`**). Keine weitere allgemeine Designrevision, keine erneute Foundation-Entwicklung, keine künstliche technische Zwischenphase und keine Wiederholung bestandener Prüfungen ohne konkreten Anlass. Technische Nachweisgrenzen und alle neun Veröffentlichungs-Gates bleiben separat auf **`HOLD`**. [Entscheidungen](docs/ENTSCHEIDUNGEN.md) · [Vertrag](docs/DESIGN_RICHTLINIEN.md) · [Matrix](docs/OA-RC1-MATRIX.md).

## Historie · Design Freeze vorbereitet · 31.12.2026

VR4 ist gestalterisch akzeptiert. [Alle vier Details](http://127.0.0.1:4397/system/#design-freeze) in ~/SHAYE-DF-01-04 bleiben bis zur persönlichen Bestätigung offen. Produkt d9d371d hält den Theme-Schalter rechts neben dem Index und die gesamte Kopfzeile beim Öffnen stabil. Es erhält 753bdff. Dieser Stand trennt die Schriftproben von der Linklinie, verstärkt die große Fotomarke und richtet die Kopfmarke am Raster aus. [Matrix](docs/OA-RC1-MATRIX.md) · [Vertrag](docs/DESIGN_RICHTLINIEN.md). Keine Produktionsfreigabe.

## Historie · Audit III · HOLD

[Website](http://127.0.0.1:4376/) · [14 Punkte](http://127.0.0.1:4377/system/#audit-iii) · [Konsistenz](http://127.0.0.1:4377/system/#konsistenz). Produkt e0c0abd einschließlich der privaten Systemkorrektur 1da2b1a. ~/SHAYE-VR4 bleibt lokal. Gemeinsame E-Rollen, Markenrichtung, Galerie, Vorschauen, Profil und Lesesatz geändert. [Matrix](docs/OA-RC1-MATRIX.md) und [Bedienung](SHAYE_BEDIENUNG_UND_WARTUNG.md). Sichtbare Änderungen und Journal-Satz persönlich prüfen. VR3 und frühere Berichte bleiben historisch.

**Visual Review III · HOLD.** [Nur die 13 Änderungen und betroffene Nachbarbereiche prüfen](http://127.0.0.1:4365/system/#visual-review-iii). Besonders Markenbreite, Signatur, Mono-Bewegung, Suchkarten und Journal-Arbeitsfassung beurteilen. Vorherigen Freeze erhalten. Danach nur konkrete Rückmeldungen bündeln.

**V1.0.0-RC1 (30.12.2026) · HOLD.** Technisch und gestalterisch überarbeiteter interner Abnahmestand:
1. **Persönliche Nachabnahme:** Die 23 ursprünglichen Punkte bleiben als Historie erhalten. Maßgeblich ist die Teilabnahme aus Visual Review II.
2. **Inhalte ergänzen:** Weitere Projekte, Texte, Bilder, ggf. Rift-Bachelorarbeit und höher aufgelöstes Profilbild nachliefern.
3. **Redaktionelle & rechtliche Freigaben:** 9 Archivtexte, 3 Konzepte, 60 Rechtegruppen (203 Verwendungen), 7 Downloadarchive, Impressum, Datenschutz, E-Mail-Zustellbarkeit (`mailme@shaye.de`) und 73/7 offene Alt-URLs.
4. **Reale Release-Autorisierung & separates Deployment:** Erst nach Freigabe über Alfahosting / FileZilla (SFTP) live schalten und Sitemap einreichen.

**V0.9.4.** Vor RC1 stehen persönliche Abnahme, Rechte, öffentliche Ablagetrennung, Geräte und der konkrete Host aus. [Releasevertrag](docs/RELEASE-0.9.4.md)

**V0.9.3.** Persönliche Abnahme, Redaktion, Einzelrechte und Abgrenzung der öffentlichen Ablage bearbeiten. Danach den konkreten Host und die autorisierte Ausgabe prüfen. [Releasevertrag](docs/RELEASE-0.9.3.md)

**V0.9.2.** Die private statische E-Ausgabe steht für die Sichtung bereit. Der nächste Schritt ist die persönliche Entscheidung unter /system/#vergleich. Rechte, Host, reale Geräte und Produktionsauftrag bleiben getrennte Freigabepunkte. Der [Vertrag](docs/RELEASE-0.9.2.md) führt die technische Umsetzung.

**ODA R03.** Die technische Entwicklung konzentriert sich auf die statische E-Ausgabe. Für den realen Betrieb folgen gesonderte Rechte-, Geräte-, Metadaten- und Hostingprüfungen. Die persönlichen Entscheidungen stehen unter [Entscheidungen](docs/ENTSCHEIDUNGEN.md).

**ODA R02.** Die synthetische E-Projektion ist lokal geprüft. Nächste Schritte sind die [persönlichen Entscheidungen](docs/ENTSCHEIDUNGEN.md), Einzelrechte, die Geräteprüfung und ein gesonderter Hostingtest. Die vorangehenden Planungsstände folgen als Verlauf.

**ODA-01.** E ist ausgewählt. [Gestaltung und nächste Entscheidungen](docs/CREATIVE_DIRECTION.md). Satz, Header, Kurzname, Kuration und Profilquelle persönlich beurteilen. Für die spätere Veröffentlichung die neue Projektion getrennt qualifizieren. Die früheren Vergleichsaufträge dokumentieren den Verlauf.

**PA2** ist der technische Vergleichsstand. Zuerst [aktuelle Bilder](docs/DESIGNSTUDIEN.md#pa2) und echte Geräte beurteilen. PA1-R4 bleibt historische Referenz. Danach Präferenzen pro Seite festhalten. Keine Auswahl, native Zusammenführung oder Releasefreigabe beschlossen. LP-Erweiterungen bleiben optional.

Stand 28.12.2026 · [Eigentümervorgabe](docs/ENTSCHEIDUNGEN.md) · [Aufnahme mit Agent oder Studio](docs/REDAKTION.md) · [Gestaltung](docs/DESIGN_RICHTLINIEN.md)

**Ziel für den nächsten Besuch aus einer Bewerbung:** Wer gestaltet hier, welche Arbeit belegt den eigenen Beitrag und wie erreiche ich die Person? Die Reihenfolge unten betrifft Entwicklungsaufgaben. Welche Arbeiten sichtbar werden, bleibt kuratierbar. Der erste freigegebene Stand darf eine Auswahl enthalten. Die Release-Gates gelten unverändert, HOLD.

## Nächste Umsetzung

**PA1.** Der technische Korrekturlauf ist vom persönlichen Urteil getrennt. Zuerst [Review-Revision und Bildbelege](docs/DESIGNSTUDIEN.md#pa1) unabhängig beurteilen lassen. Dann reale Geräte, Zoom, Touch, Motivwirkung und die Projektwege vergleichen. Die Endgeräteabnahme ist offen. Der frühere große Verschiebungswert von E bleibt ein Beobachtungspunkt.

[Vollständige Studien D und E](docs/DESIGNSTUDIEN.md) sind lokal umgesetzt. Drei Konzepte lassen sich jetzt je Route und Aspekt [bewerten](http://127.0.0.1:4331/). Die folgenden Punkte gelten vor einer Kombination.

| Schritt | Aufgabe | Nachweis für die nächste Entscheidung |
|---|---|---|
| 1 · Sichtung | Auf Smartphone und Desktop jeweils Einstieg → Arbeiten → Oase oder SHAYE Design → Profil → Kontakt durchlaufen. Danach Architektur, Schriftprobe und Suche vergleichen. | Exportierte Präferenzen je Seite und Aspekt. Offene Punkte bleiben offen. |
| 2 · Echte Inhalte | Eine belegte eigene Entscheidung je Referenz mit Detailbild prüfen. Für Architektur nach einer größeren Vorlage fragen, die aktuelle Kontaktadresse bestätigen und Nutzung beruflicher Beispiele getrennt klären. | Beleg und Verwendungszweck pro Inhalt. Keine Platzhalter oder verpflichtende Rangfolge. |
| 3 · Erst nach Auswahl | Für jede gewünschte Übernahme Trägerfläche, Typografierolle, Raster und Fokusfolge festhalten. Erst eine Verbindung an derselben Route privat durchspielen. | Kritische Übergänge und mobile Ansicht mit dem Ausgangskonzept vergleichen. Erst danach weitere Seiten übertragen. |
| 4 · Referenzpflege | Die PA1-Korrekturen an Motivträgern, Schrift-Lab, Videoplatz und Systemgalerie auf echten Geräten beurteilen. | Original erhalten, Korrekturen isoliert mit Vorher-Nachher-Beleg qualifizieren. |

## Ausgangslage vor D und E

[WX01–05](docs/WEBSITE-WX.md) setzen den Einstieg, die Navigation, zwei Projektinszenierungen, Profil, Arbeitsübersicht und kompaktere Serienansichten um. Die frühere Aufgabenliste unten beschreibt den Ausgangspunkt.

1. Anhand der privaten Ansichten A/B/C entscheiden, wie stark Name, erste Arbeit und Fotografie gewichtet werden sollen. Auswahl im Studio veränderbar lassen.
2. An Oase und SHAYE Design je eine belegte eigene Entscheidung mit Detailbild und kurzer Bildlegende verbinden. Vor neuen Aussagen die historischen Texte mit dem Eigentümer klären. Aktuellen Kontakt bestätigen.
3. Bei Architektur eine höher aufgelöste Fassung des ersten Motivs prüfen oder die maximale Darstellung begrenzen. Danach an einer realen neuen Serie prüfen. Für Ebner erst freigegebene Beispiele und belegte Rollen verwenden.

## Ausgangslage vor WX01–05

**1 · Den Weg vom Werk zum Kontakt schließen.** Ohne neue Inhalte umsetzbar. Im Kopf bezeichnet „Projekte“ ausschließlich Software unter `/projects/`. „Selected Work“ führt zur gesamten Designauswahl. „Profil“ und „Kontakt“ sind im Menü vorhanden. Nach Oase führt „Weitersehen“ zu vier weiteren Arbeiten und zurück zur Auswahl. Der direkte Profilweg fehlt im Hauptinhalt.

- In `src/lib/routes.ts` und der gemeinsamen Navigation „Software“ erproben. Den Begriff für die Arbeitsübersicht mit Home und „Weitersehen“ abstimmen, bestehende URLs beibehalten. Im Bereich „Weitersehen“ in `src/pages/[...slug].astro` für Fallstudien einen dezenten Link zu Profil und Kontakt neben der Rückkehr zur Auswahl anbieten. Die Arbeit bleibt der visuelle Schwerpunkt.
- Abnahme an Oase und SHAYE Design. Mit Tastatur und Touch vom Einstieg zur Arbeit, weiter zum Profil und wieder zur Auswahl gelangen. Fokus auch am Seitenende sichtbar, Menü mit Escape schließen, keine doppelte Navigation oder horizontales Scrollen. Zielpfade in Suche, Registern und Ausgabe prüfen. Die Kontaktadresse ist im Bestand als ungeprüft gekennzeichnet. Vor öffentlicher Nutzung bestätigen lassen, keine Testmail versenden.

**2 · Startseite und Profil aufeinander abstimmen.** Der Einstieg nennt Disziplinen, der Name steht klein über „Selected Work“. Im Profil wiederholen sich Name und Disziplinen vor dem biografischen Text. Die aktuelle Studie A eignet sich als Vergleichsbasis, B und C bleiben erhalten.

- In `HomeView.astro` eine Variante mit lesbarer Namenszeile, präziser belegter Positionierung und klar erkennbarem Projektlink neben dem ersten Motiv testen. Auf 390 px verdrängt die zusätzliche Zeile das Werk nicht aus dem ersten Bildschirm. In `/about/` Wiederholungen kürzen und einen passenden Arbeitsnachweis verlinken. Keine neue Stellenbezeichnung, Referenz oder Erfolgszahl ohne Quelle.
- Abnahme bei 390 und 1440 px sowie 200 % Textvergrößerung. Name, Schwerpunkt und erste Arbeit erfassbar. Kontakt funktioniert über das Profil. Kuratierung mit einer und fünf Arbeiten prüfen, ohne eine Studie festzuschreiben.

**3 · An einer realen Arbeit zeigen, wie Entscheidungen entstanden.** Oase und SHAYE Design nutzen bereits unterschiedliche Farben, Typografie und Einstiege. Bei Oase steht nach dem Titel zunächst die Geschichte des App-Konzepts. Die persönliche Leistung ist noch nicht bestätigt. Anhand der ersten belegten Arbeit eine prägnante Einleitung aus Aufgabe, eigenem Anteil und Ergebnis entwickeln. Eine Gesamtansicht mit einem Detail verbinden, an dem sich die Entscheidung nachvollziehen lässt. Bei fehlenden Angaben die Aussage weglassen.

- Für Ebner zuerst erlaubte Ablage, Auftrag, Teamanteil, Vertraulichkeit und getrennte Nutzungszwecke klären. `WorkIndexView.astro` und Profil haben bereits bedingte Verweise auf berufliche Arbeiten. Die Detailseite muss auch bei direktem Einstieg verständlich sein. Interne, nur für Bewerbungen erlaubte und zurückgezogene Arbeiten in allen öffentlichen Ausgabepfaden ausschließen, auch bei manueller Kuratierung. Vor Freigabe mit Negativfällen prüfen.
- Abnahme mit konkretem Material. Eigene Leistung und Teamarbeit unterscheidbar, Bilder und Bildtexte passen zur Aussage, Reihenfolge im Studio änderbar, unzulässige Quellen fehlen auch in Suche, Vorschau der Distribution und abgeleiteten Dateien. Keine leere berufliche Rubrik.

## Materialabhängige Arbeiten und damalige Ausgangslage

| Priorität | Beobachtung und Umsetzung | Abnahme |
|---|---|---|
| 4 · Übersicht · WX05 umgesetzt | Bei 390 px ist die Arbeitsübersicht 3.678 CSS-Pixel lang. Über den vorhandenen Karten einen direkten Sprung zwischen Auswahl und Archiv erproben. Für die Orientierung ein Werkmerkmal pro Karte verwenden, sofern belegt. | Zurück zur zuvor betrachteten Karte, Fokus erhalten. Keine Dopplung durch Kuratierung, leere Bereiche entfallen. |
| 5 · Fotografie · WX05 kompakter | In „Architektur“ stehen sechs Ansichtsschalter vor dem ersten Bild. Bild und Serienidee zuerst zeigen. Ansichten kompakt zugänglich halten, eine passende Ausgangsansicht pro Serie am Material testen. | Hoch- und Querformate, Reihenfolge, Bildtexte und Schärfe bei langsamer Verbindung prüfen. Alle sechs Modi, Tastatur und Rückkehr aus Vollbild erhalten. |
| 6 · Eigene Gestaltung und N05A | Vier Familien sind bereits in ihrer Schrift anwählbar. Aus einer konkreten Schriftprobe oder persönlichen Arbeit ein Anwendungsbeispiel mit Detailansicht und direktem Übergang zum vorhandenen Tester entwickeln. | Schrift und Anwendung verständlich, Entscheidung für das Motiv begründbar. Fallback, Achsen und mobile Lesbarkeit prüfen. Keine implizite Downloadfreigabe. |
| 7 · Software | `/projects/` zeigt Repositories. Für Glide, STEPS und Chess & Chains einzeln erst nach qualifiziertem Release und passendem Marketingmaterial einen realen Nutzungsschritt mit versionsgleichem Bild zeigen. | Commit, Release, Screenshots, Rechte, Links und Einschränkungen nachweisbar. Ohne Material bleibt die bestehende Übersicht. Keine Änderung der Produkt-Repositories. |

## Redaktionelle Prioritäten

**Agent und Studio sind gleichwertige Wege.** Die bisherige Reihenfolge aus fünf Studio-Vorhaben ist abgelöst. Die vorliegende Roadmap enthält keine ursprünglichen Einzeldefinitionen für LP01–LP10. Die folgende Zuordnung ist ein neuer Arbeitsvorschlag aus den vorhandenen fünf Themen, keine Rekonstruktion historischer Tickets. Alle zehn Studio-Erweiterungen sind optional. Bestehende Funktionen, Tests und Schutzgrenzen bleiben erhalten.

| Vorschlag | Aufgabe heute | Wann sich eine Studio-Erweiterung lohnt |
|---|---|---|
| LP01 · Neuanlage | Agent registriert den Fall im bestehenden Modell | Wiederholt fehlen selbstständig anlegbare Standardfälle |
| LP02 · Layoutbau | Bestehende Module komponieren, gezielt ergänzen | Dasselbe zusätzliche Modul wird bei mehreren Arbeiten benötigt |
| LP03 · Berufsfelder | Arbeitsblatt und geprüftes professional-Modell | Wiederholte Änderungen an denselben Feldern ohne Agent erforderlich |
| LP04 · Belege und Medien | Bestehende Register und erlaubte Bildzuordnung | Konkrete Zuordnungsfehler trotz bestehender Prüfungen |
| LP05 · Stapelimport | Agent bedient vorhandenen Fotoimport | Wiederkehrende Stapel verursachen messbare Handarbeit |
| LP06 · Serienauswahl | Auswahlseite, Bildtexte und getrennte Revisionen | Wiederholte Auswahlwechsel verlieren nachweislich Zeit oder Kontext |
| LP07 · Bewerbungssammlungen | Vorhandene Kuratierung und gezielte private Auswahl | Mehrere Fassungen müssen dauerhaft parallel gepflegt werden |
| LP08 · Kategorien | Bestehende Zuordnung, Titel- und Serienfilter | Reale Besucher finden relevante Arbeiten wiederholt nicht |
| LP09 · Softwarepflege | Releasebezogene Aufnahme durch Agenten | Wiederkehrende geprüfte Releases benötigen gleiche Pflege |
| LP10 · Foundry-Pflege | Neue Familie anhand echter Schriftdateien einbinden | Wiederholte Familienaufnahmen erfordern gleiche manuelle Schritte |

Vor zusätzlicher Bedienoberfläche einen konkreten Arbeitsvorgang, bestehende Alternative, erwartete Ersparnis und Folgekosten für Tests und Pflege festhalten. Kein CMS-Projekt, keine zusätzliche Datenbank. Fehler an bestehenden Funktionen weiterhin gezielt beheben.

## Historische Meilensteine

Frühere Freeze- und Prioritätsangaben dokumentieren ihre jeweilige Phase. Die aktuelle Priorisierung steht oben. Bestehende Release-Sperren gelten fort.

0.2.0 bildete die gesicherte technische Grundlage. 0.3.0 migrierte die historischen Arbeiten in die private Vorschau. 0.4.0 (Interaction & Quality Foundations) behebt die technischen Befunde aus Review 01 und Review 02: fail-closed Datenvalidierung, typisierte Modul-/Asset-/Video-ID-Referenzen, atomarer Derivat-Cache, exakter Asset-Guard, Byte-Range-Vorschau-Server, konsistente Client-Zustände, differenzierte Art Direction und reproduzierbares synthetisches Review-Fixture.

Die öffentliche Freigabe bleibt weiterhin auf null Dateien gesperrt.

0.5.0 stellt drei Einstiege und vier Projektwelten zur persönlichen Auswahl.

0.6.1 konsolidiert vier lokale Editorwege. R06 ergänzt die Governance und korrigiert die Tastaturführung im Studio. Nachweise in docs/R06.md.

0.7.0 liefert die synthetische Graphprüfung, Leistungs- und Fokusmessungen, SEO-Trennung, URL-Kandidaten und sichere Übernahme neuer Generationen. Der reale öffentliche Astro-Ausgabegraph ist offen.

| Ziel | Abnahmekriterium |
|---|---|
| 0.8.0 | Lokal gemessen. Fünf synthetische Astro-Routen, Hostgrenzen, Releasewechsel und Rücknahme. Produktion HOLD. |
| 0.9.0 | RC0 lokal synthetisch. RC1 blockiert. J72–J75 offen oder teilweise geprüft. |
| 1.0.0 | Separate ausdrückliche Freigabe und dokumentierter Rückweg. |

Eigentümerentscheidungen in docs/ENTSCHEIDUNGEN.md. Geführter Basiswechsel und Aufbewahrung bleiben nachrangig.

R10 · Feature Freeze. Technische Testprojektion und private Belegvorlage siehe docs/FORTSETZUNG-1.0.0.md. Reale Abnahme, Host, Staging und Go bleiben getrennt.
