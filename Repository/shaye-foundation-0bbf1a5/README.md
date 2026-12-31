> **Lokales Studio freigegeben** · Redaktion ab Basisrevision 0. Veröffentlichung HOLD. [Gerätewechsel](docs/GIT-STRATEGIE.md) · [Prüfstand](PROJECT_STATE.md)

**V0.9.4 · E · HOLD.** Private statische Ausgabe mit npm run release -- --private-static. Die Produktionsfreigabe benötigt die gesonderte Prüfung des Eigentümers. [Releasevertrag](docs/RELEASE-0.9.4.md)

**V0.9.3 · E · HOLD.** Die private Website entsteht mit npm run release -- --private-static. Der öffentliche Export erfordert einen externen Eigentümerbeleg. [Releasevertrag](docs/RELEASE-0.9.3.md)

**V0.9.2 · E · HOLD.** Aktueller Einstieg über [Bedienung und Wartung](SHAYE_BEDIENUNG_UND_WARTUNG.md), [Releasevertrag](docs/RELEASE-0.9.2.md) und [Hosting](DEPLOYMENT.md). npm run release -- --private-static erzeugt die private statische Website. Der normale Release-Aufruf sperrt.

**V0.9.1 · E · HOLD.** Für den lokalen statischen Test mit der vorhandenen Fixture und installierten Abhängigkeiten npm run release -- --synthetic ausführen. Die Ausgabe liegt in einem neuen privaten Testordner. [Vertrag und Prüfungen](docs/RELEASE-0.9.1.md).

[PA2 bewerten](http://127.0.0.1:4333/) · [PA2 prüfen](docs/DESIGNSTUDIEN.md#pa2) · [Drei Konzepte vergleichen](http://127.0.0.1:4331/). PA1-R4 bleibt getrennt.

# SHAYE 0.9.2 · Real Static Distribution · HOLD

Private Astro-Website. Die Entwicklung erfolgt ausschließlich in diesem Verzeichnis. Der historische Bestand und die Arbeitsvorbereitung 1.2.0 bleiben getrennt. Das Ergebnis in `dist/` enthält gesperrte Inhalte.

## Private Designstudien D und E

[Vergleich und Bewertungsmatrix](http://127.0.0.1:4331/) · [Bestand](http://127.0.0.1:4328/) · [D · Editorial](http://127.0.0.1:4329/) · [E · Immersiv](http://127.0.0.1:4330/)

Für die vier Studienports nur den gemeinsamen Start nach [PA2](docs/DESIGNSTUDIEN.md#pa2) verwenden. Der Einzelstart weiter unten gilt für isolierte Tests bei freien Ports.

## Website und Redaktion

[WX01–05 · Änderungen, Bildvergleich und Prüfverfahren](docs/WEBSITE-WX.md) · [Private Website](http://127.0.0.1:4328/) · [Arbeiten](http://127.0.0.1:4328/work/) · [Profil](http://127.0.0.1:4328/about/). Der Menüpunkt Software bleibt unter `/projects/`.

Die [Roadmap](ROADMAP.md) priorisiert den Besuch aus einer Bewerbung. Neue Arbeiten können direkt mit einem [Agentenauftrag](docs/REDAKTION.md#auftrag-an-einen-agenten) aufgenommen werden. Für kleine Änderungen an vorhandenen Arbeiten steht das Studio bereit.

## Content Studio

[Neue Arbeiten aufnehmen und das Portfolio kuratieren](docs/REDAKTION.md)

Im bestehenden privaten Projekt mit Node 26 und installierten Abhängigkeiten `npm run studio` starten. [Studio öffnen](http://127.0.0.1:4336/). Falls der Port bereits belegt ist, den laufenden Stand prüfen. Die getrennte Astro-Vorschau des Studios nutzt den Folgeport 4337. `STUDIO_PORT` kann beide verschieben. `npm run studio -- --readonly` verhindert Speicher- und Wiederherstellungszugriffe. Der normale Website-Server auf 4328 zeigt weiterhin den unveränderten redaktionellen Ausgangsstand.

1. In Case Studies eine Arbeit öffnen. Textfelder, Bilder und Reihenfolge bearbeiten. Der Einstieg bleibt zuerst. In Fotografie eine Serie für Bildunterschriften wählen. In Startseite Studie und bis zu fünf Arbeiten wählen. Unter Journal die Kapitelbezeichnungen vorhandener Bildtafeln bearbeiten.
2. Vorschau erstellt einen isolierten Astro-Build mit allen geprüften Änderungen. Den danach sichtbaren Link öffnen. Nur die letzte Vorschau bleibt aktiv. Bei einer Studie bestimmt das Fragment die Ansicht.
3. Speichern legt nach erfolgreicher Prüfung eine neue lokale Revision an. Zurück und Wiederholen arbeiten vor dem Speichern. Verwerfen setzt die aktuelle Bearbeitung zurück. Unter Versionen erzeugt Wiederherstellen eine neue Revision.
4. Bei einem Versionskonflikt zuerst „Entwurf sichern“ privat ablegen. „Vergleichen“ zeigt die drei Stände. Konflikte einzeln entscheiden, übernehmen und separat speichern. Eine belegte Vorschau lässt sich erneut starten. Vor Basiswechsel die Anleitung in docs/STUDIO_ARCHITECTURE.md beachten.

Die synthetische Umgebung des ZIP startet mit `npm run studio:fixture` auf Port 4346. Im Entwicklungsprojekt bei fehlendem fixture-Verzeichnis einmalig `node scripts/python.mjs scripts/make_fixture.py fixture` ausführen. Den Generator nur auf ein neues Ziel anwenden. `npm run qa:studio` verwendet Testordner und temporäre Ports. Zusätzlich `node scripts/python.mjs tests/website_focus.py` mit gesetzter SHAYE_PREVIEW_URL ausführen. Generator und Driftcheck über `node scripts/python.mjs tests/verify_kit.py --generate` und `npm run design`.

## Studien und Qualitätssicherung

Beim gemeinsamen Start läuft R bereits auf 4328. Nur für die isolierte Einzelprüfung bei freien Ports aus dem Projektverzeichnis in zwei Terminals starten.

    SHAYE_PREVIEW_PORT=4328 npm run preview

    export SHAYE_PREVIEW_URL=http://127.0.0.1:4328/
    npm run probes
    npm run browser
    npm run visual
    node scripts/python.mjs tests/studies.py

PowerShell setzt die Variablen mit `$env:SHAYE_PREVIEW_PORT="4328"` und `$env:SHAYE_PREVIEW_URL="http://127.0.0.1:4328/"`. Die Studien liegen unter /#home-a, /#home-b und /#home-c. Der Bildvergleich liegt in `.local/ENTSCHEIDUNG-0.5.0.html`. Die Screenshots liegen im benachbarten Ordner screens. Für den Doppelbuild vor dem Browsertest `node scripts/python.mjs scripts/repeat_build.py` ausführen. Für das Review die Referenzdatei .local/perf61.json aus dem gesicherten Stand behalten, die Ausgabe von npm run probes in .local/probes07 und die Zusammenfassung der lokalen Einzeltests in .local/units07.txt sichern.

## Erlaubte Einstiegspunkte

Alle privaten Build- und Dev-Einstiegspunkte erzwingen automatisch den exakten Asset- und Hash-Guard (`scripts/asset-guard.mjs`) — auch über die Astro-Integration `shayePrivateGuard` in `astro.config.mjs`:

    npm run dev        # lokaler Dev-Server auf 127.0.0.1:4321 mit vorgeschaltetem Asset-Guard
    npm run build      # statischer privater Build nach dist/ mit Pfad- und SHA-256-Prüfung
    npm run preview    # privater Loopback-Preview-Server auf 127.0.0.1:4327 (GET/HEAD, Range 206/416)
    npm run build:fixture  # unabhängiger synthetischer Build nach dist-fixture/ (ohne private Daten)

[Startseite](http://127.0.0.1:4328/) · [Bibliothek](http://127.0.0.1:4328/system/) · [Schriften](http://127.0.0.1:4328/type/) · [Serien](http://127.0.0.1:4328/fotografie/)

Der Preview-Server liest ausschließlich `dist/` und bindet an `127.0.0.1`. Niemals den Projektordner oder die Auditablage mit einem allgemeinen Dateiserver ausliefern.

## Neu aufsetzen

Git mit SHA-256-Unterstützung, Python 3.12, Node 26+, FFmpeg mit `ffprobe` und GitHub CLI (`gh`) installieren. Der normale Import arbeitet offline gegen den lokalen Cache; `--refresh-external` lädt externe Projekt-Screenshots nur auf ausdrücklichen Aufruf.

    npm ci --ignore-scripts

macOS

    python3.12 -m venv .local/venv
    .local/venv/bin/python -m pip install -r requirements.txt
    .local/venv/bin/python -m playwright install chromium firefox webkit

Windows PowerShell

    py -3.12 -m venv .local/venv
    .local\venv\Scripts\python.exe -m pip install -r requirements.txt
    .local\venv\Scripts\python.exe -m playwright install chromium firefox webkit

## Import, Build und Regression

    npm run import -- "/Pfad/zum/privaten/Audit"
    npm run check
    npm run build
    npm test
    node tests/test_schema.mjs
    node tests/test_asset_guard.mjs
    node tests/test_release_policy.mjs
    node scripts/python.mjs tests/test_import.py
    node scripts/python.mjs tests/test_preview.py
    node scripts/python.mjs tests/test_refs.py
    node scripts/python.mjs tests/test_review_privacy.py
    npm run preview

Im zweiten Terminal (bei laufender Vorschau auf `127.0.0.1:4327`):

    npm run nojs
    npm run browser
    npm audit
    gitleaks dir dist --redact=100 --no-banner

`npm run release` bricht absichtlich mit Exit 2 ab (null reale Freigaben in `content/publication.json`).

## Migration und Review-Paket

`npm test` schließt `npm run migration` ein. Die Tabellen liegen unter `.local/content_migration.csv`, `.local/asset_disposition.csv`, `.local/url_matrix.csv` und `.local/media_registry.json`.

    node scripts/python.mjs scripts/review.py

Erzeugt `.local/SHAYE-V0.9.0-Review.zip` inkl. `.sha256`, bytegleichem Quellcode (read-only privacy-gescannt), synthetischem ausführbarem Fixture, anonymisierten Rohprotokollen, `build-manifest.json`, Migrationstabellen, Matrix mit 75 Positionen und EXIF-freien Screenshots.

## Versionsverwaltung

Siehe `docs/GIT-STRATEGIE.md`. Getrennte SHA-256-Historie ohne Remote. Keine Verbindung mit der öffentlichen Historie herstellen. Windows wurde hier nicht ausgeführt.

## Qualifikation 0.7.0

- `npm run graph` baut und prüft das abgeschottete synthetische Profil. Weitere Angaben in [GRAPH](docs/GRAPH-0.7.0.md).
- `npm run design` prüft Rollen und Spiegel. `npm run qa:studio` schließt Merge- und Fehlersimulationen ein.
- `npm run focus:r06`, `npm run focus:r06 -- --private-copy` und `node scripts/python.mjs tests/focus07.py` verwenden die lokale Vorschau auf 4328. [Prüfprotokoll](docs/QUALITY-0.7.0.md).
- `node scripts/python.mjs tests/evidence07.py` validiert die gespeicherten Pflichtzahlen. Im Review-Archiv `python tests/evidence07.py review` verwenden.
- [Abnahme](docs/ABNAHME-0.9.0.md) und [Fortsetzung](docs/FORTSETZUNG-1.0.0.md). HOLD. Keine automatische Veröffentlichung.

## 0.9.0 · Lokale Prüfung

[Release-Vertrag](docs/RELEASE-0.9.0.md) und [Owner-Entscheidungen](docs/ENTSCHEIDUNGEN.md) beachten. RC0 nur synthetisch. RC1 blockiert.

Im aktivierten Python-venv nach Installation der Voraussetzungen aus [Infrastruktur](docs/INFRA-0.8.0.md) ausführen.

    python -BO tests/distribution08.py
    python -BO tests/routes08.py
    python -BO tests/evidence07.py
    python -BO tests/negative08.py
    python -BO tests/rollout09.py
    python -BO tests/negative09.py
    python -BO tests/receipt08.py .local

Die letzte Prüfung gilt für den archivierten Lauf mit unveränderten Protokollen. Nach einem neuen Lauf ist die alte Quittung ungültig. Die Distribution liegt im frisch erzeugten Ordner aus .local/qualified08. Kein produktives Ziel. Lokale Simulation endet automatisch.

Galerie gezielt nachprüfen mit python -BO tests/gallery08.py after gegen die laufende private Vorschau. Die Vorher-Reihe stammt aus dem gesicherten Stand vor ac32987. Neue Messungen in einem separaten Testverzeichnis ablegen, damit archivierte Nachweise unverändert bleiben. Das Archiv mit python -B scripts/ci08.py nach npm ci prüfen. Die SHA256SUMS.txt ist vor der Ausführung gegen die separat erhaltene ZIP-Prüfsumme abzusichern.

## R10 · Lokaler Abschlussstand

[Abschlussbericht und Betriebsübergabe](docs/FORTSETZUNG-1.0.0.md) und [private Bearbeitung](docs/RELEASE-0.9.0.md). Die neue Prüfausgabe ist ein synthetisches Review unter HOLD. Der RC0-Gesamtlauf unter Windows ist durch die WebKit-Wiedergabe blockiert.

## Mac-Übergabe · Delta R10
Aktueller Einstieg und Grenzen in [DELTA-R10](docs/DELTA-R10.md). Für den neuen privaten Belegentwurf nach dem Build `node scripts/python.mjs scripts/owner09.py` ausführen und .local/living/Owner-Decision-Center.html lokal öffnen. Das frühere Formular im Elternordner ist historisch.
