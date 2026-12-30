# SHAYE 1.0.0-RC1 · Private Nachabnahme · 30.12.2026

**[Prüfung öffnen](http://127.0.0.1:4365/system/) · [Website](http://127.0.0.1:4364/) · [23 Befunde](http://127.0.0.1:4365/system/#nachabnahme) · [Vergleich](http://127.0.0.1:4365/system/#vergleich)**

Erst die Wirkung der ganzen Website beurteilen. Danach im System die Größe wechseln und die Links, den Index, Schrifttester und Bildwechsel selbst ausprobieren. Für jede Karte Original und RC1 öffnen. „Bereich öffnen“ startet die jeweilige Seite. Auch Fokus, Touch, dunkle und helle Darstellung prüfen. Weitere Wünsche über „Punkt ergänzen“ eintragen. Zuletzt „Protokoll sichern“ wählen.

Die Eingaben bleiben im selben Browserprofil auf 127.0.0.1:4365 je Commit. Nur ein Fenster bearbeiten. JSON ist eine bearbeitbare Sicherung ohne Rückimport. Frühere Statusdaten wurden nicht übernommen oder gelöscht. Die Screenshots sind private Referenzen, teils gemeinsame Ausschnitte. Für Bewegung und den aktuellen Zustand führt die Live-Seite. Alle 23 Entscheidungen beginnen OFFEN.

## Lokaler Betrieb

Die laufende Sitzung ist ein temporärer macOS-Benutzerjob ohne Autostartdatei. Zum Beenden im Terminal `launchctl remove de.shaye.rc1.review` ausführen. Nach Abmeldung oder beendetem Job [start.command](start.command) doppelklicken. Terminal offen lassen, mit Ctrl+C beenden. Beide Server laufen nur auf 127.0.0.1. Der Start prüft SHA256SUMS und bricht bei belegten Ports ab. Bei Fehler keine zweite Vorschau starten. Python wird nur für die lokalen HTTP-Server gebraucht. Das Produkt liegt allein in [site-private](site-private/). Für die E-Studie kommen preview/E und die eingefrorenen Ressourcen preview/R sowie proof zum Einsatz.

[Pflege und Geräteprüfung](../Developer/shaye-foundation/SHAYE_BEDIENUNG_UND_WARTUNG.md) · [Systemvertrag](../Developer/shaye-foundation/docs/DESIGN_RICHTLINIEN.md) · [Entscheidungen](../Developer/shaye-foundation/docs/ENTSCHEIDUNGEN.md) · [Nachweise](Nachweise/)

## Referenz und Bestandsschutz

- Branch development in ~/Developer/shaye-foundation. Produkt, E-System und Prüfansicht a0f94cf1d6c472592ce1de9d95c17d52a09d4757597c20a0d7cff4c5d988cb50. Ergänzende Tests 511a0b4, Dokumentation 9bd59c8. Keine späteren Änderungen an Renderer, Client oder Content.
- Git-Baum content 4599994c978db89536586660b9f42424f9156b48c67b814d3e00e8571368b32d. Snapshot der privaten Projektion fc69fbfdb1cb6e6475ff1751dd5d4e031e52e47199b6b94063a165c4c7ddbf2e in private-manifest.json. Studienidentität preview/generation.json. Belegzuordnung proof/reference.json. Protokoll im System unter #nachabnahme.
- Rückweg über lokalen Branch archive/rc1-qualified-84a9c66 und unveränderte Lieferung ~/SHAYE-1.0.0-RC1. Archivprüfsummen und Allowlist geprüft, 655 private ZIP-Einträge ausgelesen und mit dem Webroot verglichen. V0.9.4 aus ~/SHAYE-094-iIKNHM. Google-Audit und lokaler HTML-Export stimmen nach Entfernung von Listennummern, Satzzeichen und Leerraum in 9701 Buchstaben/Ziffern überein. Kein Bild- oder Versionsgleichheitsnachweis aus dem Zeitstempel.
- Integrität im Lieferordner mit `shasum -a 256 -c --quiet SHA256SUMS`, danach bei laufenden Servern `python3 Nachweise/verify.py`. Der Index bindet Website, Studien, Bilder, Startdateien und Nachweise. Diese Anleitung, veränderliche Sitzungslogs und Arbeitslauf bleiben außen vor. Keine neuen Lieferarchive. Alte Archive repräsentieren ausschließlich den alten Stand.

## Abschlussrevision

| Auftrag | Umsetzung | Nachweis und Grenze |
|---|---|---|
| 1–4, 28, 31 | PASS | Bestehende statische E-Projektion. Nur Rift-Hinweis und Fehlerdokument geändert. 606 Mediendateien, Katalog, Content und zentrale 34.975 Byte CSS plus 10.274 Byte JS unverändert. Kein neuer Laufzeitcode im Portfolio, keine neue Abhängigkeit. Umfangreichere Konsolidierung ohne belegten Nutzen entfällt. |
| 5–8, 10–12 | PASS | Zwanzig Komponenten, zehn Font-IDs, Rollen, Zustände und Eigentümergrenzen dokumentiert. Vier Skillpaare, 17 lokale Glide-Quellen geprüft. Gezielte Übernahme von Revisions-, Nachweis- und Freigabetrennung. Keine Übernahme der Desktop-Laufzeiten. Aktueller Remote-Stand UNVERIFIED. |
| 9, 21 | PARTIAL | Sieben CSS-Breiten plus 2560er Außenfenster. Längere Texte und verändertes Bildformat nur zur Laufzeit in Chromium, ohne horizontalen Seitenüberlauf. Fokus und Zoom auf Astro-Basis. Keine vollständige Überdeckungsprüfung aller Kombinationen. Physische Geräte UNVERIFIED. |
| 13–16, F03 | PARTIAL | maintenance.log belegt synthetische Quellregistrierung, Projekt, bestehende Arbeit, Bildwahl, Reihenfolge, Hero, Journal und Neuzuordnung eines Fixture-Schnitts. studio.log belegt Fotoimport, Abwahl, Save, Neustart und Vorschau. Die erste Position ist geschützt. Keine Neuanlage aller Typen allein per Studio-UI. Kein Import einer neuen echten Fontdatei und kein vollständiger visueller Durchlauf jeder Inhaltsart. |
| 17–24, F02 | PASS | ui-final.log, hub.png, families.png, protocol.png und proof. Drei Browser mit Eingabe, zusätzlichem Punkt, Neuladen und Export. Chromium axe ohne Befund im Einstieg und Protokoll. Kein vollständiger Screenreader-Test. Persönliche Bewertung UNVERIFIED. |
| 25–27, 32, F01/F04–F07 | PASS | check, build, final-test, nojs, focus07, browser2, verify_rc1-2, adversarial_audit-2, contracts, syn, test_public_release, indexing_policy und release_atomic jeweils als .log. 51 interne Routen, 234/234 Matrixfälle, 65/65 Funktionen, 30 Fokusprüfungen. Separat 44 private Routen in drei Engines, 109 Projektanker, 72/72 plus 22/22 RC1-Prüfungen und 15/15 Zusatzprüfungen. Prüfumgebung lokal. Fremder Offline-Neubuild und externe Browser UNVERIFIED. |
| 29–30, 33–35 | PASS | Start nach Beenden des Benutzerjobs erneut geprüft. Alle 655 Webdateien per Manifest und HTTP geprüft, Fehlerstatus auch bei Zugriff auf interne Pfade. Nur die Systemseite änderte sich bei der letzten visuellen Anpassung, danach erneuter UI-Test. |
| Veröffentlichung | BLOCKED | HOLD. Reale Exportprobe endet mit Code 2 ohne Autorisierung. Kein Push, kein Hosting-Eingriff, keine Rechteerteilung. Versionsanhebung und zusätzliche Gesamtarchive N/A. |

Die ersten RC1-Prozesse verloren beim Ende der Shell ihre Verbindung. Gültig sind die Läufe mit Suffix -2. Abgebrochene Browseranfragen hinterließen BrokenPipe-Meldungen im Serverlog. Der alte Browserlauf erwartete eine zweite Rift-Variante und sechs Regler. Der korrigierte Lauf browser2 prüft fünf sichtbare Achsen und den Schnittwechsel an Ulmer Fraktur. Die Astro-Matrix ist von der E-Prüfung zu unterscheiden. Vergleichsbilder des ersten internen Entwurfs sind historisch, die aktuelle Systemansicht zeigen hub.png, families.png und protocol.png.

Nächster Schritt ist die persönliche Sichtung. Motivwahl und Reihenfolge, Profilquelle, weitere Arbeiten einschließlich Rift, Texte, Rechte, Downloads, reale Geräte und spätere Veröffentlichungsentscheidung bleiben offen. Änderungen nur gesammelt in einem weiteren Auftrag.
