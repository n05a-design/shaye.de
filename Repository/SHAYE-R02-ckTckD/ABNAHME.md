# SHAYE 0.9.0 · Owner Design Audit R02

**Entwicklung lokal konsolidiert · Veröffentlichung HOLD**

Am 29.12.2026 wurden alle 21 persönlichen Anforderungen und acht Zusatzbefunde einzeln geprüft. Die [Einzelabnahme](OWNER_DESIGN_AUDIT_STATUS.csv) enthält die Originalkriterien, den vorherigen Reviewstatus, Codeorte, Befehle und Nachweise. 20 PASS und 9 PARTIAL beziehen sich auf die dokumentierten Tests. Die persönliche Abnahme steht aus.

[Vergleich](Vergleich.html) · [Creative Direction](CREATIVE_DIRECTION.md) · [Eigentümerentscheidungen](OWNER_DECISIONS.md) · [Header-Matrix](HEADER_MATRIX.csv)

## Ausgang und Sicherung

Der aktive Checkout auf development begann bei 915eedf5a5dbf510efc63e8745d68c766b0dcd638b5c7b7603d14a04ea50e013. Der andere lokale Foundation-Checkout stand auf 0121b87. Die Eingangsarchive wurden anhand ihrer Prüfsummen kontrolliert. Der private Git-Bestand wurde als Bundle gesichert und in einem separaten Checkout mit Git fsck geprüft. Die vorherige E-Generation und Referenzbilder bleiben lokal. Der vollständige Originalvergleich liegt ausschließlich im lokalen Prüfverzeichnis. Stand.json enthält die Prüfsummen. Kein Push oder Deployment.

- Getesteter Quellstand 57cf5754a09518ceb7b3dc206140ff64e26669a8b9f837793471c4ca1ecac549
- HEAD einschließlich Dokumentation d9430314edfb2a78be445d232856a805d5705a7d211a762cc95fa56662a582a6
- SHA-256 der privaten Generation bda099c546857ba5e7fa2e4ea2f9a4d5cfe82dbd7eaba5eddd33ad2f1f9364ad
- SHA-256 des synthetischen Vertrags 8b21db2be4247bebc565b347bbfc6eac98346d8488bbddc8b05857e2eff10e7b

Die Browserquittungen beziehen sich auf den Quellstand. Der Folgecommit verändert ausschließlich Dokumentation. npm run check und npm test liefen am finalen HEAD erneut erfolgreich. Der Arbeitsbaum war sauber.

## Galerie und Projektstruktur

Der geprüfte ODA-01-Patch verlor bei voller Überdeckung #strategie und #tafel-1, bei teilweiser Überdeckung #tafel-1. Ohne Ziel entstand ein TypeError. Review/QA/repro.log enthält die Reproduktion. Die neue Zuordnung verwendet die Asset-ID des gemeinsamen Quellbilds über verschiedene Derivate hinweg. Anker der wegfallenden Tafeln stehen am erhaltenen Motiv. Ein vorhandener Modulname bleibt erhalten. Bei leerem Bestand bleibt ein Sprungziel ohne leere Galerie.

Die Prüfung der zwölf Projektseiten ergab 60 entfallende Wiederholungen und 49 zusätzliche Tafeln. Die Galerie entfällt bei Oase, Frontend Magazin und Kinderbuch vollständig. Alle 109 Ziele sind im DOM, als Querverweis und beim Direktaufruf mit und ohne JavaScript erreichbar. Text und Bildreihenfolge wurden gegen die Ausgangsdokumente geprüft. Sieben Journalartikel behalten ihre Titel und Absatztexte.

## Statische Auslieferung

Die ausgewählte E-Gestaltung wird nach dem Astro-Build mit derselben Komposition wie in der Vorschau angewendet. Der Prüfvertrag verlangt E an jedem HTML-Dokument und prüft feste Hashes und alle Verweise. Ein gewöhnlicher HTTP-Server lieferte die 18 Seiten direkt aus. Der Browsertest prüfte 27 Dateien und 296 Verweise. Die private E-Vorschau lieferte 51 HTML-Seiten und 610 Ressourcen mit geprüften Hashes sowie sieben geprüfte Video-Range-Antworten. Der Vergleich mit einem separat komponierten E-Build derselben synthetischen Inhalte ergab identische Titel, Styles, DOM und 36 identische PNG-Aufnahmen. Die Vorschau im Ordner Export nutzt verkleinerte JPEGs. Review/QA/release-views.log enthält die ursprünglichen PNG-Hashes.

Die zwei freigegebenen Testmotive verweisen auf eine Serie und einen Case. Der private Slider behält Streetart, Architektur, Landschaft und Oase. Private Einträge verschwinden aus der synthetischen Nutzungsbilanz und dem Snapshot. Ein zusätzlicher Test mit 17 Routen und ohne freigegebene Motive ergab den reinen Textauftakt. Fehlende Ziele, geänderte Bytes, fehlende Bild- oder Schriftfreigaben und interne Pfade wurden abgewiesen. Lab und System bleiben intern. Die tatsächliche Veröffentlichung bleibt mit Exit 2 gesperrt. Keine Rechte wurden erteilt. scripts/release.mjs ist ein Sperrprüfer. Der reale Export erfordert eine gesondert autorisierte Anbindung an die geprüfte E-Stufe.

## Historische Fehler und Vertragswechsel

Review/QA/negative09-original.log und Review/QA/synthetic10-original.log enthalten die Originalfehler mit ersetzten lokalen Pfaden. Die fünf HTML-Dokumente des Transportprofils sowie CSS und JS hatten nach Änderungen an Komponenten und Client andere Hashes beziehungsweise Dateinamen. Die geänderten Eingänge und sieben Ausgabedateien wurden nach zwei identischen Neubauten neu gebunden. Der frische Lauf prüfte 15 Browserfälle, 26 negative Fälle, 86 Verweise und elf zusätzliche Ablehnungen.

Die frühere R10-Routenliste verlangte zusätzlich Lab und dessen Detailseite. Der neue Vertrag umfasst 18 Routen, 52 Eingänge und 366 Nutzungen. Die frühere Quittung bleibt historisch. Der neue Lauf bestand 162 HTTP-Fälle und 453 Manipulationsversuche. Acht nachträgliche Quittungsmanipulationen wurden abgewiesen. Die Kopie der Fixture wurde außerhalb des Repositories mit vorhandenen Abhängigkeiten geprüft. Der erste Kopierversuch per git ls-files erfasste den ignorierten Fixture-Ordner nicht. Die geprüfte Kopie enthält ihn vollständig. Der erste private Slider-Test scheiterte am fehlenden Software-Nachweis. Die isolierte 17-Routen-Prüfung lässt dieses Projekt aus. Der separate 18-Routen-Test verwendet synthetische Nachweise.

## Browser und Gestaltung

- Chromium 161.0.8219.4, Firefox 162.0.1, WebKit 27.2. Je 639 Studienfälle, darunter 213 für E. Zusätzlich je 312 E-Ansichten aus 13 Seiten, sechs Breiten, zwei Themes und zwei Bewegungseinstellungen.
- Die eigenständige Basissuite meldete 234 Browserfälle und 65 Funktionsprüfungen. Der NoJS-Lauf prüfte 51 Routen. Tastatur, Fokus, Textvergrößerung und echter Chromium-Browserzoom bei 200 % wurden separat geprüft. Touch wurde in Chromium emuliert.
- Zwölf Interaktionskontexte mit sichtbarem Index, Slider, Dialog, Galerie und Tester. Keine axe-Verstöße oder Seitenfehler in diesen Zuständen. Die drei erzwungenen Fehler führten jeweils zu Exit 1. Videowiedergabe per Klick mit Testhandler, Pause und Seek über die Medien-API. Die native Bedienoberfläche auf realen Geräten bleibt zu prüfen.
- Der strikte WebKit-Lauf scheiterte bei 1920 px an einer Differenz von 0.015625 CSS-Pixel zwischen den Fototeasern. Der Nachtest protokolliert die Differenz und prüft die gerundeten oberen und unteren Bildkanten. Diese stimmen überein. Das Layout blieb unverändert. Review/QA/probe.log und Review/QA/webkit-pixels.log dokumentieren beide Läufe.
- 36 Motive in vier Darstellungen, 204 Header-Zustände und 48 zusätzliche Interaktionsbilder. Die lokale Vergleichsseite enthält die 17 Originalreferenzen mit PA2, ODA-01 und R02. Das portable Paket enthält ODA-01 und R02 als Bildpaare in zwei Ansichten. Die Originaldateien bleiben lokal.

## Offene Grenzen

A03, A05, A07 und A10 betreffen Kurzname, Header, Versalien und Motivwahl. Die Vorschläge stehen in OWNER_DECISIONS.md. A08 bleibt wegen der fehlenden realen Freigaben offen. A06 enthält zehn geprüfte Dateien und 140 Rasterproben. Bei Rift treten bei extremen Achsenkombinationen noch Schnittflächen auf. Die Maskenprobe bei 100 px nutzt die tatsächlich vorhandenen Zeichen und einen Schwellenwert von 100. Sie liefert keine universelle typografische Untergrenze.

F01 und N06 betreffen die Ladephase. Der Film zeigt bei 100 ms Latenz und 500000 Byte/s zuerst die Wortmarke, danach das Bild. Auf dem gelben Manifest ist kurz eine Ersatzschrift sichtbar. Akzeptabel sind lesbarer Text, stabile Flächen und ein nachvollziehbarer Bildaufbau. Der Schriftwechsel bleibt zur Sichtung offen. 386 Videoframes bei 25 fps und 108 Einzelmessungen mit maximal 0.626 s Abstand belegen diesen Lauf.

F03 bleibt durch die Profilquelle von 800 × 400 px begrenzt. Die vollständige Ansicht nutzt contain. Bei DPR 2 ist die Breite auf 400 CSS-Pixel begrenzt. Eine größere Vorlage des identischen Motivs wurde nicht gefunden. Keine künstliche Hochskalierung.

**Freigabegrenzen** bleiben persönliche Sichtung, Einzelrechte, reale Safari- und Windows-Geräte, Hosting und Prüfung der später tatsächlich freigegebenen Ausgabe.
