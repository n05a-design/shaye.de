# Öffentlicher Ausgabegraph · synthetische Qualifikation

**HOLD.** Das abgeschlossene Profil SYNTHETIC_ONLY ist ein separater statischer Build für zwei Testseiten. Es unterstützt genau die geprüften Vorlagen aus scripts/graph07.py. Ein allgemeiner Astro-Produktionsrenderer und die Freigabe privater Quellen gehören nicht zu diesem Profil.

## Vertrauensgrenze

`npm run graph` baut und prüft das Profil. Die einzige Datenquelle ist tests/synthetic07.json mit zwei Testtiteln und vier künstlichen Binärressourcen. Kleine WebP-Muster, eine FontTools-Testschrift mit Rechteckglyphen und ein stummes WebM aus dem synthetischen Testbestand. Keine Studio-, Original-, Audit- oder dist-Eingabe. Es gibt keinen konfigurierbaren Eingabe- oder Ausgabeparameter. Die Artefakte landen in einem frischen lokalen Unterordner graph07-…/site. actual.json liegt daneben. Nur diese Testressourcen sind für diesen Lauf vorgesehen.

Das separat versionierte Soll in tests/approval07.json fixiert den Eingabedigest, Dateinamen, Bytezahlen, SHA-256, Herkunft, sämtliche direkten Nutzungen einschließlich ihrer Rolle und die transitive Menge je Einstieg. Ein geänderter Teststand braucht eine erneute inhaltliche Prüfung des Solls. Der Test erzeugt keine neue Positivliste. Das Soll ist ein lokaler Testvertrag und keine Rechtezuweisung.

## Kanten und Nachweis

- 15 Dateien, 35 direkte Nutzungen. Header und Footer, kanonische Adresse, Open Graph, srcset, Einzelbild, Video, Poster, CSS-Import, Schriften, SVG, statischer Modulimport, dynamischer Chunk, fetch, Routendaten, Sitemap und Robots werden am tatsächlichen Dateibaum geprüft.
- Jede Zieladresse muss lokal auflösbar sein. Nur die Testdomain portfolio.invalid wird auf die entsprechenden lokalen Pfade abgebildet. Navigations- und Indexziele werden gegen die getrennt geprüften Routenknoten validiert. Ein Link allein bewirkt keine Medienfreigabe für die verlinkende Seite.
- Der Parser unterstützt nur die feste Syntax der Testvorlagen. Beliebige CSS-/JS-Ausdrücke oder fremde Bundles lassen sich damit nicht qualifizieren. Vollständiger Bytevergleich gegen die fixierten Hashes und eine zweite Renderausgabe verhindern die Akzeptanz zusätzlicher dynamischer Verweise innerhalb dieses Vertrags. Geschützt wird gegen Abweichungen von der geprüften Quelle. Eine gleichzeitige Manipulation von Programm und vertrauenswürdigem Soll erfordert unabhängige Codeprüfung.
- tests/test_graph07.py prüft Positivfall und 18 Manipulationen in getrennten Kopien. Die Browserprobe öffnet beide Seiten über Loopback, sperrt fremde Ziele und prüft u. a. dynamischen Import und Routendaten. review/graph07.json enthält den gemessenen Graphen und die Namen der gesperrten Varianten.
- scripts/public-policy.mjs bleibt als früherer Modelltest erhalten. `npm run release` muss mit Exit 2 blockieren. R09, D32 und E36 bleiben für die tatsächliche öffentliche Astro-Ausgabe PARTIAL. Die Prüfung dieses Profils auf beliebige produktive Inhalte zu übertragen wäre unzulässig.

## Routing

Die private Astro-Ausgabe hat noindex,nofollow, einen sperrenden HTTP-Header und robots.txt mit Disallow für alle Pfade. Canonicals, Social-URL und die interne Prüf-Sitemap der 51 Seiten verwenden preview.invalid. Die synthetische Sitemap enthält ausschließlich die zwei Testziele. Beide reservierten Domains dienen nur der Trennung. Kein automatischer Wechsel auf shaye.de. Nur deutsche Inhalte, keine erfundenen hreflang-Gegenstücke oder strukturierten Personen-, Rollen- und Produktdaten.

scripts/migration.py ergänzt 246 Altzeilen über 14 Hosts und 17 neue Pfade um candidate_host, candidate_path, candidate und candidate_target. 53 KEEP, 42 mögliche 301, 73 mögliche 410, 42 EXTERNAL und 53 PROTECTED. Leere Pfade und Schrägstrich bleiben als ursprüngliche URLs erhalten. Eine vorhandene HTTP-Variante ist ein HTTPS-Kandidat. Keine Redirect-Kette wird aktiviert. Geschützte Downloads, Store, interne Bibliothek und ungeklärte Rechtsziele bleiben gesperrt. production_http_status bleibt TBD und release HOLD. Die 263 Zeilen sind in review/url_matrix.csv enthalten.
