# Neue Arbeiten ins Portfolio aufnehmen

**Visual Review II.** Das Journal zeigt persönliche Gedanken zu Gestaltung. Arbeitsfassung für die Übersicht „Gedanken zu Design, Typografie und gestalterischen Fragestellungen.“ Historische Artikelkennzeichnungen bewahren. Kategorieüberschriften mit passendem übergeordnetem Ziel verlinken, Selbstlinks und doppelte Aktionen vermeiden. Jede sichtbare Einleitung muss Information, Perspektive oder Orientierung hinzufügen. Reine Wiederholungen wie „Fotografische Serien.“ entfallen. Alttexte, Namen, SEO, Rechtsangaben und individuelle Aussagen schützen. „Arbeiten und Themen entdecken.“ bei Bedarf später durch einen konkreten Filterhinweis ersetzen.

Für Suchtreffer nur registrierte Cover oder verifizierte Softwarebilder einsetzen. Ohne Bild typografisch bleiben. Eigene Verwendung je Position und Derivat prüfen, keine automatische Rechteübertragung. Bildtexte nicht als zusätzliche Suchbegriffe aufnehmen.

**RC1.** [Pflege in Kürze](../SHAYE_BEDIENUNG_UND_WARTUNG.md) und [aktive E-Vorschau](http://127.0.0.1:4365/system/). Frühere Vergleichsports unten gehören zu ihren Studiengenerationen.

## Gestaltung vergleichen

Bei transparenten Arbeiten im tatsächlichen Raster und im geöffneten Bildbetrachter hell und dunkel prüfen. Bei Bedarf die betroffene Verwendung und geeignete Trägerfarbe im Arbeitsblatt notieren. Keine Änderung der Datei selbst oder der Entwurfsversion. [Vorgehen für die Studien](DESIGNSTUDIEN.md#pa1).

Die Auswahl in der [privaten Vergleichsseite](http://127.0.0.1:4331/) bleibt getrennt von redaktionellen Revisionen. Vor dem Gerätewechsel die Präferenzen als JSON privat exportieren. Für den Agenten Route, Bildschirm, Aspekt und gewünschte Wirkung benennen. Der Export dokumentiert Wünsche, er ändert keine Website. Ein Studio-Entwurf auf 4337 ist noch kein Build der drei Websites. Aktualisierung siehe [Designstudien](DESIGNSTUDIEN.md).

## Auftrag an einen Agenten

Ein Ordner mit zulässigem Material und ein kurzer Auftrag genügen für den Einstieg. Das Arbeitsblatt ist optional. Kleine Korrekturen können direkt im Studio oder mit einem Agenten erfolgen. Bei neuen Arbeiten kann der Agent die Aufnahme bis zur geprüften privaten Vorschau übernehmen.

> Prüfe das Material in [privater Ordner] für [Zweck]. Mein Beitrag war [gesicherte Angaben]. Beachte [Nutzung und Vertraulichkeit]. Entwickle aus den vorhandenen Motiven eine passende Darstellung. Erhalte bestehende Entwürfe. Zeige mir die private Vorschau, die offenen Fragen und die durchgeführten Prüfungen. Veröffentlichung bleibt HOLD.

### Ablauf für Codex, ChatGPT und Antigravity

1. **Rahmen klären.** Preflight gemäß AGENTS.md. Arbeitsstand, aktiven Entwurf und Speicher prüfen. Nur den bezeichneten Eingang unter `.local/inbox/` und zulässige Quellen auswerten. Vor Verarbeitung vertraulicher Arbeit klären, ob Speicherung, Synchronisierung und die konkret eingesetzte KI dafür zugelassen sind. Keine selbstständige Weitergabe an andere Dienste. Bei fehlendem Dateizugriff den Entwurf als Vorschlag kennzeichnen und die Umsetzung an einen Agenten mit lokalem Zugriff übergeben.
2. **Material sichten.** Originale unverändert lassen. Dateitypen, Auflösung, Seitenverhältnis, Dubletten, Reihenfolge, Metadaten und Beleglage prüfen. Arbeitskopien gruppieren, eine Auswahl begründen und offene Fragen bündeln. Sichtbare Merkmale, belegte Aussagen und Vorschläge getrennt halten. Für unsichere Rolle, Wirkung, Kontakt oder Freigabe keine Tatsachen ergänzen.
3. **Präsentation formulieren.** Erst die Aufgabe des Besuchers benennen, dann Leitmotiv, konkurrierende Einstiege und Bildfolge am Material beurteilen. [Gestaltungsvertrag](DESIGN_RICHTLINIEN.md) und vorhandene Komponenten nutzen. Nur erforderliche Layoutvarianten entwickeln. Für eine Serie die vorhandene Fotoaufnahme unten nutzen. Ein neuer Fall benötigt kein neues Editorformular.
4. **Entwurfsstand schützen.** Vor einem Basiswechsel die tatsächlich aktive Generation bestimmen, parallele Schreibvorgänge beenden und nach [Studio-Vertrag](STUDIO_ARCHITECTURE.md) sichern. Bei bestehender Kette Basis pinnen, Backup und Revision prüfen. Auch eine leere Ausgangskette dokumentieren. Unveröffentlichte Änderungen aus einer offenen Sitzung zuerst sichern. Keine Revision manuell überschreiben. Bei reiner Layoutänderung ohne Basiswechsel keine unnötige Migration.
5. **Einbinden.** Stabile IDs und [Felder](FELDER.md) verwenden. Nur registrierte Medien über die vorgesehenen Importwege verarbeiten. Je nach Änderung Katalog, Layout, Text, Bildbeschriftung, Routen, Nutzungseinträge und Rechtebelege abgleichen. Abgeleitete Daten mit ihren Erzeugern aktualisieren. Keine zusätzliche Quelle neben dem Katalog, keine manuelle Änderung an dist oder Freigabestatus. Ein Entwurf für Bewerbungen darf nicht in die öffentliche Auswahl gelangen.
6. **Kompatibilität belegen.** Nach einem Basiswechsel alte und neue Basis vergleichen. Konflikte offen ausweisen und nur mit geklärten Entscheidungen in eine neue Generation übernehmen. Quittung und erneutes Öffnen prüfen. Steuerbare Felder im Studio und der Vorschau vergleichen. Schreib-, Wiederherstellungs- und Negativfälle nur in isolierten Testketten ausführen. Neue geschützte Felder bleiben lesend. Bei Inkonsistenz die bisherige Generation erhalten und die Übernahme stoppen.
7. **Privat abnehmen.** `npm run check`, `npm run build` und `npm test` ausführen. Bei geändertem Layout oder Verhalten zusätzlich die passenden HTTP-, Tastatur- und Sichtprüfungen laut README ausführen. Für Daten- und Studioänderungen die einschlägigen Schema-, Import-, Studio- und Recovery-Fälle ergänzen. Gebaute Basis auf 4328 und Entwurf über 4336/4337 unterscheiden. Verlinkungen, mobile Bildfolge, Suchtreffer und Ausschluss nicht freigegebener Daten kontrollieren. Fehlende Läufe offen benennen.
8. **Übergeben.** Änderungen, geprüfte Revision, lokale URL, Belege, offene Entscheidungen und Rückweg kurz festhalten. Kanonische Dokumente und beide Skillspiegel gemäß Abschlussregel aktualisieren, nur geeignete Dateien lokal versionieren. Keine Rohmedien, vertraulichen Angaben oder Studio-Daten in Commit, Review oder öffentliche Ausgabe übernehmen. HOLD bleibt unabhängig von der redaktionellen Abnahme.

Beginne mit einer Arbeit, die für die angestrebte Stelle besonders aussagekräftig ist. Notiere Zielgruppe und Aufgabe, deinen konkreten Beitrag, die wichtigste Gestaltungsentscheidung und ein belegbares Ergebnis. Eine kurze Bildfolge sollte auch ohne den ausführlichen Text verständlich sein. Fehlende Angaben bleiben offen. Die Auswahl lässt sich später ändern.

## In zehn Minuten zur ersten Arbeitsprobe

1. Wähle eine konkrete Aufgabe aus deiner Zeit bei Ebner, die eine für die angestrebte Stelle wichtige Fähigkeit zeigt. Falls die Ablage noch nicht geklärt ist, beginne mit einer eigenen Designarbeit. Für ungeklärte Arbeitgeberdaten auch keine vertraulichen Dateinamen oder Vorschaubilder synchronisieren.
2. Lege im passenden Eingang einen Unterordner mit einer dauerhaften Kurzbezeichnung an. Kopiere [das Arbeitsblatt](ARBEIT.md) als `Redaktion.md` hinein. Eine leere Kopie liegt unter `.local/inbox/_redaktion/VORLAGE.md`. Nur die passenden Felder bearbeiten.
3. Schreibe zunächst drei kurze Aussagen zu Aufgabe, eigenem Beitrag und belegbarem Ergebnis. Wähle als erste Bildfolge ein Gesamtmotiv, ein Detail der Gestaltungsentscheidung und, sofern vorhanden, die Anwendung. Bei Teamarbeiten benenne die eigene Leistung ausdrücklich.
4. Prüfe, ob die Bildfolge auch ohne längeren Text verständlich ist. Erst am tatsächlichen Material über Hoch- oder Querformat, Beschnitt, Maßstab, Bildabfolge und typografische Gewichtung entscheiden. Vor einer Umsetzung kontrollieren, welches Material in Bewerbung und öffentlichem Portfolio jeweils zulässig ist.

### Material je Arbeit trennen

| Bereich | Ablage und Zweck |
|---|---|
| Original | Separat gesicherte Quelle. Nur einen zulässigen Verweis aufnehmen. Keine Originale in den Importordner kopieren |
| Arbeitsmedien | `medien/` für bearbeitete, bereinigte und eindeutig benannte Kopien |
| Redaktion | `Redaktion.md` für Text, Bildreihenfolge, Alternativtexte, Rollen und Belegverweise |
| Marketing | `marketing/` für Produkttexte, Screenshots und Präsentationsmaterial mit Versionsangabe |
| Ausgabekandidaten | `auswahl/` für konkret geprüfte Ableitungen. Der Ordner erzeugt keine Freigabe |

Ordner nur bei Bedarf anlegen. Neue Inhaltstypen können zunächst mit derselben Vorlage unter `_redaktion/weitere/<kurzname>/` vorbereitet werden. Für den Fotoimport ausschließlich die gewünschten Arbeitskopien und `series.json` direkt im separaten Stapel ablegen. Keine Unterordner als Importquelle verwenden.

## Private Eingänge

Alle Pfade gelten ab der aktiven Foundation. Die Eingänge unter `.local/inbox/` sind von Git ausgeschlossen, werden aber durch OneDrive synchronisiert. Originale und Belege getrennt sichern. Vertrauliches Material nur dort ablegen, wo Speicherung und Synchronisierung erlaubt sind. Für jedes Projekt einen eigenen Ordner mit stabiler Kurzbezeichnung verwenden.

| Inhalt | Eingang | Was bereitlegen |
|---|---|---|
| Fotografie | `.local/inbox/<stapel>/` | Arbeitskopien und `series.json` je Serie |
| Persönliche Designs | `.local/inbox/_redaktion/design/` | Projekttext, Rolle, Bildfolge, Bildnachweise |
| Ebner GmbH | `.local/inbox/_redaktion/ebner/` | Zeitraum, Kontext, eigene Leistung, Team, Zielgruppe, Ergebnis, Nachweis zu Nutzungsrechten und Vertraulichkeit. Bis zur Klärung nur unbedenkliche Notizen |
| Glide, STEPS, Chess & Chains | `.local/inbox/_redaktion/software/` | Unterordner `glide`, `steps`, `chess-and-chains`. Zweck, Zielgruppe, Rolle, Grenzen, Version, geprüfter Commit, passende Screenshots und geprüfte Links |
| N05A Type Foundry | `.local/inbox/_redaktion/n05a-type-foundry/` | Pro Familie Schnitte, Achsen, Version, Schriftproben und Nachweise zu Webnutzung und Weitergabe getrennt erfassen |

**Nur Fotostapel haben einen direkten Importbefehl.** Der Ordner `_redaktion` dient der Vorbereitung. Für andere Arbeiten erst Quellen und Rechte prüfen, Medien registrieren und über den bestehenden Import aufnehmen. Neue Projekt-IDs und Quellfelder gemäß [Feldvertrag](FELDER.md) einbinden und vor dem Basiswechsel den aktuellen Entwurf sichern. Ein kopierter Ordner erzeugt keinen Eintrag. Neue Arbeitgeber- und Drittmaterialien einzeln prüfen. Die Eigentümererklärung gilt für den belegten historischen Eigenbestand.

## Eine Fotoserie aufnehmen

1. Einen Stapelnamen mit Kleinbuchstaben am Anfang und danach nur Kleinbuchstaben, Ziffern oder Bindestrichen wählen, maximal 41 Zeichen. Für eine Serie eine neue, eindeutige ID mit denselben Regeln wählen. Große Bestände in thematische Serien aufteilen.
2. Statische sRGB-Kopien ohne eingebettetes ICC-Profil vorbereiten. JPEG, PNG und WebP bis je 100 MB sind möglich. Flache Dateinamen ohne zusätzliche Punkte oder Pfade verwenden. Keine verknüpften Dateien. Originale außerhalb des Eingangs aufbewahren.
3. [Vorlage für series.json](STUDIO_ARCHITECTURE.md#private-fotoaufnahme--delta-r10) ausfüllen. Titel, Kurztext, Tags und Reihenfolge festlegen. Pro Datei Motiv für den Alttext beschreiben, eine Bildunterschrift und die belegte Rechtegrundlage ergänzen. Mindestens ein Foto auswählen.
4. Im Projektordner auf dem Mac ausführen. `stapelname` jeweils durch den eigenen Ordnernamen ersetzen.

```sh
node scripts/python.mjs scripts/intake.py stapelname
```

5. Den ausgegebenen Wert von `key` aufbewahren. In `.local/intake-KEY/selection.html` die Auswahl prüfen. **Auswahl speichern** lädt eine neue JSON-Datei herunter. Die bisherige Eingabedatei separat sichern, die geprüfte Auswahl als `series.json` im Stapel ablegen und den Befehl erneut ausführen. Bei geänderter Auswahl gilt der neue Schlüssel. Erzeugte Verzeichnisse unverändert lassen.
6. Die Serie in einer eigenen Studio-Kette öffnen. `KEY` durch den vollständigen Schlüssel ersetzen. Bei laufendem Hauptstudio zwei freie Ports verwenden.

```sh
SHAYE_INTAKE=KEY STUDIO_PORT=4356 npm run studio
```

7. Im [Serienstudio](http://127.0.0.1:4356/) Auswahl und Bildtexte prüfen, speichern und die Vorschau auf Port 4357 öffnen. Nach erneutem Start mit demselben Schlüssel die Revision kontrollieren. Für eine zusätzliche Serie `node scripts/python.mjs scripts/intake.py naechster-stapel VORHERIGER_KEY` verwenden. Der Vorgängerschlüssel übernimmt die Aufnahmebasis. Gespeicherte Studio-Änderungen liegen in einer separaten Kette. Vor dem Wechsel sichern und abgleichen. Keine automatische Übernahme in die Hauptkette.

## Bestehendes Portfolio kuratieren

Im [Hauptstudio](http://127.0.0.1:4336/) ein bis fünf vorhandene Arbeiten für die Startseite auswählen und anordnen. Bei Bedarf für die nächste Bewerbung ändern. Die übrigen Arbeiten bleiben erhalten. Bei Projekten die vorhandenen Abschnittstexte, Modulreihenfolge und registrierten Bilder prüfen. Rolle, Ergebnis und Rechte sind geschützte Quellfelder.

Vor dem Speichern Rückgängig und Wiederholen für einzelne Änderungen nutzen. Danach Revision notieren, Entwurfsvorschau auf Port 4337 prüfen und erneut öffnen. Wiederherstellen legt eine neue Revision an. Die Website auf Port 4328 zeigt den gebauten Basisstand. Bei einem Konflikt beide Fassungen sichern und vergleichen. Ein lokaler Entwurf ändert den Veröffentlichungsstatus **HOLD** nicht.

## Was im Studio heute funktioniert

Stand 28.12.2026 · Laufende private Basisrevision 0. Die Übersicht enthält zwölf Case Studies, fünf Fotoserien mit 70 Bildern und sieben Journal-Einträge. Es gibt keine feste Rangfolge.

| Aufgabe | Bedienweg und Grenze |
|---|---|
| Neues Projekt anlegen | **Vorbereitung im Arbeitsblatt.** Keine Neuanlage im Studio. „Arbeit hinzufügen“ in der Startseite fügt nur einen vorhandenen Fall zur Auswahl hinzu |
| Fotografie importieren und Serie erstellen | **Teilweise.** Reale Verarbeitung über den oben beschriebenen Befehl, lokale Auswahl und eigene Studio-Kette. Kein direktes Hochladen oder Zusammenführen im Hauptstudio |
| Projekte und Kategorien organisieren | **Teilweise.** Bereiche und Titelfilter vorhanden. Keine freie Kategorienpflege und keine globale Reihenfolge im Editor |
| Medien zuordnen | **Teilweise.** In „Case Studies“ ein Werk öffnen und pro vorhandenem Bildplatz aus den registrierten Medien dieser Arbeit wählen. Kein allgemeiner Medienpool |
| Beschreibungen bearbeiten | **Direkt.** Vorhandene Projektabschnitte, Bildunterschriften der Serien und Journal-Kapitel. Rollen, Ergebnisbestätigung, Rechte und weitere Stammdaten bleiben geschützt |
| Module anordnen | **Direkt.** „Nach oben“ und „Nach unten“ verschieben vorhandene Module unter dem festen Einstieg. Keine neuen Modultypen im Studio |
| Startseite kuratieren | **Direkt.** Private Studie wählen und eine bis fünf vorhandene Arbeiten hinzufügen, entfernen und sortieren |
| Berufliche Arbeit aufnehmen | **Vorbereitung.** Fachfelder für Kontext, Verantwortung, Beitrag und Nachweis vorhanden. Werkzeuge und Entscheidungsbegründungen zunächst im Arbeitsblatt festhalten. Kein Formular für einen neuen Arbeitgeberfall |
| Software und Foundry | **Lesend.** Produkt- und Schrifteinträge suchen und ansehen. Neue Marketingdaten, Schriftdateien und Varianten werden außerhalb des Editors qualifiziert |
| Speichern und Wiederherstellen | **Direkt.** Zurück, Wiederholen, Speichern und Versionen. Bei Basisrevision 0 ist noch keine frühere Nutzerrevision vorhanden |
| Private Vorschau | **Direkt.** „Vorschau“ zeigt den Entwurf auf 4337. Die gebaute Basis auf 4328 bleibt getrennt |

### Von der Arbeitsprobe zur Präsentation

**Berufliche Arbeiten.** Den Einstieg mit Motiv und präziser Kurzbeschreibung beginnen. Danach Aufgabe, eigene Verantwortung im Team und eine visuell belegte Entscheidung zeigen. Anschließend die konkrete Anwendung oder das Arbeitsergebnis darstellen. Werkzeuge dort nennen, wo sie den Arbeitsprozess erklären. Keine erfundene Wirkung. Die historische Eigentümererklärung deckt Arbeitgeberarbeiten nicht ab. Auch eine Bewerbung ist ein eigener Nutzungszweck.

**Software.** Glide, STEPS und Chess & Chains getrennt führen. Erst die Nutzeraufgabe, dann den Ablauf mit versionsgleichen Bildern, anschließend den eigenen Beitrag und Grenzen beschreiben. Vor einer Produktpräsentation den tatsächlichen Release, Commit, Marketingmaterialien, Lizenz, Ziel-Links und Bildfreigaben prüfen. Der technische Datencheck allein bescheinigt keine Release-Reife. Kein Eingriff in die Produktprojekte.

**Foundry und Fotografie.** N05A als eigenständige Schriftpräsentation führen. Schriftbild an konkreten Anwendungen und Detailproben zeigen. Bei einer Bildserie die Bildfolge zunächst als kleine Auswahl auf Rhythmus und Dopplungen prüfen. Große Stapel erst nach Klärung des Speicherplatzes verarbeiten.
