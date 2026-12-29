# Roadmap, Gates und Abnahmekriterien

## Gate A0 (neu, verpflichtend)
Vor jeder Veröffentlichung: Zugangsdatenrotation/Entkräftung, bereinigte Historie, Positivliste, Rechteprüfung und Eigentümerfreigabe. Status FAIL. Sichere lokale Arbeiten gemäß 10/11 möglich; kein öffentliches Release.


| Gate | Ergebnis | Freigaberegel |
|---|---|---|
| A Bestandsschutz | Scope, Root, Repo/Hash, Backup- und Restore-Nachweis, Ausschlüsse | keine destruktiven Aktionen, Blocker dokumentieren |
| B Audit | Inventar, Route-/Asset-/Rights-Matrix, Abhängigkeitsgraph, Browser-Baselines, priorisierte Befunde | keine unklassifizierten Pfade ohne dokumentierten Blocker; keine Secret-Ausgabe |
| C Zielarchitektur | ADR, IA, Token-/Komponentenplan, isolierter POC falls sicher | kein Produktionsbuild, Architekturentscheidung zur Review |
| D Migration | Inhalte, Bilder, Font-Templates, Galerien, Case Studies, GitHub-Showcase | alle Alt-URLs und Inhalte dispositioniert; keine ungeprüften Inhalte im Public-Build |
| E QA | automatisierte Checks und reale Browser-Prüfung | keine offenen kritischen Fehler, dokumentierte Ausnahmen |
| F Public/Hosting | Rechte-/Secret-/History-Gate, Staging, Deploy-/Rollback-Paket | explizite Freigabe vor erstem öffentlichen Push oder Deploy |

## Liefergegenstände Initialauftrag A–C
Im lokalen, privaten Audit-Verzeichnis: `STATUS.md`, `Audit_Report.md`, `inventory.jsonl`, `protected_paths.json`, `url_matrix.csv`, `asset_matrix.csv`, `rights_matrix.csv`, `dependency_graph.json`, `baseline/` (Screenshots + Manifest), `ADR-001.md`, `migration_plan.md`, `component_inventory.csv`, `test_results.json`, `next_prompt.md`. POC in separatem Verzeichnis mit README und tatsächlichem Testbericht. Nicht alle Dateien müssen bereits alle Daten enthalten; BLOCKED/NOT RUN explizit und mit Ursache. Keine vertraulichen Dateiinhalte in Reports.

## Testmatrix (Ziele, keine bereits erzielten Ergebnisse)
- Build, Schema, Typecheck, HTML/Links/Assets: PASS; alle Routen, Alt-URLs, Downloads prüfen. Keine doppelte kanonische URL und kein unbeabsichtigtes noindex.
- Chromium/Firefox/WebKit automatisiert plus reale Safari-Prüfung; 320×568, 375×812, 768×1024, 1024×600, 1280×800, 1440×900, 1920×1080, 2560×1440, 3840×2160; Landscape und 200% Zoom, Reflow separat bis 320 CSS px. Prüfe nicht nur Startseite.
- Navigation: Rechts-/Mittel-/Modifierklick, Back/Forward, Deep Links, Fokus, Skip Link, Dialog Escape, Touch, Reduced Motion, JS deaktiviert für Inhalte.
- Accessibility: WCAG 2.2 AA als Ziel, axe plus manuelle Prüfung (Kontrast, Tastatur, Screenreader, Textvergrößerung); keine automatisierte Konformitätszertifizierung behaupten.
- Performance: Lighthouse ≥90 als Ziel unter dokumentierten Bedingungen, LCP ≤2,5 s, INP ≤200 ms, CLS ≤0,1 als gute Feldschwellen am 75. Perzentil; Labor/Field unterscheiden, fehlende Feldwerte nicht ersetzen. Bilder mit Dimensionen, responsive Quellen, kein unnötiges JS, Medienbudgets je Seitentyp nach Baseline.
- Security: öffentliche Build-Allowlist, Secret-/History-Scan, Lizenzmatrix, Dependency-Audit, CSP, externer Embed-Fallback; keine geschützte App im Build. Kein originweiter Cache-Eingriff.
- Hosting: reproduzierbarer Build, MIME/HTTPS/Redirects, korrekte base paths, Staging-Smoke-Test, Deploy-Manifest und getesteter Rollback; geschützte App-Pfade und ihre Serverregeln unverändert.

## Zustandsmodell
PASS / FAIL / BLOCKED / NOT RUN, jeweils command, timestamp, environment, scope, exit code (falls ausgeführt), evidence path, finding. Erfolgreicher Build ist nicht gleich Release-Freigabe. Der Initialprompt endet nach Gate C; Folgeauftrag aus dem tatsächlichen Audit ableiten.
