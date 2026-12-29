# SHAYE 0.9.2 · Real Static Distribution

**Private statische Website qualifiziert · Veröffentlichung HOLD.** Die [Einzelabnahme](Einzelabnahme.csv) führt 20 PASS und neun PARTIAL. Die [Phasenmatrix](V0.9.2-Status.csv) führt die 22 Abschnitte des neuen Auftrags. Die persönliche Sichtung, Rechte und der konkrete Produktionshost bleiben offen.

[Wartung](SHAYE_BEDIENUNG_UND_WARTUNG.md) · [Hosting](DEPLOYMENT.md) · [Vertrag](RELEASE-0.9.2.md) · [Entscheidungen](Entscheidungen.md) · [Freigaben](Freigaben.md)

## Ausgang und Wiederherstellung

Der dauerhafte Checkout stand auf 0121b87. Der getrennte Mac-Stand 2ebc80e war dessen direkter Nachfolger. Beide Git-Bundles wurden geprüft. Die vollständige lokale Sicherung enthielt 132327 Dateieinträge und Verweise. Beim Vergleich wich allein der binäre Git-Index ab. Die daraus gelesenen versionierten Einträge waren identisch. Git fsck und der separate Mac-Klon bestätigten beide Ausgangsstände. Die lokale Übernahme erfolgte per Fast-forward. Der öffentliche main entsprach dem angegebenen SHA-256-Commit mit 15381 Dateien und 802 eindeutigen Blobs. Die historischen Detailzahlen stammen aus der unabhängigen Prüfung. Keine Änderung der öffentlichen Ablage.

- Getesteter Quellstand 5c8159a9ac428eec1f46500de64234d18138239c08ddaea540c34a36ff25e247
- Dokumentation 9dd115639610b47ff01230778f122ed6728310b0e01b01018df259bb229645dc
- E-Generation 0e91c873aa1ffbc70e18fab65a5e3cadaba248db3171226bf90362c91949a22c
- Privates Manifest eb75b8bb67e45d54eaa4e6b5e402a0785ad007b0f1086e551411c85daf97604a
- Synthetischer Vertrag 5806e4e3fd1d2c5d58ef812befcc74275dd409aab717762fbeb16ebdd6fe38ca

Die vollständigen Runner-Hashes, Versionen und Lauf-IDs stehen in Stand.json. Die Quellen der separaten Fixture sind im Review enthalten. Die privaten Rohregister, Originaldateien und realen Schriften bleiben außerhalb des Reviews.

## Reale Ausgabe und Freigabe

npm run release -- --private-static selektiert die reale private Basis aus dem validierten Katalog. Die Asset-Prüfung bindet alle 606 Derivate. Der gemeinsame E-Renderer verarbeitet zwei isolierte Builds. Der endgültige Dateisatz enthält 44 eigenständige Seiten, eine Fehlerseite, 589 WebP-Bilder, sieben Videos, zehn Webfonts, CSS, JS, Sitemap und robots.txt. 655 Dateien und 1549 Graphverweise. Die private Ausgabe behält die vier Hero-Motive, zwölf Case Studies, fünf Fotoserien, sieben Journalbeiträge, vier Schriftfamilien und vier Softwareprojekte. Sieben geschützte Downloadarchive bleiben ausgeschlossen.

Eine neue Installation mit npm ci --offline --ignore-scripts reproduzierte alle 655 Dateihashes. Der synthetische Export reproduzierte 27 Dateien. Beide Manifeste stimmen mit ihren Gegenläufen überein. Das Produktionskommando sperrt mit Exit 2. Der lokale Snapshot ist ausdrücklich PRIVATE_STATIC und HOLD. Die öffentliche Ausführung benötigt weiterhin einen autorisierten, rechtegeprüften Snapshot und einen separaten Freigabeschritt.

## Unabhängiger Betrieb

Die isolierte Kopie enthielt ausschließlich die 655 Webdateien. Apache 2.4.67 lief lokal mit eigenem Webroot, DirectoryIndex und Fehlerseite. Der erste Anlauf erbte eine übergeordnete Serverregel und lieferte HTTP 500. Die lokale Testkonfiguration deaktivierte daraufhin externe Overrides. Der Test prüfte alle Dateihashes und MIME-Typen, 44 direkte Verzeichnisaufrufe, neun 404-Antworten, sieben 206-Ausschnitte sowie einen kodierten Pfad. Die Serverkonfiguration blieb außerhalb der Website.

Chromium, Firefox und WebKit absolvierten je 132 statische Browserfälle. Pro Engine wurden alle 44 Seiten bei 390 px mit reduzierter Bewegung, bei 1440 px mit normaler Bewegung und mobil ohne JavaScript aufgerufen. Die Prüfungen deckten native Navigation, Slider, Theme, Suche, Filter, Galerien, Lightbox, Schrifttester und Videowiedergabe ab. Die externen Netzaufrufe waren blockiert. WebKit nutzte interne Blob-Bilder derselben Origin. Die Prüfung erlaubte ausschließlich diese lokalen Bildobjekte. Bei deaktiviertem JavaScript blieben Inhalte und Bildlinks erreichbar.

Die 109 historischen Projektziele waren direkt mit und ohne JavaScript erreichbar. Fehlende, kodierte und doppelte Ziele sowie unerwartete Medien, private Pfade, Rechte- und Hashabweichungen wurden abgewiesen. Die private E-Vorschau umfasste 51 Seiten. Die 44 Portfoliodokumente stimmten nach Abgleich der dokumentierten Unterschiede in Hauptinhalt, Navigation und Styles überein. Bei 88 Paaren waren 83 Aufnahmen pixelgleich. Vier Unterschiede betrafen bekannte Auslassungen und einer den Fußbereich. Der Export entfernt interne Navigation, Lab-Suchergebnisse, Downloadlisten und private Hinweise. Der Titel der Startseite und die HOLD-Kennzeichnung unterscheiden sich.

## Gestaltung und Studio

Die reale Schriftprüfung erfasste zehn Schriftdateien und 1270 Rollenproben. Der Foundry-Titel hatte geerbte Rift-Werte für andere Schriften. Die korrigierte Ausgabe verwendet nur vorhandene Achsen innerhalb der dokumentierten Grenzen. Die vier geänderten Familienseiten wurden neu gebaut. Der Test bestätigt die Werte, keine universelle Kollisionsfreiheit. Die Extremkombinationen im Tester bleiben experimentell. Die Wortmarke blieb bei gedrosseltem Chromium-Netz in beiden Themes bei 324 und 1195 px stabil. Die Ersatzschrift ist im Fehlerfall sichtbar. Die Filmaufnahme umfasst 402 Frames bei 25 fps.

In einem frühen Firefox-Lauf ohne JavaScript wurde während der Schriftladung eine Überbreite gemessen. Die Wiederholungen nach dem Aufbau bestanden. Die gezielte Probe mit fehlender Schrift ergab auf der Frontend-Seite 390 px. Die WebKit-Fototeaser unterscheiden sich bei 1920 px um 1/64 CSS-Pixel. Die gerundeten Kanten stimmen überein. Die persönliche Sichtung und eine größere Profilvorlage bleiben offen.

npm run qa:studio meldete 39 Prüfeinträge. Die Editor-, Konflikt-, Backup-, Wiederherstellungs- und Vorschautests nutzten getrennte Testketten. Eine Fotoaufnahme mit 300 Testbildern und die separat geprüfte Studio-Übernahme bestanden. Die redaktionelle Hauptbasis blieb unverändert. Studio und Entwürfe sind keine Laufzeitbestandteile der statischen Website.

## Prüfgrenzen

npm run check, npm run build und npm test bestanden. Die Basissuite meldete 234 Browserfälle und 65 Funktionsprüfungen. Vor der gezielten Foundry-Korrektur liefen zusätzlich je 312 E-Ansichten in drei Engines. Danach wurden 213 bytegebundene E-Fälle in Chromium, die 396 statischen Browserfälle und die betroffenen Funktionsprüfungen wiederholt. Die Prüfbereiche überschneiden sich. Drei negative Kontrollen für Überlauf, fehlende Beschriftung und Seitenfehler lieferten Exit 1.

Die synthetische Pipeline bestand 162 HTTP-Browserfälle, 453 Manipulationsprüfungen und acht Quittungsmutationen. Der getrennte Fixture-Lauf bestätigte 36 pixelgleiche Vergleichsaufnahmen. Ein erster Versuch hatte das zweite Hero-Bild vor vollständiger Dekodierung angefordert. Der erfolgreiche Lauf wartete auf ein nachweislich geladenes Bild. Die gesonderte Auslieferung enthält ausschließlich synthetische Screenshots.

Die vollständigen Einzelrechte, die endgültige Origin, Hostregeln, HTTPS, Cache, echte Safari- und Windows-Geräte sowie Screenreader bleiben gesonderte Punkte. Der Produktionsstand wurde weder bereitgestellt noch freigegeben.
