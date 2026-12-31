# Alfahosting · Vorbereitung, HTTPS-Check, FileZilla-Upload & Rollback

**Status:** Vorbereitung für späteren produktiven Betrieb · **Veröffentlichung bleibt HOLD.**  
**Kanonische Hauptdomain:** `https://shaye.de/` · **Zielhost:** Alfahosting · **Übertragung:** FileZilla (bevorzugt **SFTP** statt unverschlüsseltem FTP).

---

## 1. Lesende Live-Prüfung `https://shaye.de` (Stand 30.12.2026)

Ausschließlich lesend geprüft (keine Änderungen am Server, keine DNS-/Zertifikatsänderungen):

| Merkmal | Ergebnis | Einordnung |
|---|---|---|
| `http://shaye.de/` | `HTTP/1.1 200 OK`, `Server: nginx`, `Last-Modified: 08 Nov 2022` | Historische Website wird noch direkt über HTTP ausgeliefert (noch keine automatische 301-Weiterleitung auf HTTPS beobachtet) |
| `https://shaye.de/` | `HTTP/2 200`, `Server: nginx`, `Accept-Ranges: bytes` | HTTPS erreichbar; Video-Range-Unterstützung serverseitig grundsätzlich angekündigt |
| TLS-Zertifikat | `issuer=Let's Encrypt (CN=YR2)`, gültig **09.11.2026 – 07.02.2027**, SAN enthält `shaye.de`, `*.shaye.de`, `n05a.de`, `*.n05a.de`, `shaye.agency`, `timvontrostorff.de`, `timvt.de` u. a. | Gültiges Multidomain-/Wildcard-Zertifikat aktiv |
| TLS 1.3 | `Protocol: TLSv1.3`, `Cipher: TLS_AES_256_GCM_SHA384` | Lokal erfolgreich verhandelt — der frühere V0.9.4-TLS-1.3-Befund betraf nur die damalige lokale Testumgebung, nicht `shaye.de` |

*Hinweis:* Die erfolgreiche HTTPS-Verbindung zur historischen Website (Stand 2022) beweist noch nicht die Kompatibilität aller zukünftigen `.htaccess`-Regeln auf dem realen Webspace (insbesondere da `nginx` als Frontend-Proxy vor Apache agiert).

---

## 2. Was vor dem ersten echten Upload noch geklärt wird

Zugangsdaten werden **niemals** in Prompts, Git oder öffentliche Dateien eingetragen. Unmittelbar vor der autorisierten Übertragung werden lediglich folgende Eckpunkte geprüft:

1. Exaktes Ziel-Webroot-Verzeichnis für `shaye.de` im Alfahosting-Kundencenter.
2. Konkreter Tarif-Support für **SFTP** (verschlüsselt, Port 22 bzw. laut Alfahosting-Anleitung) oder mindestens **FTPS** (FTP über explizites TLS).
3. Bestehende `.htaccess` im Webroot (vor jeder Änderung lokal sichern!).
4. Lage geschützter/paralleler Anwendungen (`Listing Desk`, `Job-Profil`, `Musik-Scanner`), damit diese außerhalb des Upload-Zielordners bleiben.
5. Ob HTTP→HTTPS im Alfahosting-Kundencenter direkt als Option aktiviert werden kann (bevorzugt vor einer manuellen `.htaccess`-Regel).
6. Entscheidung zu den 73 historischen URL-Entfernungen und 7 fehlenden Zielen (siehe `docs/RC1-EIGENTUEMER-ANTWORTEN.md`).

Weitere Domains und Subdomains (`n05a.de`, `timvontrostorff.de`, etc.) sind **erst nach dem Start der Hauptdomain** erforderlich.

---

## 3. FileZilla-Übertragungsanleitung (erst nach ausdrücklicher Freigabe!)

Die Upload-Dateiliste bleibt bis zur echten Freigabe **leer**.

1. **Sicherung des Altbestands:** Aktuellen Inhalt des Webroots von `shaye.de` (inkl. `.htaccess`) über FileZilla in einen lokalen Sicherungsordner außerhalb des Entwickler-Repositorys herunterladen und Datum notieren.
2. **Autorisierte Dateien prüfen:** Nur Dateien aus dem freigegebenen `PUBLIC`-Exportordner (`AUTHORIZED` im Manifest, **keine** `.local/`, `preview/`, `review-package/`, `studio/`, `system/`, `lab/`).
3. **Verbindung:** In FileZilla Servermanager auf **SFTP** (oder falls nicht im Tarif: FTPS explizit) stellen. **Binärmodus** für Übertragungen wählen. Keine Synchronisation mit automatischer Löschung.
4. **Neuer Zielordner / Mischstand vermeiden:** Wenn der Alfahosting-Webspace das Umschalten des Domain-Webroots unterstützt, in einen neuen Ordner (z. B. `shaye-rc1-upload`) hochladen und erst nach Stichprobe umschalten. Ist kein Ordnerwechsel möglich, kurzes Wartungsfenster einplanen und erst HTML/Assets sauber ersetzen.
5. **`.htaccess` prüfen:** Angepasste Version von `docs/hosting/alfahosting.htaccess.template` testen — anschließend direkt prüfen:
   - `https://shaye.de/` (200)
   - `https://shaye.de/work/`, `/type/`, `/fotografie/`, `/kontakt/` (200)
   - `https://shaye.de/unbekannt/` (404 mit eigener `404.html`)
   - Videodatei unter `/media/*.webm` (206 Range-Request)
   - Geschützte Nachbaranwendungen unverändert erreichbar
6. **Suchmaschinen erst danach:** Nach erfolgreicher Live-Prüfung `https://shaye.de/sitemap.xml` in Google Search Console einreichen.

---

## 4. Verständlicher Rollback („Rücknahme“)

„Rollback“ bedeutet einfach: **Falls nach dem Upload etwas kaputt ist, sofort den vorher gesicherten funktionierenden Stand zurückspielen.**

- **Mit Webroot-Umschaltung:** Im Alfahosting-Panel die Domain `shaye.de` wieder auf den vorherigen Ordner umstellen (Dauer: wenige Sekunden).
- **Ohne Webroot-Umschaltung:** Die in Schritt 1 gesicherten Dateien + alte `.htaccess` per FileZilla wieder in das Webroot zurückkopieren und die Stichproben-URLs kurz im Inkognito-Fenster neu laden.
