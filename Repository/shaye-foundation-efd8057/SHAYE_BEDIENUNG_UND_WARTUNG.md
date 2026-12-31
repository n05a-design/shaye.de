# SHAYE 0.9.4 · Bedienung und Wartung

## Design Freeze (31.12.2026 · PASS) & Content Completion

Die persönliche Nachabnahme ist abgeschlossen (`DF-01` bis `DF-04`: `PASS` / `ACCEPTED`). Der versiegelte Stand `~/SHAYE-DF-01-04/` (`d9d371d`, `1901` Prüfsummen) bleibt die geschützte Designreferenz. Die technische Performance-, Codequalitäts- und Build-Qualifikation (`~/SHAYE-Perf-RC1/`, `tests/test_perf_budget.py`, `docs/PERFORMANCE_VERTRAG.md`) schließt sich bestandsgeschützt an. Neue Inhalte werden künftig über die bestehenden Schnittstellen gemäß [Content Completion](docs/CONTENT_COMPLETION.md) und [Redaktion](docs/REDAKTION.md) vorbereitet und integriert. Das separate [SHAYE Content Desk V2.5.2](docs/CONTENT_DESK.md) (`Repository/SHAYE-Content-Desk-V2.5.2/`, `verify_host.py`, `foundation_bridge.py`) bleibt als Offline-Eingabehelfer unberührt. Veröffentlichung **`HOLD`**.

## Historie · DF-01 bis DF-04

[Nachabnahme](http://127.0.0.1:4397/system/#design-freeze) und [Bilder](http://127.0.0.1:4397/system/#konsistenz). In ~/SHAYE-DF-01-04 bei Bedarf start.command öffnen. 4396 zeigt die private Website, 4397 die Prüfung. Für DF-04 den Index öffnen, das Theme wechseln, die Wortmarke ansteuern und Escape drücken. Pro Karte lokal bewerten, anschließend „Protokoll sichern“. Der Export überträgt keine Freigabe. VR4 bleibt unverändert.

## Historie · VR4 · Persönliche Sichtung

[Privates System](http://127.0.0.1:4377/system/) öffnen. Unter „Live prüfen“ Seite und Breite wählen. Das Fenster zeigt echte CSS-Pixel, bei Überbreite seitlich scrollen. Theme im Fenster separat wechseln. Mit Tab, Escape und Touch-Schaltern prüfen. Im Vergleich zuerst den Gesamteindruck, dann Lesbarkeit, optische Größen und Grundlinien, Abstand und Bewegung, Bildausschnitt, Eigenständigkeit der Arbeiten sowie Profil und Kontakt bewerten.

[Visuelle Konsistenz](http://127.0.0.1:4377/system/#konsistenz) zeigt Bilder aus der E-Ausgabe. Ansicht und Rolle wählen, Ausschnitte in Originalgröße öffnen und über den Zeilentitel live vergleichen.

[Audit III](http://127.0.0.1:4377/system/#audit-iii) verbindet 14 Auditpunkte mit Originalbild und Vorher/Nachher. „Bereich öffnen“ führt zur neuen Website. Bei Punkt 01 die Slider-Tasten mit Maus oder Tab ansteuern. Index öffnen, bei Oase bis zum vierten Motiv schalten und die Schriftlinks auch per Tab prüfen. Pro Karte Datum, OFFEN / AKZEPTIERT / KORREKTUR, Wunsch und Screenshotnamen erfassen. „Punkt ergänzen“ nimmt weitere Beobachtungen auf. Nur ein Fenster zum Bearbeiten verwenden. „Protokoll sichern“ lädt den Stand als JSON herunter. Speicher ist browser- und commitlokal, beim Löschen der Websitedaten oder im privaten Fenster können Notizen verloren gehen. Kein Upload, kein automatischer Import oder Freigabeschritt.

Der neue private Ordner SHAYE-VR4 enthält start.command und start_rc1.py. Der frühere Freeze ist die historische Referenz. Auf macOS start.command öffnen oder im neuen Ordner `python3 -B start_rc1.py` ausführen. Die Standardbibliothek ab Python 3.9 genügt für den Server. Mit `--check` nur die Prüfsummen prüfen. Bei belegten Ports bricht der Start ab. Ctrl+C beendet beide Server im Terminal. Ein temporärer macOS-Job wird mit `launchctl remove de.shaye.rc1.vr4` beendet. Keine Windows-Qualifikation. Bei laufender Sitzung zuerst die dortige Anleitung beachten. Die Produktseite auf 4376 kennt keine Studien. 4377 ergänzt ausschließlich im privaten Kontext Studien und Bildbelege. Auf einem eigenen Android-Gerät mit autorisiertem USB-Debugging kann man mit adb reverse tcp:4376 tcp:4376 die Website auf dem Gerät unter http://127.0.0.1:4376/ öffnen. Danach adb reverse --remove tcp:4376 ausführen und Debugging deaktivieren. Für iOS nur eine vorab eingerichtete vertrauliche Verbindung zum eigenen Rechner nutzen. Ohne solche Verbindung eine getrennte Freigabe planen, befristet, nur für das Testgerät mit Zugriffsschutz und Firewall, ausschließlich site-private. Niemals den gesamten Lieferordner oder den Systemport ins Netz stellen. Hochformat, Querformat, Schriftvergrößerung, Browserleisten und echte Gesten prüfen.

## Neue Arbeit vorbereiten

1. Einen privaten Ordner je Arbeit anlegen. Titel, Kurzbeschreibung, Jahr, eigener Beitrag, belegte Ergebnisse, gewünschte URL und Reihenfolge mitgeben. Originale behalten. Pro Datei Quelle, Nutzungserlaubnis, Alternativtext, Bildunterschrift und gegebenenfalls Sperrfrist notieren. Rechte vor Weitergabe klären. Unklare Downloads gesperrt lassen.
2. Für große Bilder möglichst mindestens 1800 Pixel Breite liefern. Der Import begrenzt die Stufen 480/960/1800 auf die Quellbreite. Für Fotoserien statische JPG/JPEG, PNG oder WebP als sRGB-Arbeitskopie ohne eingebettetes ICC-Profil, maximal 100 MB je Datei. Keine Originale überschreiben. Für Film WebM, Poster und gewünschte Reihenfolge vorbereiten.
3. Hero und Fokuspunkt markieren, Desktop und schmalen Ausschnitt prüfen. Für Designprojekte Einleitung, Kontext, Referenzen, Bildfolge und Abschluss frei kombinieren. Zur Wahl stehen cover/split/poster als Einstieg, overview, palette, type, full, comparison, grid, process, sketch, moodboard, spreads, video, system und closing. Bei Vorher/Nachher erst die Reihenfolge festlegen. Galerieziele #tafel-N folgen der Bildposition, daher nach Umordnung alte Ziele prüfen.
4. Eine neue Seite wird an der Quelle aufgenommen. Stabile ID und Slug, Katalogbilder, editorial, layouts und captions zusammen prüfen. Hero über site.heroSlides mit Ziel, Asset und Alt zuordnen. Beiträge benötigen postCovers, journal und plates. Schriftstudien brauchen autorisierte Fonts, hashgebundene Variante, Elternfamilie, Primärschnitt und Partner in familyConfig. Software mit belegtem Versionsstand und Screenshotquelle, digitale Kunst mit zugeordneten Medien anlegen. Titel und Kurztext speisen die Metadaten. Für Fotoserien gibt es den Auswahlimport in [Redaktion](docs/REDAKTION.md).
5. In der lokalen Studio-Sitzung die aktuelle Revision öffnen, Projekttexte, Bildunterschriften oder Journaltafeln bearbeiten, registrierte Bilder zuordnen und Mehrbildfolgen sortieren. Den Einstieg beibehalten. Vorschau prüfen, ausdrücklich speichern und nach erneutem Öffnen kontrollieren. Neue Dateien, neue Familien, zusätzliche Module und Hero-Motive brauchen eine Änderung der Quelle. Die kuratierten Arbeiten im Studio sind eine eigene Auswahl. Bei Konflikten den neuen Stand vergleichen und keine ältere Revision darüber schreiben.
6. Einen neuen privaten E-Build getrennt vom Freeze prüfen. Links, Titel, Bildtexte, Video, beide Themes, 320 und 1440 px, Tastatur, ausgeschaltetes JS und alte Sprungziele beachten. Der Studio-Entwurf wird weder automatisch zur Website noch zur Veröffentlichung.

## Entwicklungsumgebung und gezielte Prüfungen

package.json verlangt Node ab 22.23.4 und npm ab 9.6.5. Geprüfte lokale Kombination Node 26.15.1, npm 11.21.3 und Python 3.12. Vor dem Neubuild npm ci nach Lockfile, Python-Umgebung .local/venv mit requirements.txt und über deren Python -m playwright install chromium firefox webkit einrichten. Vollständiger Cache oder Netzwerk für die Installation erforderlich. Privater Katalog und registrierte Medien müssen separat vorliegen. Das statische Webroot benötigt diese Werkzeuge nicht.

Für die beiden RC1-Skripte je Lauf SHAYE_RESULTS als neuen absoluten Ordner außerhalb von Git setzen. Website und System lokal auf 4376/4377 starten. Mit .local/venv/bin/python tests/verify_rc1.py --contracts-only die ergänzten Verträge ausführen, ohne Parameter bei breiter Regression. tests/adversarial_audit.py benötigt zusätzlich SHAYE_RC1 als Lieferordner, SHAYE_V094 als früheres statisches Webroot und den freien Port 4369. node tests/maintenance.mjs prüft vorbereitete synthetische Quellen im Studiomodell. tests/intake_studio10.py prüft separat die tatsächliche Aufnahme und Speicherung einer Fotoserie. Alle Prüfberichte und Screenshots bleiben privat.

## Frühere Bedienhinweise zur Paketbasis

Die Website besteht aus einzelnen HTML-Seiten, CSS, JavaScript und lokalen Medien. Sie läuft auf einem gewöhnlichen statischen Webserver. Astro erzeugt die Dateien auf dem Entwicklungsrechner. Das Studio ist ein optionaler lokaler Editor.

**HOLD.** Die echte private Ausgabe enthält persönliche Inhalte und Medien. Sie ist nur für lokale Prüfungen bestimmt. Die spätere Veröffentlichung braucht einen eigenen genehmigten Snapshot.

## Einstieg auf dem Mac

Im Terminal in den Projektordner wechseln. Der aktive Branch heißt development.

```sh
cd /Users/shaye/Developer/shaye-foundation
git status -sb
node -v
npm -v
.local/venv/bin/python -V
```

Der geprüfte Aufbau verwendet Node 26.15.1, npm 11.21.3 und die Python-Umgebung aus requirements.txt. Die Node-Pakete sind durch package-lock.json gebunden. Auf einer frischen Arbeitskopie mit Python 3.12 oder 3.14 die Umgebung anlegen. Bestehende Installationen vor einem Wechsel sichern.

```sh
npm ci --ignore-scripts --no-audit --no-fund
python3 -m venv .local/venv
source .local/venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
```

Die reale Installation braucht den separat gesicherten Katalog .local/catalog.json und die dazugehörigen Dateien unter .local/public/media. Beide gehören zum selben Stand. Der Import und die Vorprüfung prüfen die registrierten Hashes. Ein Arbeitsbaum ohne diese Daten kann mit der mitgelieferten synthetischen Fixture getestet werden.

## Wo Änderungen hingehören

| Inhalt | Datei oder Bereich |
|---|---|
| Name, Profil, Kontakt | content/profile.json |
| Auswahl, Startseite, Titelbilder | content/site.json |
| Projektmodule und Reihenfolge | content/layouts.json und content/editorial.json |
| Bildunterschriften und Tafeln | content/captions.json und content/plates.json |
| Journal und Themen | content/journal.json |
| Software und Funktionsbeschreibungen | content/projects.json und content/software.json |
| Seiten und Navigation | src/pages/[...slug].astro und src/lib/routes.ts |
| Komponenten | src/components/ und src/layouts/BaseLayout.astro |
| Gemeinsame Gestaltung | src/styles/system.css, identity.css und direction.css |
| E-Inszenierung | variants/E.css und variants/build.py |
| Verhalten | src/client.ts |
| Schriften | src/lib/media.ts und die registrierten Varianten im privaten Katalog |
| Freigaben | content/publication.json und separate Entscheidungsbelege |

Bearbeite die Quellen in einem Texteditor. JSON verlangt doppelte Anführungszeichen und keine abschließenden Kommas. Bestehende IDs behalten. Änderungen an einer JSON-Datei gemeinsam mit den zugehörigen Bild-, Seiten- und Modulreferenzen prüfen. Die erzeugten HTML-Seiten und die Dateinamen unter dist sind Ergebnisse des Builds.

Bei einem neuen Projekt zuerst das Arbeitsblatt docs/ARBEIT.md mit gesichertem Text, eigenem Beitrag, Zeitraum, Medien, Alttexten und Nutzungszweck ausfüllen. Die zulässigen Arbeitskopien in .local/inbox/_redaktion/design ablegen. Ein neuer Fall benötigt einen registrierten Katalogeintrag, eine eindeutige ID, den Slug, passende Layoutmodule und die zugehörigen Verwendungen. Die Aufnahme erfolgt über die bestehenden Import- und Modellprüfungen. Für eine neue allgemeine Unterseite die Route in src/lib/routes.ts und den Inhalt in der Seitenvorlage ergänzen. Nach dem Bau den direkten Aufruf und die Verlinkung kontrollieren.

Schriftdateien nur als registrierte Webvarianten verwenden. Die Familie und ihre primäre Variante stehen in content/site.json. Die tatsächlich vorhandenen Achsen und Zeichen stammen aus dem Katalog. Breite und Laufweite sind getrennte Werte. Für den Schrifttester sind Extremwerte vorgesehen. Bei neuen Schriften vor dem Einsatz die Nutzungsbedingungen und die Darstellung im Browser prüfen.

## Fotografien

Ein Fotoeingang enthält Arbeitskopien und eine series.json. Der Stapelname beginnt mit einem Kleinbuchstaben und verwendet Kleinbuchstaben, Zahlen und Bindestriche. Die Vorlage steht in docs/STUDIO_ARCHITECTURE.md. Bilder als statische sRGB-Dateien ohne eingebettetes ICC-Profil und mit flachen Namen ablegen. Die Originale separat sichern.

```sh
node scripts/python.mjs scripts/intake.py stapelname
```

Unter .local/intake-KEY/selection.html die Auswahl prüfen. Die neue series.json sichern und den Import wiederholen. Die Ausgabe nennt den neuen Schlüssel. Die Serie in einer eigenen Studio-Kette öffnen.

```sh
SHAYE_INTAKE=KEY STUDIO_PORT=4356 npm run studio
```

KEY durch den vollständigen Schlüssel ersetzen. Das Serienstudio läuft auf 4356 und die Vorschau auf 4357. Die Übernahme in die Hauptbasis erfordert einen expliziten Abgleich. Der vollständige Ablauf steht in docs/REDAKTION.md.

## Lokales Studio

```sh
npm run studio -- --readonly
```

Das Studio ist unter http://127.0.0.1:4336/ erreichbar. Für Änderungen die lesende Sitzung beenden und nach der Sicherung mit npm run studio starten. Nur eine Person schreibt zur selben Zeit. Vorhandene Arbeiten öffnen, Texte ändern, Bilder aus dem jeweiligen Projekt auswählen und Module verschieben. Im Journal lassen sich Kapitel bearbeiten. Die Startseite kuratiert vorhandene Arbeiten. Software und Schriftinformationen sind lesend. Neue Projekte, Rechte und vollständige Medienimporte erfordern die vorgesehene Aufnahme.

Nach einer Änderung zuerst die Vorschau auf 4337 ansehen. Dann speichern und die Revision erneut öffnen. Die Versionsansicht erlaubt den Rückgriff auf eine vorhandene Revision. Bei einem Konflikt beide Fassungen prüfen. Die Studio-Vorschau enthält den Entwurf. Der statische Export verwendet die geprüfte Basis aus content und .local/catalog.json. Entwürfe müssen vor dem Export ausdrücklich in die Basis übernommen und erneut geprüft werden.

## Prüfen und bauen

```sh
npm run check
npm run build
npm test
npm run qa:studio
npm run release -- --private-static
```

Der letzte Befehl erzeugt zwei isolierte Builds und prüft die Hashes. Die letzte Zeile nennt den statischen Ordner b/dist. Das Manifest liegt in b/manifest.json. Nur b/dist ist die Website. Der gewöhnliche Release-Aufruf muss derzeit mit Exit 2 sperren. Der Testmodus npm run release -- --synthetic nutzt ausschließlich die künstlichen Dokumente und Medien unter fixture.

Für die private E-Vorschau nach einem Build einen neuen, bisher unbenutzten Ordner außerhalb von Git wählen.

```sh
export SHAYE_STUDIES="$HOME/SHAYE-Vorschau-$(date +%Y%m%d-%H%M%S)"
node variants/start.mjs
```

Die ausgewählte Vorschau läuft auf 4330. Die private Entscheidungsseite liegt unter http://127.0.0.1:4330/system/#vergleich. Die früheren Vergleichsstände bleiben als historische Referenz erhalten. Eine geprüfte Generation lässt sich mit node variants/start.mjs --existing erneut öffnen. Bei geändertem Quellstand eine neue Generation bauen.

Für die private Distribution eine Kopie des statischen Ordners in einem separaten Verzeichnis auf einem lokalen HTTP-Server bereitstellen. Die Startseite und die Unterseiten an der Wurzel betreiben. Ein Server mit Unterstützung für Bytebereiche ist für Videos sinnvoll. Ein einfacher HTTP-Server ohne Range-Unterstützung genügt für eine erste Sichtung. Die vollständige Prüfung verwendet den Webserver mit 404-Seite und korrekten MIME-Typen. Die Entwicklungsserver ausschließlich auf Loopback betreiben.

## Sicherung und Wiederherstellung

Vor dem Wechsel alle Schreibsitzungen beenden. Git-Stand, private Daten und letzte funktionierende Ausgabe gemeinsam sichern. Ein Bundle enthält nur versionierte Daten. Medien, Katalog, Register, Eingänge und Studio-Ketten separat und vertraulich sichern.

```sh
git bundle create "$HOME/SHAYE-Stand.bundle" --all
git bundle verify "$HOME/SHAYE-Stand.bundle"
git clone "$HOME/SHAYE-Stand.bundle" "$HOME/SHAYE-Wiederherstellung"
git -C "$HOME/SHAYE-Wiederherstellung" fsck --full
```

Für jede Sicherung einen neuen Namen verwenden. Den wiederhergestellten Stand in einem separaten Ordner mit den zugehörigen privaten Daten ergänzen. Abhängigkeiten installieren, Quellen prüfen und einen neuen privaten Export erzeugen. Das Ergebnis mit dem gesicherten Manifest vergleichen. Erst danach den neuen Arbeitsstand verwenden. Für eine schnelle Sichtung reicht die unveränderte letzte statische Ausgabe mit ihren Hashes.

## Späterer Betrieb

Die private ZIP-Datei und die synthetische Testausgabe sind für den Upload gesperrt. Ein später genehmigter Build braucht einen eigenen freigegebenen Dateisatz und eine geprüfte Zielwurzel. Die Schritte für Sicherung, Übertragung, Prüfung und Rücknahme stehen in DEPLOYMENT.md.


## Freigabe und sichere Ablage

Der [Releasevertrag](docs/RELEASE-0.9.4.md) beschreibt den gesonderten öffentlichen Export. Der aktuelle Stand sperrt auch npm run release -- --public. Die letzte Zeile eines erfolgreichen privaten Builds bezeichnet ausschließlich dessen lokale Ausgabe. Für die spätere Veröffentlichung nur ein ausdrücklich autorisiertes Manifest verwenden. Prüfverzeichnisse, Wiederherstellungsdaten, Register und Entwürfe außerhalb synchronisierter Projektordner halten. Öffentliche Review-Dateien nur aus einer geschlossenen, einzeln geprüften Allowlist übernehmen.

Für die synthetische Prüfung den Befehl python -B tests/test_public_release.py innerhalb der eingerichteten Python-Umgebung verwenden. Für die private Abnahme die dort erzeugte Ausgabe mit dem privaten Manifest und der aktuellen Dateiliste vergleichen. Die laufende private Vorschau und das statische Testverzeichnis dürfen unterschiedliche Ports verwenden.


## Portabilität und Rücknahme

Die getestete Mac-Installation verwendet Node 26.15.1, npm 11.21.3 und Python 3.12.16. Der separate synthetische Review-Lauf bestand mit Node 22.23.4 und npm 10.9.9. Für ein neues Gerät die Lockfile-Installation wiederholen. Die Offline-Installation benötigt einen vollständigen Cache. Git-Bundle, Katalog, Medien und Revision getrennt sichern. Die Wiederherstellung immer in einer frischen Arbeitskopie prüfen. Den alten Stand bis zur Abnahme erhalten.

PENDING markiert einen unvollständigen Lauf. Nur ein geprüfter b/dist mit passendem Manifest ist ein qualifizierter Stand. Für eine öffentliche Übergabe zusätzlich die aktuelle Autorisierung über verify_public kontrollieren. Die Vorschau läuft regulär auf 4330. Die lokale Abnahme kann einen abweichenden Port verwenden.
