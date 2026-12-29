# SHAYE 0.9.1 · Technische Abnahme R03

**20 PASS und 9 PARTIAL. Produktion HOLD.** Die [Einzelabnahme](Einzelabnahme.csv) führt die 29 Originalkriterien mit Prüfbereich, Code, Befehl, Exit, Ergebnis und offenem Punkt. [Bildvergleiche](Vergleich.html) · [Entscheidungen](Entscheidungen.md) · [Gestaltung](CREATIVE_DIRECTION.md) · [Releasevertrag](RELEASE-0.9.1.md)

## Herkunft und Sicherung

Der aktive Checkout auf development begann bei d9430314edfb2a78be445d232856a805d5705a7d211a762cc95fa56662a582a6. Das Bundle wurde in eine separate Arbeitskopie geklont und mit Git fsck geprüft. Alle sechs R03-Dateihashes und die 307 Einträge des R02-Manifests wurden geprüft. Der Patch lässt sich auf die gesicherte Basis anwenden. Die bisherige Generation bleibt separat erhalten.

- Quellstand 0a3090245aeaae31f9dc260b729c11989aa6a07468ecc82a6865eff89d8dae5f
- Dokumentation 2ebc80ef64a14e99c665155278bc50faca121edee522da50ebbed3f5f44bc9c1
- Generation 06bea0ad4b1964da7862fc63fb0b765f38708979dc27e685e6cf51ebf7472ae0
- Testvertrag d575349ff11290975f4114bd8fb5fc855c8c92c83d90f7c8aa17504db514ccb7
- Synthetischer Lauf 574d3d79-4c8d-473c-905a-f62579ab53a6
- Chromium-E-Lauf be5c2984608d47d2bc85e58cc58e535b

Stand.json enthält die Laufzeitversionen und Skripthashes. Der letzte Commit betrifft nur die Dokumentation. Der Arbeitsbaum war sauber. Keine Veröffentlichung, keine Rechte- oder Lizenzänderung.

## Statische Ausgabe

Der reguläre Einstieg npm run release -- --synthetic führt die fest gebundene Testprojektion über scripts/release_e.py und scripts/synthetic10.py. Der Test prüft 52 Eingänge und 366 Einzelverwendungen vor dem Bau. Zwei unabhängige Astro-Builds durchlaufen dieselbe E-Komposition wie die Vorschau. Die Ausgabe muss 27 Dateien und 296 Verweise exakt treffen. Das Manifest liegt neben dem statischen Baum.

Die 18 HTML-Dokumente sind einzeln aufrufbar. Die Prüfung umfasst 162 HTTP-Browserfälle mit und ohne JavaScript, 453 Manipulationsfälle und acht abgewiesene Quittungsänderungen. Ein zusätzlicher Direktabruf prüfte jede index.html, sechs 404-Antworten und einen 206-Videoausschnitt. Der separate Vergleich unter einem gewöhnlichen lokalen HTTP-Server bestätigte Titel, DOM, Styles und 36 pixelgleiche Chromium-Aufnahmen. Er verwendet dieselben synthetischen Inhalte in beiden Durchläufen. QA/views3.log enthält die PNG-Hashes. Der erste Bildvergleich lief vor Abschluss des Renderns auseinander. Der erfolgreiche Lauf wartete auf Schriftbereitschaft, Bilddekodierung und zwei Animationsframes.

Die separate Installation per npm ci --offline erzeugte identische Dateihashes. Der erste Aufruf ohne Inhaltsordner in dieser Kopie endete mit Exit 1. Mit SHAYE_CONTENT_DIR=fixture/content ergibt sich die erwartete Sperre mit Exit 2. Der eigentliche Projektaufruf npm run release sperrt ebenfalls mit Exit 2. Der Adapter akzeptiert ausschließlich das Testprofil. Die Anbindung eines autorisierten realen Snapshots und die gesonderte Freigabe bleiben für den späteren Betrieb erforderlich. Die Fixture nutzt portfolio.invalid und Disallow: /. Die private Vorschau nutzt preview.invalid und noindex. Origin, Canonical, OG, Sitemap, robots, Redirects, Fehlerseiten, MIME, Range, Cache und Sicherheitsheader am tatsächlichen Host stehen aus.

## Referenzen

Das mitgelieferte Skript reproduzierte in R02 die Annahme eines fehlenden lokalen Ziels und einer doppelten ID. Der gemeinsame Prüfer in variants/references.py kontrolliert jetzt alle endgültigen HTML-Dokumente. Die Regression akzeptiert den gültigen kodierten Sprung und verweigert fehlende lokale, seitenübergreifende, kodierte und absolute Ziele sowie doppelte IDs, interne Verweise und zusätzliche Schriftdateien. Ein erster Test erwartete für den internen Link eine andere Fehlerbezeichnung. Der alte Export scheiterte nach Änderung des Fallbacks korrekt am neuen Pin.

Die fünf Galeriefälle liefen erneut. Alle 109 privaten Projektziele waren in zwölf Projekten mit und ohne JavaScript erreichbar. 60 wiederholte Tafeln bleiben über Aliase erreichbar. 49 Zusatztafeln bleiben in den Galerien. Die private E-Vorschau lieferte 51 HTML-Seiten, 610 Ressourcen und sieben geprüfte Video-Range-Antworten.

## Schrift und Ladeverhalten

Die drei Rift-Dateien stimmen mit dem Fontregister überein. 108 Browserproben mit sieben Texten decken Standardwerte, Extremkombinationen und repräsentative E-Rollen ab. Die Schriftdateien definieren fi, fl, ffi und ffl über GSUB. Die Browserbreiten ändern sich beim Abschalten der Ligaturen. Bei maximalen Kombinationen überlagern sich dagegen sichtbare Buchstaben und Zeilen. Der Tester kennzeichnet diese Möglichkeiten als experimentell. Tastatur und Touch setzen die Ausgangswerte zurück. Die Proben sind keine pauschale Garantie für beliebige Textfolgen.

Die Wortmarke nutzt einen lokalen Arial-Fallback mit size-adjust 92.7 %. Der erste Versuch wurde durch die CSS-Kurzschreibweise überschrieben. Die korrigierte Fassung bindet den Fallback über --rift-word ein. Bei 100 ms Latenz und 500000 Byte/s blieb die gemessene Breite in beiden Themes bei 324 px mobil und 1195 px am Desktop. Zuvor wechselte sie von 349 auf 324 px beziehungsweise von 1289 auf 1195 px. Chromium-CLS sank in den langsamen Läufen von 0.00223 auf 0 und von 0.0166 auf 0.00044. Das sind Einzelmessungen in der lokalen Umgebung.

16 Vorher- und 16 Nachherläufe enthalten Kaltstart, erneuten Aufruf, langsame und ausgefallene Fonts. Der private Film enthält 397 Frames bei 25 fps. 108 zusätzliche Einzelmessungen haben bis zu 1.081 s Abstand. Der erste Aufnahmelauf scheiterte vor dem ersten darstellbaren Frame. Der Wiederholungslauf wartet auf das erste Element. Lesbarer Text und stabile Flächen bleiben das Ziel. Die Ersatzschrift ist im Fehlerfall weiterhin sichtbar.

## Regression und Grenzen

npm run check, npm run build und npm test bestanden. Die Basissuite ergab 234 Browserfälle und 65 Funktionsprüfungen. Die E-Prüfung umfasst 213 bytegebundene Chromium-Fälle und zusätzlich je 312 Ansichten in Chromium, Firefox und WebKit. Diese Abdeckung überlappt. Der NoJS-Lauf prüfte 51 Routen. Zwölf Interaktionskontexte deckten Menü, Slider, Dialog, Galerie und Tester ab. Drei gezielt ausgelöste Fehler lieferten jeweils Exit 1. Der WebKit-Nachweis zeigt bei 1920 px eine Differenz von 1/64 CSS-Pixel bei den Fototeasern. Die gerundeten Kanten stimmen überein.

Die persönlichen Entscheidungen betreffen A03, A05, A07 und A10. F03 bleibt durch die Profilquelle begrenzt. A06, F01 und N06 behalten die beschriebenen Schrift- und Ladegrenzen. A08 bleibt wegen der fehlenden realen Freigaben offen. Die Tests ersetzen keine Prüfung auf echten Geräten, mit Screenreadern oder am Produktionshost.
