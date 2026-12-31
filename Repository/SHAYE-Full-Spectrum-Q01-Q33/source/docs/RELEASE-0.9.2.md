# SHAYE 0.9.2 · Architektur und Betrieb

## Vier getrennte Ausgaben

| Bereich | Eingang | Ausgabe |
|---|---|---|
| Entwicklung | Geprüfte Basis mit internen Routen | Astro dist und E-Vorschau mit lokalem Vergleich |
| Synthetische Prüfung | Festgelegte Fixture und Testberechtigungen | 18 Routen und 27 Dateien mit separatem Testvertrag |
| E privat | Reale Basis und registrierte HOLD-Derivate | Eigenständige statische Ausgabe mit 44 Routen und 404 |
| Öffentlich | Gesondert genehmigter Snapshot | HOLD. Kein freigegebener Dateisatz vorhanden |

scripts/release.mjs akzeptiert die beiden ausdrücklich benannten lokalen Modi. Der reguläre Aufruf prüft die Veröffentlichungssperre. scripts/release_e.py bindet die Ausgabe. scripts/private_static.py prüft den realen Katalog und die Asset-Hashes. scripts/snapshot.mjs wählt das Portfolio und entfernt interne Inhalte vor dem Rendern. scripts/snapshot.py bindet die Eingänge, prüft zwei getrennte Builds und vergleicht die Ergebnisse. Der gemeinsame E-Renderer liegt in variants/build.py. Die Prüfung kontrolliert HTML, Ressourcen und IDs. Das private Manifest liegt neben dem Webroot. Die Freigabe für einen öffentlichen Lauf benötigt weiterhin eine eigene Autorisierung und die Anbindung der realen Einzelentscheidungen.

## Konsolidierung

| Einordnung | Bestand und Entscheidung |
|---|---|
| Aktiv benötigt | Astro, Zod, src, content, Katalog, registrierte Medien, E-Komposition, Asset-Guard und Referenzprüfung |
| Entwicklungswerkzeug | Node, Python, npm, Playwright, axe-core, FontTools, Pillow, ffmpeg und die lokale Vorschau |
| Historische Referenz | R und D, PA1/PA2, frühere Pins, alte Versandprofile und Quittungen |
| Ausschließlich intern | Studio, Redaktionsentwürfe, Lab, System, Vergleich und Eigentümerbelege |
| Redundant | Doppelte node_modules-Regel in .gitignore bereinigt. Fehlerseite über dieselbe Funktion erzeugt. |
| Spätere Archivierung | Ältere einmalige Prüfpackager, Kopien historischer Routenregister und Vergleichsläufe nach gesicherter Wiederherstellung |

Die beiden Katalogebenen haben unterschiedliche Aufgaben. Der generierte Katalog hält die geprüften Quelldaten, content ergänzt die redaktionelle Darstellung. Das Studio verwaltet Entwürfe. Der synthetische Katalog ist ein Testbestand. Für die spätere Pflege ist das gemeinsame Rendering die maßgebliche Stelle. Die früheren Referenzstände bleiben reproduzierbar.

Die direkten Laufzeitabhängigkeiten des Builds sind Astro und Zod. Die vier Entwicklungsabhängigkeiten unterstützen Typprüfung und Accessibility. Die ausgelieferte Website startet keinen Paketmanager. Die CSS-Schichten enthalten bewusst überlagernde Regeln für Basis und E. Die JavaScript-Interaktionen sind in src/client.ts gebündelt. Die Prüfung rechtfertigt keine pauschale Entfernung von Regeln, Bibliotheken oder historischen Tests.

## Rechnerwechsel

Die getrennte Foundation bleibt lokal auf development. Ein späteres privates Repository für shaye-foundation sollte leer beginnen und das SHA-256-Format unterstützen. Zuerst in getrennten Testklonen auf macOS und Windows prüfen, ob Git, Transport und CI das Format durchgängig unterstützen. Das historische Repository bleibt eigenständig. Kein Remote wurde eingerichtet.

Feature-Branches lokal vom geprüften Stand erstellen. Nach Prüfung in development integrieren. Ein eigener Abnahmebranch kann später den qualifizierten Stand binden. Keine automatische Veröffentlichung nach Merge. Die vier getrennten Bereiche Quellcode, private Daten, Studio-Revision und genehmigte Ausgabe jeweils mit ihrem Stand abgleichen.

Für Gerätewechsel Schreibzugriff beenden, Sicherung und Wiederherstellung prüfen und den Stand per verifiziertem Bundle übertragen. Privaten Katalog, Medien und Revisionen verschlüsselt und getrennt übertragen. Auf dem Ziel die Abhängigkeiten über Lockfile und requirements.txt neu installieren. Nur ein Gerät schreibt. Der Windows-Test steht offen.

OneDrive kann Index, Referenzen, Objekte und Sperrdateien in unterschiedlicher Reihenfolge synchronisieren. Ein Cloud-Konflikt oder Platzhalter kann einen scheinbar vollständigen Arbeitsbaum unbrauchbar machen. Aktive Git-Verzeichnisse außerhalb des Sync-Ordners halten. Eine zulässige Übergabe besteht aus einem geschlossenen Archiv mit Prüfsumme. Vor einem späteren Push alle versionierten Dateien, erreichbaren Commits, Lizenzen und Geheimnisse unabhängig prüfen. .gitignore schützt nur noch unversionierte Dateien. Die historische Ablage bleibt getrennt.
