# SHAYE Content Desk V2.4 – Creative Workspace

**Private Arbeitsstudien. PARTIAL / HOLD.** Keine neue Inhaltsdatenbank, kein natives Website-Rendering, keine zusätzliche Webserver-Laufzeit.

## Einstieg

Aktives Projekt öffnen, Arbeitsmedien in der bestehenden Medienbibliothek verbinden, SHA-256 nach Bedarf prüfen, passende Module in der bestehenden Sequenz anlegen. Unter **Bildfolge & Module → Creative Workspace / 2.4** einen der fünf Arbeitsmodi wählen. Die Vorschauparameter, nicht übernommene Auswahl, Schrift-/Videowiedergabe, Token-Auszug und Vergleichsbilder sind sitzungsbezogen. Nur bestätigte Änderungen gelangen in die bestehenden Datenverträge. Vor deren Übernahme wird ein Arbeitsstand im lokalen Projektbestand gesichert. Bei 20 vorhandenen Versionsständen und notwendigem neuem Checkpoint wird abgebrochen, nicht still gelöscht. Externe Recovery-Sicherungen bleiben erforderlich.

## Komposition & Design Review

Abschnitt auswählen. Ein Konzept kann mit vorhandenem Modulbezug, Großformat, asymmetrischem Raster, versetzter Zweiteilung oder Raster, 16:9 / 1:1 / 3:4, engem / normalem / großzügigem Abstand, Cover/Contain und einem Theme-/Breitenmodus studiert werden. Die Vorschau zeigt höchstens 12 Medienreferenzen eines Moduls; das Modul selbst bleibt vollständig. Doppeldeutige Dateinamen werden nicht aufgelöst. Nicht zuordenbare Medien erscheinen als Platzhalter. Desktop/Mobile sind bewusst beschränkte Konzeptbreiten, keine Browser-Emulation. Im Layout wird Systemschrift verwendet, nicht die tatsächliche Rift-Instanz; die separate Schriftprobe kann lokale Schriften verwenden. Layout und Farben sind keine native Komponentenvorschau. Längere Auswahltexte können im schmalen Desktop-Innenlayout visuell gekürzt erscheinen; das native Auswahlmenü enthält den vollständigen Text.

**Inszenierung als Modulhinweis übernehmen** hängt einen gekennzeichneten Konzeptauftrag an die vorhandenen `notes` an, ohne Modultyp, Referenzen, Rechte oder Fit-Feld zu ersetzen. Identischer Hinweis wird nicht nochmals angehängt. Die native Umsetzung bleibt dem Entwicklungsagenten nach Vertragsprüfung vorbehalten.

## Fotografie

Kontaktbogen mit Suchfilter und Seiten (24 pro Seite) aus zur Einbindung ausgewählten Bildreferenzen; Referenz-, Beleg- und Downloadrollen ausgeschlossen. Fehlende lokale Vorschaubytes erscheinen als Platzhalter. Auswahl und Reihenfolge separat bearbeiten; max. 300 Bilder in der Kuratierung, 4000 Zeichen im Modulreferenzfeld. Bestehende Mehrbildmodule übernehmen oder kuratierte Sequenz nach Schutzversion und Bestätigung in einem solchen Modul speichern. Modulwahl folgt der Objektidentität bei Verschiebung und wird bei Entfernung ungültig. Mehrdeutige, doppelte oder ungeeignete Ausgangsreferenzen werden beim Laden abgewiesen. Kein Import in die Foundation, keine Änderung der Originale, keine Rechtsprüfung.

## Typografie

Eine ausgewählte, verbundene TTF/OTF/WOFF/WOFF2-Datei bis 20 MiB laden. Dateisignatur und Browser-FontFace-Laden werden geprüft. Die unkomprimierte SFNT-fvar-Tabelle wird begrenzt und mit Bereichsprüfung ausgelesen; maximal 32 Achsen. WOFF/WOFF2 können bei Browserunterstützung angezeigt werden, aber ihre Achsen werden hier nicht extrahiert. Browser-Sanitizer und fvar-Lesen sind keine umfassende Schriftvalidierung. Größe 16–160 px, Schriftprobe max. 2000 Zeichen, Achsen innerhalb der gelesenen Grenzen. Dark-/Light-Vergleich. Nur für das Schriftfamilienprofil kann die Studie als Text in `fontSpecimens` angehängt werden; keine automatische Übernahme von `fontAxes` als definitive Schriftmetadaten, keine Freigabe und keine Schriftbytes in diesem Text. Schriften werden bei Projektwechsel und ungültiger Medienverbindung entfernt. Das Paket enthält keine Schriftdateien; Testglyphen werden im Test generiert.

## Moving Image

Eine ausgewählte, verbundene Videodatei bis 256 MiB lokal öffnen. Keine externe Anfrage und kein Autoplay. Gültige vom Browser gelieferte Dauer ist Voraussetzung der Zeitplanung. Start, optionales Ende, Posterzeit und bestehende Bildreferenz festlegen. Posterzeit muss innerhalb des Clipbereichs liegen; Ende muss nach Start liegen. Native Controls für Wiedergabe/Seek, Clip wird nicht geschnitten. **Aktuellen Frame privat als PNG sichern** erzeugt nur bei pausiertem, dekodiertem, nicht seekendem Video einen Download bis 40 Megapixel, ohne das Bild im Projekt zu registrieren. Posterbild für eine spätere Website-Nutzung separat bewusst als Medium hinzufügen, prüfen und zuordnen. Clipplanung wird als Hinweis in `sequenceNotes` und ein Poster als `posterRef` übernommen. Keine automatische Medienfreigabe. Video wird beim Verlassen des Arbeitsmodus / Bereichs oder Projektwechsel beendet und der URL widerrufen. Browser- und Codec-Abhängigkeit, keine Transkodierung und keine garantierte Wiedergabe der Foundation; geprüft wurde synthetisches VP8-WebM in Chromium.

## Foundation-Referenz

Historischer lesender GitHub-Abgleich: `n05a-design/shaye.de`, Ref `5711d7e`, `foundation/src/styles/system.css`, vom Connector gemeldete Datei-ID `190343e97852b8c123f594cf4c27eb85e307c5b02b93578ebfe5d54a38456f18`. Historische Komponentenbezeichnungen: Case.astro, Foundry.astro, Gallery.astro, Media.astro, Software.astro und Tester.astro; keine Aussage über aktuelle Schnittstellen.

| Token | Dark | Light |
|---|---|---|
| paper | #121212 | #e0e0e0 |
| surface | #323237 | #f9f9f9 |
| ink | #e0e0e0 | #2c2c2e |
| accent | #fedb43 | #2c2c2e |

Aktueller lokaler Quellstand nicht verfügbar. Auf dem eigenen Rechner nach Prüfung von AGENTS.md, Skills, HEAD/Branch und Arbeitsbaum im ausdrücklich gewählten sauberen Foundation-Repository:

```sh
python creative_reference.py /Users/shaye/Developer/shaye-foundation /PRIVATE-PFAD/creative-reference.json
```

Windows: die beiden tatsächlichen absoluten Pfade in Anführungszeichen setzen. Python, Git und ein Ziel-Dateisystem mit Hardlink-Unterstützung sind für dieses optionale CLI erforderlich, nicht für die Website oder Desk. Ziel liegt außerhalb des Quellrepositorys, existierendes Ziel wird nicht überschrieben; nur unterstützte eindeutig vorhandene `src/styles/system.css` oder `foundation/src/styles/system.css` und dort jeweils vier eindeutige literal-hex Tokens im Dark-/Light-Root-Block akzeptiert. Abweichende Struktur führt zum Abbruch. Das CLI ermittelt Git-HEAD, SHA-256 der CSS-Bytes und Komponentennamen; erzeugt einen UTF-8-JSON-Wrapper mit String `payload` und SHA-256 dieses Strings. Der Desk prüft die Bytebindung und das enge Schema. Keine CSS-Datei, kein freies HTML und keine JavaScript-Ausführung aus importierten Referenzen. Hash ist Integritätsnachweis, kein Herkunfts-, Signatur-, Freigabe- oder Authentizitätsnachweis. Ein Import kann nur den Farb-/Komponenten-Auszug ändern, nicht den verbindlichen Foundation-Intake-Vertrag oder die Website. Aktuelle Quelle ggf. unabhängig auf dem lokalen Gerät vergleichen.

Zwei autorisierte lokale PNG-/JPEG-/WebP-Renderbilder (bis 20 MiB, nach Dekodierung bis 40 Megapixel) können getrennt von der Konzeptvorschau verglichen werden. Keine automatische Verbindung zu einem Host, keine automatische Browseraufnahme; Route, HEAD, Viewport und tatsächliche Herkunft selbst prüfen. Screenshots werden nicht im Projektbestand, Recovery oder Intake gespeichert, bei Projektwechsel bzw. expliziter Entfernung freigegeben.

## Verträge, Tests und Wartung

Draft 1.6, Workspace 1 inkl. Lifecycle, Recovery /1, Intake /2, Bridge und Empfängerverifier bleiben unverändert. Neue Studien werden ausschließlich über bestehende Felder `notes`, `refs`, `fontSpecimens`, `sequenceNotes`, `posterRef` gespeichert. Private Vergleichsdateien und Token-Referenzen gelangen nicht automatisch in Agentenpakete. Bestätigte Notizen / Medienreferenzen müssen wie bisher ausdrücklich ausgewählt, zulässig und vor Export geprüft werden. Keine automatische Rechteerhöhung; Release HOLD.

`tests/creative.py` prüft elf Gruppen (CLI, Negativfälle, Komposition, Foto, stabile Modulwahl, doppeldeutige Referenzen, Token-/Bildimport, lokale variable synthetische Schrift, WebM und Frame-Download, Ressourcenisolation, Responsive Matrix). `tests/creative_delivery.py` ergänzt zwei echte Rundläufe für Agentenpaket /2 und V2.4↔V2.3-Recovery. FontTools erzeugt die Testschrift zur Laufzeit; ffmpeg mit libvpx erzeugt Testvideo. Die Webanwendung benötigt keines dieser Werkzeuge. Die historische CSS-Quelle wurde lesend über GitHub untersucht; der CLI-Nachweis nutzt ein synthetisches Git-Repository. Physische Geräte, echte native Foundation-Ausgabe, tatsächliche Rift-Schrift, WOFF2-Achsen, weitere Codecs, native Browserpersistenz und reale persönliche Abnahme bleiben offen.
