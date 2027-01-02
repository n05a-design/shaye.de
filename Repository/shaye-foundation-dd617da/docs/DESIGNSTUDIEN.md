# SHAYE · Drei vollständige Website-Konzepte

**ODA-01.** Die Wahl von E ersetzt die offene PA2-Richtungsfrage. [Gestaltungsstand](CREATIVE_DIRECTION.md). Neue Generation mit SHAYE_STUDIES außerhalb von Git erzeugen. Die persönliche Ansicht unter /system/#vergleich ergänzt die frühere PA2-Hilfe.

## PA2

Website b3b2f79, vollständige Matrix 3b560c9. Die neueren Runner- und Dokumentationscommits ändern keine Website-Bytes. Zum [Bewerten](http://127.0.0.1:4333/) separat ausführen.

```sh
python3 "$HOME/SHAYE-Varianten/PA2/serve.py"
```

Alternativ Entscheidung/index.html im PA2-Ordner direkt öffnen. Browser speichern pro Ursprung. Vor einem Wechsel JSON exportieren und im neuen Kontext ergänzen. Wiederherstellen ersetzt den aktiven Bestand nur nach Bestätigung. Sicherung vorher getrennt aufbewahren. 4331 und 4333 speichern getrennt. PA1-R4 bleibt unverändert. R4.1 korrigiert nur die schmale Abnahmeansicht und den Filterfokus der historischen Referenz. Der PA2-Export bindet die Website-ID und den SHA-256-Wert des Bildregisters über das bestehende Feld sourceArchiveSha256.

GHA03/08. 639 Fälle je Engine, inklusive der 51 Seiten ohne JavaScript. Nur bei gültiger Ersatzdarstellung und unabhängig geprüftem Medienhash dürfen vom Browser abgebrochene Teilanfragen als aufgeklärt gelten. Alle Ereignisse bleiben in den Einzelquittungen. Die Prüfung umfasst keine native Safari-Abnahme. Bei Neuläufen den Ausgangscommit, die Generation und den zeitlichen Bezug erneut prüfen.

Privater Ordner außerhalb von Git. Im Projekt die qualifizierte Python-Umgebung aktivieren und für diesen Stand ausführen.

```sh
export SHAYE_STUDIES="$HOME/SHAYE-Varianten/PA2/live"
node variants/start.mjs --existing
```

Dafür müssen 4328–4331 frei sein. Separat npm run studio auf 4336 starten und im Studio die Entwurfsvorschau auf 4337 öffnen. Für neue Ausgaben zuerst die eigenen Vorschauen stoppen, npm run build ausführen und einen neuen absoluten, unbenutzten Pfad unter einem vorhandenen privaten Elternordner wählen. Ohne --existing erzeugt der Starter eine frische Generation. Geänderte Quellen und Ausgaben führen beim Neustart zum Abbruch. Die Prüfsummen sind keine Signatur. Bei abgebrochenem Build alte Stände und Sperrreste schützen. Keine parallelen Schreibzugriffe.

| Profil | Lauf |
|---|---|
| Schnell | npm run check, npm run build, npm test vor dem gemeinsamen Start |
| Studio | npm run qa:studio und tests/intake10.py, tests/intake_studio10.py nur isoliert |
| Design | In sauberer Arbeitskopie python -B variants/qualify.py für drei frische Matrices, danach verify.py, check.py, focus.py, plates.py, conformity.py und performance.py gemäß Prüfplan unten |
| Bilder | python -B variants/capture.py je R, D, E ohne Filter. Alle 624 Ansichten unter compare/pa2 neu aufnehmen und variants/review_test.py prüfen. Die private PA2-Hilfe nutzt zusätzliche B/C-Aufnahmen, eigene Metadaten und getrennten Speicher. Kein automatischer Import aus PA1. |
| Vollständig | Alle Profile plus HTTP-, Graph-, Rechte-, Negativ- und synthetische Tests aus README und QA-Skill. Die historische Receipt08 ist keine aktuelle Quittung. |
| Release | Gesonderte reale Qualifikation nach RELEASE-0.9.0.md. HOLD. |

IR01. Alle fünf historischen Demo-Schnitte besitzen bei Ziffern nur für 2 und 5 Konturen. Standardprobe und Reset in R/D/E verwenden 25. Freie Eingabe bleibt möglich. E auf state-of-the-x mobil dunkel weiter unter Last beobachten. Keine automatische Aufwertung historischer Bilder.

Die folgenden PA1-Abschnitte sind zeitgebundene Belege.

## PA1

Korrekturfassung vom 28.12.2026. V0.9.0 + R10 Delta, development, HOLD. Persönliche Abnahme, externe Beurteilung und jede Kombination sind offen. Die ursprünglichen Befunde PA03 (Anker) und PA04 (Farben) behalten ihre Identität.

### Referenzen und Wiederanlauf

- Basis f3f406b, ursprüngliche Studien f74f0ba, eingefrorene Dokumentation und Originalreview 43b401c7758d.
- Privat ab ~/SHAYE-Varianten liegen Review-43b401c7758d und Pre-Acceptance-43b401c7758d. Remediation-43b401c7758d enthält base.bundle, die isolierten Testbelege, das vollständige PA1-Review und das Delta. Keine Git-Aufnahme dieser Bestände.
- Website 84a6ad6 und neue Tests cc233f0. Der vollständige Endcommit steht in der ZIP-Einleitung. Der alte Git-Stand braucht zum privaten Nachbau weiterhin die separat geschützten unveränderten Inhaltsquellen, Register, Derivate und die passende Toolchain.
- PA1 wurde mit gemeinsamen dist-Assets geprüft. Neustart und Bildpfade ab PA2 wie oben.
- Vor Rechnerwechsel zusätzlich im historischen Elternordner git check-ignore -v shaye-foundation-mac-weitergabe/.local/test und git ls-files shaye-foundation-mac-weitergabe prüfen. Erwartet sind Ausschluss und leere Dateiliste. Die lokale Regel wird nicht automatisch übertragen.

### Komponenten und Prüfverträge

| Rolle | Daten und Verwendung | Grenzen und Prüfung |
|---|---|---|
| Media und Dialog | Media.astro ordnet geprüften IDs dark zu. canvas kann je Verwendung dark, light, neutral, transparent oder project mit --project-canvas wählen. Ohne Zuordnung bleibt die bisherige Fläche. Dialogwechsel übernimmt oder entfernt die Rolle. | Alle Breiten, beide Themes. Originale unverändert. Transparenz auf dem sichtbaren Hintergrund bewerten. Individuelle Projekttöne auch im Dialogkontext prüfen. |
| Schrift-Lab und Video | Die Bedienelemente erben den dunklen Träger und Signal. Das stumme Lab-Video hat 1000 × 500 Pixel. | Normal, Hover, Aktiv, Auswahl, Fokus, reduzierte Bewegung, deaktivierte Probe und Zoom. |
| SystemLibraryView | Namen aus der Galerie, Werte aus berechneten Farbflächen bei Start und Themewechsel. Ohne JS bleiben semantische Variablennamen. | Je sechs Token in drei Konzepten und zwei Themes. Bestehende Fontbeispiele und Achsen im Tester bleiben an die gemeinsame Registry gebunden. |
| .running | D, aktuelle Rubrik und Kontakt aus Navigation. Auf kleinen Breiten wird das Register zum Menü. | Kopfzeile, Menü, letzter Fokuspunkt und Rückweg auf /system/ und im Projekt prüfen. |
| .billboard | E, erste vorhandene Galerieabbildung als Sprung zur Tafel. Ohne Galerie kein zusätzlicher Einstieg. | Bildzuschnitt, Titelkontrast, Tastatursprung und Dialog am Beispiel Architektur. |
| .study-sample und Startseiten | Private Systembeispiele führen zu Start, Oase, Architektur und Rift. R verwendet A/B/C, D und E verlinken Auftakt, Schrift und Fotobühne ihrer eigenen Startseite. | Fünf Abschnittslinks pro Galerie. Ziel im selben Konzept, sichtbar und fokussiert, Browser-Zurück. |

Zusätzlich zum Prüfplan unten python -B variants/plates.py und python -B variants/conformity.py ausführen. Der erste Lauf misst qualifizierte Transparenzen nach Scrollen und Dekodieren sowie den Dialog. Ein absichtlich grauer Träger muss abgewiesen werden. Die Streuung ist ein Regressionssignal für diese konkrete Auswahl und kein ästhetisches Gesetz. Der zweite Lauf prüft Farbmuster, Fragmente, Lab-Zustände und Verschiebungen einschließlich absichtlicher Gegenproben. Bei einem Ausschlag die betroffene Aufnahme prüfen. Kein pauschales Absenken der Anforderungen.

Synthetische Prüfungen bleiben getrennt. tests/inputs08.sha256, scripts/public08.py und tests/projection10.json binden die neu verglichenen Builddaten. Fünf historische Testseiten unterscheiden sich nur bei den CSS-/JS-Verweisen. Für R10 bleiben 20 Routen, 345 Kanten und 393 synthetische Nutzungen. Alte receipt08 gilt nur mit den zugehörigen alten Laufdaten. Keine Rechtewirkung aus dem Testprofil.

### Historische Vergleichsgrundlage vor PA1

28.12.2026 · 0.9.0 + R10 Delta · development · private Vorschauen · HOLD

[Vergleich öffnen](http://127.0.0.1:4331/) · [Bestand](http://127.0.0.1:4328/) · [D · Editorial](http://127.0.0.1:4329/) · [E · Immersiv](http://127.0.0.1:4330/)

## So funktioniert die Beurteilung

1. Im Vergleich zuerst die Seite wählen. Das Menü ist eine eigene Ansicht. Hell und Dunkel beziehen sich auf die Aufnahme. Die Live-Seiten haben jeweils einen eigenen Farbschalter.
2. Zwischen erstem Bildschirm und ganzer Seite wechseln. Ein Klick auf das Bild öffnet die Datei. Über „Live“ auf die gleiche Route wechseln, um Fokus, Bewegung, Schriftprobe und Galerie auszuprobieren. Für die Menüansicht auf der Live-Seite das Menü öffnen.
3. Über „Bewerten“ den Aspekt wählen und die Wirkung festhalten. Pro Route, Bildschirm, Farbschema und Aspekt gibt es einen Eintrag. Neue Eingaben ersetzen nur diesen Eintrag. Ohne Präferenz bleibt die Wahl offen. Die Auswahl wird lokal im Browser auf Port 4331 gespeichert. Bei gesperrtem Speicher oder vor einem Gerätewechsel die JSON-Datei exportieren. Diese Datei privat halten. Sie enthält eigene Notizen.
4. Eine Entscheidung kann sich auf ein Detail beschränken. Welche Ansicht macht den eigenen Beitrag klar? Wo wird das Bild groß genug? Ist die nächste Arbeit leicht zu finden? Es gibt keine automatische Rangfolge oder Übernahme.

## Creative Direction

**Bestand · SHAYE als Verbindung der Disziplinen.** Name, kuratierte Arbeit und Profil sind gleichzeitig sichtbar. Das Menü bleibt am oberen Rand der Seite. Die drei bisherigen Startstudien lassen sich weiter über die Adressen mit #home-a, #home-b und #home-c ansehen. Für den Gesamtvergleich ist der reguläre Einstieg A abgebildet. Der Bestand bleibt auf dem visuellen Stand von f3f406b53ed0.

**D · Editorial / Professional.** Ein nummeriertes Register begleitet die Desktop-Lektüre. Auf kleinen Bildschirmen wird es zum aufklappbaren Inhaltsverzeichnis. Die laufende Kopfzeile nennt den Bereich und hält den Kontaktweg bereit. Das Register setzt die historische Wortmarke mit einem kleinen warmen Farbakzent auf helles Papier oder einen dunklen Grund. Auf dem Titel steht der Name in zwei Zeilen. Die zweite kuratierte Arbeit liefert bei aktueller Belegung eine fotografische Nahaufnahme als Einstieg. Die Auswahl bleibt variabel. Die Hauptwirkung entsteht durch das Verhältnis von Arbeitsprobe, großem Titel und präzisen Randnotizen.

**E · Experimental / Immersive.** Das erste Motiv aus dem historischen Fotobestand und der variable Rift-Schriftzug bilden die Bühne. Die Steuerung wechselt auf Wunsch das Bild. Bei Fokus oder Mauszeiger über der Bildsteuerung öffnet sich die Schriftform. Keine Einführungssequenz und kein Eingriff in das Scrollen. Der große Index und die gelbe Kontaktfläche verbinden die unterschiedlichen Projektwelten. In den Serien wechselt die Ausrichtung der großen Bilder, die Schriftseiten beginnen mit der Schriftprobe. Der Name und die Positionierung folgen auf das erste Bild.

## Sichtung und Unterschiede

| Aspekt | Bestand | D | E |
|---|---|---|---|
| Berufliche Positionierung | Name und erste Arbeit im selben Blick | Name und direkter Kontakt dominieren, engerer Satzspiegel | Zunächst Bild und Marke, mehr Weg zur Person |
| Navigation | Viele Ziele sofort sichtbar | Stabiles Register zum Wechseln, kostet Bildbreite | Große Ziele im Index, ein zusätzlicher Schritt zum Öffnen |
| Arbeiten | Kuratierte Folge mit kompaktem Archiv | Nummerierte Doppelseiten und dichtes Register | Wechsel aus großen Einzelbildern und versetzten Paaren, längere Wege |
| Oase und SHAYE Design | Individuelle Einstiege in Blau und Gelb | Erst Titel und Projektzugänge, dann Werk und Kapitel am Rand | Erst Bild, dann Titel im jeweiligen Farbfeld, große Prozessbilder |
| Fotografie | Sechs kompakte Modi | Kontaktbogen, mehrere Aufnahmen gleichzeitig sichtbar | Auftakt als beschnittenes Titelmotiv, ganze Bilder in der Folge |
| Foundry | Schriftfamilien direkt erproben | Größenvergleich über Buchstabenpaar und Schriftname | Große Proben auf wechselnden Flächen, danach der gemeinsame Tester |
| Software und Lab | Funktionale Listen und Experimente | Zweispaltige Einträge, gegliederte Metadaten und begrenzte Bühnen | Große Produktfelder und breite interaktive Studien |
| Journal und Suche | Listen mit Inhaltsvorschau | Register mit Bild, Titel und Status, abgesetzter Lesetext | Bildauftakt vor dem Artikel und flächige Trefferpaare |
| Profil und Kontakt | Porträt und Disziplinen | Verdichtete Profilseite, wiederkehrender Kontaktweg | Großformatiges Porträt und abschließendes Kontaktmotiv |
| Systemseiten | Vorhandene Galerie, normale HTTP-Fehler | Satzspiegel für Downloads und Recht, eigene Fehleransicht | Zentrale Textspalte, Bühnenbeispiele und eigene Fehleransicht |

Die Reihe Architektur misst bei 1440 px Breite im Bestand 4.850 px, in D 3.128 px und in E 10.725 px Höhe. Die Übersicht der Arbeiten misst 2.820, 3.155 und 7.576 px. D hilft beim direkten Vergleich. E lässt die einzelnen Arbeiten länger wirken, verlangt bei umfangreichen Serien aber viel Scrollen. Für große neue Bestände vorab Bildgrößen und Reihenfolge an einem echten Import prüfen. Der erste historische Architekturabzug hat nur 834 Pixel Breite. Seine Darstellung als große Fläche erhöht die Auflösung nicht.

## Gestaltungsverträge und Komponenten

| Baustein | Rolle und Zustände | Prüfung und Einsatz |
|---|---|---|
| Kopf und Register | P1, P3, P6. Gleiches Zielregister, aktive Seite, geschlossen, geöffnet, Escape und Tastatur. D wechselt bei 60 rem, E hat durchgehend einen Index. | Alle Seiten, Menüaufnahme, Tastaturprüfung einschließlich letzter Zeile |
| Einstieg und Kapitel | P2, P4, B11. Überschriften geben das Werk wieder. Die Kapitelnummer ist ergänzend. Keine unbelegten Texte zur eigenen Leistung. | Home, Projektansichten und Beispiele unter /system/ |
| Galerie und Schriften | P4, P5, B17/B19. Fokus auf den tatsächlichen Bildflächen, vorhandene Modi, Lightbox und Schriftregler. | Architektur, Ulmer Fraktur, Rift, Systemgalerie |
| Bewegung | B01/B16. Kurze Rückmeldung für Bedienelemente. Der Buchstabenwechsel von E ist eine künstlerische Reaktion auf die Motivwahl. Reduzierte Bewegung deaktiviert Übergänge. | Bildsteuerung und Lab, Farbschalter unabhängig |
| Vergleich | P1–P6. Native Auswahl, Großansicht, Notiz, Speicherstatus und lokaler Export. Keine Freigabefunktion. | Ausschließlich auf 4331, isolierter Browserkontext im Test |

**Bewusste Abweichungen.** D nutzt ein zusätzliches Registerzeichen und wärmere Papierfarben. E zentriert redaktionelle Titel über dem Bild. Formulare folgen weiter ihrer Lesereihenfolge. Die abweichenden Flächen und Schriftrollen sind auf die privaten Studien begrenzt und schaffen keine Studio-Tokens. Bei einer Übernahme müssen die betreffenden Zustände im Zielkontext erneut geprüft werden. Der Gestalter entscheidet über die Wirkung, der umsetzende Agent prüft den technischen Vertrag.

**Konkrete Korrekturen aus der Sichtprüfung.** Das Register von D bleibt beim Lesen oben sichtbar. Der Journalvorspann hat genügend Breite. E hält Porträt und Profiltext auf breiten Bildschirmen nebeneinander und hinterlegt transparente Titelbilder vor dem Abdunkeln. Beide Studien reservieren Platz für die Suchwerkzeuge und das Lab-Video. Die gelben Lab-Schalter liegen auf einer dunklen Fläche. Tafel 12 der Ulmer Fraktur brauchte einen dunklen Hintergrund. Alle fünf vorhandenen Demo-Schnitte besitzen bei den Ziffern nur für 2 und 5 sichtbare Konturen. Die dekorative Probe und der initiale Testtext in D und E verwenden daher 25. Ein erklärender Hinweis erhält den Bezug zur alten Probe. Die Schriftdateien sind identisch.

## Technische Trennung und Wiederanlauf

Die Referenz bleibt der geschützte Astro-Build mit identischen Routen und Inhaltsquellen. Die Studien komponieren seine HTML-Elemente vor dem Ausliefern neu. Es gibt keine clientseitige Umgestaltung nach dem ersten Anzeigen. Die privaten Dateien liegen standardmäßig in `SHAYE-Varianten` im Benutzerordner. Die aktuelle Maschine verwendet die gemeinsame private Python-Umgebung aus der Projektanleitung.

1. Bei geänderten Quellen `npm run check`, `npm run build` und `npm test` im aktiven Foundation-Verzeichnis ausführen.
2. Für den aktuellen gemeinsamen Start gilt der Abschnitt PA2.
3. Nach Änderungen Screenshots der betroffenen Konzepte über `python -B variants/capture.py R`, entsprechend D und E, aktualisieren. Live-Seiten und Aufnahmen sind getrennt. Die Aufnahme öffnet Chromium hell und dunkel, de-DE, DPR 1, reduzierte Bewegung, 390 × 844 und 1440 × 900. Extrem lange Ganzseiten werden für WebP proportional auf höchstens 16.000 Pixel Höhe verkleinert. Die Menüaufnahme umfasst den Bildschirm.
4. Die Studio-Vorschau auf 4337 bleibt ein eigener Entwurf. Die drei Websites folgen dem letzten Website-Build. Bei einer Studio-Änderung gelten die vorhandenen Revisions- und Übernahmeregeln. Die Prüfungen können den aktiven Entwurf lesend in beiden Layouts zusammensetzen. Kein automatischer Rückfluss der Vergleichsdaten.

## Prüfplan

Alle Befehle in der privaten Projektumgebung ausführen. Für die Referenz gelten zusätzlich die HTTP- und Regressionstests im README.

| Befehl | Umfang |
|---|---|
| `python -B variants/verify.py` | Routen, interne Verweise, Medien und Bytevergleich, Video-Teilanfragen, private Ausschlüsse, 4337 und Revisionsvergleich |
| `python -B variants/check.py` | Inhaltsabgleich und Tastaturwege aller drei Websites in Chromium, Firefox und WebKit |
| `python -B variants/check.py D` und entsprechend E oder R | Vier Breiten mit zwei vollständigen axe-Durchläufen pro Website. Im ursprünglichen R trat der Kontrastfehler auf. PA1 muss ohne diesen Befund laufen. |
| `python -B variants/matrix.py chromium` und entsprechend firefox und webkit | Alle Routen mobil, Desktop und ohne JavaScript sowie 15 Zielseiten bei 320, 768, 1024 und 1920 px |
| `python -B variants/focus.py` | Enger Bildschirm, 200 % Text und echter 200-%-Browserzoom, beide Farbschemata, Tab zum letzten Bedienelement |
| `python -B variants/performance.py` | 126 lokale Messungen mit eingeschränkter CPU und Bandbreite, Browsercache aus, sieben Routen, zwei Profile, drei Wiederholungen |
| `python -B variants/review_test.py` | Alle Bilder decodieren, Direktziele, Darstellungswechsel, Matrix, Speichern, Export und axe |

## Grenzen des ursprünglichen Vergleichs vor PA1

Die Referenz behält ihren geringen Kontrast im hellen Schrift-Lab, die fast unsichtbare transparente Tafel und die Verschiebung beim Laden des Videos. Bei E trat in einer mobilen Dunkelaufnahme von State of the Unknown eine Summe von Layoutverschiebungen von 0,219 auf. Sechs unmittelbare Wiederholungen zeigten keine einzelne Verschiebung über 0,01. Vor einer Übernahme unter langsamem Font- und Bildladen prüfen. Eine Aufnahme ist keine Feldmessung. Echte Smartphones, native Safari-Abnahme und die persönliche gestalterische Freigabe bleiben offen.

Eine spätere Synthese setzt die Auswahl des Eigentümers voraus. Ein Seitenregister verändert die verfügbare Bildbreite. Ein großes Titelbild verändert Leseeinstieg, Kontrast, Ladeprioritäten und Fokusfolge. Bei jeder gewünschten Kombination zuerst diese Abhängigkeiten gemeinsam prüfen. Keine Vermischung der Studien, keine Freigabe von Arbeiten oder Kontaktangaben.

## Historischer Prüfnachweis vor PA1 · 28.12.2026

| Bereich | Beobachteter Stand |
|---|---|
| Referenz | Astro Check ohne Fehler, Warnungen oder Hinweise. Build 51 Seiten, npm test bestanden. 661 vorhandene Ausgabedateien bytegleich. D und E mit je 51 Seiten und eigener Fehleransicht, 104 HTML-Dateien beim Wiederaufbau bytegleich. |
| Bestehende Website-Prüfungen | 234/234 Browserfälle, 65/65 Funktionen, 1.008/1.008 Kompositionsfälle, 63 Studienfälle, 54 Fokus- und Sichtbarkeitsprüfungen, 30 Randprüfungen, No-JS 51 Routen und fünf private Ausschlüsse. |
| Variantenmatrix | Chromium, Firefox, WebKit jeweils 639 Aufrufe. Je Engine und Konzept 51 Routen in zwei Ansichten, 51 ohne JavaScript sowie 15 Zielseiten in vier zusätzlichen Breiten. In den 1.917 Fällen keine fehlerhaften Seitenergebnisse. Die Prüfung wartet ohne JavaScript auf die unmittelbare Darstellung, da die Schrift-Promise in Firefox hier hängen blieb. |
| Zugänglichkeit | Pro Studie 204 Layoutprüfungen, davon 102 axe-Prüfungen. D und E ohne gemeldeten Verstoß. Bestand mit einem Befund im hellen Lab. 60/60 zusätzliche Fokusgrenzen und 18/18 Browserdurchläufe über Menü, Thema, Suche, Projekt, Fotofilter, Galerie, Dialog und Schriftprobe. |
| Bilder und Vergleich | 624 decodierte Aufnahmen, davon 612 Ganzseiten und 12 Menüansichten. Kein horizontaler Seitenüberlauf oder defektes sichtbares Bild in den Messdaten. Zusätzliche Pixelprüfung der Bildflächen identifizierte im Bestand zweimal die kontrastarme Schrifttafel. In D und E keine leeren Prüfflächen. Speichern, Neuladen, Export und Live-Ziele geprüft. |
| Daten und Studio | 608 referenzierte Ressourcen je Website bytegleich mit dist. 1.010 interne Verweise im Bestand, 1.124 in D und 1.174 in E. Alle 51 Entwurfsseiten auf 4337 in beiden Studien im Speicher zusammengesetzt. Revision, Verlauf und Entwurf unverändert. Studio-Suite mit 39 Datensätzen sowie isolierter Fotoimport, Wiederöffnung und Revision bestanden. |
| Schutz und Testprofile | npm run graph und probes bestanden. 16 Asset-, 19 Schema-, 13 Import-, 12 Datenschutz- und neun Freigabeprüfungen bestanden. 15 synthetische Distributionsfälle, 26 Ablehnungen, elf zusätzliche Manipulationen, 81 gzip-Übertragungen, WebM in drei Engines. R10 mit 180 Browserfällen, 479 Ablehnungen und acht Quittungsmutationen. Keine Aktivierung. |
| Laufbindung | Die alte receipt08 passt erwartungsgemäß nicht zu den geänderten Arbeitsprotokollen. Im zugehörigen Basisreview ergab Python 3.14 abweichende gzip-Bytes. Mit der archivierten Prüflogik und Python 3.12.16 bestanden. Die neue R10-Matrix besitzt eine eigene geprüfte Quittung. |
| Governance | Vier Skills geprüft und jeweils bytegleich gespiegelt. 17/17 Blob-IDs des Pins im GitHub-Baum bestätigt. Der lokale Glide-Checkout enthält den Pin nicht. Aktueller Vergleich gegen 6eea13b3c7f4, nur ein nativer Integrationstest seit WX. Keine Übernahme und keine Glide-Laufzeitabnahme. |

### Leistung

Median der 21 Messungen pro Konzept und Profil, jeweils drei Läufe der Startseite, Arbeiten, State of the Unknown, Architektur, Rift, Oase und SHAYE Design. Chromium lokal ohne Cache. Mobiles Profil bei 10 Mbit/s, 60 ms und vierfacher CPU-Drosselung. Desktop bei 30 Mbit/s, 20 ms und zweifacher Drosselung. LCP bezeichnet den Zeitpunkt des größten sichtbaren Inhalts, CLS die Layoutstabilität. Die Ergebnisse dienen dem Vergleich auf diesem Gerät.

| Konzept | LCP mobil | CLS mobil | LCP Desktop | CLS Desktop |
|---|---:|---:|---:|---:|
| Bestand | 332 ms | 0,001 | 148 ms | 0,007 |
| D | 332 ms | 0,002 | 160 ms | 0,002 |
| E | 356 ms | 0,003 | 148 ms | 0,004 |

### Preflight 10 und Abschluss 22

1–5 vorab. Vorhandene Astro-Kompositionen, Werkfarben und Bedienelemente geprüft. Auftrag D/E betrifft das Portfolio. Keine Auswahl, keine neue Inhaltsquelle und kein neuer Freigabestatus. 6–10 vorab. Ausgangspunkt development, 91 Commits, SHA-256 und sauberer Arbeitsbaum. Git-Bundle verifiziert. Integration nach dem privaten Build, getrennte Gestaltungs-, Daten- und Abnahmegrenzen. Keine Migration oder Kopie des Medienbestands.

| Abschluss | Beleg |
|---|---|
| 1–4 | Auftrag, Schnittstellen, Architektur und Rollen oben sowie in ARCHITECTURE und DESIGN_RICHTLINIEN. |
| 5–8 | Tests, Negativfälle, Wiederaufbau und Revisionsvergleich oben. Version, Schema und Studio-Vertrag unverändert. |
| 9–12 | Galerie auf /system/, README, Vergleichsanleitung und vier Skill-Paare. Keine neuen redaktionellen Felder oder Übersetzungen. |
| 13–15 | Review-Quellenliste ergänzt. Keine neue Abhängigkeit oder Lizenz. Aufnahmen und Bewertungen bleiben privat. Routen- und Medienvertrag erhalten. |
| 16–18 | ROADMAP, ENTSCHEIDUNGEN und CHANGELOG angepasst. Keine Vorentscheidung zur Kombination. |
| 19–22 | Technische Grenzen oben. PROJECT_STATE aktualisiert. Sicherung außerhalb OneDrive. Lokale Commits auf development, aktuelle Kennung über git log. Synthetisches Review getrennt vom privaten Bildvergleich. Veröffentlichung HOLD. |

## Nachprüfung PA1

Die Zahlen hier betreffen die korrigierte Ausgabe. 153 Routenzuordnungen und 612 Chromium-Ansichten bei 390 und 1440 in beiden Themes. Die neue Messung meldete keinen axe-Verstoß und keinen horizontalen Überlauf. 708 gerenderte Verwendungen, zwölf Dialoge, zwölf absichtliche Fehlträger und 60 Sprungziel-Aufrufe geprüft. Alle 184 Altauffälligkeiten ließen sich in der korrigierten Ausgabe wiederfinden. Die persönliche Bildbeurteilung bleibt erforderlich.

Der frühere Sprung auf E bei State of the Unknown ist in sechs erneuten Läufen mit erhöhter Latenz nicht wieder aufgetreten. Es gibt keine gesicherte Einzelursache. Die Videoabmessung im Lab stimmt mit der geladenen Datei überein. Das frühere Architekturmotiv bleibt in seiner historischen Auflösung. Der Prüfbericht und die 17 Zeilen des Befundregisters sind Teil der privaten Revision. Eine Messung unter gleichzeitiger Last ist im Paket gesondert vom isolierten Budgetlauf ausgewiesen.
