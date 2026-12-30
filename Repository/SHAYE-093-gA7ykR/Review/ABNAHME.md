# SHAYE 0.9.3 · Technische Abnahme

**HOLD · 0 öffentliche Freigaben.** E bleibt unverändert. Die persönliche Sichtung, Rechteklärung, Behandlung der bereits veröffentlichten QA-Artefakte und der Auftrag für den konkreten Host stehen aus.

Geprüfter Quellstand 0f6e8d6f00d1a939edd6226c0f756731cc2a6bd603f0504a1f853c297604ec34

Dokumentation ba1e5ce2f9d8b43f962e9a110dcfd23f247a39b37fe5cb544f1af190a3804b8c

## Private Website

Die 655 Webdateien stimmen bytegenau mit dem finalen Vergleichsstand static2 überein. Das neue Manifest bindet die aktuelle Eingangsgrundlage. 44 HTML-Routen, 404, 589 Bilder, sieben Videos, zehn Webfonts, CSS, JS, Sitemap und robots.txt. 1549 Graphverweise. Der Testserver Apache 2.4.67 nutzte ausschließlich den statischen Webroot. Alle Dateien wurden per HTTP und Hash überprüft. Die direkten Aufrufe, neun 404-Fälle und sieben Range-Requests bestanden. Der Export wurde separat wiederholt. Beide Manifeste stimmten überein.

Chromium, Firefox und WebKit absolvierten je 132 Seitenaufrufe. Je 44 mit reduzierter Bewegung mobil, 44 am Desktop und 44 mobil ohne JavaScript. Navigation, Filter, Suche, Galerien, Lightbox, Schrifttester, Videowiedergabe, Seek, Theme und Bewegung wurden im Funktionslauf geprüft. Axe wurde auf ausgewählten Seiten eingesetzt. 109 Projektziele wurden in Chromium mit und ohne JavaScript aufgerufen und mit den Bildreferenzen abgeglichen. Der Graph wies manipulierte IDs, fehlende und kodierte Fragmente, interne Routen und fremde Dateien zurück. Zehn Fontdateien und 1270 Rollenproben sowie 16 Ladefälle mit kaltem, warmem, verzögertem und fehlendem Font wurden geprüft.

Die [Exportparität](Exportparitaet.md) dokumentiert die fünf Abweichungen einzeln. Die [Einzelabnahme](Einzelabnahme.csv) übernimmt 20 PASS und neun PARTIAL aus der vorherigen Abnahme. Die aktuelle Evidenz ergänzt sie um den identischen Ausgabestand und gezielte Regressionen. Die früheren Einzelprüfungen wurden dabei nicht vollständig wiederholt.

## Autorisierung

Der öffentliche Adapter verwendet dieselbe E-Komposition. Der isolierte Test bindet 400 Positionen und 28 Dateien. 24 Negativfälle wurden gesperrt. Der erste Lauf scheiterte am unterschiedlichen JSON-Schlüsselsortierverhalten des Profils. Die kanonische Profilreihenfolge korrigierte die Abweichung. Eine unabhängige Installation aus dem Review mit npm ci --offline --ignore-scripts bestand den neuen Test, den bisherigen synthetischen Export, die Graphprüfungen und den Galerietest.

Die ältere synthetische Ausgabe mit 27 Dateien bestand 162 Browser- und 453 Manipulationsfälle. npm run check, npm run build und npm test bestanden. Der reguläre und der öffentliche Aufruf endeten mit Exit 2. Ein echter autorisierter Export und ein produktiver Host wurden nicht geprüft. Ein lokaler Pin setzt die Kontrolle über das Benutzerkonto und den geprüften Code voraus.

## Redaktion und Rechte

44 Seiten wurden zugeordnet. Neun Archivtexte und drei unbestätigte Konzepte betreffen die zwölf Cases. Vier Softwareprojekte benötigen redaktionelle Belege. Die Eigentümererklärung wurde mit dem bestehenden Register und dem aktuellen Katalog abgeglichen. 265 historische Medienzuordnungen und 857 referenzierte Verwendungen. 60 Ausnahmegruppen, 203 Einzelverwendungen, darunter 17 Bilder ohne historische Zuordnung, acht ungeklärte Schriftdateien und sieben gesperrte Archive. Zwei Software-Screenshots liegen innerhalb der 17 Bilder. Private Detailregister bleiben separat.

## Grenzen

Die öffentliche Ablage enthält fünf versehentlich veröffentlichte QA-Verzeichnisse. Eine lokale Allowlist begrenzt die neue Review-Auswahl. Eine Bereinigung des öffentlichen Bestands erfordert eigene Eigentümermaßnahmen. Der Glide-Upstream wurde lesend mit dem vorhandenen Pin verglichen. Der abweichende Stand bleibt für diesen Release zurückgestellt. Es gab keinen Push, kein Deployment und keine Änderung an den geschützten Anwendungen. Echte Geräte, Hostregeln und persönliche Sichtung bleiben offen.
