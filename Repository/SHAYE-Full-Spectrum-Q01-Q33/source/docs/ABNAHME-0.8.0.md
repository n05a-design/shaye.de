# 0.8.0 · Technischer Abnahmebericht

**Lokale Qualifikation mit offenen Grenzen. HOLD.** Keine produktive Auslieferung. 61 bisherige Befunde wurden mit der R08-Matrix nach ID und Status abgeglichen. Der Abgleich ist keine erneute Einzelabnahme. Mit sieben Folgepositionen ergeben sich 53 PASS, 11 PARTIAL und 4 DEFERRED. I63 benennt die gemeinsame Nacharbeit an R09, D32 und E36. I64/I67 bewerten die lokale Vorbereitung.

## M0 und M1

development 1934359, SHA-256. Separater Bundle-Klon mit fsck und Rücklesen des Studio-Archivs per Dateivergleich. Die 21 fehlenden R05-Pfade bleiben lokal ungeklärt und unverändert. Glide entwicklung beim ersten Arbeitsschnitt zweimal lesend geprüft. Qualifizierter Pin 72bd35ac8e7b81dc9c6d91a443b3b4cf7b314d86, System 1.141.39, Shell 0.24.1, Bento 0.12.0. Lokaler Blobvergleich und Register jeweils 17, vier Skillpaare bytegleich. Beim Wiederanlauf waren nur Versionsangaben der erfassten Regeln geändert. Abgleich mit 7bf1f17d und Begründung in GATES-0.8.0.md. Kein Runtime-Test von Glide.

Alle 13 R08-Prüfsummen und 352 Prüfsummen im Originalreview 0.7.0 bestätigt. Der alte Zähler akzeptierte acht manipulierte Protokollkopien. Kandidat und integrierte Rohdatenprüfung wiesen alle acht zurück. Zusätzlich neun Fehlerfälle am aktuellen Gate unter -O. Der unveränderte Fallvertrag stammt aus R08. Rohdatenprüfung und Zähler bleiben kombiniert. review/receipt08.json bindet den Lauf an App-Commit, Runner-Snapshot, Eingaben, Katalogdigest, Toolchain, Build und Protokolle. SHA-256 ist hier eine Integritätsprüfung, keine unabhängige Signatur. Frühere R05-Ausgangsdaten, merge-before, focus07-before und perf-0.6.1 bleiben historische Belege. Die aktuelle Wiederholung steht u. a. in r05-final, merge07, focus07 und lab-before/after.

## M2 und M3

[Infrastruktur und Betriebsgrenzen](INFRA-0.8.0.md). 13 Dateien, 86 Kanten, zwei identische Astro-Builds, 15 Browser-/Routenkombinationen und 26 abgewiesene Manipulationen oder Betriebsausfälle. 11 separate URL-Negativfälle. 53 KEEP, 42 mögliche 301, 73 mögliche 410, 42 EXTERNAL, 53 PROTECTED. Keine Aktivierung. Alter Kontrollgraph zusätzlich mit 18 Negativfällen. Die synthetische Projektion umfasst ausschließlich den festen Testumfang. Allgemeine Astro-Bundles und reale Veröffentlichungsrechte bleiben offen.

## M4 · Vergleich und Geräte

Private Builds vor und nach der Galeriekorrektur. Methode siehe QUALITY-0.7.0.md. Messung mit Chromium 161, 1440 × 900 und 390 × 844. Unveränderte Grenzen aus lab_compare07.py vor der neuen Messung. 60 übernommene Vorherläufe aus d1b744c und 60 neue Messungen aus ac32987, alle 20 Nachher-Medianprofile im Budget. Verteilungen mit drei Werten, interpoliertem p75 und Maximum in quality08.json. Kleine Stichprobe, keine Feldmessung.

| Kaltprofil | Transfer vorher → nachher | LCP ms vorher → nachher | CLS nachher |
|---|---:|---:|---:|
| Work Desktop | 374008 → 374008 B | 104 → 120 | 0,006 |
| Architektur Desktop | 601862 → 602097 B | 108 → 116 | 0,006 |
| Digitale Skulptur mobil | 286460 → 286695 B | 372 → 356 | 0,001 |

Der ältere Desktop-Anstieg um 109396 B bleibt bestehen. Bei rund 742 CSS-Pixeln lädt das erste Work-Bild 960 bzw. 1800 Pixel mit 27656 bzw. 51524 B. Sichtvergleich der Oase-Schrift zeigt bei DPR 2 glattere Kanten. Kein pauschales Herunterskalieren. Auf Architektur verschob sich die Galerie in der DPR-1-Probe von y 461 auf 540 beim Einblenden der Modi. DPR 2 reproduzierte diesen großen Sprung in der Einzelprobe nicht. Das Bild liefert 834 Pixel für 1296 CSS-Pixel. Die Bildquelle bleibt ein offener Qualitätspunkt. Bei Rift stieg der Desktop-CLS von 0,009 auf 0,055, weiterhin im Budget. Die kleine Stichprobe erlaubt keine sichere Ursachenzuordnung.

**Korrektur I65.** Die Schaltflächen wurden erst vom Client eingeblendet. Die vorhandene Flex-Zeile reserviert jetzt ihre eigene Höhe bei aktiviertem Scripting. Vorher lagen die Sprünge bei 139,2 / 89,6 / 78,5 CSS-Pixeln für 320 / 768 / 1440 Pixel. Nachher 0 in allen neun Browser-/Breitenpaaren. Desktop-CLS Architektur 0,068 → 0,006. Die sechs Screenshots unter screens/gallery-* zeigen die Phasen. Fertige und skriptfreie Ansicht jeweils bytegleich vor und nach der Änderung. Die zusätzliche Regel kostet 235 B auf betroffenen HTML-Seiten. Bei aktivierten, aber nicht geladenen Skripten bleibt der reservierte Raum leer.

Safari 27.3.1 BLOCKED. SafariDriver verweigerte die Sitzung wegen deaktivierter Fernsteuerung. Keine Systemeinstellung geändert. Windows, echte mobile Geräte, VoiceOver und NVDA NOT_RUN. WebKit ist ein eigener Test. Vor Abnahme die Schritte in QUALITY-0.7.0.md mit Browser-, System- und Geräteversion dokumentieren. Besonders Editorfehler ansagen lassen, Fokus am Listenende und nach Dialogschluss prüfen. Keine vollständige WCAG- oder Feldabnahme.

## M5 und M6

Lokaler macOS-Git-Klon qualifiziert. GitHub-Ziel, Windows-Git und gehostete CI NOT_RUN. Für das entpackte synthetische Paket gilt scripts/ci08.py. Der private Stand enthält 51 Routen und 661 bytegleiche Dateien in zwei Builds. Astro-Check 0 Fehler, Warnungen und Hinweise. 51 NoJS, 234 Browserkonfigurationen davon 48 mit axe, 65 Funktionen, 1008 visuelle Fälle, 63 Studien, 54 Theme-/Fokusprüfungen, 30 gezielte Fälle und zweimal 36 R06-Fälle. 39 Studio-Prüfungen, 14 R05, zehn Merge-Fälle, vier Unterbrechungen. Design- und Governance-Tests, Medien, Referenzen, Schema, Datenschutz und Releasegrenzen geprüft. npm audit meldete keine Schwachstellen. Build-Scan ohne Gitleaks-Treffer. Release Exit 2.

Commitfolge ab 1934359 mit 5f665e0 Evidenz, d1b744c Version, bec6bd8 Projektion, cfe4f9b Simulation, ded6d90 Laufbindung, 3729153 Export und e6af7e8 Governance. Fortsetzung mit d1815e4 CSV, ac32987 Galerie und 18a72d9 Laufprüfung. Finalen Stand separat per git log --oneline 1934359..HEAD und ZIP-Prüfsumme nachvollziehen. Siehe GATES-0.8.0.md und OWNER-0.8.0.md.

## Soll-Ist-Abgleich R08 und Fortsetzung

| Arbeit | Status | Nachweis und Grenze |
|---|---|---|
| M0 · Ausgangslage und Governance | PASS | Wiederherstellung, 17 Quellen und 17 Transfers, vier Skillpaare, 13 Paketprüfsummen. Glide-Folgeabgleich in GATES |
| M1 · I62 | PASS | Kanonisches Gate ruft die Rohprüfung auf. Gültiges Original und acht manipulierte Kopien über den tatsächlichen Einstieg mit -BO. Weitere neun Negative im Test negative08. Quittung im Export und in der Fixture-CI |
| M2 · I63 | PARTIAL | Fünf synthetische Routen PASS. 15 Laufzeitfälle mit HTTP-Herkunft und Chunkmanifest. R09, D32, E36 für reale Distribution weiter PARTIAL |
| M3 · I64 und I67 lokal | PASS | 26 abgewiesene Fälle einschließlich Teilübertragung, Abbruch, falscher Wurzel, Link und abweichender Bytes. 11 URL-Fehlerfälle. Unbekannte Dateien im verwalteten Baum blockiert, fremde Nachbarpfade erhalten |
| M3 · echte Server | NOT_RUN | Keine Freigabe. Hostfähigkeiten UNKNOWN. Keine produktiven Regeln |
| M4 · I65 und I66 | PASS | Galerievergleich und Messgrenzen oben. Footer aus package.json, synthetisches HTML ohne private Kennzeichnung |
| M4 · I68 native Geräte | PARTIAL | Desktopbrowser und Fokusmatrix lokal. Safari BLOCKED. Windows, echte mobile Geräte und Screenreader NOT_RUN |
| M5 · I68 Git und CI | PARTIAL | Lokaler SHA-256-Klon und lokale synthetische Pipeline. Kein Nachweis der Kompatibilität mit GitHub, Windows oder gehosteter CI |
| M6 · lokaler Prüfumfang | PASS | Ergebnisdaten und Prüfsummen im Archiv. Nachlauf der frischen Extraktion samt Commit und endgültiger ZIP-Prüfsumme im separaten Abschlussprotokoll |
| Persönliche Freigaben | DEFERRED | OWNER-0.8.0.md. Kein belegter Produktionsentscheid |

Die ältere Extraktion hatte COMPLETE erreicht. Beim ersten Export hatte die Datenschutzbereinigung einen historischen Store-Webpfad mit einem privaten Dateipfad verwechselt. Die eng begrenzte Korrektur erhält nur das geprüfte URL-Paar. Vor der Galerieänderung stimmten alle exportierten Entwicklungsquellen mit dem Arbeitsbaum überein. Das frühere Archiv und seine Messungen sind separat gesichert.

Die erneute Qualifikation verwendet den Vorlauf C8758CF5-A803-4492-9366-C9D52B726F41 für die ursprüngliche Laborreihe und den unveränderten Kontrollgraphen. Der kontrollierte Vorherzustand der Galerie wurde beim Wiederanlauf am unveränderten Build gemessen. Der aktuelle Lauf 27C01C25-43B6-420E-B749-CEFDC6BCBD9A verwendet ac32987 für die Anwendung. Die Korrektur betrifft die Rendering-Geometrie der gemeinsamen Galerie. Deshalb wurden privater Build und Browser, Studio-Vorschau, Messung, synthetische Ausgaben und frischer Pakettest erneut angesetzt.

### Manuelle Abnahmeschritte

1. Safari und VoiceOver am Mac, Edge oder Firefox mit NVDA unter Windows sowie iOS und Android jeweils mit Geräte-, OS- und Browserversion protokollieren. Kein Ergebnis aus einer anderen Engine übernehmen.
2. Galerie in beiden Themes mit und ohne JavaScript öffnen. Bildbeginn beim Laden, bei 200 % Browserzoom und separat vergrößertem Text vergleichen. Bei schmaler und niedriger Ansicht alle Modusschalter bis zur letzten Zeile vorwärts und rückwärts fokussieren.
3. Bild öffnen, vor und zurück wechseln, Escape drücken. Fokus muss zum Bild zurückkehren. Mit Screenreader prüfen, dass die vorübergehend unsichtbare Bedienleiste nicht vorzeitig angesagt wird.
4. Im isolierten Studio einen Feldfehler provozieren, Meldung, Zuordnung und Tastaturkorrektur kontrollieren. Danach Versionskonflikt in zwei Tabs und getrennte Vorschau nach QUALITY-0.7.0.md prüfen. Fehler und ausgelassene Fälle je Gerät festhalten.

## Bestandsschutz

Alle 56 vor Beginn gesicherten lokalen Studio-Verzeichnisse, darunter Testkopien, wurden nach den neuen Studio-Läufen gegen das separat entpackte Archiv verglichen. Keine Abweichung. Neue Testgenerationen liegen separat. Im versionierten content-Verzeichnis gegenüber 1934359 ist nur die Versionsangabe der publication.json geändert. Die drei Freigabelisten bleiben leer. Keine Wiederherstellung im historischen Repository und keine Zugriffe auf geschützte Anwendungen.
