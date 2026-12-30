# Abnahme 0.6.0 · Content Studio & Design Governance

**Privater MVP technisch geprüft. Redaktionelle und produktive Freigabe offen.**

Ausgangspunkt war development bei 1a24b7a, eigenständiges SHA-256-Repository ohne Remote. Das Git-Bundle wurde in einem separaten Verzeichnis wiederhergestellt und mit fsck geprüft. Das private Archiv mit Build, Medien, Protokollen und altem Review liegt im QA-Ordner SHAYE-0.5.0-pOyL9w. Der alte Website-Prozess auf 4328 blieb in Betrieb. Das Studio läuft unter 4336. Der Entwurfsserver startet bei Bedarf auf 4337.

## Ergebnis

- M0 integriert die Methoden des bereitgestellten R04-Registers für Glide e98f2404de8d1a897a87148ecc349a6300e17935. Zwölf Quellen sind in docs/glide_sources.json referenziert. Maßgeblich für die Übertragung sind die 14 Entscheidungen in docs/GLIDE_TRANSFER.csv. Keine erneute Remote-Analyse, kein Glide-Code, keine Lizenzänderung. 25 Rollen, 16 Kontrastberechnungen, 13 Kit-Tests und vier wortgleiche Skillpaare. Die beiden G44-Fehler waren reproduzierbar. Alle acht isolierten R04-Fälle bestehen nach dem Fix.
- M1 liefert eine lokale Hülle, die Gesamtzahlen einschließlich zwölf Arbeiten, zwölf offener Rollen und 70 Aufnahmen aus dem Bestand berechnet. Journal, Schriftfamilien, Software, Lab und Profil führen lesende Listen und Details. Die administrative Oberfläche hat keine Astro-Route.
- M2 liefert stabile Modulschlüssel für 50 Module, bearbeitbare Projekttexte, registrierte Bildzuordnungen und Reihenfolge nach dem Einstieg. Nicht bearbeitbare Felder und Originale bleiben erhalten. Die drei Editoren teilen ein strikt validiertes Revisionsformat. Vorbereitung und Commit sind getrennt. Es gibt keine automatische Übernahme in die Basis.
- M3 umfasst Bildtexte für fünf Serien, Home-Kuratierung und A/B/C als Entwurfswahl. Die öffentliche Entscheidung bleibt offen. B wird zusätzlich durch einen kompakten typografischen Abschnitt nach der Werkauswahl erprobt, C bleibt fotografischer Einstieg. Native Anker funktionieren ohne JavaScript. Mit JavaScript markiert aria-current die aktive Studie. Interne Pfeile sind von externen Verweisen getrennt.
- M4 erweitert die Prüfungen um echte Farbwerte, Fokusziele, lange Texte und die redaktionellen Schreibpfade. Die Vergleichsbilder wurden aus der aktuellen Website erzeugt. Die historische Entscheidungsvorlage von 0.5.0 bleibt als Vergleichshilfe erhalten.

## Prüfnachweise

| Prüfung | Lokaler Befund |
|---|---|
| Astro, npm test | 0 Fehler, Warnungen und Hinweise. 51 HTML-Seiten und alle Referenzprüfungen. Zwei Builds mit 660 bytegleichen Dateien. Keine Studio-Routen oder erkannten Studio-Ressourcen in dist. |
| Sechs Basissuiten | Privat 80 Fälle einschließlich echter Dateitests. Fixture 77 Fälle. Schema zusätzlich privat 19, synthetisch 18. |
| Regression | 51 Smoke, 51 No-JS, fünf Ausschlüsse, 234 Browserfälle, 65 Funktionen, 1008 Varianten. 63 gezielte Studienprüfungen einschließlich aller sieben Videos in drei Engines. 18 R03-Proben plus Grenztests. |
| G45 Website | 54 Fälle mit berechneter Hintergrundfarbe, aktiver Studie und fokussierbarem unverdecktem Work-Link in drei Engines. |
| Studio | Getrennte Datenverzeichnisse für Fixture und private Testkopie. Je drei Astro-Entwurfsvorschauen mit Inhaltsprüfung, expliziter Save, Reload, Rückgängig, Wiederholen, Restore und zweiter Tab mit veralteter Revision. Die normale private Historie blieb leer. |
| Studio-Browser | 36 Kombinationen aus sechs Breiten, zwei Themes und drei Engines. Zusätzlich zwei Editorläufe und ein Nur-Lesen-Lauf. 200 Prozent Root-Schrift bei langen deutschen Texten, Fokus und Trefferprüfung, Menü-Escape, Dialog, leerer Filter, ungültige Texte und Konflikte. axe in Chromium an Übersicht, Dialog, Case, Serie und Home in beiden Datenumgebungen. |
| Schutz und Recovery | Origin, Host, CSRF, Pfade, Symlink, Payloadlimit, unbekannte Felder, fehlende IDs, externe Basisänderung, ungültige Reihenfolge, unterbrochene Vorbereitung, Zustand zwischen Link und Bereinigung. Preview verändert die Historie nicht. npm audit ohne bekannte Befunde, Gitleaks ohne Treffer im Build. |
| Paket | 136 Website- und 11 Studio-PNGs, synthetische Umgebung, Quellcode, Skills, Vertrag, Protokolle und Manifest. Separat entpacken und nach REVIEW_README.md prüfen. |

Geprüft mit Node 26.15.1, npm 11.21.3 und Python 3.12.16 auf macOS. Chromium 161, Firefox 162 und WebKit 27.2 über Playwright. Exakte Versionen stehen im Review. Der erste Studio-Durchlauf blockierte eine vom Test eingesetzte Inline-Style-Regel. Die Testmethode wurde angepasst, die CSP blieb streng. Ein temporärer Kontrastbefund beim Wechsel der Home-Ansicht führte zur Entfernung des Hintergrund-Farbübergangs. Die erneute Prüfung bestand.

Manuell verglichen wurden die drei R04-Montagen und Studio-Aufnahmen von Übersicht, Formularen, Dialog und mobiler Ansicht. Die synthetische Schrift zeigt bewusst Platzhalterglyphen. Im Fixture verwendet das Studio deshalb Systemschrift. Keine vollständige menschliche Designabnahme, kein physischer Geräte-, Windows-, Screenreader-, Safari-, Stromausfall- oder Hostingnachweis. Browserzoom wurde simuliert.

## Performance und offene Punkte

Lokaler 12-Routen-Vergleich unter denselben Chromium-Einstellungen wie zuvor. Von 250.183 auf 250.910 Bytes für Home, von 340.736 auf 341.334 für Work und von 955.875 auf 956.473 für Architektur. Bei Digitale Skulptur stieg die Übertragung von 390.880 auf 467.216 Bytes. Das Laden von Medien im Messfenster variiert. Der Einzellauf erlaubt keine gesicherte Ursachenzuordnung. Alle zwölf Routen bleiben im jeweiligen Arbeitsbudget. Keine Feldmessung.

Der Abgleich der 43 Vorbefunde hält 31 PASS, neun PARTIAL und drei DEFERRED fest. G44 bis G49 sind im beschriebenen Umfang umgesetzt. G50 bleibt der persönlichen Entscheidung vorbehalten. R09, D32 und E36 bleiben teilweise offen, weil der gerenderte öffentliche Abhängigkeitsgraph fehlt. Das Release endet weiterhin mit 2. Die drei öffentlichen Listen sind leer. Keine Änderungen an geschützten Anwendungen, historischen Beständen oder Glide. Kein Push oder Deployment.
