# Private Prüfnachweise

Die Ausgabe e0c0abd ist in ../private-manifest.json gebunden. Die Bildzuordnung steht in ../proof/reference.json. Die Dateien roles-dark.json und roles-light.json enthalten die Rollen samt berechneten Zuständen, pages.json die Routenprüfung. Die Systembilder zeigen die private Abnahme. Für die optische Prüfung die Links aus ../START.md nutzen.

Die Protokolle seal-* betreffen den Endstand. Die zugehörigen exit-Dateien enthalten den Prozessstatus. seal-product dokumentiert den Timeout im parallelen Lauf, seal-isolated den separaten Wiederholungslauf. cross.py protokolliert die verwendete Zusatzprüfung mit den damaligen lokalen Testports. Die dauerhaften Skripte liegen unter tests/audit3_*.py im Entwicklungsrepository.

last-* gehört zu 01786e2, einschließlich der Bewegungsreihen und rc1-browser-report.json. v4-* und rc1-closure-report.json gehören zu b53acef. serve.log dokumentiert die separate Serverprüfung. Unterschiede und Grenzen siehe ../BERICHT.md. Die Messdaten sind privat.
