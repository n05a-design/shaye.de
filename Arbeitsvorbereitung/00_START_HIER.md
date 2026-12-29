# SHAYE.DE — Arbeitsvorbereitung V1.2.0
Stand: 26.12.2026 | Status: vorbereiteter Arbeitsauftrag, keine Produktionsfreigabe

## Vorrang / Sicherheits-Gate A0
Die aktive Auditgrundlage ist `10_SHAYE_Deep_Repository_Audit_V1.2.0.md`; `11_Sicherheitsgate_A0.md` hat bei Sicherheit und Freigabe Vorrang. A0 FAIL. Alte Auditstände sind historisch, keine aktuelle Freigabe. Alle Berichte privat halten.

## Ziel
SHAYE wird eine eigenständige Creative-Direction- und Creative-Technology-Plattform: kuratierte Case Studies, N05A Type Foundry, Fotografie, Blog und eigene Software/GitHub-Projekte. Gestalterisches Erbe erhalten, technische Altlasten konsolidieren, Wartungsaufwand drastisch senken. Keine erfundenen Referenzen, Rollen oder Erfolge.

## Start in 5 Schritten
1. ZIP entpacken; den enthaltenen Ordner `Arbeitsvorbereitung` in das lokale SHAYE-Arbeitsverzeichnis legen. Vorhandene abweichende Dokumente nicht blind überschreiben; gegebenenfalls separat sichern. Der alte Projektgrundlagenstand ist im Paket archiviert.
2. Bestehenden Website-Bestand unverändert lassen. Backup und Git-Klon außerhalb des produktiven Webroots organisieren. Arbeitsvorbereitung ist zunächst lokal/privat.
3. In Codex das **übergeordnete Arbeitsverzeichnis** öffnen, das Bestand und Arbeitsvorbereitung enthält. Nicht den gesamten Benutzerordner freigeben. Falls das Repository bereits existiert, in einen separaten Ordner klonen und dessen Objektformat prüfen. Keine alte SHA-1-Historie in einen SHA-256-Remote pushen.
4. Modell GPT-6.3 Astra, falls verfügbar; höchste sinnvoll verfügbare Reasoning-Stufe für das erste Audit. Alternativen und genaue Befehle in `05_GitHub_Codex.md`.
5. Inhalt von `01_CODEX_STARTPROMPT.md` als erste Nachricht senden. Der Agent liest alle aktiven Dokumente und nutzt vorbereitete Daten statt das Chat-Audit zu wiederholen.

## Aktive Dokumente und Reihenfolge
- `10_SHAYE_Deep_Repository_Audit_V1.2.0.md`: aktuelle Remote-Evidenz, Delta, HTML/CSS, Risiken.
- `11_Sicherheitsgate_A0.md`: verpflichtende Eigentümermaßnahmen und Freigabe.
- `02_Projektbrief.md`: verbindliche Scope-Vorgaben und strategisches Ziel.
- `03_Architektur_Designsystem.md`: technische und gestalterische Zielarchitektur, zu qualifizieren.
- `04_Content_IA.md`: Navigation, Case Studies, Galerien, Schriften und GitHub-Projekte.
- `05_GitHub_Codex.md`: Repo, Modell, Hash, Rechte, Workflow.
- `06_Audit_Befunde.md`: nachgemessene Stichprobe und Onlineprüfung.
- `07_Roadmap_Abnahme.md`: Gates, Testmatrix und Liefergegenstände.
- `08_Quellen.md`: Quellen und Prüfgrenzen.
- `Daten/`: maschinenlesbare Seeds und tatsächliche Stichprobenmessungen.
- `Vorlagen/`: AGENTS, README, Lizenzgrenzen, Git-Ignore, ADR, Content-Beispiele. Entwürfe, nicht automatisch ins Repo kopieren.
- `Werkzeuge/`: lokal ausführbarer lesender Inventar-Helper (Python 3, Standardbibliothek).
- `Archiv_Projektgrundlage_V1.0.0.md`: bisherige ausführliche Ausarbeitung; nur Hintergrund, bei Widersprüchen haben aktive V1.2-Dokumente Vorrang.

## Verbindliche Priorität
Benutzeranweisungen > Scope/Schutzregeln dieser Version > bestätigte Evidenz > Vorschläge > Archiv. Unbekannte Entscheidungen nicht als Fakten behandeln. Kein produktiver Upload, öffentlicher Push, Lizenzwechsel oder irreversibler Eingriff ohne separate Freigabe. Listing Desk, Job-Profil und Musik-Scanner niemals bearbeiten. Bei unklaren Grenzen zuerst isolieren.
