# SHAYE Designrichtlinien – Gestaltungsvertrag 1.0

## RC1 · E im Portfolio

[Entscheidungen](ENTSCHEIDUNGEN.md) führen die Richtung, [Creative Direction](CREATIVE_DIRECTION.md) die Bewegung. Technische Werte sind überprüfbare Umsetzung. **Design Freeze verbindlich (31.12.2026):** VR4 sowie `DF-01` bis `DF-04` sind vollständig persönlich abgenommen (`PASS` / `ACCEPTED`) und bilden auf Basis von Produkt `d9d371d`, Regressionstests `5245820` und dem versiegelten privaten Stand `/Users/shaye/SHAYE-DF-01-04/` die verbindliche Gestaltungsgrundlage. Frühere abweichende Werte sind historisch.

### Verbindlicher Design Freeze · Geschützte Produktreferenz (31.12.2026)

Zukünftige Inhalte und Funktionen entstehen auf Grundlage dieser akzeptierten Gestaltung und dürfen sie nicht unbegründet verändern. Geschützt sind insbesondere:

1. Creative Direction Variante E – Experimental / Immersive.
2. Typografische Rollen und Schriftachsen (inkl. SE-Rift-Grenze `wght > 450 ⇒ wdth = 0` und Initialen `450 / 0 → 90`).
3. SHAYE-Wortmarken (`.word` und `.brand`).
4. Landing-Konturverstärkung (`DF-02`, `0.020em currentColor` ausschließlich auf der großen Fotomarke).
5. Header-Raster und Positionsstabilität (`DF-03`, `DF-04` inkl. offenem Index und Theme-Wechsel).
6. Gemeinsame Interaktionsverträge (`A3`: Hover, Fokus, Touch, Auswahl, Reduced Motion).
7. Ausnahmen für Schriftfamilien-Wortzeichen (`DF-01`: Proben ohne Linie, Begleittext mit Linie).
8. Individuelle Case Studies.
9. Medien- und Galerieverträge (Standard `1` / Vollbild `0`, Lightbox, `cover`/`contain`-Regeln).
10. Visuelle Suche.
11. Linksbündige Fließtexte.
12. Dark und Light Theme (`only dark` / `only light`).
13. Profil-, Journal- und Kontaktgestaltung.

Der Design Freeze schließt keine Weiterentwicklung aus; Abweichungen von geschützten Rollen erfordern eine begründete Eigentümerentscheidung. Inhaltliche Integration richtet sich nach [Content Completion](CONTENT_COMPLETION.md). Veröffentlichung bleibt **`HOLD`**.

### Kaskade und Rollen

`src/styles/system.css` definiert die Grundrollen, `identity.css` Signal und Schriftkorrekturen, `direction.css` die Grundkomposition. Erst `variants/base.css` und `variants/E.css` ergeben den freizugebenden visuellen Kontext. Studio-Tokens bleiben im Studio. Das unkomponierte Astro-dist ist keine E-Referenz.

| Rolle | Dunkel | Hell |
|---|---|---|
| --paper / --surface | #0e0e10 / #222225 | #f3f2ed / #e4e3de |
| --ink / --accent | #f6f5ee / Signal | #101013 / #101013 |
| --signal | #fedb43 | #fedb43 |

Signalgelb als Fläche mit dunkler Schrift einsetzen. Auf heller Seite Textakzent über ink. Trennung über --rule, Fokus blau #1972ed mit weißer und schwarzer Außenkante. Kontrast auf dem tatsächlichen Hintergrund prüfen, insbesondere bei Bildwechsel. Explizites Theme hat Vorrang vor Systemwahl. Kontaktfarben bleiben lokal.

--edge = clamp(1.15rem,4vw,6rem), --gap = clamp(1.1rem,2vw,2.4rem). Sequenzraster zwölf Spalten mit 5vw Zeilen- und 1.7vw Spaltenabstand. E verdichtet vor allem bei 60rem und 45rem, Bedienflächen teils 48rem, Oase 55rem. Intro-Titel clamp(2.4rem,8.5vw,16rem), Zeilenhöhe .98, wght 450, wdth 50. Introtext bis 38ch, 1.2. Laufweiten Display/Titel/UI .005/.012/.02em. Keine festen Baseline-Offsets über alle Familien. Im Schriftvergleich die Grundlinien, Oberlängen und Unterlängen bei gleicher Rolle prüfen. Die Testergröße ist unabhängig von der optischen Korrektur. Große mobile Aa-Proben der Typeseite nutzen die bestehende 26vw-Regel.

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

Niemals nach Familiennamen allein auswählen. Der K-Fehler betrifft die Interpolation, deshalb auch Zwischenbilder prüfen. Für regulären Satz bei Gewicht über 450 ausschließlich Breite 0. Für reguläre Initialen bei 450 von 0 bis 90. Auch die Marken halten diese Grenze ein. Dies sind freigehaltene Gestaltungspfade, keine Garantie über das gesamte Achsenfeld. Im experimentellen Tester bleiben extreme Kombinationen bewusst zugänglich. Keine Glyphen verändern. Optische Faktoren, liga/dlig und weitere Achsenwerte stehen in der Creative Direction. Änderung an Primärdatei oder Features erfordert eine neue Sichtprobe und Prüfung von `buildRouteFontCSS`, `Tester.astro` und `content/site.json`.

### Audit III · verbindliche Bewegungsrollen in E

Echte SE Rift Variable aus `f-0a37f7b438c7484c5d35.woff2`. Nicht genannte Achsen bleiben auf ihren Dateistandards. Keine Wide-Ausnahme für höhere Gewichte. Jede andere Zeichenfolge, Datei oder Achsenänderung erfordert eine neue Kontur- und Browserprüfung. Keine künstliche Skalierung.

| Rolle | Achsen und Verhalten |
|---|---|
| .word | 450, rift 100, Breite 50 → 0 → 50 über beide Pfeile, 450 ms, 24vw bis 34rem. DF-02 nur große Fotomarke mit 0.020em currentColor als Textkontur. Kleine Eckmarke unverändert ohne Kontur. |
| .brand | 450, Breite 50 → 0 → 50, 0.01em. DF-03 ohne Kontur. Breiter unsichtbarer Satz reserviert die intrinsische Breite. Rechtsbündig, optischer Ausgleich der S-Vorbreite um 0.035em Richtung Außenrand. Sichtbarer Beginn an --edge, rechte Kante, Kategorieabstand und Navigation bleiben beim Verengen stabil. 360 ms. |
| Showcase | Identität. wght 360→900, Schrift. futr 0→100 bei wght 360, wdth 0 und rift 100, Digitales. mono 0→100 bei 450. Hover, Fokus und Touch, 420 ms. |
| .signature-name | Titellink mit Initiale 0 → 90 bei 450. Gemeinsames Profilziel und Tabstopp mit dem Button rechts. |
| .signoff-word | Kontakt bei wght 450, wdth 0, rift 85, mono 0↔100 in 700 ms. Pfeil separat. Entfällt auf /kontakt/. |
| .contact-pill | mailme@shaye.de bei wght 450, wdth 0, mono 0↔100 in 420 ms. Lokale Farbwirkung, keine Futur-Achse. |

Weiches cubic-bezier(.22,.7,.25,1) in beide Richtungen. Reduced Motion schaltet Übergänge ab und erhält die Zustände. Für die Navigation keine künstliche Wartezeit. Für die Prüfung tests/vr2_font.py und tests/vr2_motion.py gegen die echte E-Ausgabe verwenden.

### Zustandsvertrag · A3

Grundfläche paper oder surface, Vordergrund ink. Fokus in beiden Themes über den blauen Ring mit heller und dunkler Trennung. Alle zustandsfähigen Rollen reagieren über Hover, sichtbaren Tastaturfokus und Drücken. Touch aktiviert das Ziel unmittelbar. Bei reduzierter Bewegung bleiben die Endzustände ohne Übergang. Nicht vorhandene Zustände sind N/A. Deaktivierte native Buttons bleiben gedimmt und inaktiv.

| Rolle im Renderer | Ruhe | Interaktion und Auswahl |
|---|---|---|
| primary, auch das Profilfeld | Signal auf Carbon oder umgekehrt | Ganze Fläche wechselt über --button-over und --button-on zu Weiß mit dunklem Text auf dunklem oder gelbem Träger, auf hellem Papier umgekehrt. Unterstreichung ohne Maßänderung. |
| secondary, Filter, Galerieschalter | Kontur oder Grundfläche | Kontrastfläche. aria-pressed kennzeichnet Auswahl, Linie und innere Kontur unterscheiden erneute Interaktion. |
| text, Headerkontext, Links im Footer | Vordergrund des Trägers, Inline-Verweise unterstrichen | --action-ink und Linie. Signal auf Dunkel und Bild, #174fc4 auf Hell, #163d98 auf Gelb. |
| title, Index, Projekt, Fotografie, Artikel, Software, Suche, Kategorie, Signatur | Rift 450, Breite 0 am Anfangsbuchstaben | Wie Textlink, nur Initiale 0 → 90 in 220 ms. aria-current bleibt unterstrichen. Kategorie behält Wide-Satz im Rest. |
| media, gallery | Originale im eigenen Kontext | Bildrahmen oder Linkzustand. |
| sample · DF-01 | Familienwortzeichen und Aa in Originalinstanz | In allen Zuständen ohne Linie, auch an Vorfahren und Pseudoelementen. Aktionsfarbe und Fokusring. Rift behält Futur und Touch-Schalter. Nur der Begleittext im Aufruf trägt die reguläre Linklinie. |
| Menü, Theme, Slider, Tester | Beschriftung, Symbol oder nativer Wert | Signalfläche oder Umriss, aria-expanded, aria-pressed bzw. ablesbarer Wert. Slider steuert zusätzlich die Bühne. |
| brand, Showcase, contact | Bewegungsrollen oben | Kontakt und E-Mail behalten Mono, Pfeil separat. Keine Titelinitiale. |

Intro-, Projekt-, Profil- und Abschnittsüberschriften nutzen 450/50. Kontext-H3 nutzen 450/30, verlinkte Karten-H3 die Titelrolle. Funktionale Mono-Etiketten, das leichtere „von“, originale Familienproben und die Demonstrationen bleiben eigenständig. Absätze, Einleitungen und Metadaten beginnen links. Die Oase- und Foundry-Beschreibung nutzen dieselbe Größenstaffel. Zentrierung bleibt auf Inszenierung, kurze Bildunterschriften und Bedienung begrenzt. Vorschaukarten nutzen cover. Vollständige Originale, mobile Oase-Bühne, Lightbox und Porträt behalten ihre eigene Einpassung.

### Komponenten der Variante E

Für alle Zeilen gelten paper, ink, edge, gap, sichtbarer Fokus und Grundfunktion ohne JavaScript über Links oder Dokumentinhalt. Prüfung über [/system/](http://127.0.0.1:4377/system/) und denselben Weg im privaten Produkt. Aktionen über Tastatur und Touch erreichbar halten. Dekorative Übergänge bei Reduced Motion aus. Für Initialen 220 ms, Manifest 420 ms mit cubic-bezier(.22,.7,.25,1).

| Baustein | Inhalt und Gestaltungsrolle | Varianten, Zustände und Grenze |
|---|---|---|
| Header | Marke, Kontext, Theme, Index | DF-04 · In E behalten Marke, Kategorie mit Punkt, Kontextlink, Index und einzelner Theme-Schalter beim Öffnen, Theme-Wechsel und Schließen dieselben x/y-Positionen pro Viewport. Der Schalter bleibt rechts vom Index. Nur Zeichen, aktive Farbe und Indexfläche darunter wechseln. Reihenfolge 6 gehört ausschließlich zu Studie D. Platz für klassische Scrollleisten bleibt reserviert. DF-03 gilt auch im offenen Zustand. |
| Index | Navigationsziele in drei Spalten | Klein stapeln, offen/geschlossen, Escape und Rückfokus, N05A mit vollem zugänglichem Namen |
| Footer | Abschluss, Recht und Weiterwege | Umbruch erlauben, Kontaktseite ohne doppelte Einladung |
| Hero | Motiv, Ziel, Alt und Credit | Höhe über svh, proportionale Bühne, Oase-Ausnahme, Wechsel über benannte Tasten, erster Einstieg ohne JS |
| Projektkarte | Titel, Link und Werkmotiv | Spanne im Raster variabel, kompakt stapeln, vollständiger Linkname und lesbarer Fokus |
| Case-Header | Einstieg über Titel und Motiv | Bildgeführt Text vor Bild, split/poster als begründete Einzelkomposition, schmal Lesbarkeit vor Höhe |
| Case-Medien | Kontext, Vergleich, Prozess oder Video | Reihenfolge je Werk, contain bei unteilbaren Motiven, Bildtexte und stabile Sprungziele |
| Galerie | Bildfolge mit Alternativtexten | Standard 1, aktive Taste über aria-pressed, Vollbild 0 als fortlaufendes Vollformat, DOM-Lesefolge erhalten |
| Lightbox | Vergrößerung und Bildwechsel | Bildlink als Basis, Dialogname, Vor/Zurück, Escape und Fokus zurück, Motiv in beide Dimensionen einpassen |
| Familienkarte | Name und dekorative Probe | Zwei Spalten bis zur Stapelung, --optical-label und --optical-display trennen, Aa nicht doppelt vorlesen |
| Schriftvorschau | Primärschnitt und Beispiel | Achsen je Datei, Filled außerhalb des variablen Testers, Ligaturen lokal, keine abgeschnittenen Unterlängen |
| Tester | Text, Größe, Laufweite, Zeilenhöhe und Achsen | Ganzzahlige Achsen und px, Tracking 0.01em, Zeilenhöhe 0.05, aria-valuetext angleichen. Regler umbrechen, eindeutige Labels und Reset, Demo-Ziffern 2/5 bei Ulmer, Rift bis Zeilenhöhe 1.4 |
| Variable Links | Gemischter Satz, animierter Anfang | .flw-wrap hält das Wort als ein Flex-Element, .flw-cap nur die Initiale. Keine pauschalen span-Regeln. Offset .15em, Strich max(2px,.06em), Hover und Fokus |
| Kontakt-CTA | Große Einladung im Abschluss | Wort ungeteilt, sichere Breite, Tastaturziel bleibt sichtbar |
| Kontaktbühne | Mailto als einzige Hauptaktion | Vollhöhe, Pill innerhalb des Viewports, aktiv über Hover/Fokus, Tippen öffnet Mailprogramm, keine Theme-Persistenz |
| Profil | Porträt, Arbeitsfelder und Text | Zwei Achsen, mobil untereinander, vollständiges Bild mit Alt, Navigation mit Abstand zur Linie |
| Software | Verlinkte Einträge und Details | Name als ein Wortverbund, Metadaten separat umbrechen, nur belegte Versionen und Bilder |
| Journal | Übersicht, Artikel und Tafeln | Lesesatz und begrenzte Zeilenlänge, Titel manuell auf lange Komposita prüfen, Text je Bild-ID |
| Suche und Filter | Suchfeld, Kategorie und Treffer | Zugeordnetes responsives Cover mit Overlay oder typografischer Ersatz, eigener Nutzungsnachweis. Schmal untereinander, URL und Zurück prüfen, leere Treffer erklären, Status zugänglich halten |
| Digitale Skulptur | Sieben stumme Filme | Proportion und Poster je Werk erhalten, Steuerung und Seek prüfen, keine automatische Tonspur |

### Änderungsentscheidung

1. Systemisch gelten Änderungen an Tokens, Achsen, gemeinsamem Renderer oder Client. Beide Themes, Tastatur, reduzierte Bewegung, schmale und breite echte E-Seiten sowie alle betroffenen Verwendungen vergleichen. Bei Eingabeänderung synthetische Pins nur nach geprüftem Byte-Diff nachführen.
2. Individuell bleiben Motiv, Dramaturgie, Farbe und Modulfolge am Projekt. Begründung und betroffene Route festhalten. Keine globalen Ausnahmen aus Einzelfällen ableiten.
3. Studien bleiben privat. Die Systemseite bindet review.html, review.css und review.js erst bei der E-Studiengenerierung ein. Screenshots und Notizen bleiben außerhalb von Git und Distribution.
4. Eine neue Richtung, eine Abweichung vom Eigentümerregister oder die Übernahme eines Versuchs als Standard benötigt eine ausdrückliche Entscheidung. Technische Tests, persönliche Sichtung, Rechte und Publikation getrennt bewerten.

## Bisherige Grundlagen

**ODA-01.** Die [Creative Direction](CREATIVE_DIRECTION.md) führt die private E-Komposition. Der übergreifende Vertrag für Rollen, Kontrast, Fokus und Studio gilt weiterhin.

R09 bewahrt den Vertrag. Die Home-Auswahl ist offen. Die lokale Entscheidungsvorlage verwendet native Bedienelemente und markiert den Entwurf getrennt von einer Freigabe.
Grundstand 26.12.2026 · Studien und PA1 nachgeführt am 28.12.2026 · aus Glide-Prinzipien übersetzt, nicht Glide-Framework-Import. Aktiv für die private Entwicklung. Referenzen: `docs/glide_sources.json` im Review (G-S03–06, G-S08, G-S10–11).

## Private Studien D und E

Die [Gestaltungsverträge und Prüfergebnisse](DESIGNSTUDIEN.md) konkretisieren die Portfolio-Rollen für beide Studien. D arbeitet mit Register und Satzspiegel. E verbindet Bildbühne und aufrufbaren Index. Die redaktionellen Überschriften dürfen dabei bewusst andere Achsen nutzen als Formulare. Beide Fassungen binden die vorhandenen Controls und behalten den Schalter für die Farbdarstellung. Die Galerie unter `/system/` zeigt die jeweilige Komposition. Die ursprüngliche Referenz bleibt unter 43b401c7758d erhalten. Die Korrekturfassung PA1 wird getrennt beurteilt. Bei transparenten Motiven die Sichtbarkeit auf der tatsächlichen Fläche einschließlich Bildbetrachter belegen. Die Systemgalerie zeigt den aktiven Farbwert. Kontrastziele und zulässige redaktionelle Ausnahmen bleiben unverändert.

## Website · WX01–05

Die Navigation benennt Ziele stabil als Arbeiten und Software (P1, P6). „Selected Work“ bleibt eine historische Studienbezeichnung. Die gemeinsame Namenszeile bildet die Hauptebene, der Werktitel die jeweilige Einstiegsebene. Die Farben von Oase und SHAYE Design bleiben auf das Werk begrenzt (P2). Kontext, Bildstrecke und Kontakt führen jeweils zu einem klaren Ziel (P3). Serien bieten Masonry und Editorial, das Bild erhält Vorrang. Leere Bereiche und unbelegte berufliche Stationen entfallen (P4, P5). Die bestehende Galerie, Karten, Fokusrollen und Studio-Tokens bleiben gemeinsam nutzbar. [Beispiele und Nachweis](WEBSITE-WX.md).

## Zwei Kontexte – eine gemeinsame Rollenquelle
**Portfolio**: SHAYE ist eine kreative, editoriale Website. Rift, Signalgelb, Fotografie, projektspezifische Farbwelten, asymmetrische Typografie und immersive Studien bleiben erhalten. Kreative Komposition, nicht Dashboard. **Studio**: lokales Werkzeug; ruhige, dichte, verständliche Arbeitsoberfläche. Gemeinsame semantische Rollen für Farbe, Fläche, Abstand, Typografie, Interaktion, Zustände, Radien und Motion; komponentenspezifische Projektionen statt zweiter globaler Skala. Bestehende CSS-Tokens zunächst inventarisieren, keine pauschale Ersetzung. design/design-contract.json führt die Studio-Rollen. tests/verify_kit.py bindet die gemeinsamen Farbwerte an system.css und prüft Signal und Motion gegen identity.css und direction.css.

## Grundsätze (Glide P1–P6, angepasst)
- P1: Standardhandlungen verständlich, native Webkonventionen, kein unnötiger Erklärtext; konsistente Navigation und Tastaturbedienung.
- P2: Farbe, Größe, Position und Form vermitteln Bedeutung; rein dekorative Arbeitscontrols vermeiden. Redaktionelle und künstlerische Gestaltung bleibt bewusst frei.
- P3: Eine primäre Aktion pro Absicht; Tastatur, Kontextmenü und UI dürfen dieselbe Operation ansprechen. Mehrere kontextgerechte Links zur selben Arbeit sind nicht per se verboten.
- P4: Arbeitsinhalt vor Bedienelementen; Toolbars kompakt, leere Slots nehmen keinen Platz. Editorialer Weißraum ist ein absichtlicher Gestaltungswert, keine Verschwendung.
- P5: Standard zeigt Relevantes, fortgeschrittene Einstellungen on demand; kein Verlust wichtiger Rechte-/Fehlerzustände.
- P6: Stabile Begriffe, einfache Komponenten und Datenmodelle, bevorzugt native Controls und vorhandene Muster.

## Semantik und Geometrie (D115/D112/D113)
- Reguläre UI-Texte linksbündig an gemeinsamen Textachsen, einschließlich tatsächlichem Eltern-Padding und Iconabstand. Fachliche Einrückung bleibt stabil. Bildkomposition, typografisches Plakat, Logo, Glyphenstudie, Diagramm und numerische Vergleichsspalten dürfen bewusst abweichen; Ausnahme dokumentieren.
- Abstände je Rolle, nicht je Einzelproblem definieren. Für den Studio-Pilot werden die semantischen 4/6/8/10/12/16er Bezüge aus Glide als CSS-rem-Vorschläge (bei 16px Basis) abgebildet; reguläre Karten 18/15, kompakte 12/10. Kein Desktop-Pixelzwang. Skalierung einmal, Browserzoom und Textvergrößerung nicht doppelt kompensieren. Website besitzt fluide Layoutrollen (`--edge`, `--gap`, `--measure`); nicht durch Studio-Abstände ersetzen.
- Studio-Header und Inhaltsfläche teilen sichtbare Außenachsen, Werkzeugabstand kommt aus einer Rolle, kein künstlicher Doppelrand. Sidebar wird responsiv und keyboard-accessible, nicht starr auf Desktopmaße gesetzt.
- B15: Controls bleiben vollständig sichtbar, erreichbar und lesbar, keine Überdeckung. Umbrechen oder vertikal reorganisieren. 44 CSS px als SHAYE-Ziel für häufige Touch-Aktionen; kleinere Inline-/Textlinks fachlich begründen. Fokus darf nicht verdeckt werden, kein globaler Scroll-Lock.
- B11: Titel/Primärinhalt haben Vorrang. Metadaten können umbrechen oder sinnvoll reduziert werden. Keine blinde Textkürzung, Tooltips nie einziger Informationsweg.

## Farbe, Material, Typografie
- Website behält bestehende Palette, Schriftfamilien und Projektwelten. Studio nutzt dieselben Brand- und semantischen Farbrollen mit funktionalen Flächen. Textkontrast normal ≥4,5:1, groß ≥3:1; nicht-textliche relevante Grenzen/Zustände ≥3:1, zusätzlich Form/Text/Icon statt Farbe allein. Test tatsächliche Zustände, nicht nur Tokenpaare.
- B17/B19: Ein Element folgt seiner wirklichen Trägerfläche. Gefüllte Aktion, Hover, Aktiv, Disabled und Fokus müssen als Zustände erkennbar sein; kontrastierende Fokusringe auf farbigen Flächen separat. Keine ungewollten Rechtecke auf Bild-/Farbflächen, keine dekorativen Kartenrahmen aus Pflichtgefühl.
- B10/B12/B14: Ein Symbol hat stabile Bedeutung. Interner Link →, externer Link ↗ (wenn sinnvoll), Chevron für Aufklappen, Schließen für Schließen. Native Linksemantik, Alt-/Accessible-Name wo nötig, Icon-only-Controls beschriften. Kein Zwang zur Glide-Symbolschrift.
- Rift als markante Display-Schrift, lesbare System-/Serifenschrift für lange Texte und Studio-Formulare. Variable Achsen anhand Font Registry, keine erfundenen Bereiche. Redaktionelle Display-Typografie und UI-Textrollen getrennt.

## Bewegung und Bedienzustände (B01/B16/B03)
- Sofort verständliche Rückmeldung, lange Operationen asynchron mit Status/Fortschritt und Fehlerbehandlung. Keine künstliche Wartezeit, kein Blockieren des UI-Threads.
- Standard-UI-Übergänge (Studio, Menüs, Status, Buttons) maximal 150 ms als übertragener Glide-Richtwert, unterbrechbar, kein Layoutsprung. Künstlerische Motion in Portfolio/Lab ist getrennte Rolle mit fachlicher Begründung; bestehende 420ms Manifest-Studie ist nicht automatisch falsch. Reduced Motion respektieren, Pause/Reset bei längeren Bewegungen; kein automatischer Scroll-Zwang.
- Einheitliche DOM-, visuelle und Fokusreihenfolge, Escape für temporäre Dialoge, sichtbare Fokusrückgabe. Natives `<dialog>` oder gleichwertig getesteter Modalvertrag, nicht improvisiert. Zustände: initial, hover/focus/active, disabled, busy, error, empty, readonly, dirty, saved, conflict. Bei Save keine Erfolgsmeldung vor tatsächlichem Commit der lokalen Änderung.

## Komposition und Governance
- Foundation-first: gemeinsamer Basissatz → wiederverwendbare Komposition → fachliche Views. Keine Fachlogik in generischen Controls. Studio darf Bento-artige Karten für Übersicht/Status/Settings nutzen, nicht jede Portfolioseite uniform in Karten umwandeln. Komponentenverzeichnis `/system/` bleibt private Galerie der Website; Studio zeigt eigene Komponenten in privater Galerie.
- Jede neue/angepasste Komponente: Zweck, Zustände, Datenvertrag, Rolle, responsive Grenzen, Galerie-Eintrag, tatsächlicher Einsatzort, Regression und Screenshots. Dokumentierte Ausnahmen: Scope, Grund, Alternative, Wartungsfolgen, Verantwortlicher, Test und Status. Keine konkurrierenden Tokenquellen.
- Vorher/Nachher-Nachweise nach Kontext: 320/390/768/1024/1440/1920 CSS px, hell/dunkel, reduced motion, lange deutsche Texte, 200% tatsächlicher Zoom/Textvergrößerung separat, Fehler-/Leere-/Readonly-/Dirty-Zustand, Tastatur und ausgewählte echte Geräte. Automatische Tests sind kein Ersatz für Sichtabnahme. Prüfe nur betroffene Flächen gezielt, bestehende Basissuiten erhalten.

## Grenzen
Keine Tkinter-Portierung, keine festen Glide-Breakpoints, keine Übernahme von Glide-Branding oder Drittanbieter-Referenztexten, keine Änderung an Glide selbst. SHAYE-Rechte und HOLD bleiben verbindlich.

## Web-Transfer der aktuellen Shell-Fokusregel
Für alle neuen oder geänderten scrollbaren Navigations- und Editorbereiche muss der Tastaturfokus auch in der letzten Zeile vollständig sichtbar bleiben. Nutze native Browsermechanismen und passende scroll-padding/scroll-margin bzw. dokumentierte Fokusrückführung. Prüfe mit realem Layout, kleiner Höhe und 200 % Zoom/Textvergrößerung; keine Überdeckung durch sticky Header/Footer. Für kreative Portfolio-Kompositionen bleiben die bisherigen ausdrücklich dokumentierten Ausnahmen gültig. Quelle: GT15, aktueller Glide-Pin im Quellenregister.

## 0.7.0 · Sichtbarer Fokus und Medien

Die Portfolio-Fokusrolle enthält Platz für Kontur und Versatz beim Scrollen. Die mittlere Navigation wechselt bei knappem Platz relativ zur Schriftgröße auf zwei Spalten. Die Tastaturfolge bleibt die DOM-Reihenfolge. In Galerie, Suche, Schriftprobe, Studien und Dialog den letzten erreichbaren Schalter einschließlich Ring prüfen. Echten Browserzoom und Root-Schrift getrennt ausweisen. Responsive Bilder dürfen in großen Spalten eine größere registrierte Variante wählen. Keine Qualitätsabsenkung zur Erfüllung eines Byteziels. Prüfwege in QUALITY-0.7.0.md.

## 0.8.0 · Versionshinweis

Im Portfolio stammt die private Versionsangabe aus package.json. Synthetische Distribution und Staging verwenden den gemeinsamen Footer ohne private Versionsangabe. Keine Änderung der Rollen, Fokusreihenfolge oder Galerievarianten. DPR-Proben dokumentiert die Abnahme.

Die Galerie nutzt die vorhandene Flex-Zeile und deren Umbruch. Nur bei aktivem Scripting bleibt die Zeile vor der Initialisierung unsichtbar und belegt ihre tatsächliche Höhe. Sobald die Bedienlogik bereit ist, entfernt sie hidden. Ohne JavaScript entfällt die Leiste vollständig. Die Zwischenansicht bei dauerhaft blockierter Skriptdatei behält einen Leerraum. Keine feste Pixelhöhe. Siehe tests/gallery08.py und die zwei Galerieansichten.

## R10 · Owner-Kontext
Bestehende private Werkzeugvorlage mit nativen Feldern, gelbem Fokus und Hauptaktion. Sekundäre Seitenwechsel, umbrochene lange IDs, Status in Textform und reduzierte Bewegung ohne Animation. P1–P3 und GT15 betreffen hier das eigenständige Offline-Formular. Keine neue Studio-Komponente oder Designrolle. Das synthetische Profil zeigt A zur technischen Prüfung. Die private A/B/C-Auswahl bleibt bestehen.

## Delta · Portfolio und Bewerbung
P1–P6 bleiben verbindlich. Berufliche Arbeiten verwenden dieselbe Card und dieselben IDs in Work. Alttext und sichtbare Bildunterschrift sind getrennt. Keine neuen Markenrollen, keine dauerhafte Rangfolge. Die Fotoauswahl ist ein privates Hilfsformular.

## Projektbezogene Gestaltung im Living Portfolio

Für jede Arbeit zuerst am vorhandenen Material entscheiden, welche Aussage der Einstieg trägt und welches Detail sie belegt. Ein Editorial kann mit einer Doppelseite beginnen, eine Schrift mit einem veränderbaren Wortbild und eine Serie mit einer bewusst gesetzten Bildfolge. Das sind Optionen. Keine Pflichtfolge von Modulen.

Gemeinsam bleiben Navigation, semantische Überschriften, Bedienelemente, Status, Fokus und Rückweg. Projektbezogen sind Raster, Rhythmus, Schriftinszenierung, Beschnitt, Farbe, Interaktion und Bewegung. Bestehende Rollen und Module kombinieren. Fehlende Ausdrucksformen möglichst lokal ergänzen und bei Wiederverwendung in den Komponentenbestand überführen. Aussage ohne Bewegung, Reduced Motion, Tastatur, Kontrast, Bildrechte, mobile Komposition und Schriftfallback am konkreten Werk prüfen.
