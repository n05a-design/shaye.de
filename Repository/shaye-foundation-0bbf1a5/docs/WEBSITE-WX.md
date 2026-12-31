# SHAYE · Website Experience WX01–05

28.12.2026 · development · 0.9.0 + R10 Delta · private Umsetzung · HOLD

[Website](http://127.0.0.1:4328/) · [B](http://127.0.0.1:4328/#home-b) · [C](http://127.0.0.1:4328/#home-c) · [Studio](http://127.0.0.1:4336/) · [Startanleitung](../README.md)

## Vom ersten Eindruck zum Kontakt

- **WX01.** „Arbeiten“ führt zur gesamten Auswahl samt Archiv. „Selected Work“ benennt die kuratierte Startansicht. „Software“ behält die Adresse `/projects/`. Fotografie, N05A Type Foundry, Journal und Lab bleiben eigenständige Ziele. Desktop und Menü verwenden dieselbe Reihenfolge. Keine geänderte Weiterleitung.
- **WX02.** Der Name rückt aus der kleinen Beschriftung in die erste typografische Ebene. Der Wechsel innerhalb des Namens lässt „von“ leichter stehen. A verbindet Werk und Positionierung, B betont Schrift, C Fotografie. Der erste Titel folgt der Kuratierung. Drei vorhandene Motive führen in der privaten Ansicht zur Fotografie. Der direkte Aufruf von B und C berücksichtigt die Zielansicht bereits beim Einstieg.
- **WX03.** Die archivierte Oase-Seite verbindet Logo, Farben und Mission. Im vorhandenen Material mit sechs Motiven führt die blau gefasste Zeichenwelt über Palette und Schrift zum Ablauf und zum breiten Schlussmotiv. Die Linie mit drei Punkten greift die Umlaufbahn auf. SHAYE Design zeigt im Altbestand Entwurf, Umsetzung und Prototyp. Die 13 vorhandenen Motive erlauben einen anderen Rhythmus. Der historische Schriftzug steht neben einer gelben Titelspalte, Konstruktionsansichten und Gegenüberstellungen tragen die weitere Erzählung. Die tatsächlichen Module bleiben im Studio angeordnet. Beide Seiten bieten Sprünge in Kontext und Bildstrecke sowie am Ende Profil und Kontakt. Keine neue Zuschreibung von Leistungen.
- **WX04.** Name, Positionierung, privates Porträt und Kontakt stehen zusammen. Bestätigte berufliche Einträge können hinzukommen. Das Profil führt zu den Disziplinen zurück. Der Hinweis zum historischen Mailkontakt steht vor der Adresse und beschreibt den Link auch für assistive Technik.
- **WX05.** Sprungziele mit Anzahlen sowie unterschiedlich gewichtete Raster unterscheiden Auswahl und Archiv. Berufliche Arbeiten erscheinen bei geeigneten Datensätzen separat. Bei Serien bleiben alle sechs Darstellungsarten als beschriftete Gruppe erhalten. Das erste Bild gewinnt Platz, ohne einen zusätzlichen Menüschritt einzuführen.

## Gerenderter Vergleich

Ausgangspunkt d46ba4759aa1. Aufnahmen vor der ersten Änderung und nach dem letzten Website-Build in Chromium, hell, de-DE, reduzierte Bewegung, DPR 1, 390 × 844 und 1440 × 900. Pro Stand 24 Ansichten und 18 Ganzseiten. Neben den oben genannten Seiten auch Menü, Kontakt, Software, Fotografie und Architektur. Desktop zeigt die normale Kopfzeile, mobil das geöffnete Menü. Schriften vor der Aufnahme abgewartet, für Ganzseiten Bilder vollständig nachgeladen. Die private Datei `Vergleich.html` verwendet die lokalen Ordner `before` und `v3`. Bilder und Aufnahmeskript bleiben außerhalb von Git.

| Beobachtung | Vorher | Nachher |
|---|---:|---:|
| Arbeiten, Seitenhöhe Desktop | 4.770 px | 2.820 px |
| Arbeiten, Seitenhöhe mobil | 3.678 px | 3.841 px |
| Architektur, erstes Motiv mobil, ungefähr | 440 px | 358 px |
| Architektur, erstes Motiv Desktop, ungefähr | 542 px | 321 px |
| Größte Summe der erfassten Layoutverschiebungen je Aufnahme | 0,024 | 0,027 |

Die Kopfzeile gibt dem Namen auf dem Smartphone mehr Gewicht, ohne das erste Motiv aus dem Bild zu schieben. Die Projektseiten lassen sich bereits am ersten Bildschirm auseinanderhalten. Oase beginnt mobil mit Text, SHAYE Design mit dem historischen Zeichen. Das Archiv nutzt breite Bildschirme deutlich besser aus. Mobil braucht die Orientierung mehr Höhe, die Sprünge sparen Scrollwege. Das Porträt macht das Profil persönlicher und verlängert es. Die gemessenen Verschiebungen sind Labormomentaufnahmen, keine Felddaten. In beiden Serien jeweils keine horizontale Überbreite und keine defekten sichtbaren Bilder.

**Bildgrenze.** Bei Architektur werden für das erste Bild 834 Quellpixel auf bis zu 1.296 CSS-Pixel verteilt. Schon bei DPR 1 fehlt Detailauflösung. Schärfe bei großer Darstellung bleibt offen. Der erste geprüfte Werkteaser liefert bei DPR 2 dagegen 1.800 Pixel für rund 742 CSS-Pixel.

## Technische Nachweise

Die Website lokal bauen und auf 4328 starten. Für die Browserläufe `SHAYE_PREVIEW_URL=http://127.0.0.1:4328/` verwenden. Die Python-Tests nutzen die eingerichtete Projektumgebung.

| Ausgeführt | Ergebnis |
|---|---|
| `npm run check`, `npm run build`, `npm test` | 28 Dateien ohne Astro-Befund, 51 Seiten, Vertrags- und Migrationstests bestanden |
| `npm run browser`, `npm run visual` | 234/234 Browserfälle, 65/65 Funktionen, 1.008/1.008 Layoutfälle in Chromium, WebKit und Firefox, 320 bis 1.920 px, beide Farbschemata und Bewegungseinstellungen |
| `npm run nojs`, `npm run graph`, `npm run probes` | 51 Routen ohne JavaScript, fünf private Ausschlüsse, Abhängigkeiten und Schutzgrenzen bestanden |
| `tests/studies.py`, `tests/website_focus.py`, `tests/focus07.py` | 63 Studienfälle, 54 Fokus- und Sichtbarkeitsfälle, 30 Randprüfungen einschließlich Galerierückkehr |
| `python -BO tests/website_wx.py` | Chromium in beiden Größen und Farbschemata. Tastaturwege, Anker, Archivbreiten, sechs Modi und Kontakthinweis. Keine axe-Befunde auf den geprüften Ansichten |
| `npm run qa:studio`, Vorschau aus dem aktiven Studio | Isolierte Tests einschließlich Revisionen, Wiederherstellung und Vorschau bestanden. Auf 4337 die geänderte Projektseite nachgewiesen. Entwurf, Revision und Verlauf vor und nach dem Vorschauaufruf identisch |
| `tests/quality08.py`, `tests/gallery08.py after` | Aktuelle Bildstichproben und Galeriemessungen, frühere Labordaten nur Vergleichsbasis |
| `tests/distribution08.py`, `routes08.py`, `rollout09.py`, `negative09.py` | Synthetische Distribution und Umschaltprobe, drei WebM-Wiedergaben, elf Manipulationen abgelehnt. Nach falschem Pfad mit dem vorgesehenen Ordner namens `.local` separat geprüft. Keine Route aktiviert |
| `npm run focus:r06` | 36 Tastaturprüfungen bestanden |
| `python -BO tests/synthetic10.py`, `python -BO tests/receipt10.py` mit privatem Nachweisordner | 180/180 Browserfälle, 479 einzeln zugeordnete Ablehnungen und acht verworfene Belegmanipulationen. Der erste Lauf erkannte den veralteten Sollwert 476. Zwei Home-Felder und eine Projektsignatur erhöhen die synthetischen Nutzungen von 390 auf 393. Nach Korrektur des Sollwerts vollständig wiederholt |

Die Eingabe- und Ausgabeprüfsummen wurden für die isolierten Testausgaben neu verglichen. Die geänderte CSS-Datei und die davon abhängigen HTML-Dateien ändern die Bindungen. Es gibt keine zusätzlichen synthetischen Ziele und keine neue Freigabe. Der private Nachweis erfasst Namen und Positionierung auf Home sowie die Signatur der Projektseiten. Das neu erzeugte lokale Entscheidungsregister hat 4.507 Einträge und null Freigaben.

## Preflight 10 und Abschluss 22

- **Vorab 1–5.** Vorhandene Navigation, Karten, Profil, Module und Galerie geprüft. Ziel WX01–05 gemäß Eigentümervorgabe. Die Gestaltung folgt den Arbeiten. Keine dauerhafte Auswahl, kein Ausbau des CMS.
- **Vorab 6–10.** Sauberer SHA-256-Ausgangsstand auf development, 90 Commits. Views und CSS sowie Nachweis der Nutzungen betroffen. Vier SHAYE-Skills und qualifizierte Glide-Regeln geprüft. Git-Bundle vorab verifiziert. Keine Datenmigration. Visuelle, technische und redaktionelle Abnahme getrennt.
- **Abschluss 1–4.** Umsetzung oben, bestehende Daten- und Importgrenzen. Gemeinsame Komponenten, [Designrollen P1–P6](DESIGN_RICHTLINIEN.md), kein neues Galerieelement.
- **5–8.** Prüfungen oben, Sicherung und unveränderte Basisrevision 0. Kein Wechsel von Website-, Studio- oder Schemaversion.
- **9–12.** Bestehendes Systemregister, kein neuer Komponententyp oder neues Feld. README und deutsche Wege angepasst. Keine neue Sprachfreigabe. Design- und QA-Skills samt Spiegeln ergänzt.
- **13–15.** Prüfsummen der Testprofile aktualisiert. Keine neuen Abhängigkeiten, Lizenzen oder Medien. Privater Bildvergleich außerhalb der Repositorys. Glide-Abgleich in glide_sources.json und GT17, keine Übernahme fremder Laufzeit.
- **16–20.** Roadmap, Änderungsprotokoll und Projektstand aktualisiert. Entscheidungslage bleibt offen. Browserautomation ersetzt keine native Geräteabnahme oder persönliche Sichtung.
- **21–22.** Lokaler Quellstand und Nachweise getrennt. Commit über `git log -1 -- docs/WEBSITE-WX.md` ermitteln. Kein Review-Paket für die Veröffentlichung, kein Push oder Deployment. HOLD.

## Entscheidungen für die Sichtung

1. Welche Gewichtung von Name, Werk und Schrift oder Fotografie überzeugt bei A/B/C? Die Reihenfolge bleibt veränderbar.
2. Welche eigene Gestaltungsentscheidung lässt sich je Referenz mit einem konkreten Bild und belegtem Text präzisieren?
3. Soll die Architekturaufnahme kleiner stehen oder liegt eine größere Originaldatei vor?
4. Welcher Kontakt ist aktuell? Welche beruflichen Arbeiten, Rollen und Medien dürfen getrennt für Bewerbung und Öffentlichkeit verwendet werden? Ebner bleibt bis zur Klärung ohne neue Darstellung.
