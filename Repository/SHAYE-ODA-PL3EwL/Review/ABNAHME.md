# SHAYE · Abnahmebericht ODA-01 · 29.12.2026

**Private Designabnahme PARTIAL · Veröffentlichung HOLD.** Variante E ist die bestätigte Arbeitsrichtung. 13 Anforderungen bestehen im geprüften technischen und visuellen Umfang. 8 bleiben teilweise offen. Die Statuswerte beschreiben diese Prüfung. Die persönliche Freigabe steht aus.

## Stand und Rückweg

Version 0.9.0, inneres Repository auf development. Ausgang a19b91ee8f19106ccbccb8283eae9617fcbe0a99386ec7058a86c4bef3a0139a, Ziel 915eedf5a5dbf510efc63e8745d68c766b0dcd638b5c7b7603d14a04ea50e013. Arbeitsbaum sauber. Der äußere Git-Bestand hatte bereits Verschiebungen und Löschungen. Das private Bundle wurde separat geklont, mit git fsck und HEAD-Abgleich überprüft. Bundle SHA-256 1f44633d0f873030db8a795a864a33385ddc6b83be80a91e6fc651ccbf66e371. Die PA2-Generation wurde kopiert und anhand des Quell- und Ausgabemanifests verifiziert. SHA-256 2ad69a298335b874d66a1c051d04228dad445617683b2af1c169f60ddf22e017. Aktuelle Generation adc947c7dc9bb7214ae2b1d4da830be04dcb90d4c817d5adeb9c4a252eaaa587.

Lokal auf dem Mac im Foundation-Verzeichnis SHAYE_STUDIES auf den verifizierten Generationenordner setzen und node variants/start.mjs --existing ausführen. E auf http://127.0.0.1:4330/ und Vergleich auf http://127.0.0.1:4330/system/#vergleich. R auf 4328, D auf 4329, Studienvergleich auf 4331. Für einen Neubau zuerst npm run build, dann einen neuen absoluten Ordner außerhalb von Git für SHAYE_STUDIES wählen und node variants/start.mjs ausführen. Die Studien verwenden eine gemeinsame eingefrorene Assetbasis. Private HTML-Dateien und Medien bleiben lokal.

## Quellen und Bildbelege

Die neun PDF-Seiten und die beiden gleichlautenden Listen im HTML wurden geprüft. 42 Listeneinträge ergeben 21 Anforderungen. Die 17 PNGs sind bytegleich mit den ZIP-Nutzdateien. 18 Verweise verwenden Bild 1 zweimal. ZIP-CRC und fünf Paketprüfsummen bestanden. Die 22 ergänzenden Screenshots wurden ebenfalls gesichtet. PA1-R4 ist die frühere Entscheidungshilfe, GHA1-R2 ein früherer Korrekturkandidat. PA2 ist die Vergleichsbasis. Der Glide-Abgleich gegen 933ce806 ergab gegenüber PA2 keine Änderung der 17 Referenzpfade. Der bestehende Pin gilt weiter.

Die lokale Vergleichsseite zeigt Original, PA2 und ODA-01. Die portable Fassung enthält nur die beiden Browseraufnahmen. Die Nummern 01–17 folgen der Owner-Quelle. 18–36 ergänzen die textlichen Befunde. Die Aufnahmen zeigen entsprechende Bereiche, bei abweichenden Ausschnitten oder Zuständen keine pixelgenaue Reproduktion. Bild 8 zeigt im Original einen Kartenlink, die Gegenprobe zeigt die Projektüberschrift. Bild 15 betrifft Oase. 108 Aufnahmen je Stand mit 1440 × 930 dunkel/hell und 390 × 930 hell. Die Header-Matrix erfasst 51 Seiten in zwei Ansichten. Die gelben Abschnitte wurden zu einer einzigen Aussage mit erhaltenen Links zusammengeführt. Der Film enthält 97 Chromium-Frames unter begrenzter Bandbreite. Während des Ladens sind Ersatzsatz und später eintreffende Bilder sichtbar. Die ursprüngliche statische Naht ist beseitigt.

## Einzelabnahme

| ID | Status | Umsetzung | Offene Punkte und Grenzen |
|---|---|---|---|
| K01 | PASS | E.css · wdth, ruhende Nebenachsen | Rift und Fokus mit reduzierter Bewegung geprüft. |
| K02 | PASS | E.css · asymmetrische Raster erhalten | Ausnahme Startseitenfotos. |
| K03 | PASS | E.css · Hero, Billboard, native Links | Geprüfte Viewports und Reflow. |
| K04 | PASS | build.py · Bildmodule behalten | Text und Bildfolge in den Projekten erhalten. |
| K05 | PASS | build.py, E.css · Index mit Kurzlabel | Tastatur, Touch und Rückkehr zum Menü. |
| K06 | PASS | Case.astro · Steuerung erhalten, Galerie bereinigt | Wiedergabe, Pause, Poster und Seek in drei Engines. |
| A01 | PASS | E.css, direction.css, system.css · einzelne Achse | Dekorative Übergänge. Lab und Regler als getrennte Proben. |
| A02 | PASS | Media.astro · dunkler Träger bis zum Dialog | Sechs Modi in beiden Themes. |
| A03 | PARTIAL | build.py, E.css · N05A mit vollem aria-label | Kurzname zur Bestätigung. |
| A04 | PASS | E.css, build.py · Satz und Raster beruhigt | Lange Titel dürfen an Wortgrenzen umbrechen. |
| A05 | PARTIAL | build.py, E.css · Vergleich unter /system/#vergleich | Header-Regel offen. HEADER_MATRIX.csv und Vergleichsaufnahmen. |
| A06 | PARTIAL | Tester.astro, client.ts · Familiengrenzen, Reset | Grenzen für geprüfte Proben. Weitere Schriftkombinationen optisch offen. |
| A07 | PARTIAL | E.css, build.py · Lesetext neutral, Vergleich mit Versalien | Schreibweise offen. Gemischter Satz bleibt aktiv. |
| A08 | PARTIAL | routes.ts, schema.ts, catalog.ts, inventory.mjs, projection09.py, public-policy.mjs | Privat erreichbar. Synthetischer Ausschluss geprüft. Reale Auslieferung gesperrt. |
| A09 | PASS | E.css · Rollen für Display, Titel und Index | Technische Satzprüfung. Persönliche Sichtung ausstehend. |
| A10 | PARTIAL | site.json, schema.ts, HomeView.astro, client.ts · Oase und Zähler | Private Auswahl zur Bestätigung. |
| F01 | PARTIAL | build.py, E.css · ein Manifest mit beiden Zugängen | Statische Naht beseitigt. Netzabhängiges Nachladen im Film sichtbar. |
| F02 | PASS | E.css · 2:1, gemeinsame Kanten | Ab 1024 px eine Reihe, darunter Umbruch. |
| F03 | PARTIAL | E.css, build.py · contain, Größenhinweis, DPR2-Deckel | Voller Ausschnitt. Größere Vorlage für größere Retina-Darstellung nötig. |
| F04 | PASS | build.py, E.css · Titel zuerst, kleine Vorschau | Sieben Titel und Artikelstruktur erhalten. |
| F05 | PASS | build.py · Abgleich der Quellidentität, Sprungziel erhalten | 60 Wiederholungen entfallen, 49 Zusatztafeln bleiben. Drei ganze Galerien entfallen. |

## Typografie und Bildqualität

Die zehn Fontdateien wurden mit FontTools, fvar, STAT, Register und Ausgabehash abgeglichen. Der aktive SE-Rift-Schnitt besitzt bei wght 650 für ABCDEF mit wdth 0/50/100 die Vorschübe 3248/4410/5321 und für abcdef 2859/2851/2855 bei 1000 Einheiten pro em. Die Breitenwirkung konzentriert sich auf Großbuchstaben. Die Proben zeigen die alte negative Laufweite, Null, die neue Untergrenze und das Maximum. Nicht alle beliebigen Kombinationen sind qualifiziert. Die Rechte bleiben unknown und HOLD.

Opaque zeigt in der ersten Tafel transparentes Hellgrau auf nahezu gleichem Grau. Die dunkle Fläche #121212 macht die Schrift sichtbar. Die sechs Motive wurden mit ihren Quellen abgeglichen. Das Profiloriginal portrait7.webp und die größte Ableitung messen 800 × 400. Die frühere 691 × 744 Fläche beschnitt die Seiten. Jetzt ist der Bildausschnitt vollständig. Bei 1440 CSS-Pixeln und DPR 1 wird das Bild mit rund 691 × 346 dargestellt, bei 390 und DPR 2 mit 390 × 195. Der Browser kann naturalWidth entsprechend der Pixeldichte korrigieren. Die physische Auflösung wurde separat geprüft. Mehr Auflösung für große Retina-Flächen erfordert eine neue Vorlage.

Bei zwölf Projekten wurden die oberen Bildmodule und die unteren Tafeln über Asset-ID und Quellhash abgeglichen. 60 von 109 Wiederholungen entfallen. Oase, Frontend Magazin und Kinderbuch benötigen keine weitere Galerie. Die Sprungziele bleiben erhalten. Die übrigen neun Galerien zeigen 49 zusätzliche Tafeln. Die sieben Videos und ihre Poster verbleiben in der Digitalen Skulptur. Die Poster erfüllen eine andere Funktion als die Bildstrecke.

## Ausgeführte Prüfungen

- npm run check, npm test, npm run design, npm run build:fixture, npm run probes, node tests/test_schema.mjs, node tests/test_release_policy.mjs und node tests/probe_public_policy.mjs bestanden. 22 Schematests, neun Policytests. python -B scripts/repeat_build.py ergab zweimal 661 bytegleiche Dateien. python -B variants/build.py --verify bestätigte die Generation.
- python -B variants/qualify.py am finalen Commit bestand mit 639 Fällen je Chromium 161.0.8219.4, Firefox 162.0.1 und WebKit 27.2. Die Quittungen binden HTML und Generation. 102 Chromium- und zwei Firefox-Abbrüche wurden anhand der verwendbaren Ressourcen und erneuter Byteprüfung verifiziert. WebKit meldete im abschließenden Lauf keine Abbrüche.
- npm run browser bestand mit 234/234 Fällen und 65/65 Funktionsprüfungen einschließlich Video-Seek. npm run nojs bestand für 51 Routen. tests/website_wx.py bestand in vier Ansichten. variants/check.py bestand für 51 Seiten und 18 Interaktionskontexte. Der E-Scan prüfte 204 Seitenzustände ohne Befund. variants/focus.py bestand mit 60 Randprüfungen. variants/conformity.py bestand mit 60 Zielaufrufen, 24 Lab-Zuständen und 24 Verschiebungsmessungen.
- Die ergänzende HTTP-Prüfung bestätigte je R, D und E 51 HTML-Seiten, 610 weitere Dateien, sieben Videobereiche und fünf gesperrte Pfade. variants/test_owner.py bestand für vollständige, teilweise, fehlende und leere Überlappung. Die Browserproben prüfen sechs Breiten von 320 bis 1920, beide Farbschemata, Tastatur, Touch und reduzierte Bewegung. Die zusätzliche Interaktionsprüfung umfasst zwölf Kontexte und axe in geöffnetem Index, Slider, Dialog, Galerie und Tester.
- Die Vorläufe mit npm run visual (1008/1008), tests/studies.py (63), variants/plates.py (696 Flächen, zwölf Dialoge, zwölf Negativkontrollen) und tests/quality08.py stammen aus der Zwischenrevision W4. Sie ergänzen die finale Qualifikation. Ein früherer Fokustimeout bestand bei Wiederholung. Die Sprünge zum Manifest verschoben sich beim Nachladen von Karten. Das Entfernen der überschreibenden aspect-ratio-Regel stellt die intrinsischen Bildproportionen beim Layout wieder her. Zwei zusätzliche Interaktionsläufe scheiterten zunächst an einem verfrühten Bilddecode und einer CSP-blockierten Testwartebedingung. Die Wiederholung verwendet direkte Locator-Abfragen.
- tests/owner_distribution.py prüfte 18 synthetische HTML-Seiten und fünf referenzierte Medien einschließlich Navigation, Suche, Sitemap und Nutzungsregister. npm run release lieferte erwartungsgemäß Exit 2. Die älteren tests/negative09.py und tests/synthetic10.py scheiterten an abweichenden Ausgabehashes beziehungsweise am früheren Routenvertrag. Die historische Quittung wurde nicht erneuert. Eine neue vollständige Releasequalifikation bleibt erforderlich.

## Grenzen

Im WebKit-Kontext 390 px hell blockierte der Browser einen programmatischen Wiedergabestart. Mit einem Klick auf das Video und daran gebundenem play() lief die Wiedergabe bis 0,753 s und pausierte anschließend. Der HTML-Vertrag enthält playsinline bei allen sieben Videos. Firefox liefert für die gleichnamige DOM-Eigenschaft keinen Wert.

Die persönliche Bewertung von Satz, Header, Kurzname, Kuration und Bildqualität ist offen. Browserautomation ersetzt keine native Geräteabnahme. Safari, Windows, Hosting und reale Veröffentlichung sind hier ungeprüft. Die Prüfungen ergeben keine umfassende WCAG-Zertifizierung. Die historische Veröffentlichungssperre und Rechteprüfung gelten weiter. Die Einzelmatrix, Entscheidungsvarianten, Schriftproben und der Bildvergleich ergänzen diesen Bericht.
