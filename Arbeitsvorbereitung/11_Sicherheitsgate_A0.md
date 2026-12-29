# Gate A0 — Eigentümerfreigabe und sichere Entwicklung
Status 26.12.2026: FAIL. Dieses Dokument und Audit bleiben privat.

1. Eigentümer: GitHub-Sichtbarkeit auf Private stellen. Zugriff auf alle anderen Geräte und alte Klone kontrollieren. Kein weiterer öffentlicher Push.
2. Hosting-Verantwortlicher: potenziell gültige offengelegte Datenbankpasswörter und WordPress-Authentifizierungsschlüssel widerrufen/rotieren; SSL-Reste klassifizieren. Auswirkungen auf Dienste und Sessions berücksichtigen. Keine Werte in Tickets, Chats oder Reports.
3. Lokaler Agent: unveränderten Bestand außerhalb Git/Webroot sicher sichern und Rücksicherung nachweisen. Nur redigierte Befunde dokumentieren, keine produktiven Systeme testen. Geschützte Tools ausschließlich abgrenzen, nicht verändern.
4. Agent: bereinigtes Portfolio aus freigegebener Positivliste in separatem Verzeichnis mit neuer Historie vorbereiten; Alternative qualifizierte Git-Historienbereinigung nur nach Eigentümerfreigabe. Alte Referenzen, Caches, Clones und Rechte berücksichtigen. Keine Force-Pushs oder Remote-Änderungen eigenständig durchführen.
5. Agent/Verantwortlicher: lokaler Secret-Scan aller für die Veröffentlichung vorgesehenen Git-Refs und Artefakte mit redigierter Ausgabe; frühere Exposition und Rotation gesondert bewerten. Freigabepflichtige Medien, Fontdateien, Logos und Fremdcode im Lizenzregister erfassen.
6. Eigentümer: A0 erst bei dokumentierter Rotation/Entkräftung, sauberer Historie/Allowlist, Rechtequalifikation und ausdrücklicher Freigabe schließen. Öffentlicher Release ist nicht Voraussetzung für sichere lokale Audit-/POC-Arbeit.

Quelle: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
