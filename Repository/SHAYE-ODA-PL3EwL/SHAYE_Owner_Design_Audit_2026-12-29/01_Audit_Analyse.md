# SHAYE — Owner Design Audit / Creative Direction

**Datum:** 29.12.2026 · **Revision:** ODA-01 · **Status:** persönliche Designrichtung bestätigt, Änderungen und Einzelfreigaben ausstehend.

## 1. Quellen, Scope und Prüfgrenzen

- `2026-12-29-Audit_ Webseite–Shaye.pdf`: 9 Seiten, Textfassung und bebilderte Fassung.
- `2026-12-29-Audit_ Webseite–Shaye.zip`: `AuditWebseiteShaye.html` und 17 unterschiedliche PNG-Dateien; 18 Bildreferenzen, da `image1.png` zweimal benutzt wird. ZIP-CRC-Prüfung bestanden. Die HTML-Listen enthalten 42 Einträge, deren zwei Hälften mit je 21 Punkten exakt übereinstimmen. macOS-Metadaten sind keine fachlichen Unterlagen.
- Die Textliste und bebilderte PDF-Fassung beschreiben dieselben 21 Anforderungen: 6 Erhaltungsziele, 10 Präzisierungen, 5 Beanstandungen. Doppelte Nummerierung wird nicht als zusätzlicher Auftrag gezählt.
- Kontext: Eigentümer hat Variante E (Experimental/Immersive) gewählt. Der Audit-Screenshot zeigt u. a. Port 4330 und „Private Vorschau 0.9.0“. Dies identifiziert die visuelle Referenz, nicht zwingend den aktuellen lokalen Git-HEAD. Der aktuelle Code, die übrigen im Finder sichtbaren Audit-Archive und der lokale Server wurden in diesem Schritt nicht geprüft. Befunde sind Eigentümerfeedback und Screenshot-Evidenz, nicht neue Laufzeittests.
- Maßgebliche Quellablage laut Eigentümer: `/OneDrive-Persönlich/Github/shaye.de/Audit`. Auf macOS ist der bisherige OneDrive-Pfad `~/Library/CloudStorage/OneDrive-Persönlich/Github/shaye.de/Audit` ein zu prüfender Kandidat. Tatsächlichen Pfad und Dateinamen lokal auflösen, nicht blind anlegen oder umsortieren.

## 2. Kreative Einordnung

Die Wahl von E ist eine Richtungsentscheidung: Die Website selbst soll gestalterische Kompetenz demonstrieren. Das Feedback verlangt keinen konventionellen Redesign-Rückschritt. Es präzisiert, wo Expressivität gewünscht ist und wo sie die Lesbarkeit, Orientierung und professionelle Wirkung beeinträchtigt.

**Leitsatz (Interpretation): Expressivität in der Inszenierung, Stringenz im System.** Variable Display-Typografie, Bildraster, immersive Kompositionen und Digitale Skulptur sind positive Referenzen. Index, Journal, Profil und Schrifttester benötigen eine höhere funktionale Disziplin. Das Ziel ist bewusst gesetzte Variation, nicht Gleichförmigkeit aller kreativen Disziplinen.

Die Architektur sollte deshalb drei Ebenen trennen: (1) systemweite Rollen, Tokens, Navigations- und Medienregeln; (2) verbindliche Kompositionsregeln je Seitentyp; (3) kuratierte projektspezifische Inszenierung. Die gewählte Variante E bleibt Referenz und wird vor Änderungen gesichert. Andere Varianten sind weder zu löschen noch als alternative Ausgangsbasis einzuführen.

## 3. Vollständige Anforderungsklassifikation

Die Prioritäten KEEP/P1/P2 sind eine vorgeschlagene Arbeitsreihenfolge, keine vom Eigentümer festgelegte Dringlichkeit. Alle 21 Einträge sind bindend zu berücksichtigen; bei Entscheidungen ist eine begründete Vorlage statt einer stillschweigenden Festlegung zu liefern.

### K01 – Typografie / Motion · KEEP

**Quelle:** PDF S. 1–2; Text; kein eigenes Bild.

> Die dynamische Darstellung der Schriften und eine aktive Hover-Animation mit den variablen Schrifteinstellungen.

**Arbeitsinterpretation:** Dynamische Schriftinszenierung und variable Hover-Animation erhalten. A01/A07/A09 präzisieren statt abschalten.

**Abnahme:** Vorher/Nachher in repräsentativen Überschriften, Hover/Fokus sowie Touch und Reduced Motion; erkennbare variable Typografie bleibt.

**Entscheidung:** Verbindlicher Bestandsschutz

### K02 – Raster / Art Direction · KEEP

**Quelle:** PDF S. 1–2; Text; ergänzend image16.png (A07).

> Die Bildinhalten in dem Raster, das spannend aussieht.

**Arbeitsinterpretation:** Spannende asymmetrische Bildraster und Bildkompositionen in Arbeiten und Fotografie erhalten; F02 gilt gezielt für Startseiten-Teaser.

**Abnahme:** Vergleichsscreenshots zeigen weiterhin variable Raster in Detailseiten; Startseiten-Ausnahme dokumentiert.

**Entscheidung:** Verbindlicher Bestandsschutz

### K03 – Immersion / Layout · KEEP

**Quelle:** PDF S. 1–2; Text.

> Full-Screen Inhalte und spannende Kompositionen.

**Arbeitsinterpretation:** Fullscreen-Abschnitte und starke Kompositionen erhalten; keine pauschale Reduktion auf ein Standardraster.

**Abnahme:** Repräsentative Vollbildbereiche funktionieren auf Desktop, Mobil, bei Zoom und ohne Scroll-Zwang; kein Clipping.

**Entscheidung:** Verbindlicher Bestandsschutz

### K04 – Case Studies / Editorial · KEEP

**Quelle:** PDF S. 1–2; Text.

> Gutes Zusammenspiel aus Beschreibungen und den Bildinhalten dazu.

**Arbeitsinterpretation:** Zusammenspiel aus Beschreibungen und passenden Bildinhalten erhalten; keine isolierte Medienwand als Ersatz.

**Abnahme:** Text-Bild-Zuordnungen und Dramaturgie bleiben nach F05 semantisch nachvollziehbar.

**Entscheidung:** Verbindlicher Bestandsschutz

### K05 – Navigation / Informationsarchitektur · KEEP

**Quelle:** PDF S. 1–2; Text; ergänzend image7.png (A03).

> Übersichtliches Index-Menü und gute Integration der unterschiedlichen Themenbereiche.

**Arbeitsinterpretation:** Übersichtliches Index-Menü und vorhandene Themenintegration erhalten; Labels und Zeilenführung verbessern.

**Abnahme:** Bestehende freigegebene Hauptbereiche auffindbar, native Links, DOM-/Fokusreihenfolge konsistent.

**Entscheidung:** Verbindlicher Bestandsschutz

### K06 – Motion / Digitale Skulptur · KEEP

**Quelle:** PDF S. 1–2; Text.

> Die Animationen bei “Digitale Skulptur” und dem Projekt gefallen mir sehr gut!

**Arbeitsinterpretation:** Vorhandene Animationen und Inszenierung von Digitale Skulptur als Referenz sichern; keine unbegründete Ersetzung.

**Abnahme:** Route und relevante Animationen vor/nach Änderung prüfen; Video, Fallback, Bedienbarkeit und Reduced Motion erhalten.

**Entscheidung:** Verbindlicher Bestandsschutz

### A01 – Typografie / variable Achsen · P1

**Quelle:** PDF S. 1–2; image8.png.

> Die variablen Schriften werden zu sehr gleichzeitig in unterschiedliche Richtungen gezogen. Daher können Fehler im Schriftbild passieren, oder Anzeigefehler generell. Gerne nur immer jeweils eine Achse gleichzeitig verschieben beim Hovern zum Beispiel.

**Arbeitsinterpretation:** Pro dekorativem Hover-Vorgang vorzugsweise nur eine geprüfte variable Achse ändern, andere stabil lassen. Keine deformierenden Kombinationen, keine künstliche Streckung.

**Abnahme:** Font-Metadaten und berechnete CSS-Werte belegen Achsen-/Wertebereich; schnelle Hoverwechsel ohne Überlagerung, Überlauf oder störenden Layoutsprung; Bewegungsreduktion.

**Entscheidung:** Vorgabe; konkrete Achse je Font zu qualifizieren

### A02 – Medien / Kontrast · P1

**Quelle:** PDF S. 1–2; image14.png.

> Der Bildinhalt bei Opaque ist auf grauem Hintergrund und damit quasi durchsichtig.

**Arbeitsinterpretation:** Opaque-Bildstrecke: Transparenz, Bildhintergrund, CSS-Overlay und Theme prüfen; passendes kontrastreiches Bild-Backing je Motiv statt pauschaler globaler Änderung.

**Abnahme:** Original und Ausgabe vergleichen, Motive in Dark/Light vollständig erkennbar, auch Galerie/Lightbox; keine Änderung am Original.

**Entscheidung:** Verbindliche Korrektur; Hintergrundfarbe nach Motiv

### A03 – Navigation / Labelsystem · P1

**Quelle:** PDF S. 1–3; image7.png.

> Inhalte innerhalb des Indexes dürfen nicht zu lang sein, bitte eine maximale Länge, ich will keine zweispaltigen Inhalte innerhalb des Indexes.

**Arbeitsinterpretation:** Index-Einträge kurz und einzeilig; vorhandenes mehrspaltiges Menü nicht mit unerwünschtem zweizeiligem Label verwechseln. Kurze redaktionelle Labels, responsive Spaltenwechsel.

**Abnahme:** Alle Index-Labels ohne Zeilenumbruch/Abschneiden/Überlauf, vollständige verständliche Linknamen; 320–1920 px, 200 % Zoom, längste Labels.

**Entscheidung:** Vorgabe; konkrete Kurzlabels als Vorschlag

### A04 – Typografie / Überschriften · P1

**Quelle:** PDF S. 1, 3; image15.png (Oase, nicht Journal).

> Auch in den Journal-Einträgen sind Inhalte entweder in einer zu großen Schriftgröße oder zu lang, bitte da auch darauf achten, dass es einzeilig ist.

**Arbeitsinterpretation:** Journal-Titel/Labels und analoge Textmodule in Case Studies auf unpassende Größe und Wortbruch prüfen. Bevorzugt einzeilige kurze Überschriften bei ausreichendem Platz; auf schmalen Flächen Umbruch an Wortgrenzen als Fallback.

**Abnahme:** Farbwelt und Typografie auf Oase nicht mehr mitten im Wort getrennt; Journal-Titel gut lesbar, kein erzwungenes nowrap mit Clipping, kein Kürzen des eigentlichen Artikeltitels.

**Entscheidung:** Vorgabe; Mobil-Fallback als technische Empfehlung

### A05 – Header / Layoutsystem · P2

**Quelle:** PDF S. 1, 4; image12.png; image17.png.

> Einheitliche Header-Anwendung, sind Header-Überschriften immer mit Bildern hinterlegt oder nicht. Stringentes Design ist Key.

**Arbeitsinterpretation:** Stringente Header-Regel etablieren. Vorschlag: textbasierte Bereichsübersicht, bildbasierter Detail-Hero bei geeigneter freigegebener Bildquelle; konsistente Fallbacks. Alternative einheitliche Text-/Bild-Regel in privater Vorschau vergleichen.

**Abnahme:** Header-Matrix aller Seitentypen, identische Regeln je Typ, keine zufälligen Ausnahmen; Vergleich Fotografie vs Architektur; Entscheidung sichtbar dokumentiert.

**Entscheidung:** Gestalterische Entscheidung noch offen

### A06 – Type Foundry / Schrifttester · P1

**Quelle:** PDF S. 1, 4–5; image6.png.

> Innerhalb der Schrift-Vorschau der einzelnen Schriftarten lässt sich die Laufbreite nicht so eng laufen lassen, es soll eine Mindestlaufbreite geben, die nicht unterschritten werden soll.

**Arbeitsinterpretation:** Mindestlaufweite/-breite je Font und Variante aus tatsächlicher Schriftprobe festlegen. Tracking (letter-spacing) von echter variabler Breitenachse unterscheiden; Slider, Reset, Eingaben und CSS konsistent begrenzen.

**Abnahme:** Tastatur, Zeiger und Reset respektieren dokumentierte Untergrenze; keine überlappenden Glyphen in definierten Testtexten; reale Min/Max/Default aus Fontregister, keine erfundenen Achsen.

**Entscheidung:** Vorgabe; Grenzwerte empirisch ermitteln

### A07 – Rift / Wide / Display · P1

**Quelle:** PDF S. 1, 5–6; image10.png; image1.png; image16.png; image4.png.

> Meine Rift-Schriftart hat bei “Wide” nur weitläufige Großbuchstaben, Das ist bei Überschriften kein Problem dort wird beim Hovern einfach der erste Buchstabe Weit und die Kleinbuchstaben nicht, aber bei Fließtext sieht es unprofessionell aus. Gerne ausprobieren wie es ist wenn bei Überschriften überall nur Großbuchstaben benutzt werden, ob der Hover Effekt dann überzeugt, oder ob man von den ganzen Großbuchstaben erschlagen wird.

**Arbeitsinterpretation:** Wide-Verhalten von Groß-/Kleinbuchstaben verifizieren; im Fließtext keinen ungeeigneten Wide-Zustand verwenden. Mixed Case und Versalien bei ausgewählten Überschriften vergleichbar anbieten.

**Abnahme:** Fließtext stabil lesbar; A/B-Ansichten bei identischem Inhalt/Viewport/Theme, Versalien nicht vor Eigentümerentscheidung global übernehmen; Originaltext/zugänglicher Name erhalten.

**Entscheidung:** Fließtext-Korrektur verbindlich; Versalien-Experiment offen

### A08 – Publikation / Lab · P1

**Quelle:** PDF S. 1, 7; Text; Lab im Index-Screenshot image7.png.

> Wird in der ausgelieferten Version auch “Lab” angezeigt? Weil das ist ja eher ein internes Produktions-Beispiel mit den Vorlagen.

**Arbeitsinterpretation:** Tatsächlichen Release-Export prüfen. Lab mit Produktionsvorlagen als intern behandeln; Empfehlung: öffentliche Menge enthält weder interne Route noch Navigation, Suche, Sitemap, Assets oder Debug-Links; lokale Bibliothek bleibt. Kuratierte öffentliche Experimente erst nach separater Freigabe.

**Abnahme:** Positivtest private Vorschau erreichbar, Negativtest im Public-Export kein internes Lab/System; keine reine CSS-/robots-Sperre. Falls Export noch fehlt, Fail-closed-Vertrag und Testfixture.

**Entscheidung:** Eigentümerfrage; interne Default-Empfehlung, keine öffentliche Freigabe

### A09 – Rift / globale Schriftqualität · P1

**Quelle:** PDF S. 1, 7; image3.png; image11.png; image9.png.

> Rift wird generell auf der Seite oft mit einer zu geringen Lauf-Breite benutzt.

**Arbeitsinterpretation:** Zu enge Rift-Darstellung systematisch korrigieren (Kontakt-CTA, ausgewählte Arbeiten, Profil, Beschreibungen). Tracking und Fontbreitenachse getrennt prüfen; Rollen-basierte Tokens mit sicherem Default.

**Abnahme:** Vergleich Default/Hover/Focus, Dark/Light, relevante Größen; keine sichtbare Glyphenkollision, bessere Worterkennung ohne Verlust der Identität. Keine globale Einheitsbreite über alle Display-Rollen.

**Entscheidung:** Verbindliche Korrektur; Parameter nach realer Probe

### A10 – Startseite / Hero-Slider · P1

**Quelle:** PDF S. 1, 7–8; image5.png.

> Derzeit werden nur die Bild-Projekte innerhalb des Hero-Sliders angezeigt, das ist jetzt gerade noch nicht schlimm, weil diese Woche noch neue Projekte dazukommen, aber ich will auch andere Projekte im Hero Slider haben.

**Arbeitsinterpretation:** Hero redaktionell datengetrieben für mehrere Disziplinen öffnen: Arbeiten, Typografie, Editorial, Software, Fotografie, soweit real vorhanden und freigegeben für den jeweiligen Scope.

**Abnahme:** Mindestens ein tatsächlich vorhandener Nicht-Fotografie-Beitrag im privaten Slider; unterstützte Medien/Fallbacks, Linkziele, Zähler und Navigation konsistent; neue Projekte ohne Codeänderung ergänzbar.

**Entscheidung:** Vorgabe; konkrete Auswahl kuratieren, keine neuen Projekte erfinden

### F01 – Layout / Abschnittsübergänge · P1

**Quelle:** PDF S. 1, 8; image1.png (auch A07).

> Keine Blitzer zwischen den Inhalten, wie hier im Beispiel:

**Arbeitsinterpretation:** Schwarzen Zwischenstreifen zwischen gelben Bereichen und mögliche dynamische Farb-/Ladeblitzer getrennt diagnostizieren. Ungewollte Lücken beseitigen; absichtliche Kontraste erhalten; F05 bei doppelter Aussage prüfen.

**Abnahme:** Keine ungewollte Naht zwischen gleichfarbigen Abschnitten; Filmstrip bei Kaltstart, Scroll, Reload und Themewechsel ohne unerwünschten Flash; intentionaler Abschnittswechsel bleibt erlaubt.

**Entscheidung:** Verbindliche Korrektur; Ursache nicht vorab behauptet

### F02 – Startseite / Fotografie-Teaser · P1

**Quelle:** PDF S. 1, 8–9; image2.png.

> In der Startseite bei den Fotografien sind diese nicht in einer Zeile. Innerhalb der Fotografie Ansicht macht das Sinn, aber wenn es nur wenige Objekte gibt, kommen mehr Fragen auf als wenn sie einfach stringent in einer Zeile wären.

**Arbeitsinterpretation:** Wenige Fotografie-Teaser auf der Startseite auf gleicher Zeile und gleicher optischer Baseline ausrichten, kein versetztes Masonry. Detailgalerien behalten expressive Raster.

**Abnahme:** Desktop: gemeinsame Ober-/Unterkante der Bildflächen, konsistente Captions; Tablet/Mobil responsive Reihen oder einspaltig statt Clipping/Horizontal-Overflow.

**Entscheidung:** Verbindliche Korrektur; responsive Auslegung

### F03 – Profil / Bildqualität · P1

**Quelle:** PDF S. 1, 9; image13.png.

> Hast du im Profil mein Bild zugeschnitten? Das sieht gar nicht gut aus und verpixelt.

**Arbeitsinterpretation:** Profilbild von originaler Quelldatei bis Auslieferung prüfen: tatsächlicher Crop, Seitenverhältnis, object-fit/position, Derivate, srcset/sizes, natürliche Auflösung, DPR. Original unverändert lassen.

**Abnahme:** Vorher/Nachher mit Originalvergleich; keine unbeabsichtigte Beschneidung, keine künstliche Hochskalierung oder sichtbare Pixelung bei Zielgröße; bei fehlender hochauflösender Quelle ehrlicher Blocker.

**Entscheidung:** Verbindliche Korrektur; Ursache offen

### F04 – Journal / Editorial Hierarchie · P1

**Quelle:** PDF S. 1, 9; Text; image15.png betrifft Case Study, keine Journal-Abbildung.

> Innerhalb der Journal-Beiträge herrscht eine zu große Unruhe, dort muss Ruhe eingebracht werden, Die Journalbeiträge, bzw. deren Namen der Beiträge sind zu schwer zu erkennen, hier sind die Namen der Journalbeiträge wichtiger als die Vorschau-Bilder.

**Arbeitsinterpretation:** Journal-Übersicht und Beiträge beruhigen: Titel als primäre Information, Vorschaubilder kleiner/sekundär, typografisches Raster und Lesefluss konsistent.

**Abnahme:** Titel zuerst im visuellen und semantischen Aufbau, gut scanbar; repräsentative Liste/Artikel in beiden Themes und schmalen Viewports; kein Verlust der Artikeltexte.

**Entscheidung:** Verbindliche Korrektur; konkrete Komposition als Vorschlag

### F05 – Content / Medien-Redundanz · P1

**Quelle:** PDF S. 1, 9; Text; ergänzend image1.png als möglicher Wiederholungsfall.

> Bei Beiträgen, bei denen alle Bilder schon im oberen Bereich gezeigt werden, ist die erweiterte Bildergalerie in der unteren Hälfte des Projekts überflüssig und wirkt unprofessionell. Ich will generell vermeiden dass Inhalte doppelt gezeigt werden.

**Arbeitsinterpretation:** Medienverwendungen je Projekt mit stabilen Asset-IDs/Quellhash und semantischer Rolle vergleichen. Untere Galerie weglassen, wenn sie keine neuen Inhalte bietet; bei Teilüberlappung nur sinnvolle weitere Medien oder bewusst dokumentierte Ausnahme.

**Abnahme:** Vollständig/teilweise/keine Überlappung, leere Galerie und unterschiedliche Derivate derselben Quelle testen; keine leere Überschrift/Bedienelemente, keine Originaldateien löschen; berechtigte Querverwendung zwischen Seiten bleibt.

**Entscheidung:** Verbindliche Korrektur; Wiederholung nur begründet

## 4. Querschnittsanalyse / Abhängigkeiten

1. **Typografie:** A01, A04, A06, A07 und A09 bilden einen gemeinsamen Arbeitsstrang. „Laufbreite“ ist nicht automatisch `wdth`: In image6.png steht „Laufweite -0.08 em“; das bezeichnet im UI offenbar Tracking. A07 beschreibt eine echte Wide-Glypheneigenschaft, die lokal anhand `fvar`/`STAT` und tatsächlicher Fontvarianten zu prüfen ist. Ein konkreter Zahlenwert für Tracking oder Achsen ist nicht vom Eigentümer vorgegeben. Zuerst Fontregister, Computed Styles, Glyphenproben und Rollen-Defaults analysieren; danach Hover, Schrifttester und Überschriften konsistent überarbeiten. Keine künstliche Skalierung, keine erfundenen Achsen, kein globaler Versalienzwang.
2. **Index und Header:** A03 richtet sich gegen zweizeilige Labels, nicht gegen das gelobte dreispaltige Index-Raster. Die Abbildung zu A04 zeigt Oase mit mitten im Wort gebrochenen Modulüberschriften, obwohl die Notiz Journal nennt. Beide Bereiche prüfen. A05 betrifft die Regelhaftigkeit, nicht zwangsläufig einen identischen Header für jede Disziplin. Vergleichsvarianten für die Header-Entscheidung und die Versalien-Frage bleiben privat.
3. **Komposition und Medien:** F02 ist eine Startseiten-Ausnahme vom erwünschten freien Bildraster K02. F03 ist ein Qualitätsbefund, keine nachgewiesene Crop-Ursache. A02 ist ein erkennbarer Kontrastmangel; Transparenz/Backing/Theme diagnostizieren. F05 betrifft redaktionell doppelte Inhalte und nicht bloß Dateiduplikate. F01 zeigt im Standbild eine schwarze Trennfläche zwischen zwei gelben Abschnitten; ein dynamischer Flash ist damit nicht bewiesen. Ebenfalls auf Wiederholung der Botschaft „Identität. Schrift. Digitales.“ prüfen, aber nicht ohne inhaltlichen Vergleich entfernen.
4. **Publikation:** A08 muss auf tatsächlicher Ausgabemenge und nicht allein auf einem ausgeblendeten Menüpunkt gelöst werden. Ein internes Lab darf lokal bestehen. Öffentliche Experimente bleiben als gesonderte spätere kuratierte Option erhalten. Das Audit ist keine Publikations- oder Rechtefreigabe.
5. **Startseite:** A10 und F02 betreffen die kuratierte Startseite, nicht eine globale Beschränkung der Projekte oder Fotografie. Der Hero muss disziplinübergreifend erweiterbar sein; neue Arbeiten sind angekündigt, aber noch nicht geliefert. Keine leeren, erfundenen oder ungeklärten Platzhalter als öffentliche Projekte.
6. **Journal:** F04 und A04 gemeinsam umsetzen: Titel sind wichtiger als Vorschau-Medien, kompakte Teaser, ruhiges Leselayout. Nicht jeden Artikelfließtext einzeilig erzwingen. Keine Löschung oder Erfindung historischer Texte.

## 5. Empfohlene Bearbeitungsreihenfolge

- **W0: Referenz sichern:** tatsächliche Variante E/HEAD/Build/Ports, aktuelle Auditunterlagen, Regression und Screenshots; R03/PA1/GHA1 nur nach tatsächlicher Relevanz lesen und nicht pauschal alte Arbeit wiederholen. Keine neue Version aus dem Namen „0.9.0“ ableiten.
- **W1: Typografisches Fundament:** A01/A06/A07/A09 mit A04; kontrollierte Font-Proben, Token-Rollen und Grenzwerte. K01 erhalten.
- **W2: Layout und Orientierung:** A03/A04/A05/F01/F02/F04; konsistente Header, einzeilige Index-Labels, ruhiger Journal und nahtlose gleichfarbige Abschnitte. K02/K03/K05 erhalten.
- **W3: Bild- und Projektqualität:** A02/F03/F05; Quellmedien- und Referenzprüfungen, keine Originalveränderung. K04/K06 erhalten.
- **W4: Kuration und Veröffentlichung:** A10/A08; Slider-Registry und Lab-Grenzen, nur freigegebene Inhalte pro Scope. Kein tatsächlicher öffentlicher Upload.
- **W5: Gesamtregression:** vollständige ID-Matrix, reproduzierbarer Build, Browser- und Zustandsprüfungen, visuelle Vorher/Nachher-Evidenz, Entscheidungsvorlagen, bereinigtes Review-Paket.

## 6. Offene Eigentümerentscheidungen

| Entscheidung | Empfehlung / zu liefernder Vergleich |
|---|---|
| Versalien bei Rift-Display-Überschriften | A/B mit gemischter Schreibweise und Versalien, identische Inhalte, Desktop/Mobil, Normal/Hover; keine globale Vorentscheidung. |
| Header mit oder ohne Bild | Ein Regelset nach Seitentyp als Empfehlung; Vergleich mit durchgängiger Alternative. Nicht jedes Headerbild erzwingen, wo kein passendes freigegebenes Motiv existiert. |
| Lab in der öffentlichen Website | Interne Produktionsvorlagen nicht veröffentlichen; öffentliche, kuratierte Experimente nur separat freigeben. |
| Kurze Index-Labels und Slider-Auswahl | Vorschläge anhand realer Inhalte; eindeutige Labels und vollständige Titel auf Zielseiten. |
| Mindestlaufweite je Schrift und Motiv-Backing | Technisch und optisch hergeleitete Kandidaten in Komponentenbibliothek; keine willkürlichen globalen Werte. |
| Profilbild | Falls geeignete Originaldatei fehlt oder bewusster Beschnitt nötig ist: Quelle/Variante zur Entscheidung vorlegen. |

## 7. Abnahme und Projektgrenzen

Alle 21 IDs müssen im Ergebnis eindeutig mit PASS, PARTIAL, FAIL, UNVERIFIED, BLOCKED oder begründet N/A bewertet werden. KEEP ist erst PASS, wenn die positive Eigenschaft nach der Bearbeitung nachgewiesen erhalten blieb. Offen gelassene Eigentümerentscheidungen sind kein abgeschlossener Design-PASS. Quellen, Codeänderungen, Vorher/Nachher-Screenshots, ausgeführte Befehle, Testumfang und Ergebnisse je ID verlinken. Keine Behauptung vollständiger WCAG-, Safari-/Windows- oder Hosting-Qualifikation ohne tatsächliche Tests.

Astro bleibt statischer Generator: separate HTML-Unterseiten, native Links, progressive Verbesserung, keine verpflichtende Laufzeit-API, Datenbank oder CMS. Öffentlicher Release getrennt von privater Vorschau, ausschließlich explizit freigegebene Dateien. FTP/SFTP-tauglich; keine Kopie privater Auditunterlagen in `public/`, keine heimliche Veröffentlichung, keine Änderungen an Listing Desk, Job-Profil und Musik-Scanner. Kein Frameworkwechsel, keine pauschale Neuentwicklung oder überflüssige Abhängigkeit.

**Gesamtstatus:** Die Auswertung des bereitgestellten Eigentümeraudits ist abgeschlossen. Die tatsächliche Umsetzung, aktuelle Baseline, Laufzeitursachen und endgültige Designabnahme sind offen und Gegenstand des Codex-Auftrags.
