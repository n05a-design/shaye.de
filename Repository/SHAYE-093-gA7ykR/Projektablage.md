# Projektablage · Eigentümermaßnahmen

**HOLD.** Der öffentliche HEAD f4b28a26d172496ed65d0b9ebda391b7e8b059e3fe5fca176c02efe31f11edfd entspricht dem lokal gelesenen Hauptstand. Die fünf QA-Verzeichnisse unter Repository enthalten zusammen 21.345 Dateien. Darunter sind acht Git-Bundles, 256 Fontdateien, neun ZIPs und zwei Kopien der Eigentümererklärung. Die Untersuchung umfasst die neu hinzugekommenen Pfade. Aus Dateinamen lässt sich keine Aussage über die Sicherheit der Inhalte ableiten.

| Ordner unter Repository | Dateien |
|---|---:|
| SHAYE-092-XAhA0O | 5148 |
| SHAYE-Mac-rNQABPxJ | 3058 |
| SHAYE-ODA-PL3EwL | 7202 |
| SHAYE-R02-ckTckD | 2922 |
| SHAYE-R03-7sKqw8 | 2981 |

## Persönliche Maßnahmen

1. Weitere Synchronisierung und Veröffentlichungen aus den QA-Ordnern stoppen. Den öffentlichen Zugriff durch den Eigentümer prüfen und über eine vorübergehende Einschränkung entscheiden.
2. Die öffentlich erreichbaren Bundles, Kopien der Eigentümererklärung, privaten HTML-Seiten, Register, Screenshots und Medien intern auf personenbezogene Angaben, Geheimnisse, Rechte und enthaltene frühere Git-Stände prüfen. Bei tatsächlich betroffenen Zugangsdaten den jeweiligen Zugang sperren oder erneuern. Die historischen WordPress-Testdaten waren außerhalb des Prüfauftrags.
3. Über eine getrennte Bereinigung von aktuellem Dateibaum, erreichbarer Historie, Kopien, Caches und Forks entscheiden. Vor jedem Eingriff den Originalstand sichern. Änderungen am aktuellen Baum allein beseitigen frühere Kopien nicht. Keine eigenständige Änderung von Sichtbarkeit oder Historie.
4. Eine neue öffentliche Review-Ablage nur mit exakt abgeglichenen Einträgen aus der Allowlist vorbereiten. Jeden Pfad und Hash prüfen. Eine Freigabe zur Veröffentlichung der Review-Dateien bleibt erforderlich.

## Trennung

| Bereich | Ablage |
|---|---|
| Öffentliche Review-Kandidaten | Separate leere Ablage mit ausschließlich allowlistgeprüften Dateien |
| Entwicklung | Lokale Foundation auf development außerhalb OneDrive |
| Sicherungen | Privater, gesicherter Speicher mit separat geprüftem Wiederherstellungsweg |
| Interne QA | Lokale Arbeitsordner außerhalb der Git-Wurzeln |
| Private Website | Nur das private ZIP oder ein geschützter Loopback-Webroot |
| Öffentliche Website | Nur der genehmigte Webroot mit unabhängig geprüfter Dateiliste |

Die maßgebliche V0.9.2-Referenz ist static2. Der frühere Ordner static gehört zum Zwischenstand. V0.9.3 verwendet das neue private Manifest und das neue ZIP. Die 655 Webdateien stimmen mit static2 überein. Das ist eine Konsistenzprüfung und keine öffentliche Freigabe.
