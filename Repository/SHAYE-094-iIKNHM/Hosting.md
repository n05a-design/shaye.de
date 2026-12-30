# Lokale Hosting-Qualifikation

Apache 2.4.67 auf macOS, isolierter Webroot, ausschließlich Loopback. Die private Website verwendet statische Verzeichnisse mit DirectoryIndex index.html. Der Testserver schaltete fremde Overrides und Verzeichnislisten ab. Es gab keinen Zugriff auf die Produktionsverwaltung.

| Bereich | Ergebnis |
|---|---|
| HTTP | 655 Dateihashes mit MIME-Typen, 44 direkte Seitenaufrufe und neun Fehlerantworten geprüft |
| HTTPS | 44 Seiten mit lokal vertrauenswürdigem Testzertifikat und TLS 1.2 geprüft. Das lokale Modul akzeptierte die TLS-1.3-Konfiguration nicht. |
| Medien | Sieben WebM-Bytebereiche mit HTTP 206 und Content-Range, unveränderte WebP- und WOFF2-Dateien |
| Kodierung | /%77ork/ und /work/index.html geprüft. Verzeichnis ohne abschließenden Schrägstrich liefert 301. |
| Großschreibung | Auf dem normalen Mac-Volume ergaben /WORK/ und /Work/ HTTP 200. Auf dem separaten case-sensitiven APFS-Volume ergaben beide HTTP 404. |
| Cache | no-store und X-Robots-Tag noindex, nofollow. Header set griff bei der ersten 301-Probe nicht. Header always set bestand die Wiederholung. |
| Kompression | HTML, CSS, JS und XML mit gzip und geprüften entpackten Bytes. Textdatei und Binärmedien unverändert. |
| Fehler und interne Pfade | HTTP 404 mit geprüftem Fehlerdokument. Kein Verzeichnislisting. Studio, System, Lab, Git und private Daten ausgeschlossen. |
| Suchmaschinen | Private Canonicals und Sitemap verwenden preview.invalid. Synthetische Ausgaben verwenden portfolio.invalid. Beide sperren Crawler. Produktionsindexierung nur nach separater Entscheidung. |

## URL-Abgleich

Das private Register umfasst 246 historische URLs und 17 neue Positionen. 47 direkte Ziele wurden lokal bestätigt. 22 der 42 Weiterleitungskandidaten wurden mit DirectorySlash lokal geprüft. Sieben frühere Experimente haben kein Ziel in der E-Ausgabe. Sechs interne Routen bleiben ausgeschlossen. 73 mögliche Entfernungen und 95 externe oder geschützte Positionen bleiben getrennt. Keine pauschale Weiterleitung. Keine produktive Aktivierung. Die übrigen Kandidaten müssen einzeln geklärt werden.

## Vor dem Upload

Die konkrete Hosting-Konfiguration ist UNVERIFIED. Vor einem Auftrag Hostname, Zielwurzel, Zertifikat, TLS, MIME, Caching, IP-Zugriff, 404, Redirects, Root-Wechsel und Rücknahme am tatsächlich vorgesehenen Host überprüfen. Für historische Ziele nur bestätigte Einzelregeln einsetzen. Der lokale Test bestätigt keine produktive DNS- oder FTP-Konfiguration.
