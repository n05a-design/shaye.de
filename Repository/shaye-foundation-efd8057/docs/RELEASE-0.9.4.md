# SHAYE 0.9.4 · Production Qualification

**HOLD.** Variante E führt. Die Foundation steht auf 0.9.4. Der interne Paketwert des früheren synthetischen Testvertrags bleibt bei 0.9.2. Die [Releasebedingungen der Vorversion](RELEASE-0.9.3.md) gelten mit folgenden Änderungen.

## Laufzustand und Prüfung

Die drei Exportwege benutzen getrennte, neue Arbeitsordner. Die Datei PENDING im Laufverzeichnis markiert jeden unvollständigen Stand. Der Adapter prüft die ausgegebenen Bytes, schreibt eine temporäre Datei, synchronisiert und liest sie erneut. Eine atomare Hardlink-Übernahme ohne Überschreiben legt manifest.json neben b/dist ab. Erst dann entfällt PENDING. Der alte Export bleibt erhalten. Bei einem Abbruch das Laufverzeichnis isolieren. Nur den eindeutig zugeordneten unvollständigen Lauf nach Prüfung zur späteren Bereinigung vormerken.

Ein gültiger öffentlicher Stand erfordert ein vollständiges Manifest, keinen PENDING-Marker und eine erneute Prüfung mit public_release.verify_public. Die Funktion rekonstruiert die Auswahl, die aktuelle Autorität und den Graphen. Ein bloßer Pfad oder eine alte Quittung reicht nicht. Keine automatische Übertragung.

## Freigabebedingungen

Der öffentliche Vertrag verlangt jetzt Version 0.9.4 in der getrennten Publikationspolicy und eine explizite boolesche Entscheidung indexing im öffentlichen Profil. Die Schlüssel profile, snapshot, approved und outputs bleiben an den externen SHA-256-Pin gebunden. Der Pin ist ein Fingerabdruck und keine digitale Signatur. Eigentümer, Pfade, Rechte und der Zeitpunkt der Freigabe müssen geprüft sein. Der reale Aufruf sperrt unter Windows bis zur qualifizierten ACL-Prüfung.

Private Dateien erhalten noindex,nofollow, Disallow und preview.invalid. Das synthetische öffentliche Profil erhält noindex,nofollow, Disallow und portfolio.invalid. Das ältere synthetische Testprofil bleibt bytegleich und verwendet Disallow. Testausgaben bleiben lokal geschützt. Robots-Regeln sind keine Zugriffsgrenze.

Die Produktionsprobe mit indexing false behält noindex,nofollow und Disallow. Bei ausdrücklicher Zustimmung mit indexing true erhalten reguläre Seiten index,follow und die Sitemap wird in robots.txt genannt. Die Fehlerseite bleibt noindex,nofollow. Canonical, OG, Sitemap und erlaubte Origin müssen zusammenpassen. Die beiden Produktionsprofile wurden ausschließlich mit synthetischen Daten und ohne autorisiertes Manifest geprüft.

## Prüfkommandos

- npm run release -- --private-static für den lokalen echten Stand
- npm run release -- --synthetic für die gebundene Testausgabe
- python -B tests/test_public_release.py für den synthetischen öffentlichen Prüfstand
- python -B tests/release_atomic.py für Fehler, Parallelität und Pin-Kontrolle
- python -B tests/indexing_policy.py für beide Indexierungsprofile
- python -B tests/deploy_fixture.py mit dem Pfad des synthetischen öffentlichen Teststands für die lokale Übertragungsprobe
- npm run release -- --public für den gesperrten realen Pfad

Siehe [Betrieb](../SHAYE_BEDIENUNG_UND_WARTUNG.md) und [Deployment](../DEPLOYMENT.md).
