# SHAYE Content Studio – lokaler Architekturvertrag (MVP)

## PA2 · GHA06

Bei gesetztem SHAYE_INTAKE verifiziert jede Quellenladung die vollständige Generation nach dem Python-Vertrag. JSON wird aus den geprüften Bytes gelesen. Vor dem Vorschauwechsel nach dem asynchronen Build erneut prüfen. Keine Migration von Draft v1. Bei Abweichung die Aufnahme unverändert schützen und separat neu qualifizieren. Eine laufende Sitzung ersetzt keine exklusive Schreibrolle.

0.9.0 hält den Owner-Entwurf außerhalb der Studio-Generationen. Kein Import in Revisionen oder Freigaberegister.

## Ziel
Lokale redaktionelle Oberfläche für die bereits existierende Astro-Plattform. Der statische Website-Output bleibt datenbankfrei und von der Administration unabhängig. Kein öffentliches CMS, keine neue Serverinstallation, kein WordPress, kein Cloud-Sync und keine öffentliche Admin-Route. Keine Neuentwicklung neben dem bestehenden Repository. Auswahl einer minimalen vorhandenen JS/Node-Toolchain; neue Dependencies nur mit ADR, Lizenz- und Sicherheitsprüfung.

## Schichten und Grenzen (Glide Shell/Bento übertragen)
1. Web Foundation: vorhandene Tokens, Controls, Fokus/Theme/Motion/Status, native HTML. Keine Produkt-/Datei-/Freigabelogik.
2. Studio Composition: Shell, optional Bento-Übersicht, Sidebar, Header, Toolbar, Dialoge, Statusflächen, Formular-/Editor-Komponenten. Erhält Host-Rollen, keine eigene globale Token-Skala.
3. Fachmodule: Case Studies, Kuratierung/Home, Fotografie/Captions, Journal-Kapitel. Später Foundry-Metadaten, Software, URL/SEO, Profil. Module verwenden einen fachlich typisierten Dienst. Keine beliebigen Schreibpfade aus der UI.
4. Domain und Storage: reine Schema-/Referenzvalidierung, Repository der redaktionellen JSON-Entwürfe, Revisionen, Vorschau/Build. Getrennt von Raw-/Asset-/Rights-Registry und Originalen. Existierende `validateCatalog()` als Referenz, kein zweiter konkurrierender Schema-Vertrag. Frontend nutzt dieselben geprüften Daten über lesenden Adapter.
5. Öffentliche Ausgabe: getrennte zukünftige Pipeline mit ausdrücklicher Freigabe und tatsächlichem gerenderten Abhängigkeitsgraph. Bis dahin Exit 2, null Freigaben. Studio darf HOLD nicht überschreiben, keine Produktionsexporte erzeugen.

## Erste vertikale Lieferstrecken
M0: Code-/Daten-Grenzen, vorhandene Profile und JSON-Sammlungen, Schutzpfade, sichere Fixture, vorläufige Rollen-/Skill-Integration, CLI/HTTP-Testkonzept. M1: lokale Studio-Shell, Dashboard mit tatsächlichen Statuszahlen (12 Cases, offene Rollen etc. aus Daten abgeleitet, keine Hardcodes), lesender Katalog und Detailansicht. M2: Case-Editor für vorhandene typisierte Module (50 über 12 Projekte), stabiler Modulschlüssel (ggf. explizite Schema-Migration mit Backup), Asset-ID-Auswahl, Preview, Reihenfolge und Textänderung. M3: Galerie-Captions und Kuratierung/Option A/B/C als Entwurf, Status von Rechten nur anzeigen, nicht freigeben. M4: sichere persistente lokale Änderung, Vorschau, Undo/Restore, Konflikt, Fehlerszenarien, Schema-/Referenzvalidierung, entpacktes Review-Fixture. Andere Fachmodule zunächst lesend/auf Roadmap; keine funktionslosen Schaltflächen.

## Schreibmodell
- Datenbestand über explizites Root-Verzeichnis, allowlisted relative Dokumentnamen und stabilen IDs adressieren. Keine Rohpfade, Dateiuploads, Shell-Kommandos, eval oder Ausführung aus Nutzereingaben. Keine willkürlichen Dateizugriffe. Originalsnapshot, private Auditregister, `public/media` als generiertes Ziel, Git-Metadaten, protected paths und Freigabe-Datei schreibgeschützt. Raw-Katalog und Original-Hashes bleiben intakt; neue Assets nur später über bereits geprüfte Importpipeline. Schriftbinärdateien nur anzeigen, nicht verändern.
- Draft zunächst in isoliertem privaten Workspace/Fixture. Leseoperation gibt Revision/Hash. Schreiben nur mit erwarteter Revision; konkurrierende/externe Änderungen → Konflikt, niemals last-write-wins. Validierung der gesamten betroffenen Datenbeziehungen vor Ersetzen. Preview aus Entwurfs-Overlay, nicht aus ungeprüften öffentlich zugänglichen Dateien. Speicherung erst nach explizitem lokalen Save, lokale Revision und Backup. Mehrdateiänderungen benötigen Transaktionsjournal oder gleichwertige nachgewiesene Crash-Recovery; einzelne rename-Operationen garantieren keine Mehrdatei-Atomizität. Falsche Daten → keine Teilmutation. Undo/Restore über bekannte lokale Revision, nicht durch ungeprüftes Git reset.
- State-Modell `clean / dirty / validating / saving / saved / invalid / conflict / readonly`; Status zeigt tatsächlichen Datenstand. Entwurfs- und Rechte-/Publish-Status getrennt. Freigabefelder aus publication.json bleiben serverseitig unveränderlich. Keine neuen personenbezogenen Profiltexte erfinden; keine automatische Veröffentlichung.
- Sicherheitsmodell: Loopback-only Bind, explizite Host- und Origin-Prüfung, CSRF-Token für Mutationen, keine CORS-Wildcards, keine offenen Browser-Proxy-/Upload-Endpunkte. Keine Secrets in Client/Logs. URI-, Payload-, Dateigrößen- und Schema-Limits. Separate Prozess-/Portgrenze zur statischen Preview; keine Schreib-API im öffentlichen Astro-Build. Schutz gegen Symlinks/Junctions, Traversal, falsch kodierte Pfade und TOCTOU soweit möglich; Test auch Windows. Keine Anforderung, den bestehenden Preview-Server zu einem allgemeinen Schreibserver umzubauen.
- Redaktionelle Änderung ist nicht identisch mit Rechtefreigabe. Veröffentlichtes Ergebnis erst nach eigenem Release-Gate. Review-Pakete synthetisch reproduzierbar und bereinigt, private Daten nicht versehentlich enthalten.

## Datenvertrag und Tests
Feld-Abdeckungstabelle je `content/*.json` und Katalogfeld: führende Quelle, lesbar/editierbar, Typ, Validierung, Rechteklasse, Migration, Preview-Komponente, Test. Unbekannte Felder nicht beim Speichern stillschweigend entfernen; Schema-Version und Migration explizit. Neue Komponenten und Felder im Skill und in Dokumentation nachführen.

Mindestens: Save/Reload Roundtrip, 2 Browser/Prozesse mit stale revision, ungültige Referenz/ID, unbekanntes Feld, Schreibschutz, Symlink/Traversal, ungültiger Origin/CSRF, Fehler bei Teilcommit und Recovery, Undo/Redo, Wechsel zwischen Projekten mit dirty state, History und Preview, Zero-Write bei Dry Run, Build/Schema/NoJS-Regression, keine Studio-Dateien/Routen im `dist/` und keine Freigabe. Test an synthetischen Daten, danach explizit zulässige private Kopie. Originale und geschützte Tools unverändert. Browser-Zoom, Fokus, Dialog- und Busy-/Error-Zustände prüfen. Dokumentiere exakt die ausgeführten Tests; kein Voll-WCAG- oder Hosting-Claim.

## Realisierter Vertrag 0.6.1

- studio/controls.mjs erzeugt native DOM-Knoten und den Dialog. Keine HTML-Interpolation von Inhalten. index.html und studio.css bilden die Hülle. app.mjs setzt Übersicht, Liste und Editoren zusammen. Die Website importiert keine dieser Dateien. Die Studio-Galerie ist unter Komponenten erreichbar, die Website-Galerie unter /system/.
- server.mjs bindet ausschließlich an 127.0.0.1. boundary.mjs prüft Host mit Port, Origin, Fetch Metadata und ein zufälliges sitzungsgebundenes CSRF-Merkmal. GET /data verlangt einen eigenen Header, POST /save, /preview und /restore akzeptieren nur JSON bis 256 KiB. Keine CORS-Freigabe. Die CSP der Hülle erlaubt nur eigene Ressourcen. Nur feste Dateien und registrierte Miniaturen werden ausgeliefert. Die Anwendung vertraut lokalen Benutzerprozessen. Sie darf nicht geteilt, weitergeleitet oder als Netzwerkdienst betrieben werden.
- domain.mjs erzeugt aus den fest benannten Originaldateien das Entwurfsformat 1. Das Overlay wird strikt geprüft, auf eine Kopie angewandt und mit validateCatalog vollständig validiert. Dateipfade kommen ausschließlich aus der Konfiguration oder registrierten Derivaten. Gespeichert werden keine Binärdateien, Rohtexte aus Auditregistern oder Freigabefelder.
- store.mjs schreibt in .local/studio-private bzw. .local/studio-fixture. Basisdigest, Elternrevision, laufende Nummer, Datum und Prüfsumme binden vollständige Snapshots. Die JSON-Datei wird exklusiv erstellt, synchronisiert und per Hardlink unter der nächsten freien Nummer atomar sichtbar. Eine gleichzeitige Belegung erzeugt einen Konflikt. Es gibt keinen Mehrdatei-Commit. Abbruch vor dem Link lässt einen ignorierten Rest. Nach dem Link ist eine zweite Bezeichnung nur bei derselben Datei mit gültigem temporärem Namen erlaubt. Kein Git-Reset, kein Überschreiben des Verlaufs. Nur auf lokalen Dateisystemen mit Hardlinks verwenden. Die Historie wächst mit jedem Snapshot und wird vollständig geprüft. Keine Garantie gegen Stromausfall, absichtliche lokale Manipulation oder alle Dateisystemrennen.
- preview.mjs startet scripts/build.mjs mit einem frischen Overlay, dem ursprünglichen Katalog und demselben Asset-Guard. Nur die erzeugte Website wird über scripts/serve.mjs auf dem Folgeport ausgeliefert. Die Vorschau erzeugt temporäre Dateien, aber keine Entwurfsrevision. Die vorherige temporäre Vorschau wird beim Wechsel ersetzt. Nach Prozessabbruch können private temporäre Verzeichnisse verbleiben.
- Zustände erscheinen im Kopf. Ungültige Eingaben bleiben korrigierbar, konkurrierende Änderungen blockieren das Speichern. Ein Wechsel bei ungesicherten Änderungen braucht Bestätigung. Maximal 80 Eingabeschritte pro Bearbeitung. Ein gespeicherter Stand lässt sich als neue Revision wiederherstellen.

## Betrieb und Wiederanlauf ab 0.6.1

Die Wurzel des v1-Verlaufs bleibt bytegleich. Bei alten Snapshots ergänzt die Leseansicht journal aus plates und den eindeutigen Medien-IDs des jeweiligen Beitrags. Erst neue Editor-Speicherungen enthalten die Zuordnung. Alte Browserfenster nach Versionswechsel neu öffnen. Die Artikelreihenfolge bestimmt die Projektion in plates. Archivtext, Quellen und Rechte bleiben gesperrt.

Der erfolgreiche Hardlink ist der Commitpunkt. Auch wenn eine weitere Revision folgt, quittiert der Dienst den eigenen Snapshot. Bei verlorener Antwort fragt das Studio einmal per POST /receipt mit der zufälligen requestId nach. Ohne Nachweis bleibt Überschreiben gesperrt. Bei cleanupPending Studio stoppen, privaten Ordner samt Resten sichern und Linkidentität und Verlauf prüfen. Keine automatische Entfernung fremder oder unbestätigter Dateien. Bei IO_ERROR die Ablage prüfen. Keine kaputte Kette weiterverwenden.

PREVIEW_BUSY erlaubt Wiederholen. REVISION_CONFLICT führt zu Export und POST /compare. Auswahl und aktuelle Revision werden vor Übernahme erneut geprüft. VALIDATION_ERROR liefert für bekannte Felder Pfad und Hinweis. Vollständige JSON-Anfrage einschließlich UTF-8 und Metadaten maximal 262144 Byte, auch beim Vergleich. Bis 4096 UTF-16-Einheiten je Text. Ein besonders großer Vergleich kann das Limit vor dem Speichern erreichen. Dann separat sichern. Maximal 1000 Revisionen oder 64 MiB pro neuer Verlaufskette, zusätzlich Basis, temporäre Dateien und Sicherungen. Ältere Revisionen bleiben erhalten. Kein automatisches Kürzen. 60 synthetische Minirevisionen belegten 18162 Byte. Der Platzbedarf wächst mit der tatsächlichen Snapshotgröße, nicht allein mit der Zahl geänderter Felder.

Ein Vorschauauftrag hat eine UUID. Build maximal 60 s, Serverstart 5 s. Bei SIGINT oder SIGTERM keine neuen Aufträge, eigene Kinder mit SIGTERM und nach 750 ms gegebenenfalls SIGKILL beenden, auf Prozessende warten und nur den eigenen Ordner nach Identitätsprüfung entfernen. Ein fehlerhafter Build lässt die vorherige Vorschau bestehen. Beim Portwechsel auf demselben Port endet der alte Server vor dem neuen Start. Bei Startfehler oder Portkollision kann die Vorschau daher fehlen.

## Basiswechsel im privaten Projekt

Studio stoppen. Vor Änderungen an den Quell-JSONs mit passendem Ausgangsstand arbeiten. Für ältere Ketten ohne basis.json ist die exakte frühere Basis erforderlich. Sie lässt sich nicht aus einem Hash rekonstruieren. Ab der ersten regulären Speicherung erfolgt die Sicherung der Basis im privaten Ordner. Diese Datei enthält lokale Katalogdaten und gehört niemals in Git oder das Review.

```sh
node scripts/editorial.mjs pin main
node scripts/editorial.mjs backup main
node scripts/editorial.mjs list main
node scripts/editorial.mjs export main
```

Backup erzeugt unter .local eine eigene Kopie der Basis und der nummerierten Dateien und prüft die Endrevision durch erneutes Öffnen. Zusätzlich das Originalverzeichnis privat sichern. Zum Rücklesen eine geprüfte Kopie in einen **neuen** Ordner .local/studio-private-gen-rettung legen und bei dazu passender Basis mit STUDIO_GENERATION=rettung starten. Export gibt nur lokal JSON aus und akzeptiert optional den Revisionshash als letztes Argument. Keine Ausgabe in öffentliche Logs.

Nach der Basisänderung zuerst `node scripts/editorial.mjs compare main` ausführen. Die optionale .local/studio-private/selection.json kann revision, choices und mapping enthalten. Beispiel für eine explizite Konfliktwahl

```json
{"choices":{"cases.oase.sections.context":"draft"},"mapping":{}}
```

current wählt die neue Basis, draft den Entwurf. Reihenfolge und Bildlisten sind jeweils eine gemeinsame Entscheidung. Bei geändertem Modulinhalt den alten Schlüssel in mapping explizit dem neuen Schlüssel derselben Arbeit zuordnen. Fehlende oder mehrdeutige Zuordnungen sperren den Transfer. Bei strukturell unvereinbaren Änderungen ist eine redaktionelle Einzelmigration erforderlich. Erneut vergleichen und merged, conflicts und unmapped prüfen. Nur die bestätigte Kennung des aufgelösten Plans verwenden.

```sh
node scripts/editorial.mjs adopt main auswahl FINGERPRINT
STUDIO_GENERATION=auswahl npm run studio
```

Die neue Generation muss frei sein. Die alte bleibt erhalten. Bei Folgeaufrufen auswahl anstelle von main als Quelle verwenden. In PowerShell die Variable vor dem Start über `$env:STUDIO_GENERATION='auswahl'` setzen. STUDIO_FIXTURE=1 schaltet nur die CLI auf synthetische Daten um.

## 0.7.0 · Auswahl und unterbrochene Übernahmen

choices entscheidet ausschließlich aktuelle Konfliktpfade. Für eine entfallene bearbeitete Angabe darf current die Entfernung ausdrücklich bestätigen. mapping verbindet weggefallene Modulschlüssel eindeutig mit vorhandenen Zielschlüsseln derselben Arbeit. Unbekannte, überzählige und veraltete Entscheidungen werden abgewiesen. selection.json erlaubt nur revision, choices und mapping. Nach einer Ablehnung den Vergleich erneut öffnen und veraltete Auswahl entfernen.

Eine bestätigte Übernahme baut die nächste Generation neben dem Ziel in einem privaten .stage-Ordner auf. Erst nach Pin, erster Revision, Rücklesen und erneuter Basisprüfung wird die Quittung geschrieben und das Verzeichnis umbenannt. Vor dem Umbenennen bleibt der Zielname frei. Der alte Entwurf bleibt in seiner bisherigen Generation. Unterbrochene Staging-Ordner privat sichern und den geprüften Vorgang erneut ausführen. Kein automatisches Löschen oder Verwenden solcher Reste. Studio und andere Schreibvorgänge für den CLI-Wechsel stoppen.

Nach ausbleibender Bestätigung bei bereits vorhandenem Ziel zuerst `node scripts/editorial.mjs receipt auswahl` verwenden. Der Befehl überprüft die gespeicherte Revision und gibt Fingerprint und Revision aus. Mit dem bestätigten Plan vergleichen. Bei Abweichung keine Wiederholung auf denselben Namen. Alte Generationen ohne adoption.json bleiben mit list und export lesbar. Ein fehlender benannter Stand wird beim Serverstart abgewiesen. Die Tests simulieren Ausnahmen nach mkdir, pin, commit und Umbenennung. Kein Nachweis gegen Stromausfall oder konkurrierende Manipulation des lokalen Dateisystems.

## 0.8.0 · Grenze der Distribution

Der Revisionsvertrag bleibt unverändert. Studio-Vorschau und private Generationen sind keine öffentlichen Quellen. Die unter INFRA-0.8.0.md beschriebene Projektion nutzt ausschließlich synthetische Eingaben. Die Galerieleiste reserviert in der Vorschau dieselbe Höhe wie auf der Website. Ohne Skripte bleibt sie verborgen. Tests von Recovery, Vergleich, Fokus und Vorschau verwenden isolierte Testgenerationen.

## Private Fotoaufnahme · Delta R10
Originale getrennt sichern. In .local/inbox/demo/ eine statische sRGB-Arbeitskopie ohne eingebettetes ICC-Profil und series.json ablegen.

```json
{"id":"serie-demo","title":"Serie","summary":"Beschreibung","tags":[],"photos":[{"file":"bild.jpg","alt":"Bildbeschreibung","caption":"Titel","rightsBasis":"privater Beleg","selected":true}]}
```

Mit `node scripts/python.mjs scripts/intake.py demo` prüfen. Mindestens eine Auswahl erforderlich. Im neuen Verzeichnis .local/intake-KEY die selection.html lokal öffnen. Die Auswahl als series.json herunterladen, kontrolliert im Eingang übernehmen und erneut prüfen. Für eine weitere Serie den bisherigen KEY als zweites Argument übergeben. Die Vorgängerbytes werden vor Übernahme geprüft. Originale, bestehende Serien und alte Revisionen bleiben unverändert. `SHAYE_INTAKE=KEY npm run studio` verwendet eine getrennte Kette. Hauptbestand weder automatisch aktualisieren noch veröffentlichen.

## Wiederherstellung und Schreibsperre

Die lokale Datei .local/studio-recovery.lock schützt auch einen Neustart ohne --readonly. Private Server prüfen sie beim Start und vor save und restore. Die CLI verweigert pin und adopt. Vergleich, Anzeige und Vorschau bleiben möglich. Der Marker wird nicht durch einen Test, Build oder Versionswechsel aufgehoben. Test- und Fixture-Instanzen sind getrennt. Das Anlegen einer leeren Hauptkette ist keine Wiederherstellung.

Vor Übernahme die gesamte Kandidatenkette extern sichern. Nur in einer isolierten Prüfumgebung basis.json, lückenlose Nummern, base, parent, checksum, Overlay, selection.json und adoption.json lesen und validieren. Bei unvollständiger Basis zuerst die passende Quellfassung beschaffen. Keine .pending-Datei zur Revision umbenennen. Bei Basisabweichung den Vergleich für genau die gewählte Revision prüfen, Konflikte einzeln entscheiden und nur in eine neue benannte Generation übernehmen. Danach Quittung, Neustart und Vorschau abgleichen. Owner-JSON bleibt ein separater Belegentwurf. Keine Freigabe durch bloße Hashgleichheit.

### Windows-Nachweis für den nächsten Gerätewechsel

Zuerst nur das private Inventar und die Bestätigung zu externen Entwürfen übergeben. Fehlende Verzeichnisse als fehlend melden, leere als leer. Keine Ordner anlegen. Nur abweichende oder hier fehlende Bestände separat und verschlüsselt außerhalb öffentlicher Arbeitskopien sichern.

- Unter `.local/` die vollständigen Ketten `studio-private/`, `studio-private-gen-*`, `studio-intake-*` und `backup-*` einschließlich Basis, nummerierter JSON-Dateien, Auswahl, Übernahmeprotokoll, Konfliktkopien und unterbrochener Schreibvorgänge (`.stage-*`, `.pending`). Separat auf gleichnamige temporäre Dateien außerhalb dieser Ordner achten. Nummerierte Testports sind keine Benutzerrevisionen.
- Für Redaktion und Kuratierung `content/`, für Medien und Vorschau unter `.local/` die Bestände `catalog.json`, `raw.json`, `cache_manifest.json`, `media_registry.json`, `public/`, `external_cache/`, `inbox/`, `intake-*` und `preview-*`. Nicht gespeicherte Browseränderungen gesondert melden.
- Für Rechte und Entscheidungen unter `.local/` die Bestände `register/`, `owner-declaration.json`, `attribution-*.json`, `Beleggruppen-R10.json`, `living/`, `uses09.json` und `scope09.json`.
- Außerhalb des Projekts Downloads, Desktop und eigene Sicherungsorte auf `SHAYE-Belege-DRAFT-*.json`, `SHAYE-Entscheidungsentwurf*.json`, Übergabemanifeste und private Archive prüfen. Diese erfasst das Skript nicht.
- Bei abweichendem Git-Stand die Historie mit einem verifizierten Bundle belegen. Zusätzlich Index, Arbeitsänderungen und unversionierte Dateien separat sichern. Der Status im Inventar enthält nur Pfade und Zustände. Keine automatische Zusammenführung.
