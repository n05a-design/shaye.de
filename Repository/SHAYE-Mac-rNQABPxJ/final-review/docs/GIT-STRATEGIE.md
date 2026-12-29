# Private Versionsverwaltung

development ist das bestehende SHA-256-Repository. Abzweigungen für neue Arbeit als feature/…, fix/… oder docs/… vom geprüften lokalen Stand erstellen. Deutsche Conventional Commits nach Fachgebiet, Prüfungen und offene Punkte im Übergabebericht. Für eine Abnahmekandidatur einen separaten release/…-Branch aus dem überprüften Stand vorbereiten. Erst nach dokumentierter Abnahme taggen. Keine automatischen Releases.

Vor der ersten Synchronisierung ein separates, leeres, ausdrücklich privates Ziel mit passendem SHA-256-Format und eingeschränkten Berechtigungen bestätigen. Git-Clients unter macOS und Windows mit einem Testklon qualifizieren. Verzeichnisinhalt und sämtliche zur Übertragung vorgesehenen Commits auf private Daten, Lizenzen und Geheimnisse prüfen. Ein Remote wird erst nach Autorisierung eingerichtet. Keine Verbindung oder Zusammenführung mit dem historischen öffentlichen Repository. Keine Übertragung in dieser Version.

| Bereich | Behandlung |
|---|---|
| src, scripts, tests, geprüfte content-Dateien und Dokumentation | Nur private Entwicklung. Texte und Kontaktangaben vor jeder Weitergabe prüfen. |
| .local, Audit-Snapshot, Screenshots, Medien, WOFF2 und Berichte | Privat, keine Git-Aufnahme. Der Snapshot bleibt getrennt. |
| dist, .astro, node_modules und release | Generiert, ignoriert. Keine direkte Auslieferung von dist. |
| Review-ZIP | Explizit zusammengestellter Prüfstand. Privat und außerhalb von Git. |
| Geschützte Anwendungen | Keine Inhalte, Routen oder Konfigurationen importieren. |
| Öffentliche Menge | Leer. Eigene Freigabepipeline mit transitiver Prüfung erforderlich. |

Ein Web-Release verlangt einen neuen, getrennten Positivlisten-Build mit geprüften Rechten und freigegebenen Canonicals. Bei einem Fehler nur den letzten genehmigten Webstand wiederherstellen, niemals den historischen Serverbaum spiegeln.

## R06 · Voraussetzungen einer späteren privaten Synchronisierung

1. Die drei Dateien unter docs/r06/remote sind redaktionell geprüfte Entwürfe für den historischen Einstieg. Sie werden weder installiert noch automatisch synchronisiert. Die historischen R05-Pfade gegen den freigegebenen Baum erneut prüfen.
2. Vor Anlage oder Verbindung eines privaten Ziels Eigentümerfreigabe einholen. Die lokal geprüfte SHA-256-Bundle-Wiederherstellung belegt keine Kompatibilität mit GitHub, CI oder anderen Clients. Wenn das Zielformat inkompatibel ist, stoppen und getrennte Migrationsentscheidung einholen.
3. Vor Übertragung alle erreichbaren Revisionen und LFS-Objekte gegen die Positivliste oben prüfen. Ungeklärte Medien, proprietäre Schriften, Zugangsdaten und private Pfade sperren die Übertragung. Keine Zusammenführung mit dem historischen SHA-256-Repository.
4. Vorschlag nach Freigabe für development und main ist PR-Pflicht mit Review, gesperrtem Force-Push und Pflichtprüfungen für Designvertrag, Fixture-Build, R05, Fokus und Datenschutz. Keine privaten Daten im CI. Keine Publikation durch Merge. Lokale Geräte- und private Katalogprüfungen separat nachweisen.

## Temporäre Übergabe · 27.12.2026
Nur ein Gerät schreibt. Studio und Server vor Übergabe stoppen, Status inklusive ignorierter Privatdaten inventarisieren, Git-Bundle mit --all und separates privates Hasharchiv erzeugen. Bundle verifizieren und in isoliertem Bare-Klon mit fsck und HEAD prüfen. Erst nach bestätigtem Sync und Hashvergleich auf dem Ziel die Schreibrolle wechseln. Bei fehlendem Index Staging-Zustand am Quellgerät abgleichen. Abhängigkeiten und lokale Links geräteweise neu herstellen. Kein gemeinsamer aktiver Checkout, keine Zusammenführung mit dem umgebenden Repository.

Git-Protokoll von n05a-design/shaye.de meldete object-format=sha256, Glide dagegen sha1. Der öffentliche Upload enthält einen Quellbaum mit eigener Historie. Für ein später genehmigtes privates Ziel SHA-256 bei Anlage und Protokollaushandlung verlangen. Private Historie zuvor auf Geheimnisse, Medien und personenbezogene Inhalte prüfen. Testklon und CI müssen unveränderte 64-stellige IDs, fsck und synthetische Tests belegen. Kein Fallback auf SHA-1. Berechtigung und Eignung des privaten Ziels sind offen.
