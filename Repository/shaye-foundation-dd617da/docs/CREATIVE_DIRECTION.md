# SHAYE · V1.0.0-RC1 · 30.12.2026

**Expressivität in der Inszenierung. Stringenz im System.**

Variante E (Experimental / Immersive) ist die verbindliche Creative Direction. Stand V1.0.0-RC1 setzt die 23 persönlichen Auditbefunde vom 30.12.2026 um. Veröffentlichung bleibt **HOLD**.

### Verbindliche RC1-Typografie- & Interaktionsregeln

Audit III führt die [Rollen in E](DESIGN_RICHTLINIEN.md). Beide Marken beginnen breit. Nur die Initiale der Titel und der Signatur öffnet sich. Standard und Vollbild bilden die Galerie. Ältere widersprechende Abschnitte sind historisch.
- **Sicheres SE-Rift-Profil (`f-0a37f7b438c7484c5d35`):** Bei `wght > 450` bleibt `wdth` auf `0`, um den `K`-Interpolationsüberschwinger (fehlender Master `(900, 50)`) zu vermeiden. Bei großformatigen First-Letter-Wide-Animationen (`.flw-cap`, ausschließlich erster sichtbarer Buchstabe, `wdth 0 → 90`) bleibt `wght` auf `450`.
- **Rift-Startseite (`OA-RC1-04`):** Hover, Fokus und Touch-Schalter setzen `futr` auf `100`.
- **Manifest-Showcase (`OA-RC1-05`):** Drei unabhängige Demonstrationen (`Identität.` `wght 360→900`, `Schrift.` `futr 0→100`, `Digitales.` `mono 0→100`) mit mehr Weißraum und konsolidierter Navigation (`Alle Schriftfamilien →` links, `Rift ausprobieren →` rechts).
- **Optische Harmonisierung (`OA-RC1-02`/`15`):** Rollendifferenzierte optische Faktoren `--optical-display` / `--optical-label` je Schriftfamilie (`rift: 1/1`, `opaque: 1.02/1.16`, `frontend: 1/1.02`, `ulmer-fraktur: 0.78/0.86`).
- **Ulmer Fraktur (`OA-RC1-03`/`17`):** Statischer Schnitt `UlmerFraktur-Filled` für allgemeine Vorschauen; `font-optical-sizing: none` im variablen Tester, damit `Größe` die Zwischenstreben (`opsz`) nicht verändert.
- **Ligatur (`OA-RC1-16`):** Gezielte `liga`/`dlig`-Aktivierung (`.type-ligatures`) auf „Schriftfamilien“ (`f_t`).
- **Header & Medien (`OA-RC1-08`/`10`/`13`/`20`):** „Text vor Bild“ auf bildgestützten Übersichten, Serien und Case Studies, Standard (`data-mode="1"`) als Galerieraster, `object-fit: cover` für Hero-Slides (Oase auf schmalen Viewports `< 55rem` mit `object-fit: contain` auf `#324755`, damit das App-Motiv unbeschnitten bleibt), kontextbezogene Medienbezeichnungen (*Fotografien / Aufnahmen / Abbildungen*).
- **Kontaktseite (`OA-RC1-23`):** Minimalistische Vollbild-Bühne mit zentrierter `mailme@shaye.de`-Pill; Hover/Fokus färbt die gesamte Seite signalgelb, den Button schwarz und die Schrift gelb (`wght 450, mono 100`), ohne die globale Theme-Wahl zu verändern. Keine redundante Footer-CTA auf `/kontakt/`. [Abschlussrevision](RC1-CLOSURE-AUDIT.md)

---

## Historischer Referenzstand V0.9.2 · 29.12.2026

Die Eigentümerentscheidung für E (Experimental / Immersive) führt die Entwicklung ab PA2 und die spätere statische Auslieferung. Version 0.9.2, HOLD. Die Referenz bleibt als eigene Generation erhalten. Die bestehenden Werkfarben, der Index, die Bildbühne, die wechselnden Bildrhythmen und die sieben stummen Videos der Digitalen Skulptur tragen den Auftritt. Die Seite bleibt eine Folge statisch verlinkter Dokumente.

## Schrift und Bewegung

Rift trägt die großen Titel und den Kontakt. Die Primärdatei SE Rift Variable enthält wght 100–900 (400), wdth und rift 0–100 (je 0). Die weiteren Achsen sind mono, srif und futr. Nur die Primärdatei hat rift. Wide betrifft vor allem die Versalien über wdth. Laufweite ist ein zusätzlicher Abstand in em. Die Seite nutzt .005em für Display, .012em für Titel und .02em für den Index. Beschreibungen erhalten normalen Zeichenabstand und die Leseschrift des jeweiligen Kontextes. Der Journal-Satz verwendet Georgia.

Im Display wechselt jeweils eine Achse. Bei Frontend Magazin und im Vergleich wechselt wdth von 34 auf 62, bei Kontakt von 24 auf 56. Die Bühne nutzt 18 bis 34, Karten 24 bis 50, das Manifest 70 bis 34. Das übrige Profil bleibt pro Übergang stabil. 150 ms für kompakte Interaktionen, 420–450 ms für die Inszenierung. Reduced Motion deaktiviert die dekorativen Übergänge. Das bewusst steuerbare Lab und der Schrifttester sind eigenständige Proben.

Die Tester-Untergrenze ist zugleich der Resetwert. Rift 0em, Frontend .01em, Opaque und Ulmer Fraktur .02em. Obergrenze .2em, Schritt .01em. Die Breitenachse nutzt die tatsächlichen Grenzen der jeweiligen Datei. Bei Ulmer Fraktur bleiben 2 und 5 die Demo-Ziffern. Die Werte gelten als lokale Testvorgaben. Rasterproben zeigen bei extremen Rift-Einstellungen Überschneidungen bis .2em. Für neue Schnitte und auffällige Kombinationen sind eigene Satzproben nötig. Der Rift-Tester kennzeichnet die experimentellen Achsen. Die Standardwerte der drei Dateien und die geprüften E-Proben bleiben erhalten. Bei gleichzeitig maximalen Achsen können Buchstaben und Zeilen ineinanderlaufen. Die Ligaturen fi, fl, ffi und ffl sind in den Schriften definiert.

Die Wortmarke nutzt ausschließlich während des Ladevorgangs oder bei fehlender Schrift eine metrisch angepasste lokale Arial-Ersatzschrift, sofern verfügbar. Die Breite der Wortmarke bei 100 px beträgt 307.3 px in SE Rift und 331.6 px in Arial. Daraus folgt size-adjust 92.7 %. Der Wert gilt für die Wortmarke im Ruhezustand. Der tatsächlich verwendete Displayfont bleibt vorgeladen. Sichtbarer Text und der Übergang per swap bleiben erhalten.

## Navigation und Bildfolge

Der Index behält die neun Ziele und den dreispaltigen Aufbau auf großen Flächen. N05A ist der vorgeschlagene Kurzname, der zugängliche Name bleibt N05A Type Foundry. Die Breite des längsten Labels im tatsächlichen Satz entscheidet über die Spalten. Kleine Flächen erhalten zwei oder eine Spalte. Bei langen Überschriften stehen Wortgrenzen vor Einzeiligkeit. Der Journal-Titel führt vor Metadaten und kleinem Bild. Der Artikel beginnt mit Titel, Einführung und Kapitelzugängen.

Die Startseite zeigt den manuellen Wechsel von Streetart, Architektur, Landschaft und Oase. Die Bildfolge wird über site.heroSlides in content/site.json gepflegt. Bestehende series-Einträge bleiben zulässig. Neue Einträge benötigen kind, target, asset, alt und scope. Private Einträge und ältere series-Einträge bleiben in der Vorschau. distribution markiert Kandidaten für die Projektion. Jede Nutzung braucht eine eigene Freigabe und ein ausgewähltes Ziel. Ohne Kandidaten bleibt ein Texteinstieg ohne Slidersteuerung. Die Typen case, post, family, software und series binden das Bild an das tatsächliche Ziel. Die drei Fotografie-Teaser folgen ausschließlich Serien und teilen eine 2:1-Bildfläche. Der freie Rhythmus bleibt in Galerien und Projekten erhalten.

Ein einziges gelbes Manifest führt zur Schriftprobe. Der Bildausschnitt des Profils bleibt vollständig. Opaque erhält für die helle Schrift auf transparenter Fläche den dunklen Träger auch im Dialog. Die untere Projektgalerie enthält zusätzliche Bilder. Bei voller Überdeckung führt der Sprung zur Bildstrecke direkt zum ersten Bildmodul. Jede entfallene Tafel behält ihr Sprungziel am entsprechenden Bild. Vorhandene Modul-IDs bleiben erhalten. Das Video mit seinem Poster ist eine eigene semantische Rolle.

## Foundry-Titel

Die Überschrift übernimmt die vorhandenen Achsen des primären Schnitts. Rift nutzt Gewicht 650 und Breite 50. Ulmer Fraktur begrenzt das Gewicht auf 100 und hat keine Breitenachse. Opaque und Frontend nutzen die statischen Schnitte ohne Achsenvorgaben. Die Schrifttester behalten ihre eigenen Regler.

## Offene Entscheidungen

Unter /system/#vergleich stehen Kurz- und Langform des Index, die aktuelle Motivfolge und der volle Profilausschnitt. Dort zeigen die beiden Satzproben denselben Titel mit identischen Achsengrenzen. Die Versalien sind eine lokale CSS-Probe. Für die Header-Entscheidung stehen Fotografie und Architektur jeweils mit Text vor dem Bild und als Bildbühne bereit. Empfehlung für die Sichtung ist ein textbasierter Einstieg auf Übersichten, eine Bildbühne bei geeigneten Details und ein textbasierter Fallback. Die Entscheidung über beide Systeme bleibt beim Eigentümer.

Lab und System bleiben lokal. Die synthetische E-Projektion schließt beide aus und verwendet dieselbe Komposition wie die Vorschau. Das echte Release bleibt gesperrt. Die historische Testquittung gilt nur für die damaligen Quellen. Neue Rechte, Auslieferung und Endgeräteabnahme benötigen eigene Nachweise.
