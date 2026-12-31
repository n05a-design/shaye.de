# V2.1 – Foundation Bridge / lokale Anschlussanleitung

**PRIVATE · PARTIAL · HOLD.** Diese Brücke ist eine vorbereitende CLI, kein zweites CMS, kein nativer Foundation-Importer und kein Deployment-Werkzeug. Python 3 (empfohlen 3.12+), Git; für `prepare-photo` zusätzlich Pillow aus `requirements-test.txt`. Kein Node-/Python-Zwang für die HTML-Anwendung. Die Bridge ist nicht auf dem Webserver zu installieren.

## Verifizierte historische Grundlage und Grenzen

Am Projektstand `5711d7e` (historischer GitHub-Ref, nicht aktueller lokaler HEAD) konnten lesend folgende Dateien des damaligen `foundation/`-Verzeichnisses untersucht werden:

- [AGENTS.md](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/AGENTS.md), [PROJECT_STATE.md](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/PROJECT_STATE.md), [REDAKTION.md](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/docs/REDAKTION.md)
- [Studio-Vertrag](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/docs/STUDIO_ARCHITECTURE.md), [Feldvertrag](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/docs/FELDER.md), [Schema](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/src/lib/schema.ts), [Routen](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/src/lib/routes.ts)
- [Foto-Intake](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/scripts/intake.py), [nativer Test](https://github.com/n05a-design/shaye.de/blob/5711d7e/foundation/tests/intake10.py)

Der aktuelle öffentliche Main-Root zeigte historische Verzeichnisse statt einer unmittelbar verfügbaren `foundation/`-Quelle. Der autoritative lokale Entwicklungsstand war nicht verfügbar. Das historische `scripts/intake.py` verarbeitet ausschließlich neue Fotoserien als additiven privaten Kandidaten; die vorhandene native `validateCatalog`-/Asset-Guard-/Studio-Pipeline darf nicht ersetzt werden. Die hier gelieferte Brücke führt diese Skripte nicht aus. Alle neuen Tests verwenden einen synthetischen Git-Checkout, einen echten Browserexport und isolierte Testordner. Kein echter privater Website-Build und keine aktuelle native Schema-Kompatibilität nachgewiesen.

## 1. Voraussetzungen lokal prüfen

1. Aktuellen Pfad, Branch, HEAD, Arbeitsbaum, AGENTS.md, Skills, ROADMAP und Eigentümerentscheidungen prüfen. Den autoritativen Arbeitsstand nicht resetten oder überschreiben. Die Brücke verlangt einen sauberen Foundation-Teilbaum; bei Änderungen einen geeigneten autorisierten Snapshot wählen.
2. Tatsächlichen privaten Katalog und die dazugehörige statische private Website-Vorschau auswählen (häufig `.local/catalog.json`, der konkrete Pfad ist vom aktuellen Foundation-Stand abhängig). Vor der Bridge den vorhandenen nativen Schema-/Build-Nachweis prüfen. Die Bridge beweist nicht, dass die übergebene Vorschau aus dem gewählten HEAD gebaut wurde. Sie hasht die vorhandenen `index.html`-Dateien, nicht alle Website-Assets.
3. Lokale Ausgabe in einem privaten Ordner außerhalb des Git-Repositorys und außerhalb der statischen Vorschau wählen. Kein OneDrive-Abgleich ohne passende Berechtigung. Benannte Pfade müssen echte Dateien/Ordner sein; Symlinks/Junctions werden abgewiesen. Auf macOS gegebenenfalls den physischen Pfad (`pwd -P`) verwenden.
4. Studio und andere Schreibprozesse während Snapshot/Plan/Staging stoppen. Es wird auf Snapshot-Wechsel geprüft; keine Garantie gegen absichtliche lokale Manipulation, alle Dateisystemrennen oder Stromausfall.

## 2. Inventar erzeugen und im Content Desk importieren

Die folgenden Platzhalter durch tatsächlich geprüfte absolute Pfade ersetzen. Aus dem entpackten Content-Desk-Ordner ausführen (macOS, Bash/zsh):

```sh
python3 foundation_bridge.py inventory \
  --foundation "/Users/shaye/Developer/shaye-foundation" \
  --catalog "/PFAD/ZUM/PRIVATEN/catalog.json" \
  --site "/PFAD/ZUR/PRIVATEN/STATISCHEN/VORSCHAU" \
  > "/PFAD/ZUM/PRIVATEN/WORKSPACE/SHAYE-Routeninventar.json"
```

Windows PowerShell: denselben Aufruf mit `python` und absoluten Windows-Pfaden in einer Zeile verwenden. In Windows PowerShell 5.1 kann `>` UTF-16 erzeugen; stattdessen den Python-Aufruf über `cmd /c` mit Binärumleitung oder Python `subprocess.check_output` verwenden. Der Browser normalisiert das JSON, aber für den Hashvergleich müssen die im Inventar definierten Inhalte unverändert bleiben.

Im Content Desk: Projekte → Routeninventar importieren. Erfasst werden nur interne Routen, der lokale HEAD in der Referenz und ein Snapshot-Hash. Kein Kataloginhalt, keine Medienmetadaten und keine privaten Quelldateien werden an den Browser übertragen. Der Snapshot bindet Branch, HEAD, ausgewählte Vertragsdateien, Katalogbytes und die Hashes der statischen HTML-Routen. Der Browserexport `/2` verwendet weiterhin `foundationHead:null`; der tatsächliche Abgleich erfolgt beim lokalen Empfang. Kanonische ASCII-Routen bis 500 Zeichen, 5000 Routen/2 MiB. Abweichende neue Schemas oder Pfade bewusst prüfen, nicht stillschweigend umschreiben. Archivierte Experimente können im Katalog stehen, ohne eine direkte statische Route zu besitzen.

## 3. Paket und Änderungsvorschlag

Projekt im Content Desk bearbeiten; konkretes Ziel bei neuen generischen Profilen angeben. Bei neuer Fotoserie ist nach historischem Vertrag die Route `/<id>/` vorgesehen. Vor Bestätigung Rechte, Empfänger, ausgewählte Felder und Dateibytes separat prüfen. Manifest-SHA-256 aus dem bestätigten Export unabhängig vom ZIP dokumentieren.

```sh
python3 foundation_bridge.py plan \
  --foundation "/PFAD/ZUR/FOUNDATION" \
  --catalog "/PFAD/ZUM/catalog.json" \
  --site "/PFAD/ZUR/PRIVATEN/VORSCHAU" \
  --package "/PFAD/ZUM/agent-intake.zip" \
  --manifest-sha256 MANIFEST_HASH_AUS_DEM_CONTENT_DESK \
  --out "/PFAD/ZUM/PRIVATEN/NEUEN/plan-01"
```

Die Brücke prüft zuerst die exakten Archivbytes mit `verify_intake.py`, anschließend den aktuellen Snapshot gegen den importierten Inventarhash. `/1`-Pakete müssen in `/2` neu exportiert werden. Kollisionen: vorhandene Inhalts-ID/Route, fehlende oder doppelte statische HTML-ID, widersprüchliche Ziel-ID, eingeschränkte registrierte Medienbytes (Rasteroriginale/Derivate, Font-/Videooriginale und -ausgaben, Downloads). Bekannte Byte-Dubletten bleiben explizite Prüfhinweise und sperren das direkte Foto-Staging. Native Schema- und Referenzprüfungen sind zusätzlich erforderlich. Das statische HTML-Anchor-Inventar ersetzt keine Browserprüfung.

Ausgabe: `PLAN.json`, `PREVIEW.html`, `SHA256SUMS.txt`. HTML ist escaped, ohne Skripte und ohne externe Ressourcen; **die Vorschau ist ein Änderungsvorschlag, keine gerenderte SHAYE.DE-Unterseite**. `READY_FOR_PRIVATE_REVIEW` ist keine Freigabe. `BLOCKED` (Exit 2) erzeugt ausschließlich den als blockiert gekennzeichneten Plan; keine Medienkopien. Exit 1 bedeutet Fehler. Der Plan enthält die gewählten Intake-Daten und darf nur privat gespeichert werden. `foundationHead` in PLAN ist der beim Empfang beobachtete lokale Git-HEAD, kein beweisender Buildbeleg. Bei einem veralteten Inventar neu exportieren, neu importieren und das Paket erneut bestätigen. Vorhandene Ausgabeordner werden nicht überschrieben; neue Namen wählen.

## 4. Optional: Foto-Eingang vorbereiten

Nur neue Fotoserie, keine Updates, keine nicht unterstützten Medien, keine bekannten Dubletten oder bestehende Medienidentitäten. Unterstützt JPEG, PNG, WebP mit vollständiger Bilddecoderprüfung, statisch, RGB/RGBA/L, ohne ICC-Profil, maximal 40 Megapixel je Bild. Das Agentenpaket behält das 64-MiB-Limit. Kein automatischer Beschnitt, keine EXIF-/GPS-Bereinigung; Arbeitskopien vorher separat prüfen und bereinigen. Die ausgewählte Reihenfolge entspricht dem Medienmanifest; Modul- und zusätzliche Redaktionstexte bleiben im Plan/Originalpaket und müssen bei Bedarf manuell integriert werden. Vor dem Staging das private Nutzungs- und Ablagekonzept bestätigen.

Eine separate **private** Rechtebasis-JSON anlegen. Nur belegte eigene Angaben eintragen; Beispiel ist synthetisch, kein Freigabebeleg:

```json
{"M01":"Synthetischer Beleg – im realen Einsatz ausschließlich tatsächlich geprüfte private Rechtegrundlage"}
```

Jede ausgewählte M-ID muss genau einmal enthalten sein. Der Hash der tatsächlich geprüften Datei wird separat ermittelt (`shasum -a 256 rights.json` auf macOS; `Get-FileHash rights.json -Algorithm SHA256` unter PowerShell, Wert in Kleinbuchstaben übernehmen). `PLAN.json` bzw. `PREVIEW.html` prüfen und dessen ausgegebenen Planhash übernehmen.

```sh
python3 foundation_bridge.py prepare-photo \
  --foundation "/PFAD/ZUR/FOUNDATION" \
  --catalog "/PFAD/ZUM/catalog.json" \
  --site "/PFAD/ZUR/PRIVATEN/VORSCHAU" \
  --package "/PFAD/ZUM/agent-intake.zip" \
  --manifest-sha256 MANIFEST_HASH \
  --plan-sha256 GEPRUEFTER_PLAN_HASH \
  --rights "/PFAD/ZU/PRIVATER/rights.json" \
  --rights-sha256 GEPRUEFTER_RECHTE_DATEIHASH \
  --confirm-private-storage \
  --out "/PFAD/ZUM/PRIVATEN/NEUEN/foto-01"
```

Erzeugt zusätzlich `inbox/series.json`, `inbox/Mxx.ext`, `STAGING-RECEIPT.json`, `HANDOVER.txt`. Die Arbeitskopien bleiben bytegleich; die Quittung bindet Plan, Rechte-Datei und resultierende series.json. Sämtliche Nutzdateien sind durch SHA256SUMS erfasst. Rechtebasis wird nicht aus KI-Zustimmung erfunden; keine automatische Nutzungsgenehmigung. Ausgabe wird in einem temporären Geschwisterordner vorbereitet, verifiziert und umbenannt; der Vorgang muss lokal ohne konkurrierende Schreiber durchgeführt werden.

## 5. Native Foundation-Strecke (nur auf autorisiertem lokalen Stand)

Die Brücke schreibt **nicht** in `.local/inbox`. Nach Prüfung des aktuellen nativen Vertrags und expliziter Freigabe der privaten Ablage nur den Inhalt des erzeugten `inbox/` manuell in einen neuen `.local/inbox/<stapelname>/`-Ordner übernehmen. Keine bestehenden Stapel, Studio-Generationen oder Originale überschreiben. Historischer Aufruf:

```sh
node scripts/python.mjs scripts/intake.py stapelname
```

Nur wenn dieser Befehl und die Schnittstelle im aktuellen HEAD weiterhin gültig sind. Native `series.json`-Auswahl, Derivate, `check_model`/Asset-Guard und Intake-Schlüssel prüfen; dann die nach aktuellem Studio-Vertrag separate Generation (`SHAYE_INTAKE=KEY`) nutzen. Studio-Basis und Revision vorher sichern. `npm run check`, `npm run build`, `npm test` und relevante HTTP-/Browser-/Recovery-Prüfungen im autorisierten isolierten Arbeitsstand ausführen. Persönliche Sichtabnahme der Variante E und Integration in die private statische Vorschau sind zwingend separat. Bei Abweichung stoppen; kein alternatives Schreibsystem erstellen. Native Rechte-, Lizenz- und Release-Entscheidungen bleiben unverändert. Kein Git-Push, FTP-Upload, Deployment, keine Veröffentlichung.

Für alle übrigen Profile: `PLAN.json` und das originale Intake-Paket an den autorisierten lokalen Entwicklungsagenten übergeben; dieser prüft den aktuellen Vertrag und nutzt ausschließlich bestehende Registrierungs-/Import-/Studio-Wege. Der Plan enthält keine automatisch anwendbaren Patches. Die vorhandene `shaye-agent-review/1`-Rückmeldung bleibt sitzungsgebunden; persistente Historie ist V2.2-Ziel.
