# SHAYE V1.0.0-RC1 · 31.12.2026 · privat

VR4 ist außerhalb der drei Details persönlich gestalterisch akzeptiert. Nur diese drei Entscheidungen stehen aus. Design Freeze UNVERIFIED. Produktion und Veröffentlichung BLOCKED · HOLD.

| Detail | Umsetzung | Technik | Bildsichtung | Persönlich |
|---|---|---|---|---|
| DF-01 · Schriftproben | PASS | PASS | PASS | UNVERIFIED |
| DF-02 · große Fotomarke | PASS | PASS | PASS | UNVERIFIED |
| DF-03 · Kopfmarke | PASS | PASS | PASS | UNVERIFIED |

## Sichtbare Änderungen

1. Neun Produktlinks und vier private Proben in beiden Themes mit Maus und Tastatur geprüft. Aufruf und Wort trugen vorher zwei Linien. Nun sind die Schriftproben frei, die Textzeile „Variable Schrift · Live testen“ behält ihre Linie. Farbe, Fokus und Futur bleiben erkennbar. [Vier Familien](http://127.0.0.1:4386/type/) · [Rift-Aufruf](http://127.0.0.1:4386/#home-foundry).
2. [Konturvergleich](Nachweise/s.png) von oben nach unten mit 450 ohne Kontur, 0.005, 0.008, 0.012, 0.016, 0.020 em und diagnostischer 600er-Referenz. 0.020 em nähert sich der Strichstärke der Referenz am besten. Der obere Abschluss des A bleibt flach, die Innenform offen, die Abstände bleiben auch beim Verengen getrennt. Rundungen der Ecken fallen in Firefox geringfügig weicher aus. Landing 450, Rift 100, Breite 50 → 0 → 50. Keine Kontur im Header und auf der kleinen Eckmarke. [Fotobühne](http://127.0.0.1:4386/#fotobuehne).
3. [Header](http://127.0.0.1:4386/) mit intrinsischem breitem Satz und Ausgleich der S-Vorbreite um 0.035 em. Die Kategorie rückt gegenüber VR4 mit dem verkleinerten Platz nach links. Beim Verengen bleibt sie stehen. In Chromium bei 1366 px beginnt die sichtbare Marke bei 54,67 px, das Raster bei 54,63 px. Bei Hover beginnt sie bei 92,67 px. Über alle 51 Kombinationen der Startseite maximal 0,30 px Rasterabweichung und 0,34 px Bewegung der rechten sichtbaren Kante bei dreifacher Auflösung. Der alte 4em-Platz versagt in allen Gegenproben. Die rechte Textboxkante bleibt auch im Animationsverlauf stabil.

## Belege in Nachweise

- dark.png und light.png zeigen die 16 direkten Vergleiche je Theme. Die Matrix enthält die Originalaufnahmen. review.log enthält die Browserläufe der Proben, roles-*.json die berechneten Zustände über 44 Routen.
- brands enthält reale Bewegungsreihen und Zwischenbilder bei 320 und 1366 px. ink enthält die Bildausschnitte bei 320, 768 und 1366 px mit und ohne Kontur. Die Zahl der signalgelben Pixel stieg in allen 15 Fotoproben um rund 8,5 bis 27 Prozent. Das ist ein Bildmaß, keine Umrechnung in Schriftgewicht. font.log dokumentiert die 51 geprüften Breiteninstanzen der Landing mit Kontur und K-Gegenprobe.
- geometry enthält sichtbare Kanten und Positionen bei 17 Breiten in Chromium, Firefox und WebKit, header.log die Header von 44 Routen in drei Breiten in Chromium. revision.log enthält Gegenrichtung, Systemprüfung, lokale Speicherung und Export. browser.log, nojs.log und focus.log betreffen den Astro-Ausgangsstand. Synthetische Prüfungen sind keine reale Autorisierung.
- Ein paralleler WebKit-Lauf erfasste bei 320 px keinen mittleren Animationswert (motion.log). Der separate Lauf für beide betroffenen Marken hat die Zwischenwerte und Rückkehr in allen drei Engines nachgewiesen (brands.log). Für Firefox wartet die Bildmessung vor dem Dekodieren auf das geladene Motiv. Die erste starre Annahme eines mindestens zehnprozentigen Pixelzuwachses traf bei 320 px nicht zu. Geprüft werden die definierte relative Kontur, die tatsächliche Zunahme und die sichtbare Form.
- Die neue Distribution umfasst 655 Dateien. Gegenüber VR4 änderten sich ausschließlich die eingebetteten Kompositionsstile in 45 HTML-Dateien. DOM außerhalb dieser Stile, übrige Dateibytes und Quellbindungen für Inhalte und Medien stimmen überein. Das Build-Verfahren führt geänderte Quellen in einem neuen Snapshot. Die Produktbytes der Messläufe wurden nach der letzten privaten Systemkorrektur vollständig mit der Endausgabe abgeglichen.
- Keine neue unabhängige VR4-Revision oder Evidence-Closure im vorgefundenen Git-Verlauf nach 7b9e1fe. Keine native Geräteprüfung, externe Abnahme oder allgemeine WCAG-Zertifizierung. Die persönliche Gestaltungsgenehmigung ersetzt keine Rechte- oder Produktionsprüfung.
