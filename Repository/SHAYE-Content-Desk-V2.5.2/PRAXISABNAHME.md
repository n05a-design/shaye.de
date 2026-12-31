# Content Desk V2.5.2 – lokale Praxisabnahme (offene Nachweise)

**PARTIAL / HOLD.** Diese Vorlage ist kein ausgeführter Test und keine Freigabe. Ausschließlich autorisierte Geräte, eine isolierte Foundation und tatsächlich zulässige Arbeitskopien verwenden. Private Testdaten, Medien, Screenshots und Sicherheitsberichte nicht in öffentliche Repositories oder die Webroot ablegen.

## Stand und Rückkehr

- [ ] Programm-SHA-256 aus `SHA256SUMS.txt` abgeglichen; vorherige Programmdatei und Gesamtbackup gesichert, externe Medien unverändert.
- [ ] Zielgerät / OS / Browserversion / URL-Origin / Testdatum dokumentiert.
- [ ] V1.6-Backup geöffnet, Projektzahl, Versionen, Rechte, Medienreferenzen und Modulfolge mit Original abgeglichen.
- [ ] Neues Gesamtbackup in separatem privaten Ordner geöffnet; Medien anhand SHA-256 wieder verbunden; falsche Bytes werden zurückgewiesen.
- [ ] Rollback auf die unveränderte V1.6-Datei und Öffnen des kompatiblen Backups bestätigt.

## Reale Arbeitskette

- [ ] Autorisiertes kreatives Projekt auswählen (z. B. eigene Fotoserie, eigene Case Study, Schriftstudie oder Softwareprojekt); Nutzungs- und KI-Rahmen separat klären. Keine vertraulichen Belege unnötig weitergeben.
- [ ] Projekt neu anlegen oder aktualisieren, drei Eingabetiefen und Profilwechsel nutzen, keine Daten verlieren.
- [ ] Medien organisieren, Hashes prüfen, Reconnect nach Reload, Komposition mit visueller Zuordnung planen und Review-Meldungen bearbeiten.
- [ ] Projektbezogen Empfänger benennen, ausgewählte Texte/Dateien/Module sowie sichtbare Inhalte und eingebettete Metadaten extern prüfen. Positive Angaben werden durch die Anwendung nicht rechtlich validiert.
- [ ] Agentenpaket `/2` erzeugen, Manifest-Hash separat dokumentieren, `python verify_intake.py <zip> --expected-manifest-sha256 <hash>` ausführen (Verifier und `intake_contract.json` gemeinsam verwenden). Routeninventar-Export separat gegen `contract.catalogSha256` vergleichen; `foundationHead: null` darf nicht als verifizierter Git-Stand behandelt werden.
- [ ] Auf autorisiertem lokalen Foundation-Stand HEAD, Branch, Arbeitsbaum, AGENTS.md, Skills, aktuelle Inhalts-/Medien-/Releaseverträge und Zielkonflikte prüfen. Keine Remote-Schreibzugriffe.
- [ ] Private Integration und Vorschau durch Agenten durchführen; tatsächliche Git-Diffs, QA, Rollback und Zuordnung zum Manifest dokumentieren. Keine Veröffentlichung.
- [ ] Nutzer beurteilt redaktionelle Qualität, Gestaltung, Arbeitsaufwand, Bedienung und Integrationsqualität. Nur tatsächliche Ergebnisse markieren.

## Plattformmatrix

| Umgebung | `file://` | Geschütztes HTTPS* | Opt-in-Speicherung, Reload, Konflikt | Import/Export, Medien und Tastatur | Status |
|---|---|---|---|---|---|
| macOS / Safari | | | | | UNVERIFIED |
| macOS / Chromium | | | | | UNVERIFIED |
| macOS / Firefox | | | | | UNVERIFIED |
| Windows / Chromium oder Edge | | | | | UNVERIFIED |
| Windows / Firefox | | | | | UNVERIFIED |
| iOS / Safari | ggf. N/A | | | | UNVERIFIED |
| Android / Chromium | ggf. N/A | | | | UNVERIFIED |

* Nur nach gesonderter Hostingfreigabe. Browserdaten sind origin- und profilgebunden, unverschlüsselt; ein Tab zur selben Zeit. Keine Produktivdaten bis zur privaten Abnahme.

## Accessibility / Performance

- [ ] Manuelle Tastaturbedienung ohne Maus; sichtbare Fokusindikatoren, Sprungziele, Modals/Bestätigungen, Sortieralternative.
- [ ] Screenreader (VoiceOver und/oder NVDA), Labels, Statusansagen, Fehlernavigation; Zoom 200 %, Reduced Motion und beide Themes.
- [ ] Tatsächliche Medienserie auf Zielgerät, Speicherverbrauch und Reaktionszeiten bei großen Beständen beurteilen; Datei-/Formatgrenzen prüfen.
- [ ] Fehlerfälle: abgebrochener Export/Import, volle Browserquote, verweigerte Ablage, zweiter Tab, Wiederherstellung, falscher Manifest-Hash. Externe Backups vor destruktiven Tests.

## Hosting (optional und gesondert autorisiert)

- [ ] Dedizierter geschützter Origin mit HTTPS und serverseitiger Authentifizierung; ohne Login 401/403; Framing/Directory Listing gesperrt.
- [ ] Nur `FTP-Upload/index.html` übertragen; Rückdownload, Hash, keine privaten Dateien auf dem Host.
- [ ] Tatsächlicher kontrollierter Update-/Rollback-Vorgang inkl. gesicherter Daten; keine automatische Übertragung von Projekten.

## Abnahmeprotokoll

Datum / Prüfer / Umgebung / HEAD / Paketmanifest / tatsächliche Tests / Feststellungen / Korrekturen / Retest / Status (PASS, PARTIAL, FAIL, BLOCKED, UNVERIFIED, N/A) / Eigentümerentscheidung. Separat privat dokumentieren. Ohne belegte rechtliche/redaktionelle/technische Abnahme bleibt Release HOLD.

## Zusätzliche Abnahme der Hardening-Regeln

- [ ] Kontakt-only-Profil bleibt lokal prüfbereit, Agentenausgabe gesperrt; nach exportierbarer Angabe erzeugbar.
- [ ] Nach Änderung des Nutzungsrahmens positive KI-Weitergabeangaben erneut ausdrücklich bestätigen.
- [ ] Wiederherstellung eines älteren Arbeitsstands erhält aktuelle restriktive Angaben und aktiviert keine alten positiven KI-Angaben.
- [ ] Empfänger verwendet `/2`-Verifier und den getrennt verifizierten Manifest-Hash.

## V2.1 – reale Bridge- und Foundation-Abnahme

- [ ] Aktuelle AGENTS.md, Skills, PROJECT_STATE, Schema, native Import-/Studio-Verträge und freigegebene Arbeitskopien lokal prüfen; die historische Referenz 5711d7e ist kein aktueller HEAD.
- [ ] Autorisierten sauberen Git-Stand, privaten Katalog und zugehörige statische private Vorschau auswählen, nativen Buildbeleg separat prüfen.
- [ ] `inventory`, Browserimport, Agentenexport, `plan` mit getrenntem Manifest-Hash ausführen; Plan-Hash, Branch, HEAD und Snapshot dokumentieren.
- [ ] Bei Stale Snapshot, Zielkonflikt oder eingeschränkten Medien kein Staging; neu prüfen. Bei gültigem Plan persönliche Bildreihenfolge und native Feldzuordnung prüfen.
- [ ] Für neue Fotoserie private Rechtegrundlagen und Dateihash unabhängig prüfen, `prepare-photo` nur in neuem privaten Ordner. Empfangene Bytes und `series.json` kontrollieren; keine EXIF-Bereinigung behaupten.
- [ ] Erst nach bestätigter zulässiger Ablage den Foto-Eingang manuell in einen neuen Stapel der vorhandenen Foundation überführen. Native `intake.py` und Studio gemäß aktuellen Regeln ausführen, vorher echte Studio-Revision und Basis sichern.
- [ ] Native Schema-/Asset-Guard-/Studio-/Build-Prüfung, private Website-Vorschau in tatsächlichen Browsern, persönliche gestalterische Abnahme und Rollback durchführen. Andere Inhaltsprofile bleiben Agentenaufträge; keine parallele Importlogik.
- [ ] Kein Push, kein Deployment, keine Rechteänderung; HOLD separat beibehalten.

## V2.2 – reale Lifecycle-Abnahme (offen)

- Autorisierte private synthetische Testinstanz und Offline-Datei auf macOS/Windows prüfen; Chromium, Firefox, Safari/WebKit.
- Ein reales, freigegebenes Projekt mit Arbeitskopien, mehreren Versionen und mehreren Projekten sichern. Archiv auf zweitem Gerät öffnen, fehlende Dateien prüfen, SHA-256 vergleichen, keine Originale verändern. Große Videos separat sichern (64 MiB Recovery-Grenze).
- Native IndexedDB: bewusste Speicherung, Browser-Neustart, Wiederherstellung, Tab-Konflikt, Quotenfehler, bewusstes Löschen, keine ungewollte Speicherung. Der synthetische Test belegt aktuell nur kontrollierte Ablehnung.
- Delivery: tatsächliche Agentenpakete separat aufbewahren; Manifest, externe Berichte, Foundation-Plan, Foto-Staging-Quittung vergleichen. Native Foundation-Integration und private Website persönlich prüfen; keine automatische Freigabe.
- Kompatiblen V2.1-Backupstand für Rollback erhalten. Tastatur/Screenreader, echte Touchgeräte, visuelle persönliche Abnahme; kein Deployment ohne separate Freigabe.

## V2.3 – reale Editorial-Abnahme (offen)

- [ ] Je ein autorisiertes Design-, Foto-, Software-, Schrift- und Journal-Projekt mit Profilvorlage erfassen. Bei Verwendung eines bestehenden Strukturprojekts sicherstellen, dass nur Typen und Reihenfolge übernommen werden.
- [ ] Offene Angaben über Dashboard und Feldsprünge bearbeiten; tatsächliche Zeit und Zahl redundanter Eingaben mit einem vergleichbaren V2.2-Workflow messen. Keine Zielzeit als gemessenen Wert ausgeben.
- [ ] Einen berechtigten Textbaustein aus einem realen Projekt übernehmen; Herkunft, tatsächliche Verwendung und neue Rechte-/KI-/Speicherprüfung dokumentieren; Quellprojekt bleibt unverändert.
- [ ] Einen tatsächlich vorhandenen Website-Text aus dem autorisierten aktuellen privaten Snapshot als Ausgangstext erfassen. Delta für Aktualisieren und Ergänzen prüfen; Abweichung im tatsächlichen Foundation-Stand blockiert die native Umsetzung.
- [ ] Nach expliziter erneuter Bestätigung zulässiges Intake /2 exportieren; `targetDetail` und Zieltext prüfen, native Umsetzung auf aktuellem HEAD, Git-Diff und private gerenderte Seite prüfen.
- [ ] Recovery-Archiv mit V2.3-Entwurf sichern und auf dem Zielgerät wieder öffnen; Version V2.2 nur mit bewusst gesichertem Bestand testen.
- [ ] Persönliche Abnahme der Informationsarchitektur, der Sichtbarkeit wesentlicher Eingabefelder und der tatsächlichen Arbeitsentlastung. Release HOLD bleibt unverändert.

## V2.4 – reale Creative-Workspace-Abnahme (offen)

- [ ] Aktuellen sauberen Foundation-Git-Stand mit AGENTS.md und Skills prüfen. `creative_reference.py` auf genau diesem Stand ausführen, SHA-256/HEAD separat abgleichen; abweichende Token-Syntax nicht eigenmächtig ersetzen.
- [ ] Ein autorisiertes Projekt mit realen Bildern und individueller Komposition in beiden Themes sowie auf Desktop und Mobile prüfen. Private native Website mit Rift und Variante E rendern, zwei lokal erstellte Screenshots vergleichen; Herkunft, Route, Browser, Viewport und Build dokumentieren.
- [ ] Eigene zulässige Rift-/Foundry-Schrift in TTF/OTF prüfen; Achsen mit FontTools abgleichen, WOFF2-Achsen außerhalb Desk qualifizieren. Lizenz und tatsächliche Schriftdatei getrennt prüfen.
- [ ] Foto-Sequenz und Poster eines echten Videos planen, Bildausschnitt, Farbwirkung, Codec, Seek, Frame und Zeitgrenzen auf tatsächlichen Zielbrowsern prüfen. PNG bei gewünschter Verwendung separat als Arbeitsmedium aufnehmen und Rechte prüfen.
- [ ] Schutzversionen und Rücknahme, Recovery-Rundlauf auf zweitem Gerät, tatsächliche Browserpersistenz, Mehrtab-Konflikte und Quoten prüfen.
- [ ] Neue Arbeitsbereiche auf Tastatur, Screenreader, reale Touchgeräte und Reduced Motion manuell prüfen; keine volle Accessibility-Abnahme aus synthetischer Geometrie ableiten.
- [ ] Native Agenten-/Foundation-/Studio-Integration und persönliche Abnahme. Keine Veröffentlichungsfreigabe aus gestalterischer Planung ableiten. HOLD.

## V2.5 – Daily Driver: verbindliches Abnahmetor

- [ ] Vor Test ein separates V2.4-Recovery-Archiv und Originalmedien sichern, mit SHA-256 verifizieren. Ausschließlich isolierte, freigegebene Arbeitskopien.
- [ ] Auf macOS/Windows die Browsermatrix `python tests/platform_matrix.py`, Datei-/HTTP-Probe `python tests/native.py` und `python tests/native_recovery.py` ausführen. Chromium-Executable ggf. via CHROMIUM setzen; Playwright Firefox/WebKit separat installieren. Native Tests verwenden temporäre lokale Dateien, Loopback und isolierte Browserkontexte. Keine realen persönlichen Daten. Status pro Origin/Engine dokumentieren, BLOCKED nicht als PASS werten.
- [ ] Native IndexedDB zusätzlich im echten Browserprofil: Medien speichern, Browser komplett beenden, neu öffnen, wiederherstellen, konkurrierende Tabs, volle Quota und kontrollierte Löschung. Die isolierte Automatisierung prüft Reload, nicht Browser-Neustart mit persistentem Profil.
- [ ] Metadatenablage getrennt prüfen; nur einen aktiven Bearbeitungstab nutzen (keine atomare tabübergreifende localStorage-CAS-Garantie).
- [ ] Größere reale Foto-/Videoprojekte mit tatsächlichen Größen und Originalen prüfen; CPU/RAM, Interaktionslatenz, Export/Import, gerätespezifische Quota dokumentieren. 64 MiB/110 MiB bleiben Grenzen, keine Kapazitätsgarantie.
- [ ] Redaktionellen Textbaustein ersetzen, Schutzversion vergleichen/wiederherstellen; Delta-Auftrag in tatsächlicher privater Route prüfen. Persönliche Zeitersparnis und Usability messen.
- [ ] Mit einem realen autorisierten Projekt die vollständige Kette Content Desk → /2 → Foundation Bridge → nativer Import/Studio → private Website → persönliche Abnahme durchlaufen. Aktuellen lokalen HEAD, AGENTS.md, Skills, Rechte und private Nachweise erfassen; kein Push/Deployment.
- [ ] Auf geschütztem tatsächlichem HTTPS-Origin separat nur nach Freigabe installieren und Update/Rollback, Passwortschutz, Hash, Offline-Arbeit, Speicherpersistenz und manuelle Accessibility prüfen. V3.0 erst nach dokumentierter Produktabnahme evaluieren.

## V2.5.1 – Host-Prüflauf und verbleibende Tore

- [ ] `qualify_host.py --output <neuer-privater-Ordner>` auf macOS und Windows ausführen. Installation der Playwright-Engines gemäß REAL-ENVIRONMENT.md; keine vorhandenen Benutzerprofile. HOST-QUALIFICATION.json, einzelne Reports, Logs und SHA256SUMS.txt als private Nachweise sichern. Exit 2 ist keine Freigabe.
- [ ] Nach erfolgreicher synthetischer Native-Probe reale Quota, Browserneustart im tatsächlichen Profil, Gerätewechsel, VoiceOver/NVDA und eigene Medien testen. Bei nativer Fehlerreproduktion gezielten V2.5.2-Fix erstellen.
- [ ] Mit autorisiertem Projekt auf tatsächlicher Foundation und Studio arbeiten, private Ausgabe und persönliche Abnahme dokumentieren. Veröffentlichung HOLD.

## V2.5.2 – Rückgabe und Empfang

- [ ] Native Host-Nachweise /2 auf macOS und Windows gemäß NATIVE-ACCEPTANCE.md erzeugen, vollständig und unverändert übergeben.
- [ ] Auf Empfängerseite `verify_host.py` mit erwarteter OS-Angabe ausführen. PASS nur synthetisch, PARTIAL/FAIL nicht als Abnahme behandeln.
- [ ] Reale Tore aus NATIVE-ACCEPTANCE.md mit eigener Evidenz abarbeiten; Eigentümerentscheidung separat. HOLD.
