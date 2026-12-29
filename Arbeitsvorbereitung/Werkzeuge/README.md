# Inventar-Helper
Python 3 (Standardbibliothek). Vor Einsatz echte Projektgrenzen bestimmen und zusätzliche geschützte Namen mit `--exclude` angeben. Beispiel aus dem SHAYE-Arbeitsordner, tatsächliche Pfade anpassen:

```
python3 Arbeitsvorbereitung/Werkzeuge/inventar.py --root Bestand/html --out Audit-Privat/inventory.jsonl
```

Liest reguläre Dateien nur für Hashes, folgt keinen Symlinks, überspringt bekannte geschützte Ordner und sensible Dateinamen, schreibt einen neuen Report außerhalb des Input-Roots. Der Report enthält Pfade und ist privat. Bei großen Medien kann die Hash-Berechnung zeitintensiv sein. Er ersetzt keine Referenzanalyse, keine Lizenz-/Secret-Prüfung und keinen vollständigen Test. Ausschlüsse sind bewusst konservativ und müssen dokumentiert werden. Nicht auf das gesamte Home-Verzeichnis anwenden.

## Deep Audit V1.2.0
`python3 Arbeitsvorbereitung/Werkzeuge/deep_audit.py --repo /Pfad/zum/privaten/Clone --out /Pfad/Audit-Privat/deep-audit.json --prefix 2026-12-25 --baseline a6085fd2fbcb78f67c1773cbe56498b2719c0677619032ba1ae232fa3d34952a`

Nur Git-Objekte, kein Netzwerk oder Ausführen von Website-Code. Default-Scope enger als Remote (dev/mail ebenfalls ausgeschlossen). Keine geschützten Inhalte, keine Secret-Werte. Nicht mit vollständigem Secret-Scan verwechseln. Ausgabe außerhalb Repository und Webroot halten.
