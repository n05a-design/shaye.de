## RC1 · E im Portfolio

[Entscheidungen](ENTSCHEIDUNGEN.md) führen die Richtung, [Creative Direction](CREATIVE_DIRECTION.md) die Bewegung. Technische Werte sind überprüfbare Umsetzung. Der Stand ist zur Sichtung eingefroren. Die persönliche Bewertung bleibt offen.

### Kaskade und Rollen

`src/styles/system.css` definiert die Grundrollen, `identity.css` Signal und Schriftkorrekturen, `direction.css` die Grundkomposition. Erst `variants/base.css` und `variants/E.css` ergeben den freizugebenden visuellen Kontext. Studio-Tokens bleiben im Studio. Das unkomponierte Astro-dist ist keine E-Referenz.

| Rolle | Dunkel | Hell |
|---|---|---|
| --paper / --surface | #0e0e10 / #222225 | #f3f2ed / #e4e3de |
| --ink / --accent | #f6f5ee / Signal | #101013 / #101013 |
| --signal | #fedb43 | #fedb43 |

Signalgelb als Fläche mit dunkler Schrift einsetzen. Auf heller Seite Textakzent über ink. Trennung über --rule, Fokus blau #1972ed mit weißer und schwarzer Außenkante. Kontrast auf dem tatsächlichen Hintergrund prüfen, insbesondere bei Bildwechsel. Explizites Theme hat Vorrang vor Systemwahl. Kontaktfarben bleiben lokal.

--edge = clamp(1.15rem,4vw,6rem), --gap = clamp(1rem,2.4vw,3rem). Sequenzraster zwölf Spalten mit 5vw Zeilen- und 1.7vw Spaltenabstand. E verdichtet vor allem bei 60rem und 45rem, Bedienflächen teils 48rem, Oase 55rem. Intro-Titel clamp(2.4rem,10vw,16rem), Zeilenhöhe .98, wght 780, wdth 0, rift 94. Introtext bis 38ch, 1.2. Laufweiten Display/Titel/UI .005/.012/.02em. Keine festen Baseline-Offsets über alle Familien. Im Schriftvergleich die Grundlinien, Oberlängen und Unterlängen bei gleicher Rolle prüfen. Die Testergröße ist unabhängig von der optischen Korrektur. Große mobile Aa-Proben der Typeseite nutzen die bestehende 26vw-Regel.

### Schriftregister und Grenzen

Datei und CSS-Familie entsprechen der ID, Datei jeweils `media/<ID>.woff2`. Die Namen stammen aus der PostScript-Tabelle. Variable Angaben in der Reihenfolge Minimum / Vorgabe / Maximum. Großschreibung ist relevant.

| ID | Schnitt | Einsatz und Achsen |
|---|---|---|
| f-0a37f7b438c7484c5d35 | SERift-Variable | Hauptschrift und einziger Rift-Tester. wght 100/400/900, mono wdth srif rift futr je 0/0/100. rift im Tester verborgen |
| f-cab75527ce9eff3e0ebc | SERift-Variable | Weitere Familienprobe, wght wie oben, mono wdth srif slab futr je 0/0/100 |
| f-fd48de8b401f1e404e65 | SHAIRift-Variable | Studie, wght wie oben, MONO wdth SRIF SLAB FUTR je 0/0/100 |
| f-be8af5a507bbce62042e | SE_OPAQUE-Regular | Opaque, statisch |
| f-be5899b0442f87f07b74 | SE_FRONTEND-Regular | Frontend, statisch |
| f-ef362b179d03d692dfd3 | UlmerFraktur-Filled | Allgemeine Vorschau, statisch |
| f-7058a447308d696aee26 | UlmerFraktur-Regular | Testerstart, opsz und wght je 0/0/100, automatische optische Größe aus |
| f-28cfcb7f32d13683e217 | UlmerFraktur-Regular | statisch |
| f-02f111077465295f27c0 | UlmerFraktur-Bold | statisch |
| f-176ff666bb8694f9871c | UlmerFraktur-Contrast | statisch |

Niemals nach Familiennamen allein auswählen. Der K-Fehler betrifft die Interpolation, deshalb auch Zwischenbilder prüfen. Für regulären Satz bei Gewicht über 450 ausschließlich Breite 0. Für die Initiale bei 450 von 0 bis 90, Manifest-Breite bei 360 von 80 bis 0. Dies sind freigehaltene Gestaltungspfade, keine Garantie über das gesamte Achsenfeld. Im experimentellen Tester bleiben extreme Kombinationen bewusst zugänglich. Keine Glyphen verändern. Optische Faktoren, liga/dlig und weitere Achsenwerte stehen in der Creative Direction. Änderung an Primärdatei oder Features erfordert eine neue Sichtprobe und Prüfung von `buildRouteFontCSS`, `Tester.astro` und `content/site.json`.

### Komponenten der Variante E

Für alle Zeilen gelten paper, ink, edge, gap, sichtbarer Fokus und Grundfunktion ohne JavaScript über Links oder Dokumentinhalt. Prüfung über [/system/](http://127.0.0.1:4365/system/) und denselben Weg im privaten Produkt. Aktionen über Tastatur und Touch erreichbar halten. Dekorative Übergänge bei Reduced Motion aus. Für Initialen 220 ms, Manifest 420 ms mit cubic-bezier(.22,.7,.25,1).

| Baustein | Inhalt und Gestaltungsrolle | Varianten, Zustände und Grenze |
|---|---|---|
| Header | Marke, Kontext, Theme, Index | Kompakt umbrechen, aktuelles Theme ansagen, keine verdeckte Aktion |
| Index | Navigationsziele in drei Spalten | Klein stapeln, offen/geschlossen, Escape und Rückfokus, N05A mit vollem zugänglichem Namen |
| Footer | Abschluss, Recht und Weiterwege | Umbruch erlauben, Kontaktseite ohne doppelte Einladung |
| Hero | Motiv, Ziel, Alt und Credit | Höhe über svh, proportionale Bühne, Oase-Ausnahme, Wechsel über benannte Tasten, erster Einstieg ohne JS |
| Projektkarte | Titel, Link und Werkmotiv | Spanne im Raster variabel, kompakt stapeln, vollständiger Linkname und lesbarer Fokus |
| Case-Header | Einstieg über Titel und Motiv | Bildgeführt Text vor Bild, split/poster als begründete Einzelkomposition, schmal Lesbarkeit vor Höhe |
| Case-Medien | Kontext, Vergleich, Prozess oder Video | Reihenfolge je Werk, contain bei unteilbaren Motiven, Bildtexte und stabile Sprungziele |
| Masonry | Bildfolge mit Alternativtexten | Standard 1, aktive Taste über aria-pressed, Einzelansicht mit Position, DOM-Lesefolge erhalten |
| Lightbox | Vergrößerung und Bildwechsel | Bildlink als Basis, Dialogname, Vor/Zurück, Escape und Fokus zurück, Motiv in beide Dimensionen einpassen |
| Familienkarte | Name und dekorative Probe | Zwei Spalten bis zur Stapelung, --optical-label und --optical-display trennen, Aa nicht doppelt vorlesen |
| Schriftvorschau | Primärschnitt und Beispiel | Achsen je Datei, Filled außerhalb des variablen Testers, Ligaturen lokal, keine abgeschnittenen Unterlängen |
| Tester | Text, Größe, Laufweite, Zeilenhöhe und Achsen | Regler umbrechen, eindeutige Labels und Reset, Demo-Ziffern 2/5 bei Ulmer, Rift bis Zeilenhöhe 1.4 |
| Variable Links | Gemischter Satz, animierter Anfang | .flw-wrap hält das Wort als ein Flex-Element, .flw-cap nur die Initiale. Keine pauschalen span-Regeln. Offset .15em, Strich max(2px,.06em), Hover und Fokus |
| Kontakt-CTA | Große Einladung im Abschluss | Wort ungeteilt, sichere Breite, Tastaturziel bleibt sichtbar |
| Kontaktbühne | Mailto als einzige Hauptaktion | Vollhöhe, Pill innerhalb des Viewports, aktiv über Hover/Fokus, Tippen öffnet Mailprogramm, keine Theme-Persistenz |
| Profil | Porträt, Arbeitsfelder und Text | Zwei Achsen, mobil untereinander, vollständiges Bild mit Alt, Navigation mit Abstand zur Linie |
| Software | Verlinkte Einträge und Details | Name als ein Wortverbund, Metadaten separat umbrechen, nur belegte Versionen und Bilder |
| Journal | Übersicht, Artikel und Tafeln | Lesesatz und begrenzte Zeilenlänge, Titel manuell auf lange Komposita prüfen, Text je Bild-ID |
| Suche und Filter | Suchfeld, Kategorie und Treffer | Schmal untereinander, URL und Zurück prüfen, leere Treffer erklären, Status zugänglich halten |
| Digitale Skulptur | Sieben stumme Filme | Proportion und Poster je Werk erhalten, Steuerung und Seek prüfen, keine automatische Tonspur |

### Änderungsentscheidung

1. Systemisch gelten Änderungen an Tokens, Achsen, gemeinsamem Renderer oder Client. Beide Themes, Tastatur, reduzierte Bewegung, schmale und breite echte E-Seiten sowie alle betroffenen Verwendungen vergleichen. Bei Eingabeänderung synthetische Pins nur nach geprüftem Byte-Diff nachführen.
2. Individuell bleiben Motiv, Dramaturgie, Farbe und Modulfolge am Projekt. Begründung und betroffene Route festhalten. Keine globalen Ausnahmen aus Einzelfällen ableiten.
3. Studien bleiben privat. Die Systemseite bindet review.html, review.css und review.js erst bei der E-Studiengenerierung ein. Screenshots und Notizen bleiben außerhalb von Git und Distribution.
4. Eine neue Richtung, eine Abweichung vom Eigentümerregister oder die Übernahme eines Versuchs als Standard benötigt eine ausdrückliche Entscheidung. Technische Tests, persönliche Sichtung, Rechte und Publikation getrennt bewerten.
