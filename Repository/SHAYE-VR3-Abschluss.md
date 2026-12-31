# SHAYE V1.0.0-RC1 · Visual Review III

**Privater Abnahmestand · Veröffentlichung HOLD.** [Website](http://127.0.0.1:4364/) · [System](http://127.0.0.1:4365/system/) · [13 Änderungen](http://127.0.0.1:4365/system/#visual-review-iii) · [Vergleich](http://127.0.0.1:4365/system/#vergleich)

## Referenz und Umfang

Entwicklung auf development, vor und nach den lokalen Commits sauber. Ausgang a4fcb68 nach Produkt a0f94cf, Tests 511a0b4 und Dokumentation 9bd59c8. Google Docs und lokaler HTML-Text stimmen ohne Leerraumunterschiede überein. Alle elf Bilder des zweiten Exports sind 1999 × 1301 Pixel groß und bytegleich mit den ZIP-Einträgen. Der bisherige Abnahmeordner blieb mit 1.646 bestätigten Prüfsummen erhalten. Die drei älteren im Auftrag genannten Verzeichnisse waren unter den angegebenen Home-Pfaden nicht vorhanden. Referenz ist der geprüfte Freeze.

| Stand | Kennung |
|---|---|
| Produkt | 5f577308c5d2cb46167e631374debdf0b769d27b248f461e99dabee5ce4640ec |
| Tests | ee8a7af31e4211801b1a7c9db2269157f46671e6332b8d8a137d4eac33eeec9e |
| Dokumentation und HEAD | 8167f68b8940cdb3b9cb1ab330cd81203348a2566903a423c3e63811a8344a15 |
| Alter Snapshot | fc69fbfdb1cb6e6475ff1751dd5d4e031e52e47199b6b94063a165c4c7ddbf2e |
| Neuer Snapshot | 0844e39d4c2f2f73bc6cf7532de0dd113c68a90e5c989e9552c439fb51049d60 |
| SHA-256 der privaten SHA256SUMS | ff3f7d9d42bb763a503dde001e25bf9e47499483042c0015e865ca0b9406358f |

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


## Technischer Abgleich

- **Typografie** · variants/E.css und build.py, HomeView, gemeinsame Seitenvorlage und direction.css. Die frühere Breitenbewegung vor 27812d1 erreichte 50 bei Gewicht 450. Mit dem kräftigeren Ruhebild 760 begrenzt 36 die Ausdehnung auf rund 92 Prozent der Viewportbreite. In Chromium bei 1.366 px wächst SHAYE von 988 auf 1.259 px. Der WebKit-Hover reagierte beim ersten Versuch mit :has nicht zuverlässig. Die direkte Geschwisterregel am Schalter löste das Problem. Bei der Signatur konkurrierten vererbte Rift-Werte mit der Breite der Initiale. Der eigene Namensspan bewegt nun beide T bei konstantem Gewicht, der Namenszug wächst von 442 auf 487 px.
- **Schriftprüfung** · tests/vr2_font.py, FontTools und hb-shape. 482 ganzzahlige Instanzen über sechs Rollen inklusive Endpunkten. Konturgrenzen, geformte Vorschübe und bei überschneidenden Begrenzungsrahmen paarweise Konturmasken mit zwei Pixeln je Schrifteinheit. Die Unterschneidung A/Y ist kein Konturzusammenstoß. K bei 600/50 erreichte 714,6 als Negativkontrolle. Nur die beiden festen SHAYE-Rollen dürfen über 450 mit mittlerer Breite laufen. Die Stichproben sind keine allgemeine Freigabe beliebiger Texte oder reeller Achsenwerte.
- **Animation** · tests/vr2_motion.py. Vor Messbeginn wurde ein gerendertes Ruhebild erfasst. Eine reine Zeitwarteprobe hatte in Chromium teilweise nur Endwerte und bei WebKit einen noch laufenden Rückweg geliefert. Der Test verlangt reale Zwischenwerte per requestAnimationFrame in beiden Richtungen. 36 Verläufe mit je Hin- und Rückweg bei 320 und 1.366 px. Separate Chromium-Aufnahmen halten Zwischenbilder fest. Der Tastendruck am Header nutzt den schmalen Zustand ohne verzögerte Navigation.
- **Inhalte und Interaktion** · src/client.ts, Gallery, Discovery, Card, HomeView, lib/media.ts, lib/schema.ts, lib/routes.ts, Seitenvorlage und Styles. 32 Suchziele und deren Texte abgeglichen. Die Bilder sind dekorativ, responsiv und werden bei Bedarf geladen. 30 Bilder in drei Browsern dekodiert. Alle übrigen img-Elemente und Galeriefiguren gegenüber dem Vorgänger unverändert. Fünf Testeransichten einschließlich Systemprobe. Archivtexte einzelner Beiträge bleiben erhalten. Keine Änderung am Content Desk.
- **Freigabebindung** · scripts/projection09.py und validiertes Suchmodell. Nur die Suche erhält zusätzliche Medienkanten. Katalog, Material, Inhaltsdateien und Lockfile unverändert. Der Snapshot bindet auch Quellcode. 371 synthetische Verwendungen einschließlich fünf neuer Bildplatzierungen, 298 Kanten, 27 Dateien. Der erste Lauf deckte veraltete Sollzahlen auf. Nach Abgleich bestanden 162 Browserfälle und 459 Negativfälle sowie acht Quittungsmutationen. Separater synthetischer öffentlicher Test mit 406 Verwendungen, 28 Dateien und 24 Ablehnungen. Keine echte Rechteänderung. Beide realen Aufrufe von npm run release und npm run release -- --public endeten gesperrt mit Code 2.
- **Regressionsprüfung** · npm run check, npm run build, npm test, npm run probes, tests/nojs.py (51 Routen), focus07.py (30 Prüfungen), website_wx.py (vier Kombinationen), test_serve_rc1.py, release_atomic.py und Variantenprüfung bestanden. tests/browser.py auf der früheren Astro-Arbeitsfassung lieferte 234/234 und 65/65. Maßgeblich für die finale E-Ausgabe sind verify_rc1.py mit 87/87 und adversarial_audit.py mit 22/22. Der erste parallele Lauf hatte zwei Chromium-Verbindungsabbrüche und einen unbrauchbaren Zwischenmesspunkt. Der finale Durchlauf erfasste je 99 Besuche in drei Engines ohne protokollierte Fehler oder Überlauf. Axe auf 14 Routen in beiden Themes ohne gemeldeten Verstoß. Kein Nachweis vollständiger Barrierefreiheit.
- **Schutzumfang** · Sechs Chromium-Ausschnitte bei identischer Größe und dunklem Theme sind pixelgleich. Keine globale Toleranz. Andere Bereiche wurden strukturell und funktional geprüft, eine Pixelgleichheit aller Ansichten wird nicht behauptet. tests/vr2_header.py bestätigt 132 Headergeometrien inklusive Hover und reduzierte Bewegung mit Tastatur. tests/vr2_product.py prüft Navigation, Touch-Emulation, Suchhistorie, Galerie, Tester und 276 Tafel-IDs.
- **Privater Start** · 1.660 Prüfsummen. Auf dem aktiven Produktport 655 Dateien per HTTP, 44 Routen, neun Fehlerantworten und sieben Range-Fälle geprüft. Die 57 Bildverweise im System verweisen auf die privaten Belege. Isolierte Browserprofile prüften Notiz, Bewertung, Neuladen, zusätzlichen Punkt und JSON-Export in allen drei Engines. Der alte Startjob wurde durch den neuen lokalen Job ersetzt. Die alte Referenz lässt sich nach Stoppen des neuen Jobs separat starten.

## Übergabe und Grenzen

Die nächste persönliche Beurteilung gilt nur dem Delta einschließlich der Journal-Arbeitsfassung, den Breiten und Bewegungen, der Suchlesbarkeit und sichtbaren Folgewirkungen. Windows, physische Mobilgeräte und native Safari-Abnahme UNVERIFIED. Produktion BLOCKED. Rechte, weitere persönliche Inhalte und Hosting bleiben offen. Keine Upload-Liste, kein Push oder Deployment.

Das getrennte Review enthält alle 49 geänderten Dateien im Ordner delta, bereinigte technische Messdaten und SHA256SUMS. Drei Markdown-Dateien ersetzen lokale Home-Pfade oder die private Audit-URL. Quellen.json dokumentiert die Originalhashes. Kein vollständiger Build, keine Bilder, Originalmedien oder Rohlogs. Die Prüfsummen dienen der Integrität und stellen keine Signatur dar.
