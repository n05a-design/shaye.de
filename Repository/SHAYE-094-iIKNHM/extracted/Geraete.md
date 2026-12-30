# Geräteabnahme

| Umgebung | Nachweis | Status |
|---|---|---|
| macOS · Chrome | Automatisierte Prüfung mit installiertem Browser und isoliertem Profil | PASS |
| macOS · Safari | Native Bedienung und Darstellung | UNVERIFIED |
| macOS · Playwright | Vorherige 396 Fälle in Chromium, Firefox und WebKit, identische private Webdateien | PASS |
| Windows · Edge oder Chrome und Firefox | Lokaler Browser, Maus und Tastatur | UNVERIFIED |
| iPhone · Safari | Touch, Hoch- und Querformat, Systemschriftgröße | UNVERIFIED |
| Android · Chromium | Touch, Hoch- und Querformat, Systemschriftgröße | UNVERIFIED |
| Physische Displays und Eingabegeräte | Persönliche Sichtung | UNVERIFIED |

## Kurze manuelle Prüfung

1. Einen geschützten lokalen Testhost verwenden. Gerät, Betriebssystem, Browserversion, Bildschirmgröße und Datum notieren. Nur autorisierte Geräte an den privaten Teststand lassen.
2. Home und ein Projekt über ihre direkte URL öffnen. Index per Tab, Enter und Escape oder Touch bedienen. Fokus, Zurück, Scrollposition, Header und volle Bildbühne prüfen.
3. Helles und dunkles Theme wechseln. Mit reduzierter Bewegung erneut laden. Rift im Schrifttester verstellen, zurücksetzen und nach kaltem Laden auf sichtbare Sprünge achten.
4. In Architektur zwischen Galerieformen wechseln. Lightbox öffnen, vor und zurück navigieren, schließen und zum Ausgangsbild zurückkehren. Einen Projektanker direkt aufrufen.
5. Digitale Skulptur öffnen. Videos abspielen, pausieren und an eine andere Stelle springen. Im Hoch- und Querformat auf Überdeckung und ungewolltes horizontales Scrollen achten.
6. Mit deaktiviertem JavaScript Home, Profil, Journal und ein Projekt direkt öffnen. Text und Bildlinks prüfen. Pro Gerät Ergebnis, betroffene Route und gegebenenfalls Screenshot privat dokumentieren.

Browserautomatisierung und simulierte Bildschirmgrößen sind getrennte Nachweise. WebKit ist kein Safari-Gerätetest.
