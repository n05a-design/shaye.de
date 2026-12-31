---
name: shaye-design
description: Bei Arbeiten an Layout, Typografie, Tokens, Themes, Icons, Motion, Komponenten, responsivem Verhalten oder Sichtabnahme anwenden.
---

# shaye-design

Lies `docs/DESIGN_RICHTLINIEN.md`, die führende Rollenquelle und die betroffenen bestehenden CSS-/Komponenten-Dateien. Benenne vor Umsetzung Kontext (Portfolio/Studio), Rollen, Regel-IDs und beabsichtigte Ausnahme. Foundation vor Sonderkomponente. Bewahre SHAYE-Identität und individuelle Projektwelten; keine Glide-Tk-/Brand-Übernahme. Neue oder geänderte Komponente in die private Galerie und tatsächlichen Einsatz integrieren. Teste tatsächliche Theme-, Fokus-, Überdeckungs- und Reduced-Motion-Zustände mit langen Texten. Dokumentiere Abweichungen und echte Sichtprüfung. Keine öffentliche Freigabe.

Für neue oder geänderte scrollbare UI die Fokus-Sichtbarkeit insbesondere der letzten Zeile nach dem Web-Transfer GT15 prüfen; Quellenpin und Ausnahmen nach Designrichtlinien.

Für die Web-Fokusränder und die Navigation bei Textvergrößerung auch tests/focus07.py ausführen. Die Messstufen stehen in docs/QUALITY-0.7.0.md.

Bei Ausgaben über BaseLayout den Vorschauhinweis nur privat zeigen. DPR und Layoutverschiebung nach tests/quality08.py prüfen.

Im Freeze nur ausdrücklich beauftragte Rollenänderungen. Galerie und Schriftprobe nach docs/RELEASE-0.9.0.md prüfen, Lab und native Abnahme trennen.

Im privaten Owner Center Fokus, kleine Breiten, Gruppen und Einzelbelege gemäß docs/DESIGN_RICHTLINIEN.md prüfen. Die synthetische Home-Variante ist keine Owner-Wahl.

Delta R10 · Vor Fortsetzung docs/DELTA-R10.md und den Nachtrag in docs/ENTSCHEIDUNGEN.md beachten. HOLD bleibt aktiv.

KI-gestütztes Living Portfolio · Die Website hat Vorrang. Entwickle eine eigene Bildfolge und typografische Dramaturgie am bereitgestellten Werk nach docs/DESIGN_RICHTLINIEN.md. Erhalte gemeinsame Navigations-, Fokus- und Bewegungsregeln. Keine feste Modulfolge erzwingen.

Bei Portfolio-Änderungen die Werkdramaturgie in docs/WEBSITE-WX.md beachten und die gleichen Ansichten vor und nach dem Eingriff aufnehmen.

Portfolio-Studien nach docs/DESIGNSTUDIEN.md prüfen. Vor einer Übernahme zuerst Bildwirkung, typografische Rolle, Trägerfläche und Tastaturfolge im Zusammenhang beurteilen. Vergleichsstand schützen.

Transparente Arbeiten im echten Trägerkontext nach Scrollen, im Dialog und je Theme vergleichen. Media.astro bietet explizite canvas-Rollen. Entscheidungen pro Motiv treffen. Keine automatische Bildkorrektur aus Messwerten. Farbmuster gegen die tatsächlich berechneten Farben jeder Studie prüfen. Siehe docs/DESIGNSTUDIEN.md.

PA2 gemäß docs/DESIGNSTUDIEN.md. Ulmer Fraktur mit den echten Demo-Ziffern 2 und 5 in beiden Themes prüfen. Keine Änderungen an Schriften.

RC1 E gemäß docs/DESIGN_RICHTLINIEN.md. Bei frei gesetztem Rift über 450 nur Breite 0, auch in Zwischenbildern. .flw-wrap als Wort, .flw-cap als Initiale. Größenrollen getrennt, Ulmer Filled außerhalb des variablen Testers. Echte E-Seite mit langen Inhalten, Zoom und Bewegung aus prüfen.

Audit III · 450/50 für reguläre Rift-Displays. Marken 50 → 0, Header rechts. Nur die Initiale von Titeln und Signatur verbreitern. Schrift. nur Futur. Text linksbündig, Vorschau cover. Zustände nach docs/DESIGN_RICHTLINIEN.md.

DF-01 bis DF-03 gemäß docs/DESIGN_RICHTLINIEN.md. Schriftproben ohne Linie, Begleittext mit Linie. Kontur ausschließlich auf der großen Fotomarke. Kopfmarke intrinsisch breit, am Raster und rechts verankert.

DF-04 · Header im selben Viewport in beiden Themes positionsstabil halten. Die einzelne Theme-Taste bleibt rechts vom Index. DF-03 auch geöffnet beachten.

Design Freeze (31.12.2026) · Sämtliche Gestaltungsbereiche einschließlich Variante E und DF-01 bis DF-04 sind persönlich abgenommen (`PASS` / `ACCEPTED`, Produkt `d9d371d`, `~/SHAYE-DF-01-04/`). Neue Inhalte und Funktionen bauen auf dem eingefrorenen Vertrag auf; Abweichungen erfordern eine begründete Eigentümerentscheidung. Performance-Qualifikation (`docs/PERFORMANCE_VERTRAG.md`) schützt alle Designmerkmale (`0,0 %` Pixeldifferenz). Veröffentlichung `HOLD`.
