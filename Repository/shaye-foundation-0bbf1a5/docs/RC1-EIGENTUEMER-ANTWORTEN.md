# Verständliche Antworten auf deine Audit-Fragen (V1.0.0-RC1)

Hier sind alle 17 Fragen aus dem persönlichen Audit direkt und ohne unnötigen Entwicklerjargon beantwortet.

---

### 1. Warum existieren mehrere Hero-Studien?
Im Designsystem unter `/system/` sollten drei unterschiedliche Projekt-Einstiege mit demselben Bildmaterial (Oase) vergleichbar sein: **Fläche (`cover`)**, **Doppelseite (`split`)** und **Plakat (`poster`)**. Durch eine zu breite CSS-Regel in Variante E sahen sie vorher fast gleich aus. In RC1 sind sie visuell klar unterscheidbar und sauber beschriftet.

### 2. Warum gab es unterschiedliche Schrifthöhen?
Identische CSS-`font-size` bedeutet nicht identische sichtbare Höhe. Jede deiner Schriften hat eigene interne Maße: **Rift** (Versalhöhe 0,675, x-Höhe 0,500), **Opaque** (sehr schmal, x-Höhe nur 0,394), **Frontend** (0,675 / 0,500) und **Ulmer Fraktur** (Versalhöhe 0,850, Gesamthöhe über 1,066). RC1 trennt große Proben und kleine Bezeichnungen. Die Faktoren für `--optical-display` und `--optical-label` sind bei Rift 1/1, Opaque 1.02/1.16, Frontend 1/1.02 und Ulmer Fraktur 0.78/0.86. Die optische Balance bleibt persönlich zu beurteilen.

### 3. Was verursachte die Ulmer-Fraktur-Darstellungsfehler?
Die variable `UlmerFraktur`-Datei besitzt zwei Achsen: `opsz` (Kontrast / Zwischenstreben) und `wght`. Browser aktivieren standardmäßig automatisches `font-optical-sizing`, wodurch kleine Schriftgrößen die `opsz`-Achse automatisch verändern — so verschwanden Zwischenstreben. Zudem sind in den Demo-Schnitten nur die Ziffern 2 und 5 vorhanden. Lösung: Überall in allgemeinen Vorschauen wird jetzt dein ausdrücklich gewünschter statischer Schnitt **`UlmerFraktur-Filled`** verwendet.

### 4. Welche Achsenfehler lagen tatsächlich vor?
- **OA-RC1-12 („Kontakt“) & OA-RC1-22 („App-Konzept“ auf Oase):** Ein echter Interpolations-Sonderfall in `se-rift-variable`: Bei `wght > 450` und mittleren `wdth`-Werten (zwischen `0` und `100`) fehlt in der Schriftdatei der Eckpunkt `(900, 50)`, wodurch der Buchstabe `K` nach oben ausschlägt. Fix: Bei `wght > 450` bleibt `wdth` auf `0`; für die Breiten-Animationen bleibt `wght` auf `450`.
- **OA-RC1-07 (Rift-Regler im Tester):** Die Achse `rift` verändert nur 23 Buchstaben (keinen in `Rift 0123`). Der Regler ist im Rift-Tester deshalb ausgeblendet (die Schriftdatei bleibt unverändert).
- **OA-RC1-17 (Ulmer-Fraktur-Tester):** `font-optical-sizing: none` verhindert, dass der Größenregler die Zwischenstreben (`opsz`) mitverstellt.

### 5. Welche Medienraster existieren und weshalb wird Masonry zum Standard?
Es gab sechs auswählbare Ansichten (*Editorial, Masonry, Raster, Großformat, Einzelbild, Immersiv*) für Galerien. Das ist eine einmalige Grundeinstellung bzw. optionale Ansicht für Besucher. **Masonry (`data-mode="1"`)** ist in RC1 der feste Standard auf allen Galerien; die übrigen Ansichten bleiben optional erreichbar.

### 6. Welche Funktion hatte die Outline beim Index-Eintrag „Profil“?
Es war **kein** Fokusrahmen, sondern eine ältere vertikale Trennlinie (`border-inline-start`) aus einem früheren Header-Entwurf (`WX01`), die beim Wechsel in das 3-Spalten-Indexmenü hängen geblieben war. Sie ist in RC1 restlos entfernt.

### 7. Wie wird die neue Kontaktinteraktion umgesetzt?
Die Seite `/kontakt/` enthält ausschließlich viel freien Raum und einen zentralen runden Pill-Button mit `mailme@shaye.de` (`mailto:mailme@shaye.de`). Beim Hovern, Fokussieren oder Berühren wechselt **der gesamte sichtbare Hintergrund der Kontaktseite** in SHAYE-Gelb (`#fedb43`), der Button wird schwarz (`#101010`), die Schrift gelb und morpht in der Rift-Schrift (`wght 450, futr 0` → `wght 700, futr 100`). Dein globales Light/Dark-Theme bleibt davon unberührt. Die redundante gelbe Footer-CTA („Kontakt →“) entfällt auf `/kontakt/`.

### 8. Was bedeutet Snapshot?
Ein **Snapshot** ist einfach der festgeschriebene Stand der Website zu einem bestimmten Zeitpunkt (welche Texte, Bilder, Seiten und Einstellungen genau dazugehören) — wie ein versiegeltes Paket vor dem Versenden.

### 9. Was bedeutet Hash-Pin?
Eine Prüfsumme (SHA-256) ist der eindeutige „Fingerabdruck“ einer Datei: Ändert sich auch nur ein Buchstabe, ändert sich der Hash. Der **Hash-Pin** ist die separat gespeicherte Kontrollnummer deines Freigabebelegs. So ist sichergestellt, dass wirklich nur genau der Stand online geht, den du geprüft hast. (Du musst keine Hashes von Hand vergleichen — das erledigen die Skripte.)

### 10. Welche Freigaben muss der Eigentümer später tatsächlich erteilen?
Kurz vor dem Livegang bekommst du eine einfache Übersicht:
1. Welche Seiten und Projekte online gehen sollen (und welche noch nicht).
2. Bestätigung, dass du die Rechte an den enthaltenen Bildern/Schriften/Downloads hast.
3. Bestätigung der Hauptdomain (`https://shaye.de/`) und ob Google indexieren darf (ja).
4. Bestätigung von Impressum, Datenschutz und E-Mail-Zustellbarkeit (`mailme@shaye.de`).

### 11. Was bedeutet Rollback?
**Rollback („Rücknahme“)** heißt schlicht: Sollte nach dem Hochladen ein Fehler auffallen, wird sofort wieder der vorher gesicherte, funktionierende Stand aktiviert.

### 12. Welche Informationen werden für Alfahosting später noch benötigt?
Erst kurz vor dem echten Upload: das genaue Webroot-Verzeichnis von `shaye.de`, ob dein Tarif **SFTP** anbietet, die bisherige `.htaccess` (als Backup) und wo bestehende Tools (`Listing Desk`, `Job-Profil`, `Musik-Scanner`) liegen. Bitte **keine** Passwörter in Chats schicken.

### 13. Sind weitere Domains oder Subdomains bereits jetzt erforderlich?
**Nein.** Für den Start reicht `https://shaye.de/`. Weitere Domains (`n05a.de`, `timvontrostorff.de`, Subdomains) kannst du später in Ruhe zuordnen.

### 14. Wie wird SHAYE für Google Search vorbereitet?
Individuelle Seitentitel, Beschreibungen, saubere Canonical-Links, Open-Graph-Tags, wahrheitsgemäßes JSON-LD (`WebSite`, `Person`, `CreativeWork`, `Article`, `SoftwareApplication`, `BreadcrumbList`), XML-Sitemap (`/sitemap.xml`) und differenzierte `robots.txt` (im Produktionsprofil mit `indexing: true`).

### 15. Welche Maßnahmen zur KI-Auffindbarkeit sind tatsächlich sinnvoll?
Sauberes statisches HTML, klare Struktur und `OAI-SearchBot: Allow: /` (damit ChatGPT Search deine Seite verlinken kann), getrennt von Trainings-Crawlern (`GPTBot`, `Google-Extended`, `CCBot` auf `Disallow: /`). Eine `llms.txt` ist laut offizieller Google-Dokumentation **nicht nötig** und wurde bewusst weggelassen.

### 16. Wie wird unnötiger KI-generierter Massencontent vermieden?
Google straft nicht ab, dass KI beim Programmieren geholfen hat, sondern massenhafte wertlose KI-Textseiten (*Scaled Content Abuse*). SHAYE enthält ausschließlich deine echten Projekte, Fotos, Schriften und persönlichen Arbeiten — keine künstlichen SEO-Seiten.

### 17. Wie kann der Eigentümer später weitere Projekte ergänzen?
Über das bestehende Inhaltsmodell (`content/` + `.local/catalog.json` via `scripts/import.py` oder lokal über **SHAYE Studio**). Ein neues Projekt bekommt eine eigene Case-Study-Seite mit individuellem Farbton/Modulen und kann direkt in `site.curatedCases` oder `site.heroSlides` aufgenommen werden — ohne das Designsystem umzubauen.

---

### Kurzer Status zu offenen Alt-URLs (aus dem V0.9.4-Register)
Die 263 historischen URL-Positionen aus `URL-Register.csv` bleiben unverändert erhalten. Die **73 möglichen Entfernungen** und **7 fehlenden Ziele** werden erst vor dem echten Livegang entschieden — es gibt **keine** eigenmächtige Löschung (410) und **keine** pauschale Weiterleitung auf die Startseite.

### Hinweis zum Browser-Dark-Mode-Konflikt (Abschnitt 32)
In RC1 setzt die Website `<meta name="color-scheme" content="dark light">` und schaltet bei manueller Wahl aktiv auf `only light` bzw. `only dark` um. So erkennen Chrome und Safari deine explizite Website-Auswahl und wenden kein automatisches Darkening mehr an. *Grenze:* Drittanbieter-Browsererweiterungen (z. B. Dark Reader) oder erzwungene Betriebssystem-Kontrastmodi lassen sich per Website nicht abschalten.
