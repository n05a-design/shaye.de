# SHAYE Owner Design Audit — 29.12.2026 (ODA-01)

Dieses Paket übersetzt das persönliche Audit zur gewählten Variante E in einen ausführbaren lokalen Entwicklungsauftrag. Es ist **keine neue Website**, keine Design- oder Produktionsfreigabe und enthält nicht die Original-PDF/PNG-Dateien. Diese liegen laut Eigentümer in `/OneDrive-Persönlich/Github/shaye.de/Audit`. Die tatsächliche macOS-Ablage ist zu ermitteln; ein Kandidat ist `~/Library/CloudStorage/OneDrive-Persönlich/Github/shaye.de/Audit`.

## Verwendung

1. Dieses Verzeichnis privat neben die Original-Auditdateien oder in die bestehende private Review-Struktur legen; nicht in `public/` oder einen öffentlichen Release-Export kopieren. Keine alten Unterlagen überschreiben.
2. Integrität der fünf Nutzdateien anhand `SHA256SUMS.txt` prüfen (z. B. `shasum -a 256 -c SHA256SUMS.txt` im Paketordner).
3. `01_Audit_Analyse.md` und `02_Anforderungsmatrix.csv` vollständig lesen; die Matrix enthält 21 Originaltexte mit ID, Quelle, Interpretation und Abnahmekriterien.
4. `03_CODEX_Owner_Design_Review.md` als ausführlichen Auftrag verwenden. Er enthält alle Anforderungen auch ohne zusätzliche Matrix.
5. `04_Abnahmevorlage.csv` als separate Ergebnismatrix kopieren und mit tatsächlicher Evidenz füllen. Sämtliche Status sind anfänglich UNVERIFIED, da der lokale Code in diesem Chat nicht geprüft/umgesetzt wurde.

Original-Audit und bereits verbindliche technische Projektgrenzen haben Vorrang. Bei offenen Gestaltungsfragen Vergleichsvarianten statt stillschweigender Festlegung liefern. Aktuellen E-Stand lokal sichern und weiterentwickeln; keine Neuentwicklung, kein Push oder Deployment ohne Freigabe.

## Paketprüfung

Quell-ZIP: CRC-Prüfung PASS. HTML: 42 Einträge, exakt übereinstimmende Hälften mit je 21 Punkten; 17 unterschiedliche PNG-Dateien, 18 Referenzen. Anforderungsmatrix: 21 eindeutige IDs (6 KEEP, 14 P1, 1 P2 als vorgeschlagene Prioritäten), sämtliche Quellen und Abnahmekriterien vorhanden. Keine Laufzeittests des aktuellen E-Builds in diesem Paket behauptet.
