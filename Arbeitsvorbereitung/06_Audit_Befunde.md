# Audit-Evidenz 26.12.2026

## Aktualisierung V1.2.0
Dieser ältere Stichprobenbericht bleibt als Evidenz erhalten. Aktueller Remote- und Variantenbefund in 10_SHAYE_Deep_Repository_Audit_V1.2.0.md; dortige Prüfgrenzen und 11_Sicherheitsgate_A0.md haben Vorrang.


## Bestätigte lokale Stichprobe
Elf Originaldateien wurden aus den Chat-Uploads gelesen; insgesamt 330,069 Bytes (ohne Bilder/Fonts/weitere Unterseiten). SHA-256 je Datei in `Daten/Stichprobe_Dateien.csv`; Messmethode und Details in `Daten/Stichprobe_Messwerte.json`. Node v22.16.0 in Chat-Container, kein Laufzeit-/Browser-Test.

| ID | Befund | Status / Priorität |
|---|---|---|
| A01 | 295 a, 353 div, 1 h1, 59 h2, 57 img, 32 distinct src, 6 section, 13 script Tags. Wiederholte Inhalte in HTML und online erkennbar. | bestätigt; P1 |
| A02 | stylesheet.css 88.695 Zeichen; 13 @media (11 unterschiedliche Schwellenwerte), 103 position:absolute, 31 !important, 636 vh / 252 vw Regex-Vorkommen. | bestätigt; P1 |
| A03 | Native Ziel-IDs fehlen für #aboutme, #design, #fotografie, #kontakt, #n05a-type, #projekte. Fullpage-Laufzeit kann Anker anders handhaben. | statisch bestätigt; Browser prüfen; P1 |
| A04 | cursor.js: node --check FAIL (Unexpected token '}'); fehlende lokale Definitionen cursor/h. Nicht als direktes script src in index eingebunden. Andere JS-Dateien syntaktisch PASS. | bestätigt; tatsächliche Verwendung offen; P1 |
| A05 | f-ly.js: 28 Links (0–27), Math.round(Math.random()*28) kann 28 erzeugen (~1/56). | bestätigt; P1 |
| A06 | fullPage 3.1.2 Header GPLv3/kommerziell, jQuery 3.6.0 Header; fullpage.js async, globale Overflow-Sperren. | bestätigt; Race Condition nur Hypothese; Lizenz P0 |
| A07 | sw.js importScripts Workbox 6.3.0; direkt in HTML eingebunden und laut Inline-Logik Registrierung. Caches assets/images maxEntries 1000, Alterslimits 999999s / 7 Tage. Root Scope im Manifest. | bestätigt im Code; tatsächliche Controller und App-Wechselwirkung offen; P0 |
| A08 | Manifest JSON gültig; 9 screenshots, 6 shortcuts, portrait-primary, minimal-ui, scope '/', nichtstandardisierte permissions/version. | bestätigt; P2 |
| A09 | XML-Sitemap parsebar: 33 URLs inkl. PDF; Daten 22.08.2022. robots.txt ohne allgemeine Wildcard-Gruppe, zwei HTTP/HTTPS-Referenzen. | bestätigt; P1 |
| A10 | fonts.css und stylesheet.css wiederholen Tokens, Overflow/Selection-Regeln und Font-Faces; unterschiedliche Dateinamen der Animationsschrift. | bestätigt; tatsächliche Fontdateien fehlen; P1 |
| A11 | Globale user-select/overflow-Sperren, viewportbasierte Typografie, entfernte Input-Outlines. | statisch bestätigt; WCAG-Konformität nicht gemessen; P1 |

## Erneute Onlineprüfung
Startseite, HTML-Sitemap, Oase, Rift, Architektur, Blog, Store, fonts.n05a.de, About, Kontakt, Moodboard und Portfolio lieferten extrahierbare Inhalte. Startseite zeigt mehrfach dieselben Projekte. Architektur-Seite hat mehrere Bildvorschauen; Store und fonts.n05a.de liefern sehr ähnliche Inhalte. Moodboard und Portfolio liefern wenig eigenständigen Text; visueller Inhalt kann bei Textextraktion fehlen. Abrufe von Root-Sitemap, robots.txt und verschachtelter Sitemap waren im Webtool nicht möglich. Kein daraus abgeleiteter 404-Status. Kein Live-Browser, kein Netzwerk-Waterfall, keine Lighthouse-Messung, keine vollständige Status-Matrix. URL-Seeds enthalten die jeweils erneute Beobachtung. Vorige Analyse (Archiv) ist ergänzend, nicht neu bestätigtes Material.

## Noch lokal zu leisten
Gesamtinventar, Abhängigkeitsgraph, Link-/HTTP-Matrix, CSS/JS je Unterseite, Originalmedien und Schriftachsen, neue Komponenten, Rechte-/Secret-/Git-Historienprüfung, Hosting, Browser-Baselines, vollständige Tests. Kein Zugriff auf produktive Server-Konfiguration oder unbekannte lokale Dateien im Chat. Keine tatsächliche Repo- oder Lizenzfreigabe verifiziert.
