# Performance und Accessibility · 0.7.0

## Messung

Der übernommene Vergleichswert von 956473 B auf Architektur und 602821 B auf Rift stammt aus dem separaten 12-Routen-Test des früheren Reviews. Diese Datei wurde auf Gleichheit mit dem alten ZIP geprüft. Die damalige Methode mischte transferSize und encodedBodySize. Für den Versionsvergleich gelten ausschließlich die zwei gleichartig erhobenen neuen Reihen in review/lab-before.json und review/lab-after.json.

Chromium 161.0.8219.4 auf macOS. Isolierter temporärer HTTP-Server auf Loopback mit privatem Cache für 600 Sekunden, keine Kompression. Das reale Vorschauprogramm behält no-store und Range-Support. Der Laborserver ist keine Hosting-Simulation. Mobil 390 × 844, 4-fache CPU-Drosselung, 10 Mbit/s, 60 ms Latenz. Desktop 1440 × 900, 2-fach, 30 Mbit/s, 20 ms. DPR 1, Reduced Motion. Je Route und Profil drei frische Kontexte mit Kaltaufruf und anschließendem Aufruf im selben Kontext. Insgesamt 60 Messungen auf c821383 und 60 auf dem optimierten Website-Stand 527caaf. Pro Lauf nach load, fonts.ready, networkidle und weiteren 300 ms messen. Die Warmläufe übernehmen den Themewechsel des ersten Laufs.

Für den Vergleich auf getrennten privaten Builds das gleiche tests/lab07.py aus 0.7.0 gegen das jeweilige dist ausführen. Die Messung des früheren Standes benötigt dessen damalige Build-Dateien. Die JSON-Dateien separat aufbewahren. Beispiel im jeweiligen Build-Verzeichnis

    python tests/lab07.py before
    python tests/lab07.py after
    python tests/lab_compare07.py

Die Navigation und lokale Ressourcen werden für transferSize und encodedBodySize unabhängig summiert. Ein Cachetreffer darf 0 Transferbytes haben. Fehlende Messwerte werden als null behandelt und sperren die jeweilige Budgetprüfung. LCP in ms aus dem letzten beobachteten Eintrag, CLS als größtes Sitzungsfenster. themeFrameMs misst die Zeit vom Click-Zeitstempel bis zum zweiten requestAnimationFrame. Das ist eine Interaktionsprobe und keine Feld-INP-Messung.

## Mediane der Kaltaufrufe

| Route | Mobil B vorher → nachher | Desktop B vorher → nachher | Mobil LCP ms vorher → nachher |
|---|---:|---:|---:|
| Architektur | 384873 → 385794 | 600941 → 601862 | 268 → 304 |
| Rift | 181425 → 182340 | 181425 → 182340 | 316 → 280 |
| Digitale Skulptur | 1055252 → 286460 | 1159142 → 390350 | 408 → 340 |
| State of the Unknown | 178045 → 179097 | 212969 → 214021 | 252 → 248 |
| Work | 296186 → 251958 | 264612 → 374008 | 256 → 268 |

Die zusätzlichen Laborgrenzen wurden im Entwicklungslauf festgelegt. Kalt mobil 420000 B, Desktop 650000 B, warm 10000 B, LCP 1500 ms, CLS 0,1 und Theme-Probe 120 ms. Alle 20 Medianprofile blieben innerhalb dieser Grenzen. Keine statistische Signifikanz oder Feldabnahme. Die vollständigen Paare einschließlich Cache, CLS, Transfer und Inhaltsgröße stehen in review/performance07.json.

Die mobile Kopfzeile verschob den Hauptinhalt beim nachträglichen Schließen der Navigation von y≈292 auf 76. Die früh aktivierte Menüsteuerung erhält den NoJS-Fallback. Auf Digitale Skulptur sank der mobile CLS-Median von 0,236 auf 0,001. Die Videos laden anfangs nur Poster. Die Seek-Tests laden die Videos anschließend explizit. Die responsive Auswahl mit auto und Rückfallwert spart auf Work mobil rund 44 KB, benötigt am Desktop rund 109 KB mehr. Breite Kartenspalten wählten dort 800–1000 statt 480 Pixel. Die größere Darstellung bleibt zugunsten der Bildqualität bestehen. Architektur bleibt ein Optimierungsziel, der Desktop-CLS stieg von rund 0,001 auf 0,068. Kein Font-Subset, keine neue Vorladung und keine Medienneukodierung.

## Accessibility-Matrix

| Umfang | Ergebnis | Beleg |
|---|---|---|
| R06 Website und Studio | je 36/36 mit Fixture und privatem Kopiestand, Chrome-Tabzoom 200 %, Root-Schrift 200 %, kleine Höhe, beide Themes | focus-r06.json und focus-r06-private.json |
| Portfolio vor der Korrektur | 12/30 mit abgeschnittenem Ring oder Überlauf, übrige 18 bestanden | focus07-before.json |
| Portfolio nach der Korrektur | 30/30. Studien, Suche, Tester, Galerie und Lightbox mit Rückkehr. 320 × 430, 768 × 430 mit Root-Schrift 200 % und echter Chromium-Zoom 200 %. Beide Themes und Reduced Motion | focus07.json |
| Browser | Chromium, Firefox, WebKit. 234 Konfigurationen, zusätzliche 65 Funktionsfälle und 54 Fokus-/Themefälle | browser.json, feature_checks.json, focus.json |
| Studio | Zwei Editorabläufe, 36 Geometriefälle und Readonly. Prüfungen mit langem Text und axe für ausgewählte Zustände | studio.json und units.txt |
| Native Geräte, Safari, Windows, Screenreader | NOT_RUN | separate persönliche Prüfung erforderlich |

Der ältere 720-Pixel-Test mit DPR 2 ist eine Simulation. Der separate Zoomtest verwendet chrome.tabs.setZoom und verifiziert den Zoomwert und die Viewportbreite. Automatische Prüfungen belegen keine vollständige WCAG-2.2-AA-Konformität.

### Manuelle Prüfung vor einer Freigabe

Mit VoiceOver in Safari und NVDA in einem Windows-Browser jeweils Tastatur und Screenreader getrennt protokollieren. Bei kleiner Fensterhöhe bis zum letzten Navigationsziel tabben und mit Umschalt-Tab zurückgehen. Kontrollieren, dass Header und Fußbereich den Ring nicht verdecken. Bei 200 % Zoom und anschließend mit vergrößerter Standardschrift wiederholen. Menü, Dialoge und Galerie mit Enter öffnen, Escape schließen und Rückkehr prüfen. Suche filtern und zurücksetzen, Fundzahl anhören. Schriftprobe und Achsen per Pfeiltasten bedienen. In einer isolierten Studio-Testgeneration einen leeren Journaltitel speichern, Feldname und Fehleransage prüfen, korrigieren und die Revision erneut laden. Gerät, Version, Eingabemethode und Abweichung je Schritt erfassen.
