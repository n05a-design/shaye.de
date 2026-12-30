# Sichtvergleich · E privat

Chromium mit reduzierter Bewegung, 890 px Höhe, 390 px Dark und 1440 px Light. Alle 44 Seiten wurden nach Schriftladung und Bilddekodierung in Vorschau und Export verglichen. 83 von 88 Aufnahmen waren pixelgleich. Die Koordinaten geben die bounding box der abweichenden Pixel an. Die lokale Diagnosereihe änderte nur den DOM der Testseite.

| Seite | Breite | Bereich x1, y1, x2, y2 | Ursache und Bedeutung |
|---|---:|---|---|
| Downloads | 390 | 0, 398, 390, 884 | Gesperrte Listen entfallen. Der folgende Inhalt und Fußbereich rücken auf. Beabsichtigte Änderung der Seitenhöhe. |
| Downloads | 1440 | 0, 626, 1440, 890 | Wegfall derselben Listeneinträge. Der Fußbereich erscheint früher. Beabsichtigte Verschiebung im unteren Bildbereich. |
| Kontakt | 390 | 0, 630, 390, 778 | Fußzeile mit privater Kennzeichnung und ohne Systemlink. Beabsichtigter neuer Umbruch. Kontaktinhalt unverändert. |
| Suche | 390 | 27, 478, 36, 491 | Trefferzahl 39 → 32. Sieben Lab-Einträge entfallen. Die abweichenden Pixel liegen in der Ziffer. |
| Suche | 1440 | 1295, 519, 1304, 532 | Dieselbe Ziffer im rechten Ausgabefeld. Beabsichtigte Filterung ohne Verschiebung des Rasters. |

In allen fünf Fällen ergab der gezielte Abgleich der entfernten Einträge, der Fußzeile und des berechneten Trefferzählers jeweils null abweichende Pixel. Die beiden Suchproben erforderten zusätzlich die Aktualisierung des Zählers nach der DOM-Änderung. Keine globale Seitenausnahme. Alle 44 Seiten stimmten beim unabhängigen Vergleich von Hauptinhalt, Navigation und Stil nach den dokumentierten Profilunterschieden überein. Die privaten Vergleichsbilder bleiben im lokalen Ordner paired.
