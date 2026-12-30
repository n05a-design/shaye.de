# SHAYE 0.9.4 · Bedienung und Wartung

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

Der [Releasevertrag](RELEASE-0.9.4.md) beschreibt den gesonderten öffentlichen Export. Der aktuelle Stand sperrt auch npm run release -- --public. Die letzte Zeile eines erfolgreichen privaten Builds bezeichnet ausschließlich dessen lokale Ausgabe. Für die spätere Veröffentlichung nur ein ausdrücklich autorisiertes Manifest verwenden. Prüfverzeichnisse, Wiederherstellungsdaten, Register und Entwürfe außerhalb synchronisierter Projektordner halten. Öffentliche Review-Dateien nur aus einer geschlossenen, einzeln geprüften Allowlist übernehmen.

Für die synthetische Prüfung den Befehl python -B tests/test_public_release.py innerhalb der eingerichteten Python-Umgebung verwenden. Für die private Abnahme die dort erzeugte Ausgabe mit dem privaten Manifest und der aktuellen Dateiliste vergleichen. Die laufende private Vorschau und das statische Testverzeichnis dürfen unterschiedliche Ports verwenden.


## Portabilität und Rücknahme

Die getestete Mac-Installation verwendet Node 26.15.1, npm 11.21.3 und Python 3.12.16. Der separate synthetische Review-Lauf bestand mit Node 22.23.4 und npm 10.9.9. Für ein neues Gerät die Lockfile-Installation wiederholen. Die Offline-Installation benötigt einen vollständigen Cache. Git-Bundle, Katalog, Medien und Revision getrennt sichern. Die Wiederherstellung immer in einer frischen Arbeitskopie prüfen. Den alten Stand bis zur Abnahme erhalten.

PENDING markiert einen unvollständigen Lauf. Nur ein geprüfter b/dist mit passendem Manifest ist ein qualifizierter Stand. Für eine öffentliche Übergabe zusätzlich die aktuelle Autorisierung über verify_public kontrollieren. Die Vorschau läuft regulär auf 4330. Die lokale Abnahme kann einen abweichenden Port verwenden.
