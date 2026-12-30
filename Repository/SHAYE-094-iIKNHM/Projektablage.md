# Projektablage · Entscheidung des Eigentümers

Der lesend geprüfte öffentliche HEAD ac35ccc87c8f803fcd4307cbac832fd07bf69bcf1b5e94d8b0e20547a8447933 enthält 40.787 versionierte Dateien. Die sechs QA-Verzeichnisse unter Repository enthalten 25.406 Dateien, neun Git-Bundles, drei Kopien der Eigentümererklärung, zwölf ZIP-Dateien und 306 Schriftdateien. Der V0.9.3-Ordner umfasst 4042 Einträge. Darunter sind das private statische ZIP und die interne Wiederherstellungsgrundlage. Die öffentlich sichtbaren Pfade wurden gezählt. Der Inhalt sämtlicher früherer Git-Stände wurde nicht untersucht.

| Bereich | Ziel |
|---|---|
| Historische Ablage | Bestand und Pfade erhalten. Keine globale Migration. |
| Aktive Foundation | Separater lokaler Git-Arbeitsbaum, ohne OneDrive-Synchronisierung |
| Originalmedien | Separat gesicherte private Quelldaten, nur über registrierte Eingänge |
| Wiederherstellung | Geschützter Speicher für Git-Bundle, Katalog, Medien und Revisionen |
| QA | Eigener temporärer Ordner außerhalb aller synchronisierten Git-Wurzeln |
| Review | Leerer Zielordner und ausschließlich die geprüfte Allowlist |
| Öffentliche Website | Nur bestätigter PUBLIC-Webroot mit gesondertem Upload-Auftrag |

1. Weitere Veröffentlichungen aus dem QA-Baum anhalten. Die bereits öffentliche Erreichbarkeit und eine mögliche vorübergehende Einschränkung persönlich entscheiden.
2. Betroffene private Dokumente, Medien, Register und Bundles einzeln prüfen. Bei tatsächlich offengelegten Geheimnissen die jeweiligen Zugänge zurückziehen. Den aktuellen Stand und die Wiederherstellung sichern.
3. Eine getrennte Änderung am öffentlichen Bestand vorbereiten. Nur die genehmigten Pfade entfernen. Vorher und nachher die historischen Verzeichnisse und geschützten Anwendungen über den Git-Baum vergleichen.
4. Über frühere Commits, fremde Kopien, Caches und Forks separat entscheiden. Eine Änderung am aktuellen Baum entfernt keine alten Objekte.
5. Das Review in eine frische Staging-Ablage entpacken. Dateinamen und SHA-256 gegen die Allowlist prüfen. Zusätzliche Dateien ausschließen. Veröffentlichung des Reviews separat bestätigen.

Die Prüfung enthielt keine Remote-Änderung. Das historische Verzeichnis 2026-12-25 und die geschützten Pfade weisen gegenüber 814671e keine Git-Differenz auf.
