# Freigabe und lokaler SHA-256-Pin

**HOLD.** Der Pin ist ein SHA-256-Fingerabdruck des Freigabedokuments. Er ist weder ein privater kryptografischer Schlüssel noch eine Signatur. Es gibt keinen Schlüsseldienst. Die Vertrauensgrenze liegt beim Eigentümer des lokalen Kontos, der geprüften Software und des unabhängigen Pin-Speichers.

## Vorbereitung und Kontrolle

1. Ausschließlich in einer getrennten, gesicherten Arbeitskopie prüfen. Die private Basis behält ihren HOLD-Status. Das öffentliche Profil benötigt die freigegebene Redaktion, Einzelnachweise, Rechtsinhalte und einen ausdrücklich festgelegten Indexierungswert. Die [Releasebedingungen](RELEASE-0.9.4.md) beschreiben den Umfang.
2. Die Eingangsbindung, die vollständige Positionsliste und die gerenderten Dateien der lokalen Probe vergleichen. Das Prüfverzeichnis bleibt PENDING. Der Freigabebeleg muss die tatsächliche Entscheidung, Ablaufdatum und Bedingungen enthalten. Keine Testfreigaben übernehmen.
3. Das Dokument erst nach der persönlichen Entscheidung unter .local/public-release.json ablegen. Der Eigentümer prüft den kanonischen Hash aus dem unabhängigen Prüfstand. Im Projektordner berechnet dieser lesende Befehl den Vergleichswert.

```sh
.local/venv/bin/python -B -c "import sys,json;sys.path.insert(0,'scripts');from projection09 import sha;print(sha(json.load(open('.local/public-release.json'))))"
```

4. Nur den unabhängig bestätigten Wert unter ~/.config/shaye/public.sha256 hinterlegen. Beide Dateien mit 0600 und die Verzeichnisse privat halten. Kein Sync, kein Git. Die Prüfung kontrolliert Eigentümer, Dateimodus, einzelne Links, reale Pfade und Verzeichnisrechte. Unter Windows sperrt der reale Aufruf bis zur qualifizierten ACL-Prüfung.
5. Die Ausgabe vor jeder Übergabe erneut mit scripts/public_release.py und verify_public prüfen. Die Funktion erwartet den vollständigen Pfad zum bestätigten b/dist. Sie prüft aktuelle Autorisierung, Snapshot, Positionsbindung, Graph und Bytehashes. Ein allein vorliegendes Manifest genügt nicht.

## Wechsel, Verlust und Widerruf

Ein geänderter Inhalt, eine neue Verwendung, ein geändertes Profil oder ein anderer Ausgabedateihash erfordert eine neue Freigabe. Bei Verlust den Ablauf stoppen. Nur aus einer unabhängigen geprüften Sicherung wiederherstellen und die Gültigkeit erneut bestätigen. Bei Widerruf den Pin aus dem aktiven Pfad nehmen und den Beleg als widerrufen kennzeichnen. Frühere Kopien getrennt nachvollziehen. Bereits ausgelieferte Dateien erfordern eine eigene Rücknahme.

Bei einem kompromittierten Konto kann ein Angreifer sowohl Dokument als auch Pin ändern. Die getrennte Ablage schützt gegen versehentliche Änderungen und vertauschte Freigaben. Sie ersetzt keine unabhängige Identitätsprüfung. Die Tests verwendeten ausschließlich synthetische Belege und lokale Testpfade.
