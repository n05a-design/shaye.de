# SHAYE V1.0.0-RC1 · Vollständige Anforderungsmatrix

## Design Freeze · 31.12.2026 · HOLD

VR4 gestalterisch akzeptiert. [Alle vier Änderungen bewerten](http://127.0.0.1:4397/system/#design-freeze) · [Bildvergleich](http://127.0.0.1:4397/system/#konsistenz). Produkt d9d371d, Tests 5245820. DF-01 bis DF-03 übernehmen die Nachweise von 753bdff und bf59147. Das Raster wurde zusätzlich bei offenem Index geprüft. Die technische Bildsichtung ersetzt keine persönliche Freigabe.

| ID | Änderung | Nachweis | Umsetzung | Technik | Sichtprüfung | Persönlich |
|---|---|---|---|---|---|---|
| DF-01 | Schriftproben ohne Linie, Begleittext mit Linie | 9 Produktlinks und 4 private Proben in beiden Themes, Tastatur und Maus | PASS | PASS | PASS | UNVERIFIED |
| DF-02 | Große Fotomarke mit gleichfarbiger Kontur | Drei Fotomotive, Eckmarke als Kontrolle, Rückweg und Zwischenbilder, Konturprüfung | PASS | PASS | PASS | UNVERIFIED |
| DF-03 | Ruheposition am Raster, Kontraktion nach rechts | 44 Routen, Pixelvergleich der Startseite bei 17 Breiten in drei Engines, Gegenprobe mit 4em | PASS | PASS | PASS | UNVERIFIED |
| DF-04 | Stabile Header-Zeile und Theme-Wechsel bei offenem Index | 308 Zustandsfolgen, davon 144 mit Theme-Wechsel, Markeninteraktion und Escape. Gegenproben horizontal und vertikal | PASS | PASS | PASS | UNVERIFIED |


## Revision DF-03 und DF-04

Der offene Index setzte den einzigen Theme-Schalter auf order 6 hinter die Indexfläche mit order 5. Dadurch rückten die übrigen Elemente nach rechts. Bei 1366 px sprang der Index um 72 px, bei 320 px um 52,8 px. Die Regel ist jetzt auf die separate Studie D beschränkt. In E ist Platz für klassische Scrollleisten reserviert, damit das Wachstum kurzer Seiten keinen seitlichen Versatz auslöst. Die DOM-Reihenfolge, der bestehende Schalter, Ereignisse und die Gestaltung der Indexfläche sind unverändert.

[Vergleich Dunkel](Nachweise/dark.png) · [Vergleich Hell](Nachweise/light.png). Jetzt bleibt der Schalter im selben oberen Streifen. Unterhalb beginnt unverändert das Raster der Indexlinks. Während der Verengung bleibt der Abstand zwischen der rechten Wortkante und dem Kategoriepunkt optisch stabil.

- tests/df_index.py prüfte beide Themes. Chromium auf 44 Routen, Firefox und WebKit zusätzlich auf Startseite, Kontakt und Schriftübersicht. 20 Breiten der Startseite einschließlich 320, 390, 768, 1024, 1366, 1920 und Zwischenbreiten. 308 Zustandsfolgen mit maximal 0 CSS-Pixeln Verschiebung der permanenten Elemente. Die Gegenproben mit alter Reihenfolge und vertikalem Versatz wurden erkannt. 144 Folgen umfassen auch den Theme-Wechsel im offenen Index, Rückwechsel, Fokus und Escape.
- tests/df_geometry.py mit --open-index prüfte die sichtbaren Kanten in 51 Kombinationen. Höchstens 0,30 CSS-Pixel Abstand vom Raster und 0,34 CSS-Pixel Variation der rechten gerasterten Kante bei dreifacher Auflösung. Nachweise/frames.json zeigt die laufende Breitenanimation und die Positionen über Öffnen, Hover, Rückkehr, Wechsel und Schließen auf der Kontaktseite. Die rechte Textkante blieb unverändert.
- tests/df_index_visual.py ergänzt 42 Aufnahmen. Die 406 bisherigen Bildbelege sind bytegleich übernommen. Die vierteilige Abnahme, Theme-Auswahl, Speicherung, Export und die Trennung von Produkt und Prüfung wurden gezielt überprüft. Die synthetischen Testbindungen wurden an die Ausgabebytes angepasst und geprüft. Keine neue reale Freigabe.
- Gegenüber 753bdff unterscheiden sich nur die beiden CSS-Anpassungen in 45 HTML-Dateien. Die übrigen 610 Ausgaben stimmen bytegenau überein. Unveränderte Nachweise siehe ../SHAYE-DF/DF.md. Die Browserläufe verwendeten überlagerte Scrollleisten. Klassische Betriebssystem-Scrollleisten und physische Geräte sind nicht separat verifiziert.
