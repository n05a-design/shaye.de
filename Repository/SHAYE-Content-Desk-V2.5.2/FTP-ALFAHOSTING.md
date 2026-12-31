# Content Desk V2.5.2 – FTP/FTPS-Konzept und private Testinstallation

Status: HOLD. Dieses Dokument autorisiert weder Upload noch Veröffentlichung. Das Verzeichnis `FTP-Upload/` im einzigen Gesamtpaket enthält nur die statische Anwendung, keine Nutzerdaten. Vor einer tatsächlichen Installation gesonderte Eigentümerfreigabe einholen.

## Übertragbare Prinzipien aus den beigefügten Referenzarchiven

- Listing Desk V2.0.3: `README-ALFAHOSTING-V203.md`, `BACKUP-UND-WIEDERHERSTELLUNG.md`, `UPDATE-ANLEITUNG.md` – Entwickler/FTP strikt trennen, serverseitiger Zugriffsschutz, externe Backups, Rückdownload und Hashprüfung, isolierte Testinstanz.
- Music Deals Scanner V4.2.0: `DOCUMENTATION/FTP_DEPLOYMENT.md`, `BACKUP_RESTORE.md`, `UPDATE_GUIDE.md` – Programm- und Datenverzeichnisse getrennt, neuen Release bereitstellen, Versionswechsel kontrollieren, vorherige Version und Sicherung für Rollback erhalten.
- Nicht übernehmen: PHP-/SQLite-Backend, Login-/Sessionlogik, Cron, Setup-Codes und private Serverdatenbank. Für Content Desk ist das gegenwärtig nicht erforderlich und würde die bestehende Offline- und Datenschutzarchitektur verändern.

## Zielstruktur

`content.shaye.de` (Vorschlag, noch nicht eingerichtet), separates Webverzeichnis, ausschließlich `index.html` als Anwendungsdatei. Serverseitigen Verzeichnisschutz im Alfahosting-Kundenmenü separat konfigurieren; bereits vorhandene Schutzdateien nicht überschreiben. HTTPS zwingend. Keine Ablage von JSON-Entwürfen, Medien, Entwicklerpaketen, Referenzständen, Logs oder Backups in der Webroot. Keine Nutzung desselben Origins wie andere interne Anwendungen. Noindex ist nur ein zusätzlicher Hinweis, kein Zugriffsschutz.

Die lokal gespeicherten Projekte bleiben im jeweiligen Browserprofil und Origin. Ein FTP-Upload verteilt nur den Programmstand und führt keine Datenmigration auf dem Server durch. Auf einem anderen Gerät kann die Anwendung geöffnet werden; Projekte werden bewusst per Gesamtbackup übertragen, nicht synchronisiert. Gleiches Origin (Schema/Host/Port) bei Updates beibehalten, damit eine zuvor aktivierte Browserablage erreichbar bleibt. Beim Umzug von Datei-URL zu HTTPS, Wechsel der Subdomain oder eines Browserprofils vorher Gesamtbackup herunterladen und dort öffnen. Browserablage ist keine verschlüsselte Sicherung.

## Erstinstallation (nur autorisierte private Testinstanz)

1. Eigenständiges Zielverzeichnis und separate geschützte Subdomain anlegen. HTTPS und tatsächlichen serverseitigen Passwortschutz **vor** Upload konfigurieren. Mit abgemeldetem/privatem Browserfenster prüfen, dass Zugriff verweigert wird (z. B. 401/403); keine bloße versteckte URL.
2. Gesamtpaket lokal entpacken. `python verify_ftp.py FTP-Upload/index.html` oder SHA-256 mit `SHA256SUMS.txt` abgleichen. Ausschließlich `FTP-Upload/index.html` übertragen; niemals das Gesamtarchiv hochladen. Keine FTP-Zugangsdaten in der Anwendung oder in Exporten hinterlegen.
3. FileZilla per SFTP oder FTPS (nicht unverschlüsseltes FTP) verwenden; Binärmodus. Die Datei in das zuvor geschützte Verzeichnis übertragen. Keine bestehenden Tools/Website-Verzeichnisse ändern.
4. Per FileZilla zurückladen und `python verify_ftp.py <index.html>` ausführen. Unauthentifizierten Zugriff auf / und /index.html prüfen; mit Authentifizierung HTTPS/HTTP 200 und richtige Version prüfen. Verzeichnislisting deaktiviert halten. Serverseitig Framing untersagen (z. B. X-Frame-Options: DENY bzw. CSP frame-ancestors); bei Meta-CSP ist frame-ancestors nicht wirksam. Sicherheitsheader mit der bestehenden Hosting-Konfiguration abstimmen. Developer-Archiv und Backup-Pfade dürfen nicht vorhanden sein.
5. Auf dem tatsächlichen Origin synthetische Projekte anlegen, Browserablage explizit aktivieren, sichern, Browser schließen/öffnen, Bestand wiederherstellen und Gesamtbackup importieren. Separaten Browser und mobiles Gerät prüfen. Ein synthetisches Agentenpaket lokal erzeugen, die Prüfsummen mittels verify_intake.py kontrollieren und sicherstellen, dass kein Medienupload bzw. keine API-Anfrage stattfindet. Ohne Freigabe keine echten vertraulichen Inhalte verwenden.

## Update (derselbe abgegrenzte FTP-Ordner)

Eine separate inhaltsgleiche Update-ZIP ist nicht erforderlich; derselbe `FTP-Upload/index.html`-Kandidat ist Erstinstallation und Update. Das Programm hat keine serverseitigen Nutzerdaten, die migriert werden müssten.

1. Im bisherigen Content Desk **Gesamtbackup** und gegebenenfalls Einzelentwürfe exportieren, Medien separat sichern, Backup auf Wiederherstellbarkeit prüfen. Aktuelle serverseitige `index.html` über SFTP/FTPS lokal sichern, Hash protokollieren. Zugangsschutz-Konfiguration nicht ändern. Alle Bearbeitungstabs schließen.
2. Neues Paket verifizieren. Die qualifizierte HTML-Datei nicht manuell ändern (CSP bindet den Scriptblock an seinen Hash). Neue Datei unter einem temporären Namen innerhalb des bereits geschützten Verzeichnisses übertragen, Rückdownload und SHA-256 prüfen. Erst dann kontrolliert in `index.html` umbenennen/ersetzen. Ob der Host einen atomaren Rename-over-existing unterstützt, vorher mit synthetischen Dateien prüfen. Wenn nicht, Wartungsfenster und lokale Sicherung verwenden; keine Annahme einer atomaren Veröffentlichung.
3. Nach Hard Reload richtige Version, Schutzregeln und Browserbestand testen; bei gleichem Origin ist explizit gespeicherter Bestand erreichbar. Keine automatische Speicherung oder Übertragung. Vor einem Rollback den aktuellen V2.5.2-Gesamtbestand zusätzlich als Recovery-Archiv sichern.
4. Rollback: die vorher gesicherte `index.html` über geschützten Pfad wiederherstellen und Bytehash prüfen. V2.5.2 behält die V2.2-Workspace-/Recovery- und V1.6-Draft-Schemata bewusst bei. Der Recovery-Rundlauf V2.5.2↔V2.5 und historisch V2.5↔V2.4 sind synthetisch nachgewiesen; der frühere Rundlauf mit V2.3 bleibt belegt; ein Rollback auf V2.2 ist auf Formatebene möglich; vor Rückkehr Backup und Anwendungstest durchführen. Legacy-Gesamtbackups ohne neue Lifecycle-Felder können weiterhin gelesen werden; V2.1 und ältere Programme verstehen die optionalen neuen Lifecycle-Felder und Recovery-Archive nicht. Vor Upgrade einen ursprünglichen, kompatiblen V2.1-Sicherungsstand erhalten. Für frühere Versionen bleibt ein kompatibler ursprünglicher Backupstand erforderlich; V1.5 akzeptiert das Draft-Schema 1.6 nicht. Die lokale Browserablage nutzt denselben Schlüssel; ältere Versionen nach Rollback nicht blind auf dem neuen Bestand speichern lassen. Keine manuelle Umdeklaration neuer Datenformate als alte Version.

## Live-Abnahmetor

- HTTPS, Passwortschutz (unauthentifiziert verweigert), Datei-Hash, dedizierter Origin, keine privaten Dateien auf dem Server.
- Chromium/Firefox/Safari, `file://` separat, Browserablage und Quotenverhalten nativ, Wiederherstellung nach Reload, Browserwechsel und Update; ein aktiver Bearbeitungstab, Konfliktmeldungen bei bereits geänderter Ablage.
- Reale Arbeitsabläufe und persönliche Freigabe bleiben offen. Dieses Paket installiert nichts automatisch und enthält keinen produktiven Zugangscode.

## Perspektive

Wenn geräteübergreifende, gleichzeitige Bearbeitung und zentrale Projekte später tatsächlich erforderlich werden, wäre ein getrenntes, explizit autorisiertes Hostingprofil denkbar (Authentifizierung, private Datenablage außerhalb Document Root, versionierte API, sichere Backups, Konfliktprüfung). Nicht Bestandteil V2.5; kein verpflichtendes Backend und keine automatische Datenübernahme. Der kontrollierte lokale Agentenpaket-Export bleibt erhalten; auch im gehosteten Betrieb werden die ZIP-Dateien ausschließlich im Browser erzeugt. Agentenpakete, private Masterberichte und Projektbackups niemals in der Webroot ablegen. Die Live- und Praxisabnahme bleibt offen.


## V2.1 – zusätzlicher Rückrollhinweis

V2.0 befindet sich als unveränderte HTML-Referenz im Gesamtpaket. Vor Dateiaustausch Programme und externe Backups sichern; nur `FTP-Upload/index.html` übertragen. Der neue Agentenpaketvertrag `/2` benötigt den neuen lokalen Verifier samt `intake_contract.json`, nicht den V2.0-Verifier. Der Entwurfsvertrag bleibt 1.6. Browserdaten und Medien nicht in die Webroot kopieren. Der lokale Rückrolltest ist keine Live-Hosting-Qualifikation.

## Lokale Foundation-Brücke

`foundation_bridge.py`, `FOUNDATION-INTEGRATION.md`, alle Pläne, Rechtebelege, Foto-Eingänge und Testnachweise bleiben strikt lokal und gehören nicht in die Webroot. V2.0.1 ist zusätzlich als bytegleiche Rückrollreferenz enthalten. Die Hosting-Version hat keine Verbindung zum Bridge-Werkzeug oder zur Foundation. Keine Serverinstallation der Bridge vorgesehen.

## V2.2 – lokale Medienpersistenz

IndexedDB ist getrennt von der bisherigen Metadatenablage, ausdrücklich bedienbar und origin-/profilgebunden. Vor Origin-Wechsel Recovery-Archiv und Originale extern sichern. Native IndexedDB-Qualifikation auf dediziertem, autorisiertem HTTPS-Origin ist offen: speichern, Reload/Neustart, Wiederherstellung, Konflikt zweier Tabs, Speicherquote, bewusstes Löschen, Offline-Archiv-Roundtrip. Recovery-JSON niemals auf den Server laden. Die V2.1-HTML-Rückrollreferenz befindet sich im Gesamtpaket; ein Programmrollback migriert keine neueren Lifecycle-Daten rückwärts.

## V2.4 – Creative Workspace

`creative_reference.py`, Referenzdateien, Testmedien, Vergleichsscreenshots, Quellcode und Nachweise bleiben lokal. Nur `FTP-Upload/index.html` gehört in die private Webroot. Die CSP gestattet lokale `blob:`-Schriftquellen, weiterhin keine externen Schrift-, Medien- oder API-Anfragen. Dateibasierten Import, FontFace, Video-Codec und PNG-Frame-Download zusätzlich am echten geschützten Origin prüfen. Vor Programmrollback V2.3-Referenz und aktuelle Recovery-Datei getrennt sichern.

## V2.5 – Daily Driver

Vor Update private Recovery-Datei mit Medienprüfsummen und vorhandene index.html sichern. `tests/native_recovery.py` qualifiziert auf isolierten temporären lokalen Origins native IndexedDB-Speicherung, Reload, Konflikt und Löschung, soweit die Browser verfügbar sind. Der tatsächliche dedizierte HTTPS-Origin und Browser-Neustart im eigenen Profil bleiben separat zu testen. Keine Transaktion über FTP, keine synchronisierte Speicherung. V2.4 liegt als unveränderte Referenz bei.
