# SHAYE 0.9.3 · Owner Acceptance & Release Preparation

**HOLD.** E bleibt die einzige gewählte Komposition. Die lokale Prüfung, die persönliche Entscheidung und der Auftrag zum Upload sind getrennte Schritte.

| Zweck | Aufruf | Ergebnis |
|---|---|---|
| Entwicklung | npm run build und node variants/start.mjs mit frischem SHAYE_STUDIES | Vorschau mit System und Lab |
| Synthetischer Vertrag | npm run release -- --synthetic | 18 Seiten, 27 Dateien |
| Privates Portfolio | npm run release -- --private-static | 44 Seiten, 404, 655 Dateien |
| Öffentliche Prüfung | python -B tests/test_public_release.py | 18 Testseiten, 404, 28 Dateien, HOLD |
| Autorisierter Export | npm run release -- --public | Gesperrt, solange ein Beleg fehlt |
| Standard | npm run release | Bisherige Sperre und bestehende Policy-Prüfung |

Die drei statischen Modi verwenden den E-Renderer in variants/build.py. Die private Ausgabe übernimmt die vorläufige Auswahl. Das öffentliche Profil verwendet ausschließlich die für Distribution markierten Motive, genehmigte Texte und die ausgewählten Abhängigkeiten. Test- und Projektversion sind getrennt. Das interne Astro-Projekt behält den qualifizierten Paketwert 0.9.2 des bestehenden Testvertrags. Die Foundation steht auf 0.9.3.

## Persönliche Abnahme

Im lokalen Vergleich unter /system/#vergleich Index, Header, Schreibweise, Motive mit Reihenfolge und Profilquelle sichten. Entscheidung je Punkt festhalten. Das Studio dient der Redaktion. Entwurf, Vorschau und geprüfte Basis getrennt halten. Für jede Verwendung Quelle, Zweck und Beleg dokumentieren. Den Auftrag für den konkreten Webroot erst nach eigener Prüfung erteilen.

## Freigabevertrag

1. Eine getrennte, gesicherte Arbeitskopie verwenden. Aktive private Basis und HOLD-Register erhalten. Freigegebene Redaktion und geprüften Katalog dort über die gepflegten Eingangswege übernehmen. Ausgewählte Seiten benötigen published und cleared. Bei Case Studies Herkunft sowie vorhandene Rollen und Ergebnisse bestätigen. Profilangaben und Softwarebelege prüfen. Der Medienbestand bleibt technisch HOLD. Jede ausgewählte Ressource und ihre Verwendungen benötigen cleared. Private Downloads sind ausgeschlossen.
2. In content/publication.json Version 0.9.3, approvedRoutes als Slugs mit leerer Zeichenfolge für Home, approvedFiles als exakte HTML-Pfade und approvedAssets als Liste aus path, sha256 und rights mit Wert cleared eintragen. Pfade relativ zum Webroot. Recht und Kontakt sind Pflicht. Die Auswahl muss alle Ziele, Schriftvarianten und Medien schließen.
3. Das Profil enthält distribution true, origin https://shaye.de und legal mit den endgültigen Texten imprint und privacy. In einer privaten Prüfung mit public_release.select und snapshot.render_pair die ausgewählte Komposition prüfen. Die zwei Builds müssen identisch sein. Die private Prüfkopie im isolierten Arbeitsbereich behalten. Die gesamte Eingangsbindung einschließlich Lockfile und Medien prüft der Adapter erneut.
4. Eine externe Freigabe mit scope PUBLIC, owner, evidence, expires als ISO-Datum, revoked false, profile, snapshot als kanonischem SHA-256 des Manifests, approved als vollständiger Zuordnung manifest.uses und outputs als vollständiger Dateihashliste benötigt eine tatsächliche Eigentümerentscheidung. Die Prüfhashe allein sind keine Freigabe. Die Zuordnung enthält für jede konkrete Position einen Hash der Position und des Werts. Die Ausgabe bindet zusätzlich alle gerenderten Bytes und den Linkgraphen.
5. Nur nach Zustimmung den Freigabebeleg in .local/public-release.json und den unabhängig festgelegten kanonischen Hash in ~/.config/shaye/public.sha256 hinterlegen. Beide Dateien benötigen private Dateirechte, etwa 0600. Die Kanonisierung erfolgt mit projection09.sha. Der Hash ist eine lokale Vertrauensgrenze und keine digitale Unterschrift. Die Kontrolle über den externen Pin muss beim Eigentümer liegen. Ein kompromittiertes Benutzerkonto oder veränderter Programmcode liegt außerhalb dieses Modells.
6. npm run release -- --public prüft vor und nach dem Rendern. Bei Abweichungen endet der Lauf ohne autorisiertes Manifest. Nur die Ausgabedateien des bestätigten Laufs zählen. Ein Widerruf erfordert die Sperre des Pins und die Rücknahme bereits übertragener Dateien. Ein neuer Stand benötigt eine neue Entscheidung.

Die synthetische Freigabe lebt ausschließlich im Test. Ihr Scope und ihre Origin sind getrennt. Der reguläre CLI-Aufruf liest weder Testfreigaben noch alternative Freigabepfade aus Argumenten. Eine synthetische Quittung ist kein Produktionsnachweis. Die Website benötigt auf dem Server keine Entwicklungswerkzeuge. Siehe [Betrieb](../SHAYE_BEDIENUNG_UND_WARTUNG.md) und [Hosting](../DEPLOYMENT.md).
