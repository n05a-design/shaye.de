from pathlib import Path
import shutil
def top(path,block):
 p=Path(path)
 head,tail=p.read_text().split('\n',1)
 p.write_text(head+'\n\n'+block.strip()+'\n'+tail)
top('docs/ENTSCHEIDUNGEN.md','''## Verbindlicher Rahmen für die Nachabnahme

Variante E – Experimental / Immersive. Expressivität in der Inszenierung. Stringenz im System. Zusätzlich zu den unten bestätigten Einzelentscheidungen gelten unbeschnittenes Profilbild, individuelle Case Studies, gleichwertige mobile Gestaltung, Vermeidung redundanter Elemente und Dark wie Light. Sichtprüfung sämtlicher Lösungen weiterhin offen. Eine neue Beurteilung folgt ausschließlich aus persönlichen Rückmeldungen.

Die konkrete Schriftkompensation, Achsenstufen, Wrapper, CSS-Breakpoints, Galerie-Modusnummer und Abstände sind technische Mittel für diese Ziele. Die Reihenfolge der Motive, der aktuelle Bildbestand und die konkrete Kontaktwirkung bleiben der persönlichen Sichtung vorbehalten. Fehlende Inhalte und offene Rechte siehe folgende Liste. Frühere Alternativen und Studien ändern den Stand nicht.''')
top('AGENTS.md','''**RC1 · Freeze.** Nächster Schritt ist die persönliche Sichtung. Vor weiterer Änderung Befund, betroffene Route, Rolle und Entscheidung in docs/ENTSCHEIDUNGEN.md und docs/DESIGN_RICHTLINIEN.md abgleichen. Neue Korrekturen gesammelt auf neuem Stand. Eingefrorene Ausgaben, Belege und Browserprotokolle nicht überschreiben. E ist maßgeblich. Technische Abnahme, Gestaltung, Inhalte/Rechte und Freigabe getrennt abschließen.''')
top('PROJECT_STATE.md','''**Abnahmereferenz a0f94cf · HOLD.** Entwicklung auf development. Der private Einstieg ist [System](http://127.0.0.1:4365/system/), die [Website](http://127.0.0.1:4364/) ist eigenständig. [Start, Nachabnahme und Pflege](SHAYE_BEDIENUNG_UND_WARTUNG.md). [E-Vertrag](docs/DESIGN_RICHTLINIEN.md). Eigentümersichtung und neue Inhalte stehen aus. Die folgenden Stände sind historische Belege.''')
top('ARCHITECTURE.md','''**RC1 · E.** Die Paketbasis bleibt 0.9.4. validateCatalog → Astro → variants/build.py → statische E-Dokumente. write_error entfernt strukturierte Daten der Startseite. scripts/synthetic10.py prüft deren Ausschluss. Nur render_generation → compare_headers ergänzt den privaten Bereich um review.html, review.js und review.css. Alle drei Quellen sind in der Studienidentität enthalten. Die Produktprojektion liest sie nicht. Die Live-Ansicht nutzt den separaten Produktursprung, Notizen sind an Origin und Commit gebunden. Die Studiengeneration bleibt vom content-Snapshot getrennt.''')
top('ROADMAP.md','''**Aktuell · a0f94cf · HOLD.** Zuerst [persönliche Nachabnahme](http://127.0.0.1:4365/system/#nachabnahme) einschließlich neuer Beobachtungen. Danach ein gebündelter Korrekturauftrag. Keine selbstständigen Designänderungen am Freeze. Inhaltserweiterung und reale Freigaben bleiben getrennt.''')
top('CHANGELOG.md','''## V1.0.0-RC1 · Private Nachabnahme

- E-System mit Live-Breiten, Schriftrollen und lokalen, exportierbaren Prüfnotizen je Stand.
- K-Grenze im Rift-Tester benannt. Fehlerdokument ohne geerbtes JSON-LD. Synthetische Pins an den geprüften Ausgabediff angepasst.
- Portable RC1-Prüfungen, korrigierter Schnittwechseltest und synthetischer Pflegeablauf. Keine Migration der Inhalte oder Freigabe.''')
top('docs/REDAKTION.md','''**RC1.** [Pflege in Kürze](../SHAYE_BEDIENUNG_UND_WARTUNG.md) und [aktive E-Vorschau](http://127.0.0.1:4365/system/). Frühere Vergleichsports unten gehören zu ihren Studiengenerationen.''')
top('SHAYE_BEDIENUNG_UND_WARTUNG.md','''## RC1 · Persönliche Sichtung

[Privates System](http://127.0.0.1:4365/system/) öffnen. Unter „Live prüfen“ Seite und Breite wählen. Das Fenster zeigt echte CSS-Pixel, bei Überbreite seitlich scrollen. Theme im Fenster separat wechseln. Mit Tab, Escape und Touch-Schaltern prüfen. Im Vergleich zuerst den Gesamteindruck, dann Lesbarkeit, optische Größen und Grundlinien, Abstand und Bewegung, Bildausschnitt, Eigenständigkeit der Arbeiten sowie Profil und Kontakt bewerten.

[Nachabnahme](http://127.0.0.1:4365/system/#nachabnahme) verbindet Originalausschnitt oder V0.9.4 mit dem RC1-Beleg. „Bereich öffnen“ führt zur Live-Seite, bei Punkt 01 zur internen Studie. Index öffnen, bei Oase bis zum vierten Motiv schalten und die Schriftlinks auch per Tab prüfen. Pro Karte Datum, OFFEN / AKZEPTIERT / KORREKTUR, Wunsch und Screenshotnamen erfassen. „Punkt ergänzen“ nimmt weitere Beobachtungen auf. Nur ein Fenster zum Bearbeiten verwenden. „Protokoll sichern“ lädt den Stand als JSON herunter. Speicher ist browser- und commitlokal, beim Löschen der Websitedaten oder im privaten Fenster können Notizen verloren gehen. Kein Upload, kein automatischer Import oder Freigabeschritt.

Der lokale Lieferordner SHAYE-RC1-Freeze enthält start.command. Bei laufender Sitzung zuerst die dortige Anleitung beachten. Die Produktseite auf 4364 kennt keine Studien. 4365 ergänzt ausschließlich im privaten Kontext Studien und Bildbelege. Auf einem eigenen Android-Gerät mit autorisiertem USB-Debugging kann man mit adb reverse tcp:4364 tcp:4364 die Website auf dem Gerät unter http://127.0.0.1:4364/ öffnen. Danach adb reverse --remove tcp:4364 ausführen und Debugging deaktivieren. Für iOS nur eine vorab eingerichtete vertrauliche Verbindung zum eigenen Rechner nutzen. Ohne solche Verbindung eine getrennte Freigabe planen, befristet, nur für das Testgerät mit Zugriffsschutz und Firewall, ausschließlich site-private. Niemals den gesamten Lieferordner oder den Systemport ins Netz stellen. Hochformat, Querformat, Schriftvergrößerung, Browserleisten und echte Gesten prüfen.

## Neue Arbeit vorbereiten

1. Einen privaten Ordner je Arbeit anlegen. Titel, Kurzbeschreibung, Jahr, eigener Beitrag, belegte Ergebnisse, gewünschte URL und Reihenfolge mitgeben. Originale behalten. Pro Datei Quelle, Nutzungserlaubnis, Alternativtext, Bildunterschrift und gegebenenfalls Sperrfrist notieren. Rechte vor Weitergabe klären. Unklare Downloads gesperrt lassen.
2. Für große Bilder möglichst mindestens 1800 Pixel Breite liefern. Der Import begrenzt die Stufen 480/960/1800 auf die Quellbreite. Für Fotoserien statische JPG/JPEG, PNG oder WebP als sRGB-Arbeitskopie ohne eingebettetes ICC-Profil, maximal 100 MB je Datei. Keine Originale überschreiben. Für Film WebM, Poster und gewünschte Reihenfolge vorbereiten.
3. Hero und Fokuspunkt markieren, Desktop und schmalen Ausschnitt prüfen. Für Designprojekte Einleitung, Kontext, Referenzen, Bildfolge und Abschluss frei kombinieren. Zur Wahl stehen cover/split/poster als Einstieg, overview, palette, type, full, comparison, grid, process, sketch, moodboard, spreads, video, system und closing. Bei Vorher/Nachher erst die Reihenfolge festlegen. Galerieziele #tafel-N folgen der Bildposition, daher nach Umordnung alte Ziele prüfen.
4. Eine neue Seite wird an der Quelle aufgenommen. Stable ID und Slug, Katalogbilder, editorial, layouts und captions zusammen prüfen. Hero über site.heroSlides mit Ziel, Asset und Alt zuordnen. Beiträge benötigen postCovers, journal und plates. Schriftstudien brauchen autorisierte Fonts, hashgebundene Variante, Elternfamilie, Primärschnitt und Partner in familyConfig. Software mit belegtem Versionsstand und Screenshotquelle, digitale Kunst mit zugeordneten Medien anlegen. Titel und Kurztext speisen die Metadaten. Für Fotoserien gibt es den Auswahlimport in [Redaktion](docs/REDAKTION.md).
5. In der lokalen Studio-Sitzung die aktuelle Revision öffnen, Projekttexte, Bildunterschriften oder Journaltafeln bearbeiten, registrierte Bilder zuordnen und Mehrbildfolgen sortieren. Den Einstieg beibehalten. Vorschau prüfen, ausdrücklich speichern und nach erneutem Öffnen kontrollieren. Neue Dateien, neue Familien, zusätzliche Module und Hero-Motive brauchen eine Änderung der Quelle. Die kuratierten Arbeiten im Studio sind eine eigene Auswahl. Bei Konflikten den neuen Stand vergleichen und keine ältere Revision darüber schreiben.
6. Einen neuen privaten E-Build getrennt vom Freeze prüfen. Links, Titel, Bildtexte, Video, beide Themes, 320 und 1440 px, Tastatur, ausgeschaltetes JS und alte Sprungziele beachten. Der Studio-Entwurf wird weder automatisch zur Website noch zur Veröffentlichung.

## Entwicklungsumgebung und gezielte Prüfungen

package.json verlangt Node ab 22.23.4 und npm ab 9.6.5. Geprüfte lokale Kombination Node 26.15.1, npm 11.21.3 und Python 3.12. Vor dem Neubuild npm ci nach Lockfile, Python-Umgebung .local/venv mit requirements.txt und über deren Python -m playwright install chromium firefox webkit einrichten. Vollständiger Cache oder Netzwerk für die Installation erforderlich. Privater Katalog und registrierte Medien müssen separat vorliegen. Das statische Webroot benötigt diese Werkzeuge nicht.

Für die beiden RC1-Skripte je Lauf SHAYE_RESULTS als neuen absoluten Ordner außerhalb von Git setzen. Website und System lokal auf 4364/4365 starten. Mit .local/venv/bin/python tests/verify_rc1.py --contracts-only die ergänzten Verträge ausführen, ohne Parameter bei breiter Regression. tests/adversarial_audit.py benötigt zusätzlich SHAYE_RC1 als Lieferordner, SHAYE_V094 als früheres statisches Webroot und den freien Port 4369. node tests/maintenance.mjs prüft vorbereitete synthetische Quellen im Studiomodell. tests/intake_studio10.py prüft separat die tatsächliche Aufnahme und Speicherung einer Fotoserie. Alle Prüfberichte und Screenshots bleiben privat.

## Frühere Bedienhinweise zur Paketbasis''')
for name,line in {
'design':'RC1 E gemäß docs/DESIGN_RICHTLINIEN.md. Bei Rift über 450 nur Breite 0, auch in Zwischenbildern. .flw-wrap als Wort, .flw-cap als Initiale. Größenrollen getrennt, Ulmer Filled außerhalb des variablen Testers. Echte E-Seite mit langen Inhalten, Zoom und Bewegung aus prüfen.',
'governance':'RC1-Freeze gemäß PROJECT_STATE.md. System, Einzelwerk, private Studie und Eigentümerentscheidung unterscheiden. Übernahme nur nach dokumentierter Entscheidung. Persönliche Sichtung und HOLD getrennt führen.',
'studio':'RC1-Pflegegrenzen gemäß SHAYE_BEDIENUNG_UND_WARTUNG.md. Quellregistrierung, Draft und statische Ausgabe trennen. tests/maintenance.mjs und tests/intake_studio10.py betreffen unterschiedliche Ebenen.',
'qa':'RC1 gemäß SHAYE_BEDIENUNG_UND_WARTUNG.md. tests/verify_rc1.py --contracts-only für Schriftrollen, 404, ARIA, Porträt und Bewegung. Bei breitem Eingriff beide RC1-Skripte. Lokale Belege nie in Review übernehmen. Nachabnahme mit neuen, unbewerteten Browserdaten prüfen.'
}.items():
 p=Path('.agents/skills/shaye-'+name+'/SKILL.md')
 p.write_text(p.read_text().rstrip()+'\n\n'+line+'\n')
 shutil.copyfile(p,Path('.claude/skills')/p.parent.name/p.name)
