# SHAYE Designrichtlinien – Gestaltungsvertrag 1.0

**ODA-01.** Die [Creative Direction](CREATIVE_DIRECTION.md) führt die private E-Komposition. Der übergreifende Vertrag für Rollen, Kontrast, Fokus und Studio gilt weiterhin.

R09 bewahrt den Vertrag. Die Home-Auswahl ist offen. Die lokale Entscheidungsvorlage verwendet native Bedienelemente und markiert den Entwurf getrennt von einer Freigabe.
Grundstand 26.12.2026 · Studien und PA1 nachgeführt am 28.12.2026 · aus Glide-Prinzipien übersetzt, nicht Glide-Framework-Import. Aktiv für die private Entwicklung. Referenzen: `docs/glide_sources.json` im Review (G-S03–06, G-S08, G-S10–11).

## Private Studien D und E

Die [Gestaltungsverträge und Prüfergebnisse](DESIGNSTUDIEN.md) konkretisieren die Portfolio-Rollen für beide Studien. D arbeitet mit Register und Satzspiegel. E verbindet Bildbühne und aufrufbaren Index. Die redaktionellen Überschriften dürfen dabei bewusst andere Achsen nutzen als Formulare. Beide Fassungen binden die vorhandenen Controls und behalten den Schalter für die Farbdarstellung. Die Galerie unter `/system/` zeigt die jeweilige Komposition. Die ursprüngliche Referenz bleibt unter 43b401c7758d erhalten. Die Korrekturfassung PA1 wird getrennt beurteilt. Bei transparenten Motiven die Sichtbarkeit auf der tatsächlichen Fläche einschließlich Bildbetrachter belegen. Die Systemgalerie zeigt den aktiven Farbwert. Kontrastziele und zulässige redaktionelle Ausnahmen bleiben unverändert.

## Website · WX01–05

Die Navigation benennt Ziele stabil als Arbeiten und Software (P1, P6). „Selected Work“ bezeichnet die kuratierte Startansicht. Die gemeinsame Namenszeile bildet die Hauptebene, der Werktitel die jeweilige Einstiegsebene. Die Farben von Oase und SHAYE Design bleiben auf das Werk begrenzt (P2). Kontext, Bildstrecke und Kontakt führen jeweils zu einem klaren Ziel (P3). Serien halten ihre sechs Ansichten als kompakte Gruppe verfügbar, das Bild erhält Vorrang. Leere Bereiche und unbelegte berufliche Stationen entfallen (P4, P5). Die bestehende Galerie, Karten, Fokusrollen und Studio-Tokens bleiben gemeinsam nutzbar. [Beispiele und Nachweis](WEBSITE-WX.md).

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

Die Galerie nutzt die vorhandene Flex-Zeile und deren Umbruch. Nur bei aktivem Scripting bleibt die Zeile vor der Initialisierung unsichtbar und belegt ihre tatsächliche Höhe. Sobald die Bedienlogik bereit ist, entfernt sie hidden. Ohne JavaScript entfällt die Leiste vollständig. Die Zwischenansicht bei dauerhaft blockierter Skriptdatei behält einen Leerraum. Keine feste Pixelhöhe. Siehe tests/gallery08.py und die sechs Galerieansichten.

## R10 · Owner-Kontext
Bestehende private Werkzeugvorlage mit nativen Feldern, gelbem Fokus und Hauptaktion. Sekundäre Seitenwechsel, umbrochene lange IDs, Status in Textform und reduzierte Bewegung ohne Animation. P1–P3 und GT15 betreffen hier das eigenständige Offline-Formular. Keine neue Studio-Komponente oder Designrolle. Das synthetische Profil zeigt A zur technischen Prüfung. Die private A/B/C-Auswahl bleibt bestehen.

## Delta · Portfolio und Bewerbung
P1–P6 bleiben verbindlich. Berufliche Arbeiten verwenden dieselbe Card und dieselben IDs in Work. Alttext und sichtbare Bildunterschrift sind getrennt. Keine neuen Markenrollen, keine dauerhafte Rangfolge. Die Fotoauswahl ist ein privates Hilfsformular.

## Projektbezogene Gestaltung im Living Portfolio

Für jede Arbeit zuerst am vorhandenen Material entscheiden, welche Aussage der Einstieg trägt und welches Detail sie belegt. Ein Editorial kann mit einer Doppelseite beginnen, eine Schrift mit einem veränderbaren Wortbild und eine Serie mit einer bewusst gesetzten Bildfolge. Das sind Optionen. Keine Pflichtfolge von Modulen.

Gemeinsam bleiben Navigation, semantische Überschriften, Bedienelemente, Status, Fokus und Rückweg. Projektbezogen sind Raster, Rhythmus, Schriftinszenierung, Beschnitt, Farbe, Interaktion und Bewegung. Bestehende Rollen und Module kombinieren. Fehlende Ausdrucksformen möglichst lokal ergänzen und bei Wiederverwendung in den Komponentenbestand überführen. Aussage ohne Bewegung, Reduced Motion, Tastatur, Kontrast, Bildrechte, mobile Komposition und Schriftfallback am konkreten Werk prüfen.
