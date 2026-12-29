# GitHub, Lizenzierung und Codex

## Aktualisierung V1.2.0
MPL-2.0 und SHA-256 sind im Remote bestätigt. Repository noch Public; A0 FAIL. Aktuelle Details und bindende Freigaberegeln siehe 10 und 11. Keine Remote-Mutation.


## Repository
Letzter Screenshot: Owner `n05a-design`, Name `shaye.de`, Public ausgewählt, README an, keine .gitignore, MPL-2.0 ausgewählt, SHA-1 im geöffneten Hash-Menü angezeigt. Dies ist ein UI-Snapshot vor Erstellung, keine Bestätigung der tatsächlichen Remote-Einstellungen. Gewünschte Adresse: https://github.com/n05a-design/shaye.de . Tatsächlichen Stand lokal prüfen; nicht neu erstellen oder ändern, wenn bereits vorhanden.
Beschreibung (vom Screenshot): Personal creative platform for design, typography, photography, code and digital experiences.
Topics (Vorschlag): creative-direction, creative-technology, portfolio, design-system, typography, photography, personal-website, frontend.

## SHA-256
GitHub unterstützt SHA-256 seit 03.12.2026 als Public Preview. Nicht nachträglich am bestehenden Repository umstellbar; SHA-1 und SHA-256 können nicht direkt gegenseitig push/fetch ausführen. Git >=2.30 erforderlich; für robuste Nutzung aktuelles Git auf macOS und Windows, insbesondere bei leeren Repositories (Git >=2.41 sinnvoll). Dritttools, Codex Git-Integration, CLI, GUI, CI und Skripte auf SHA-256 und 64-stellige IDs prüfen. Falls noch nicht erstellt: SHA-1 ist kompatibilitätsorientierter Standard, SHA-256 ist möglich nach Tool-Qualifikation. Falls schon SHA-256: nicht rückgängig machen, kompatibel klonen; keine Historie konvertieren. Git-Objektformat ist kein Ersatz für Secret-Schutz oder Asset-Prüfsummen.

Lesende Befehle nach Bestätigung des korrekten Arbeitsordners:
```
git --version
git status --short
git rev-parse --show-toplevel
git rev-parse --show-object-format
git remote -v
```
Remote-URLs mit Zugangsdaten nicht protokollieren. Für bereits angelegtes Repo in NEUEN leeren Zielordner klonen, nicht über den Bestand. `git clone https://github.com/n05a-design/shaye.de.git shaye-repo` erst nach Prüfung; bei privatem Repo eigene Auth. Git-Version und Objektformat nach Clone prüfen. Keine Zugangsdaten in URL.

## Lizenz-Gate
Der Nutzer hat eine globale GitHub-Lizenz gewünscht und MPL-2.0 im letzten Screenshot ausgewählt. Ob bereits wirksam freigegeben, ist nicht bestätigt. Vorgeschlagene Struktur bei bestätigter MPL-Wahl: unveränderte offizielle MPL-2.0 als Code-Lizenz; ausschließlich ausdrücklich qualifizierte eigene Code-Dateien mit MPL-Hinweis/SPDX markieren; visuelle Identität, Fotos, Texte, CV, Inhalte, Schriftprodukte separat All Rights Reserved bzw. individuelle Lizenz. Nicht alles pauschal als MPL deklarieren. MPL erlaubt auch kommerzielle Nutzung und verlangt bei relevanter Weitergabe Quellcode für MPL-abgedeckte Dateien; ist kein Schutz vor Nachahmung. Alternative bei fehlender Open-Source-Freigabe: No license/proprietäre Rechteerklärung. Keine automatische Änderung bereits veröffentlichter Rechte; frühere wirksame Lizenzgewährungen bleiben zu beachten. `Vorlagen/LICENSING.template.md` ist ein Entwurf, keine Rechtsprüfung.

Besondere Prüfung: fullPage.js 3.1.2 Header GPLv3/kommerziell; MPL allein löst diese Fremdlizenz nicht. Rechtmäßigkeit der Verbreitung, Abhängigkeit/Kompatibilität und ggf. Ablösung prüfen. jQuery-Lizenztext erhalten. Fonts und Medien nach tatsächlichen Rechteinhabern zuordnen. Drittanbieterhinweise und Original-Lizenzen beibehalten. Keine komplette Legacy-Sammlung öffentlich laden. Öffentliches Repo kann angesehen und geforkt werden; spätere Privatisierung holt Kopien nicht zurück.

## Workflow
main = qualifizierter Stand; kurze `audit/...`, `feature/...`, `fix/...` Branches. Vor Arbeit fetch/status, bei sauberem Stand fast-forward pull; klare kleine Commits, Tests vor Merge; kein force push, kein blindes add . . `git diff --cached --stat` und gezielte Dateiprüfung vor Commit. Auf zweitem Rechner clone bzw. pull; private Medien über getrennte autorisierte Ablage synchronisieren. Keine neuen Repo-Splits bis Bedarf bewiesen. `.gitignore` ist kein Schutz für bereits getrackte Dateien; Git-Historie und LFS prüfen. Secret-Fund: Stop, nicht loggen, ggf. Betreiber zur Rotation und abgestimmter Historienbereinigung auffordern. CI ohne Produktionscredentials für PRs; Deploy getrennt, manuell freigegeben. Keine Pushs im Initialauftrag.

## Codex Local
Offizielle Modellübersicht am 26.12.2026 verifiziert. Bevorzugt GPT-6.3 Astra (`gpt-6.3-astra`) für Initialaudit, ADR, schwierige Fehler, finale Review; höchste für diesen Account und Client sinnvoll angebotene Reasoning-Stufe. GPT-6.2 Sol (`gpt-6.2-sol`) für Routineentwicklung/Migration/Tests. Falls Astra fehlt, Sol oder verfügbarer leistungsstarker Codex-Kandidat. Nicht auf eine nicht vorhandene High/Extra High-Stufe bestehen; `/model` zeigt aktuelle Auswahl. Modellausführung ist nicht offline, Local bezeichnet Dateisystem/Tools. Keine unnötigen Berechtigungen oder API-Key-Eingabe im Chat. 
```
codex --version
codex -m gpt-6.3-astra
```
Alternativ `codex` starten und `/model` verwenden. Workspace Write/Approval on request sofern Client anbietet; kein Vollzugriff auf Home, kein automatischer Push. AGENTS-Vorlage nach Prüfung an den tatsächlichen Repo-Root übernehmen; Codex liest AGENTS.md entlang seiner Instruktionshierarchie. Bei Kontextwechsel STATUS.md und Gate-Bericht lesen.
