# Entwicklungsregeln

**RC1 · Design Freeze verbindlich (`PASS`) · Performance & Build qualifiziert (`PASS`) · Nächste Phase: Content Completion · `HOLD`.** Variante E ist persönlich vollständig abgenommen (`d9d371d`, `5245820`, `~/SHAYE-DF-01-04/`). Vor Änderungen `docs/ENTSCHEIDUNGEN.md`, `docs/DESIGN_RICHTLINIEN.md`, `docs/OA-RC1-MATRIX.md`, `docs/CONTENT_COMPLETION.md`, `docs/CONTENT_DESK.md` und `docs/PERFORMANCE_VERTRAG.md` prüfen. Keine unbegründete Designrevision und keine erneute Foundation-Entwicklung. Neue Inhalte über die bestehenden Verträge aufnehmen; separates SHAYE Content Desk (`V2.5.2`, `PARTIAL`, `HOLD`) nicht eigenständig verändern. Unberührte historische Ausgaben und Belege schützen. Technik, Gestaltung, Inhalte/Rechte und Veröffentlichung getrennt bewerten.

Für die Abnahme gilt die Referenzkette in [Designstudien](docs/DESIGNSTUDIEN.md). Vor einem Gerätewechsel die lokale Ausschlussregel auch im Eltern-Repository verifizieren. Prüfdateien außerhalb beider Git-Wurzeln halten.

PROJECT_STATE.md und ARCHITECTURE.md zuerst lesen. Änderungen auf diesen privaten Arbeitsstand beschränken. Keine Zugriffe auf Daten, Konfigurationen, Subpfade oder Serverrouten von Listing Desk, Job-Profil und Musik-Scanner. Keine automatischen Uploads, Deployments, Lizenzwechsel oder Historienoperationen. Kein Import historischer Skripte oder Service Worker.

Nur registrierte Daten über scripts/import.py übernehmen. Private Originale, Berichte, Browserbilder und dist niemals stagen. Keine Veröffentlichung anhand der Erreichbarkeit auf GitHub ableiten. Original, Normalisierung und redaktionelle Aussagen getrennt halten. Keine unbelegten Rollen, Erfolge oder Rechte. Vor einer Übergabe npm run check, npm run build und npm test ausführen. Für Änderungen an Bedienung oder Layout zusätzlich die HTTP-Tests aus README.md ausführen.
## Einstieg
- PROJECT_STATE.md: aktueller Stand und nächster Schritt
- ARCHITECTURE.md: Schichten, Content, Build
- docs/DESIGN_RICHTLINIEN.md: verbindliche Web-/Studio-Designrollen nach Integration
- docs/STUDIO_ARCHITECTURE.md: lokaler Studio-Vertrag
- docs/DOKUMENTENPFLEGE.md: führende Quellen und Folgewirkungen
- ROADMAP.md, docs/ENTSCHEIDUNGEN.md, aktuelle QA/Findings und LICENSING.md
- .agents/skills/shaye-design, shaye-studio, shaye-governance, shaye-qa (gleichlautend .claude/skills)

## Harte Grenzen
Glide-Prinzipien übernehmen, keine Glide-Runtime, keine historische oder geschützte Anwendung verändern. Kein öffentlicher Push, Remote, produktives Deployment, Rechte-/Lizenzänderung, Historienumschreibung oder Löschung ohne ausdrückliche Freigabe. Veröffentlichung HOLD. Skills sind projektspezifische Arbeitsanweisungen; sie dürfen diese Grenzen nie überschreiben. Sicherung, Wiederherstellung und echte lokale Tests vor Abschluss. Kein künstliches Nacharbeiten bereits bestandener Audits.

## Preflight 10 (Glide adaptiert)
1. Existiert die Funktion oder Komponente schon?
2. Existiert ein verwandtes Muster / eine gemeinsame Rolle?
3. Welcher Roadmap-/Finding-ID dient die Änderung?
4. Welche gültige Eigentümerentscheidung und welcher Designkontext gelten?
5. Wurde sie abgelehnt/verschoben; welche Produkt-/Rechte-/Schutzgrenze greift?
6. Welcher Branch, HEAD und Arbeitsbaum ist maßgeblich? Gibt es fremde parallele Arbeit?
7. Gehört sie in Foundation, Komposition, View, Domain oder Storage? Bestehende API zuerst.
8. Welche führenden Dokumente, Skills und Testverträge sind betroffen?
9. Welche Daten-/Schema-/Migrations-/Backup-/Assetfolgen entstehen?
10. Was muss technisch, visuell, redaktionell oder öffentlich separat abgenommen werden?

## Abschluss 22 (SHAYE-adaptiert)
Je betroffenem Punkt Evidenz oder begründetes N/A; niemals ungeprüft als PASS markieren.
1 Anforderungen/Abgrenzung; 2 Implementierung und Schnittstellen; 3 Architektur-/Importgrenzen; 4 Designrollen/Komponentengalerie; 5 Unit-/Integrationstests; 6 Regression/Negativtests; 7 Datenintegrität, Backup und Wiederherstellung; 8 Versionen Website/Studio/Schema/Vertrag; 9 System-/Komponentenregister; 10 führende Dokumentation; 11 Nutzeranleitung und Sprachfolgen DE/EN (keine erfundene Übersetzung/Freigabe); 12 Skills/Schema-Feldabdeckung; 13 Paket-/Integritäts-/Lizenzmanifeste; 14 Ressourcen/Rechte; 15 Ablage/Schutzgrenzen; 16 Roadmap/Restumfang; 17 Entscheidungen; 18 CHANGELOG; 19 QA/Testgrenzen; 20 Übergabe/PROJECT_STATE; 21 lokale Sicherung + thematischer lokaler Commit (Remote/Cloud nur ausdrücklich genehmigt; keine Glide-Pushpflicht); 22 Branch/Commit/Arbeitsbaum/Paket/Release getrennt dokumentiert.

## Cross-Agent Continuity
Dünne Skills verweisen auf kanonische Quellen. `docs/ENTSCHEIDUNGEN.md` enthält echte Owner-Entscheidungen, nicht vom Agenten erfundene. Keine parallel geführten Regeln, keine Ersetzung historischer Belege. Review-Paket enthält bereinigte Skills, Vertragsdaten, Tests und Evidenz. Vor Änderungen anderer Agenten Arbeitsstand prüfen; keine fremden Änderungen überschreiben.

## Glide-Referenz und laufende Skill-Pflege
Vor jedem neuen Arbeitspaket zuerst die vorhandenen SHAYE-Skills laden. `docs/glide_sources.json` ist der einzige aktive, commitgebundene Glide-Quellenstand; `docs/GLIDE_TRANSFER.csv` führt die Übertragungsentscheidungen. Zu Beginn eines neuen Meilensteins die aktuelle Glide-Entwicklung lesend mit dem Pin vergleichen, sofern Zugriff besteht. Änderungen fachlich bewerten (ADAPT / DEFER / DO_NOT_COPY), mit Begründung und Evidenz in diesen führenden Dateien pflegen. Bei fehlendem Zugriff den bisherigen Pin unverändert weiterverwenden und den Blocker protokollieren. Kein automatischer Pull, Runtime-Import, Produkt-Skill-Import, Remote-Push oder Freigabe. Alte Review-Pins bleiben historische Evidenz.
Pflichtprüfungen müssen tatsächlich ausgeführt werden: Skip, Nullabdeckung oder fehlender Runner sind NOT_RUN/BLOCKED, nicht PASS; synthetische, native, private und produktive Evidenz getrennt erfassen. Bei Navigation und scrollbaren Containern insbesondere fokussierte Zeilen am Ende vollständig sichtbar halten (Web-Transfer T393).

## KI-gestütztes Living Portfolio

Vor jeder Aufnahme die jüngste Eigentümervorgabe in docs/ENTSCHEIDUNGEN.md, ROADMAP.md und den Arbeitsablauf in docs/REDAKTION.md lesen. Bestehende Quellen und Revisionen schützen. Die Präsentation des Werks ist das Ziel. Eine fehlende Editorfunktion allein ist kein Auftrag zum Ausbau. Agent und Studio nutzen dieselben Verträge und Freigabegrenzen.
