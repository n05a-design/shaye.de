# SHAYE.DE – GitHub Soll-Ist-Audit / Ergänzung V1.1.1

Stand: 26.12.2026 | Bezug: Arbeitsvorbereitung V1.1.0 | Status: P0-Veröffentlichungsblocker; keine Produktions- oder Push-Freigabe.

## 1. Verbindlichkeit und Evidenz
Dieses Dokument ergänzt die Arbeitsvorbereitung V1.1.0. Es aktualisiert die dort noch unbestätigten GitHub- und Bestandsannahmen. Die strategischen Ziele, Bestandsschutzvorgaben und Abnahme-Gates bleiben bestehen. Die Ergebnisse beziehen sich auf den tatsächlich gelesenen GitHub-Commit `a6085fd2fbcb78f67c1773cbe56498b2719c0677619032ba1ae232fa3d34952a` (26.12.2026, 01:38:11 MEZ). Es wurden ausschließlich lesende Zugriffe durchgeführt. Keine Tests der Gültigkeit von Zugangsdaten und keine produktiven Änderungen.

Quellen: [Repository](https://github.com/n05a-design/shaye.de), [Commit](https://github.com/n05a-design/shaye.de/commit/a6085fd2fbcb78f67c1773cbe56498b2719c0677619032ba1ae232fa3d34952a), [Git-Dateibaum](https://api.github.com/repos/n05a-design/shaye.de/git/trees/a6085fd2fbcb78f67c1773cbe56498b2719c0677619032ba1ae232fa3d34952a?recursive=1).

## 2. P0 – Vor allen öffentlichen Aktivitäten
Das Repository ist öffentlich. Drei wp-config.php-Dateien enthalten nicht als Platzhalter erkennbare literale Datenbankpasswörter und Authentifizierungsschlüssel. Ob diese noch gültig sind, wurde nicht getestet. Drei Dateien liegen unter ssl/keys; bei der Stichprobe wurden keine üblichen PEM-Private-Key-Header festgestellt; Funktion unbekannt. Keine Werte in Berichten, Commits oder Chats wiedergeben.

Eigentümer: Repository zunächst privat stellen. Datenbankzugänge und Authentifizierungsschlüssel im Hosting prüfen und bei potenzieller Gültigkeit rotieren; SSL-Dateien klassifizieren und gegebenenfalls Schlüssel widerrufen/ersetzen. Alte Kopien/Forks können weiterhin existieren. Nicht bloß Dateien löschen: Git-Historie, ggf. Forks, PR-Referenzen, Caches und bereits veröffentlichte Artefakte berücksichtigen. Nach Sicherung und Freigabe bereinigte neue Historie oder abgestimmte Historienbereinigung durchführen. Keine eigenständigen Force-Pushs oder Remote-Mutationen durch den Agenten. Geheimnisse auch aus privater Audit-Ausgabe fernhalten; Befunde nur als Pfad/Kategorie und redigiert dokumentieren. Private Sicherung mit Zugriffsschutz, außerhalb Git und Webroot. Keine Tests gegen produktive Datenbanken.

Die geschützten Anwendungen listing-tool, job-profil und musik-scanner liegen im historischen Snapshot (85 Dateien). Sie bleiben technisch unverändert. Store, Misa/WordPress, Hosting-Verzeichnisse, SSL und weitere eigenständige Anwendungen zunächst ebenfalls isolieren und nicht als öffentliche Website migrieren. Ausschluss aus einem bereinigten Portfolio-Repo ist keine Löschung aus dem Hosting oder der privaten Sicherung.

## 3. Tatsächlicher Remote-Stand
- Public, default branch main, SHA-256-Objektformat anhand 64-stelliger IDs. MPL-2.0 als Repository-Lizenz erkannt; README vorhanden, .gitignore vorhanden. Kein Homepage-Link im Repository-Metadatum.
- 2 Commits, 1 Branch, keine Pull Requests, keine Actions-Runs, keine Releases; Branch laut API nicht geschützt. Keine Aussage über sämtliche administrativen Regeln.
- Root: .gitignore, README.md, LICENSE, 00_SHAYE_Projektgrundlage.md (V1.0.0), 2026-12-25/ (historischer Serverbestand). V1.1.0-Arbeitsvorbereitung, AGENTS.md, Astro-Konfiguration und CI-Workflows im geprüften Portfolio-Dateibaum nicht gefunden.
- README ist 105 Byte (Titel und Kurzbeschreibung). .gitignore schützt unter anderem .env und *.key, aber nicht die bereits getrackten Dateien, wp-config.php oder den gesamten SSL-Ordner.
- SHA-256 nicht ohne Not ändern. Lokale Git-/GUI-/CI-Kompatibilität qualifizieren. Keine SHA-1-Historie unkontrolliert importieren.

## 4. Quantitative Bestandsdaten
Git-Dateibaum nicht abgeschnitten; 35.704 Blobs/Dateipfade, 2.762 Verzeichnisse, 1.299.377.857 Byte kumuliert. 8.784 unterschiedliche Blob-IDs, 415.551.875 Byte eindeutiger Inhalt; 26.920 zusätzliche identische Dateipfade, 883.825.982 Byte rechnerische Redundanz. Git dedupliziert identische Blobs; dies sind keine Packfile-Größen oder garantierte Einsparungen.

Abgegrenzter Kandidatenbestand: alle Dateien unter 2026-12-25/ außer store, misa, wordpress, auktionshaus, listing-tool, job-profil, musik-scanner, ssl. 14.646 Pfade, 840.129.421 Byte; 562 unterschiedliche Blobs, 190.992.153 Byte; 14.084 zusätzliche Kopien, 649.137.268 Byte rechnerische Redundanz. Nicht mit endgültig freigegebenem Portfolio verwechseln; dev/mail und weitere Kandidaten noch zu klassifizieren.

| Datei/Familie | Anzahl im Kandidatenbestand | eindeutige Blobs |
|---|---:|---:|
| stylesheet.css | 58 | 37 |
| fonts.css | 58 | 3 |
| jquery-3.6.0.js | 58 | 1 |
| fullpage.js | 58 | 1 |
| f-ly.js | 58 | 1 |
| cursor.js | 1 | 1 |
| sw.js | 58 | 2 |
| manifest.webmanifest | 60 | 2 |
| offline.html | 58 | 4 |
| index.html | 58 | 52 |
| robots.txt | 22 | 2 |
| sitemap.xml | 3 | 2 |

Store: 16.039 Dateien / 326.473.371 Byte; Misa: 4.923 Dateien / 131.211.829 Byte. Nicht pauschal deduplizieren oder migrieren. 60 Dateien heißen `.htacces` (nicht `.htaccess`); tatsächliche Serverkonfiguration gesondert prüfen, nicht automatisch umbenennen/aktivieren.

## 5. Abgleich der vorigen Arbeit
Die 11 ursprünglichen Uploads (index.html, stylesheet.css, fonts.css, cursor.js, f-ly.js, fullpage.js, jquery-3.6.0.js, sw.js, manifest.webmanifest, robots.txt, sitemap.xml) und die Projektgrundlage V1.0.0 sind anhand lokal berechneter SHA-256-Git-Blob-Hashes exakt identisch mit den Root-Dateien des historischen Snapshots bzw. dem Root-Dokument. Bestehende Stichprobenmessungen wiederverwenden, sofern Hashes unverändert. Keine vollständige Wiederholung erforderlich.

Weitere gelesene HTML-Stichproben: Branding (22 IMG / 16 eindeutige src), Oase (17/11, ein iframe), Rift (15/9), Tierfotografie (22/16). Alle vier referenzieren jQuery und fullPage.js und registrieren einen Service Worker. Portfolio und Preset: beide Titel Portfolio, ein iframe, keine IMG-Elemente im Quelltext; PDF-Integration und beabsichtigte Varianten untersuchen, nicht als leeren Inhalt verwerfen. Fotografie-Ordner enthält nur drei Dateien, kein index.html; historische Galerieseiten unter architektur, landschaft, portrait, streetart, tierfotografie vorhanden. Zentrale Medienbereiche webp (401 Pfade), mp4 (12), webm (19), products (58) und css (27) inventarisieren; Referenzgraph und Rechteprüfung statt Kopieren.

Alle 58 f-ly.js-Kopien sind identisch; Index-28-Fehler im Quelltext bestätigt, tatsächliche Verwendung je Seite noch prüfen. cursor.js-Fehler weiterhin vorhanden. fullPage.js 3.1.2 Header GPLv3/kommerziell. Ein N05A Rift-Demo-Lizenztext von 2021 wurde gelesen: kommerzielle Nutzung nur mit zusätzlicher Lizenz, Vervielfältigung eingeschränkt. Keine pauschale MPL-Freigabe von Fonts, Medien oder Inhalten annehmen; bestehende Lizenztexte erhalten, Rechtsprüfung und Freigabe pro Kategorie. MPL-Lizenzstatus des Repos bestätigt, Umfang wirksamer Lizenzgewährungen und Rechte Dritter offen. Frühere wirksame Lizenzgewährungen nicht eigenmächtig rückwirkend einschränken.

## 6. Soll-Ist und nächste Reihenfolge
- Strategie/Informationsarchitektur: vorbereitet, im Repo nur V1.0 dokumentiert; nicht implementiert.
- GitHub: initialisiert, aber P0-Blocker; V1.1.0-Regeln nicht vollständig integriert.
- Audit: vollständiger Dateibaum online inventarisiert und dedupliziert; vollständige Quellcodelektüre und lokale Referenz-/Rechteprüfung ausstehend.
- Astro/static-first: Kandidat, nicht implementiert oder freigegeben. Keine vorhandene CI oder nachgewiesene Browser-Qualifikation.
- Creative-Director-Case-Studies, Fotogalerien, GitHub-Projektkatalog, Foundry: fachliche Zielvorgaben, keine nachgewiesene neue Implementierung.

Empfohlene Struktur: privater Bestand/Backups und Audit außerhalb des öffentlichen Repositorys und Webroots; bereinigtes Entwicklungsrepository ausschließlich mit freigegebenem Quellcode, freigegebenen Medien, kuratierten Inhalten und veröffentlichbarer Dokumentation. Generierter dist-Output nur nach Allowlist erstellen und niemals gesamten Server-Snapshot deployen. Keine neue visuelle Identität vor Baseline und Architektur-ADR festlegen.

## 7. Aktualisierter Codex-Startauftrag (Ergänzung zu 01_CODEX_STARTPROMPT.md)
Lies 00_START_HIER.md, sämtliche aktiven V1.1.0-Dokumente und dieses Addendum vollständig. Nutze den geprüften Commit als Ausgangspunkt; ermittle den tatsächlichen lokalen und Remote-HEAD lesend, verifiziere Änderungen und Hashes. Arbeite nicht auf Basis des öffentlichen Server-Snapshots als künftiger Webroot.

Priorisiere Gate A0 (Veröffentlichungsschutz): P0-Fund vertraulich bestätigen, geschützte Verzeichnisse abgrenzen, sichere lokale Sicherung und bereinigte Allowlist vorbereiten. Erstelle redigierte Befunde, Maßnahmen-/Rotationsliste und einen reversiblen Bereinigungsplan. Kein Zugriff auf produktive Datenbanken, kein Veröffentlichen von Geheimnissen, keine Remote-Mutation, keine automatischen Rotationen, keine Historienumschreibung. Eigentümer entscheidet und führt bzw. autorisiert externe Maßnahmen. Geschützte Tools nicht bearbeiten oder starten. Kein öffentlicher Push bis A0 ausdrücklich freigegeben ist.

Danach Gate A–B des ursprünglichen Auftrags ausführen: vollständigen lokalen Bestand und bislang unveröffentlichte Komponenten inventarisieren, Dateibaum und Online-Messwerte als Seed verwenden, Referenzgraph, URL-/Medien-/Lizenzregister, Varianten und tatsächlich verwendete Abhängigkeiten qualifizieren. Dokumentiere Differenzen zur GitHub-Baseline. Bereinige keine Dateien durch bloße Namens- oder Hash-Gleichheit.

Gate C: erst nach nachweislich bestandenem Bestandsschutz in separater lokaler Entwicklungsablage eine Architektur-ADR und einen isolierten POC erstellen (Startseite, Case Study, Fotogalerie, Type Foundry, Journal). Keine privaten Daten oder nicht freigegebenen Assets in den POC übernehmen. Falls A0 noch offen, keine Veröffentlichung und nur sichere lokale Arbeiten gemäß Gate-Regeln. Vollständigen Arbeitsstand in STATUS.md, Evidenz, Teststatus und Entscheidungen dokumentieren. Kein Deployment, Push, Lizenzwechsel oder irreversibler Eingriff ohne separate Freigabe.

## 8. Prüfgrenzen
Online geprüft: vollständige Metadaten des rekursiven Git-Dateibaums, Root-Dateien und ausgewählte Quelltexte, gezielte redigierte Konfigurationsmerkmale, Hashgleichheit der 12 früheren Dateien. Nicht geprüft: vollständiger Inhalt aller 35.704 Dateien, aktive Zugangsdaten, vollständige Git-Historie auf Geheimnisse, sämtliche Rechte, lokaler nicht gepushter Bestand, realer Browser-/Build-Test, produktives Hosting. Die frühere Onlineanalyse wurde in diesem Durchlauf nicht erneut live ausgeführt. Diese Datei ist eine Arbeitsgrundlage, keine Sicherheits-, Rechts- oder Release-Freigabe.
