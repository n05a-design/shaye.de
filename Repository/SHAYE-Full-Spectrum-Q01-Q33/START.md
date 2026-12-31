# SHAYE · Full-Spectrum Q01–Q33 · privat

**Design Freeze ACCEPTED. Veröffentlichung HOLD. Gesamtergebnis FAIL.** Es gibt keine Freigabe und keinen Upload. Dieses Paket enthält private Befunde, Quellcode, Screenshots und Pfade. Es ist kein Webroot.

## Prüfstand

Das vollständige Register liegt in checks/quality-register.json. Die sieben ergänzenden Befunde sind in PQ-Matrix.json den Prüfpunkten zugeordnet. 22 PASS, 9 PARTIAL, Q04 FAIL, Q28 BLOCKED. Der Exitcode 1 ist beabsichtigt, solange der Fehler besteht.

- Q04. npm audit ohne gemeldeten Befund. pip-audit meldet für Pillow 13.0.0 CVE-2026-137940. [GitHub Advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) nennt keine korrigierte Version. Im Python-Code wurde kein direkter ImageMath-Aufruf gefunden. Das lokale Werkzeug ist kein Bestandteil der statischen Website. Vor Freigabe neu bewerten, eine verfügbare Korrektur testen und Medienhashes erneut vergleichen.
- Q28. Der frische lokale SHA-256-Checkout mit rein synthetischen Testdateien wurde nach der Workflowkorrektur geprüft. Siehe evidence/ci-final.log und ci-final.exit. Der lokale Test verwendet uv und die vorhandene lokale Node-Version. Keine externe Actions-, CodeQL- oder Hostingausführung. Frühe CI-Proben scheiterten am fehlenden Fixture bzw. der fehlenden Git-Referenz im Export. Die erfolgreichen Prüfungen liefen mit Git-HEAD. Keine Aussage über die Kompatibilität der lokalen SHA-256-Historie mit einem externen Remote.
- Q03 bewertet Wartbarkeit nur teilweise. Q08 enthält lokale Laborwerte. Q12–14 lassen physische Geräte, native Browser und manuelle WCAG- sowie Screenreader-Prüfungen offen. Q20–21 betreffen lokale semantische Extraktion und Crawler-Regeln unter HOLD. Reale Indexierung, fremde Crawler und KI-Antworten wurden nicht überprüft. Q25 ist auf lokale HTTP- und Apache-Tests begrenzt. Q33 lässt den externen historischen GitHub-Bestand offen. Die Aussagen über dessen frühere Sichtbarkeit sind keine aktuelle Remote-Verifizierung.
- Der Auftrag wurde gegen die im Arbeitsbaum vorhandene Q01–Q33-Suite und die Ergänzung geprüft. Eine separate ursprüngliche Langfassung des Auftrags lag im geprüften Projekt nicht vor.

## Quellen, Referenz und Wiederaufbau

revision.json trennt den geprüften sauberen Produktcommit 69851eb von den anschließenden Änderungen an CI, synthetischen Testdaten und Dokumentation. source enthält den vollständigen Git-Export der Übergabe. Die Render-Eingaben wurden gegen den Produktbeleg verglichen. Die privaten Katalog- und Medienquellen bleiben lokal. Das Framework wird aus package-lock.json installiert.

baseline.json ist das Manifest aus dem geprüften Performance-Archiv mit Snapshot 435e7899. Der inzwischen vorhandene lokale Ordner meldete 9f937248. Für das Delta gilt das Archiv. Die Rekonstruktion aus 9094177 bestätigte alle 50 früheren Nicht-Mediendateien. history.json unter evidence bindet den Archivhash.

product enthält 45 HTML-Dateien, zwei CSS-Dateien, ein JS-Bundle, robots.txt und sitemap.xml. Gegenüber dem Archiv ändern sich 46 Dateien, die alte Kompositions-CSS entfällt. Vier unveränderte Textdateien liegen für einen vollständigen Neuaufbau bei. Die 606 unveränderten Produktmedien sind ausgelassen. Die fünf winzigen synthetischen CI-Medien unter source/fixture gehören nicht zur Website. Alle 9.324 Verwendungsbindungen stimmen überein.

Nach dem Entpacken mit Python ab 3.12 im Paketverzeichnis ausführen. verify.py prüft das Integritätsverzeichnis, die beiden Manifeste und die gelieferten Produktbytes. Für die Vollprüfung zusätzlich das bestehende Verzeichnis media und optional einen neuen privaten Zielpfad übergeben.

    python3 verify.py
    python3 verify.py --media /Pfad/site-private/media --dest /Neuer/Privater/Ordner

SHA256SUMS schützt vor unbeabsichtigter Änderung. Es ist keine Signatur. Der Wiederaufbau schreibt nur in einen neuen Ordner. Der Prüfer erteilt keine Freigabe.

## Messungen

596 Rohmessungen decken 45 Routen auf Desktop und Mobilgeräten mit kaltem und warmem Cache ab. 140 zusätzliche gedrosselte Messungen betreffen sieben Kernrouten. Die Rohdaten der ersten Matrix stammen aus einem vorab gebauten, byteidentischen Arbeitsstand. Dessen ursprüngliches Manifest liegt unter evidence/measured-manifest.json. Die Suite hat Snapshot, Inhalt und alle 656 Ausgabehashes mit den beiden abschließenden Builds verglichen. Die Git-Zuordnung für diese frühen Messungen ist nachträglich über die Byteidentität hergestellt. benchmark-index.json verknüpft die Berichte. Messungen auf dem lokalen Rechner können durch parallel laufende Prüfungen beeinflusst sein.

14 Lighthouse-Berichte liegen in checks/lighthouse. Der niedrigste Performancewert war 89 auf /type/ mobil. Der einzige mit null bewertete SEO-Test war is-crawlable, erwartbar unter HOLD. 90 axe-Läufe, drei Browser-Engines und 88 pixelgleiche Vergleiche der regulären Routen in zwei Themes am Desktop liegen vor. Die Vergleichsdatei führt die Bildhashes. Gezielte Screenshots und Messdaten liegen unter checks/regression-*. Die 276 routenbezogenen Tafel-IDs stimmen mit der Freeze-Referenz überein.

Die kurze Desktop-Messung der Suche endete nach 120 ms Wartezeit. Im Freeze war die Überschrift das LCP-Element, danach ein Bild. Die rekonstruierte Summe von 196.243 kodierten Bytes enthält zusätzlich drei WebP-Antworten sowie die externe CSS. Der historische Bericht bestätigt die Summe und Anzahl, aber keine individuelle Anfrageliste. Nach Netzwerkruhe wurden in beiden Fassungen Bilder erfasst. Über fünf kalte Läufe je Fassung bei 40 ms und 10 Mibit/s sank der LCP-Median von 400 auf 252 ms. Die kodierten Bytes sanken von 487.015 auf 485.682. Die Browserwerte für transferSize lagen bei 490.615 und 489.582. Deshalb blieb die Priorisierung sichtbar benötigter Bilder erhalten.

## Grenzen und Wiederholung

checks enthält die Abschlussprotokolle. prior enthält frühere Fehler einschließlich eines zu frühen Imports der noch laufenden mobilen Messung, des zunächst fehlenden Vorschauankers, eines instabilen Bildvergleichs und des veralteten synthetischen Zählvertrags. Diese früheren Läufe gelten nicht als bestanden. Die neue Messung wartet auf dekodierte sichtbare Bilder. Der synthetische Lauf prüft 162 Browserfälle und 460 Negativkontrollen. Die 24 Mutationen und die zusätzlichen PQ-Vertragstests sind getrennt ausgewiesen.

Die ausführbare Suite steht in source/scripts/qa_suite.py. Das Verzeichnis support dokumentiert zusätzliche lokale Einzelläufe mit den damaligen Umgebungsvariablen und Pfaden. Die Hauptprüfung benötigt die private Arbeitsumgebung, die DF-Referenz und lokal installierte Tools. Siehe source/docs/PERFORMANCE_VERTRAG.md. Für weitere Messungen einen neuen Ergebnisordner wählen. Keine privaten Daten an externe Analysedienste senden.
