# Paketprüfung V2.5.2

- Release HOLD; keine produktive Installation.
- HTML SHA-256: `4e04d29c7888ba3f660a8baf902322bae598cc8e99d0a6ec2062547b22b23e1b`
- 168/168 synthetische Prüfgruppen (160 Bestand + 8 neue Nachweisprüfungen) bestanden. Alle Nachweise an finalen HTML-Hash gebunden. Host-Prüflauf PARTIAL, 1 PASS und 16 BLOCKED (separate Prüfungen, nicht in den 168 enthalten). Native Speicher-, Neustart-, weitere Engine- und reale Produktabnahme offen.
- Referenzstände V1.1–V2.5.1 unverändert; kritische CLI- und Intake-Dateien byteidentisch.
- Deterministischer Rebuild bytegleich; ausschließlich FTP-Upload/index.html, byteidentisch zur Offline-Datei.
- Lokaler Dateiaustausch und Rollback auf V1.6, V2.0, V2.0.1, V2.1, V2.2, V2.3, V2.4, V2.5 und V2.5.1 bytegleich geprüft. Recovery-Rundlauf V2.5.2 ↔ V2.5.1 separat nachgewiesen.
- Explizite Dateiliste; Manifest für alle Nutzdateien (nicht sich selbst). ZIP-CRC-, Pfad-, Byte- und Hashprüfung vor lokalem atomarem Dateiaustausch. Keine privaten Nutzerdateien oder eingebetteten ZIP-Dateien.
