# SHAYE — Creative Direction & Digital Portfolio

**Dokument:** 00 — Projektgrundlage / Arbeitsvorbereitung  
**Version:** 1.0.0  
**Stand:** 26.12.2026  
**Status:** Strategischer Arbeitsentwurf; lokale Bestandsprüfung und Architekturfreigabe ausstehend  
**Domain:** https://shaye.de/  
**Empfohlener Ablageort:** `Arbeitsvorbereitung/00_SHAYE_Projektgrundlage.md`

> Dieses Dokument ist die zentrale Startdatei für die Modernisierung der persönlichen Website SHAYE. Es konsolidiert die bisherige Voranalyse und die ergänzten Anforderungen des Eigentümers. Es ist von jedem beteiligten lokalen KI-Agenten vor Arbeitsbeginn vollständig zu lesen. Es ersetzt nicht das vollständige lokale Audit und autorisiert weder einen öffentlichen Upload noch ein Produktionsdeployment.

## 1. Ausgangslage und Auftrag

SHAYE ist eine historisch gewachsene, eigenständig entwickelte Portfolio-Website aus HTML, CSS und JavaScript. Der Bestand umfasst individuelle Fullscreen-Layouts, responsive Sonderlösungen, variable Schriften, Navigationen, Galerien, interaktive Komponenten, Blogbeiträge, Projekte und verschiedene Subdomains. Viele Unterseiten besitzen eigene HTML-, CSS-, JavaScript- und Mediendateien. Neue Inhalte und technische Korrekturen müssen dadurch mehrfach gepflegt werden; Teile funktionieren nach Aussage des Eigentümers nicht mehr zuverlässig.

Das Ziel ist keine bloße Reparatur, keine generische KI-Neugestaltung und kein ersatzloser Austausch der individuellen Gestaltung. Ziel ist eine technisch moderne, modular aufgebaute, langfristig wartbare und gestalterisch eigenständige Plattform für künftige Bewerbungen als Creative Director. Die Inhalte sollen um aktuelle Arbeiten, persönliche GitHub-Projekte, kreative Technologie und Fotografie erweitert werden.

### Verbindliche Eigentümervorgaben

- Bestehende eigene gestalterische Arbeit und wesentliche Inhalte erhalten; neue Komponenten und bisher nicht veröffentlichte Projekte berücksichtigen.
- Website für zukünftige Bewerbungen als Creative Director ausrichten.
- Persönliche GitHub-Projekte präsentieren und, sofern zur Veröffentlichung freigegeben, anbieten beziehungsweise zum Download verlinken.
- Fotografien in einem eigenständigen, hochwertig präsentierten Galerie-System zeigen.
- Übergeordnete Kategorien und Unterseiten klar strukturieren; Ausgangsvorschlag: Startseite, Blog, N05A Font-Foundry, Fotografie, Persönliche Projekte.
- Die bestehenden Anwendungen **Listing Desk (`listing-tool`), Job-Profil (`job-profil`) und Musik-Scanner (`musik-scanner`) werden nicht bearbeitet.** Keine Migration, kein Refactoring, keine Abhängigkeitsupdates, keine Änderungen an Daten, Konfiguration, Zugriffsschutz oder Deployment dieser Anwendungen im Rahmen dieses Auftrags.
- Versionsverwaltung und geräteübergreifendes Arbeiten mit GitHub vorbereiten. Eine öffentliche Veröffentlichung ist grundsätzlich erwünscht beziehungsweise wird erwogen, setzt aber ein erfolgreiches Veröffentlichungs- und Rechteaudit voraus.

### Empfohlene, noch nicht verbindlich entschiedene Punkte

Astro als Static-Site-Generator, natives CSS, modulare TypeScript-/JavaScript-Logik, statische Auslieferung beim bisherigen Hosting, ein getrenntes Portfolio-Repository, optional englische Inhalte, ein Lab-Bereich und ein komponentenbasiertes Content-System. Der Agent soll diese Empfehlungen anhand des Gesamtbestands validieren. Keine dieser Empfehlungen ist als bereits freigegebener Technologiewechsel oder als Hostingwechsel zu verstehen.

## 2. Evidenz und bisheriger Analysebestand

Die bisherige Chat-Ausarbeitung stützte sich auf online abrufbare Seiteninhalte, die bereitgestellte Finder-Ansicht und elf technische Beispieldateien: `index.html`, `stylesheet.css`, `fonts.css`, `fullpage.js`, `jquery-3.6.0.js`, `cursor.js`, `f-ly.js`, `sw.js`, `manifest.webmanifest`, `robots.txt`, `sitemap.xml`.

Der Finder-Screenshot zeigt 65 Ordner auf der obersten sichtbaren Ebene des HTML-Verzeichnisses; er ist kein vollständiges rekursives Inventar. Die XML-Sitemap enthält 33 Einträge einschließlich eines PDF-Downloads, mit Datumsangaben vom 22.08.2022. Die robots.txt benennt mehrere einzelne Crawler und verweist auf HTTP- und HTTPS-Sitemap-Adressen unter www.shaye.de. Eine allgemeine Wildcard-Gruppe fehlt in dieser Probe. Robots-Regeln sind keine Zugangskontrolle.

Die vorherige Analyse benannte außerdem die folgenden Befunde und Messwerte. Diese sind **Audit-Hypothesen beziehungsweise berichtete Stichprobenwerte**, keine erneut unabhängig erhobenen Messwerte dieses Dokuments. Der lokale Agent muss sie reproduzieren, korrigieren und den tatsächlichen Geltungsbereich feststellen:

| Bereich | Bisheriger Befund / Prüfauftrag |
|---|---|
| HTML | Startseite mit sechs Fullscreen-Abschnitten; mehrfach angelegte Projektkarten für verschiedene Viewports; berichtete Zählwerte: 295 Links, 353 DIVs, 59 H2, 57 Bilder, 32 unterschiedliche Bildquellen. |
| CSS | Stark viewportabhängiges Layout; ca. 89.000 Zeichen, 13 Media Queries, 103 absolute Positionierungen, 31 `!important`, 636 vh- und 252 vw-Vorkommen laut Voranalyse. Definitions- und Zählmethoden erneut dokumentieren. |
| Typografie | Eigene Rift-, Rift-Animation-, Symbol- und Menü-Schriften; doppelte Font-/Token-Definitionen in zwei CSS-Dateien; abweichende Dateinamen der Animationsschrift. Tatsächliche Fontachsen, Dateiformate und Rechte prüfen. |
| Fullscreen | fullPage.js 3.1.2 laut Voranalyse; `responsiveWidth: 0`, globale Overflow-Sperren und starre Viewport-Höhen. Lade-/Initialisierungsreihenfolge und Lizenz prüfen. |
| Navigation | Sprungmarken und native IDs, Event-Handler, Browser-Historie, echte Links und Tastaturbedienung prüfen; Fullpage-Anker können von der Laufzeit gesetzt werden. |
| JavaScript | jQuery 3.6.0; Inline-Skripte, mehrfach implementierte Funktionen, Abhängigkeit von DOM-IDs; modulare Ablösung prüfen. |
| Cursor | Voranalyse berichtet Syntaxfehler in `cursor.js` und fehlende lokale Variablendefinitionen; Nutzung auf anderen Seiten und Inline-Variante prüfen. |
| Zufallslink | Voranalyse berichtet 28 Einträge und `Math.round(Math.random() * 28)` mit möglichem Index 28; reproduzieren und gegebenenfalls durch Auswahl aus zentralem Datenbestand ersetzen. |
| PWA | Workbox 6.3.0 laut Voranalyse; Service-Worker-Registrierung, direkte Script-Einbindung, Cache-Aktualität, Offline-Strategie, Manifest und Scope prüfen. |
| SEO | Sitemap nicht aktuell zum Gesamtbestand; Canonical-URLs, Weiterleitungen, Titel, Beschreibungen, Social-Metadaten und URL-Konsistenz prüfen. |
| Accessibility | In CSS sichtbare globale `overflow: hidden`-/`user-select: none`-Regeln, fehlende oder eingeschränkte Fokusdarstellung, starre Höhen; semantisches HTML, Zoom, Tastatur, Reduced Motion prüfen. |
| Sicherheit | CSP, externe Einbettungen, statische Nonces, öffentlich erreichbare Entwicklungsdateien und getrennte App-Bereiche prüfen. Keine Sicherheitsfreigabe ohne Audit. |

Die öffentlich extrahierte Startseite nennt unter anderem Jennifer Subke, Oase, Walk On, State of the Unknown, Digitale Skulptur, Shaye Design, Rift, Opaque, Frontend, Ulmer Fraktur, Tierfotografie, Architektur, Landschaft, Streetart, Portrait, Frontend Magazin, Alarmstufe Brot, Kinderbuch, Poster und Prints. Blog-Inhalte umfassen Branding, Balance, Design Thinking, Farbenlehre, Hierarchie, Marketing und Styleguide. Dies ist ein Startinventar, keine endgültige Veröffentlichungsliste.

**Prüfgrenzen:** Es liegt noch kein vollständiges rekursives Dateiinventar, kein belastbarer Live-Browser-Test aller Seiten, keine vollständige HTTP-Status-Matrix, kein Rechteaudit und keine bestätigte Hosting-/DNS-Konfiguration vor. Online-Abrufprobleme sind nicht automatisch HTTP-404-Befunde. Die vorige Ausarbeitung ist als Ausgangshypothese zu verwenden, nicht als Ersatz für reproduzierbare Evidenz.

## 3. Strategische Positionierung

SHAYE soll eine persönliche Plattform sein, die Creative Direction, Design, Typografie, Fotografie und Creative Technology verbindet. Die Positionierung ist aspirativ: Die Website darf keine nicht ausgeübten Berufsrollen, erfundenen Führungsaufgaben, Kunden, Projekterfolge oder Kennzahlen behaupten.

Die primäre Zielgruppe sind Recruiting-Verantwortliche, Creative Leads, Design Directors, Agenturen, Unternehmen und potenzielle Kooperationspartner. Sekundäre Zielgruppen sind Designinteressierte, Fotografiefans, Nutzer eigener Software und Schriftinteressierte.

### Kommunikationsziele

1. Innerhalb weniger Sekunden erklären, wer hinter SHAYE steht, welche Kompetenzen vorliegen und welche Zusammenarbeit gesucht wird.
2. Die stärksten Arbeiten kuratieren, statt jedes historische Projekt gleich prominent zu präsentieren.
3. Konzeption, Strategie, visuelle Systeme, technische Realisierung und tatsächlichen eigenen Beitrag sichtbar machen.
4. Einen schnellen Bewerbungszugang ermöglichen: Selected Work, Profil, Lebenslauf (wenn freigegeben), Kontakt.
5. Vertiefende Erkundung zulassen: Blog, Fotografie, Type Foundry, Software und Lab.
6. Die eigene visuelle Handschrift bewahren; Animation und Technik unterstützen die Inhalte, nicht umgekehrt.

## 4. Informationsarchitektur — Zielvorschlag

Die folgenden Bereiche sind fachliche Kategorien; die konkreten Slugs sind Vorschläge. Bestehende URLs sind vorrangig zu erhalten oder über getestete Redirects zu überführen.

| Bereich | Beispielroute | Funktion / Unterbereiche |
|---|---|---|
| Startseite | `/` | Positionierung, kuratierte Case Studies, aktuelle Projekte, Einstieg in alle Disziplinen, Kontakt-CTA |
| Selected Work | `/work/` | Creative Direction, Branding, Kampagnen, UX/UI, Webdesign, Editorial, ausgewählte berufliche und persönliche Case Studies |
| Blog / Journal | `/blog/` | Design, Strategie, Technologie, Typografie, Methoden, persönliche Fachbeiträge |
| N05A Type Foundry | `/type/` | Schriftfamilien, variable Fonts, interaktive Specimens, Glyphen, Downloads, Lizenzinformationen |
| Fotografie | `/photography/` | Kuratierte Serien, Architektur, Landschaft, Portrait, Streetart, Tierfotografie, weitere Themen nach Inventar |
| Persönliche Projekte | `/projects/` | GitHub-Projekte, Software, digitale Werkzeuge, kreative Technologien, Releases, Dokumentation |
| Lab | `/lab/` | Experimente, digitale Skulptur, Prototypen, interaktive Typografie, ältere explorative Arbeiten |
| Über mich / Karriere | `/about/` | Profil, Kompetenzen, Methoden, Werdegang, freigegebene Referenzen, Lebenslauf, Kontakt |
| Kontakt | `/contact/` | Bewerbungs- und Kooperationsanfragen, professionelle Kanäle |
| Ergänzende Seiten | nach Audit | Suche, Filter, Store/Downloads, Impressum, Datenschutz, Lizenz, 404, Sitemap |

Nicht alle Kategorien müssen als gleichrangige Hauptmenüpunkte erscheinen. Für den ersten Release wird eine reduzierte Hauptnavigation aus Work, Projekte, Fotografie, N05A, Journal und About empfohlen; Startseite über Logo, Kontakt prominent als CTA, Lab und Rechtsseiten über sekundäre Navigation. Menüreihenfolge und Benennungen nach Content-Audit qualifizieren. Ein DE/EN-Konzept vorbereiten; Übersetzungen nur aus freigegebenem Inhalt, kein automatisches Veröffentlichen erfundener Texte. Eine englische Version ist eine optionale spätere Ausbaustufe.

### Case Studies als primärer Bewerbungsbestand

Ein gemeinsames, optional erweiterbares Inhaltsmodell: Executive Summary, Challenge, Research & Strategy, Creative Direction, Design System, Execution, Outcome, Role & Responsibilities. Weitere Felder: Zeitraum, Projekttyp, Disziplinen, Status, reale Mitwirkende, Medien, Veröffentlichungserlaubnis, Cover, Alttexte, externe Links und SEO. Unbekannte Angaben als fehlend kennzeichnen, nicht ergänzen. Unveröffentlichte berufliche Arbeiten vor Freigabe auf Nutzungsrechte, Kundenschutz und interne Informationen prüfen. Eigeninitiative, Studienarbeit, Kundenauftrag und berufliche Arbeiten sauber unterscheiden.

### Fotografie

Ein datenbasiertes Galerie-System, nicht eine neue HTML-Seite pro Bild. Serien mit Titel, Beschreibung, optionalem Zeitraum und Kategorie; kuratierte Cover; flexible Grid-/Editorial-Layouts; progressive Bildauslieferung; Responsive Images mit `srcset`/`sizes`, stabilen Abmessungen, WebP/AVIF und geeigneten Fallbacks; zugängliche Lightbox mit Tastatur, Escape, Fokus-Rückgabe, Vor/Zurück und Touch-Bedienung. Originale, RAW-Dateien und hochauflösende Master außerhalb des öffentlichen Repositorys und Webroots halten. Für veröffentlichte Bilder Exportqualität, Bildrechte, Einwilligungen und EXIF/GPS-Metadaten kontrollieren. Keine künstliche Veränderung der Originalfotografie ohne Auftrag.

### N05A Type Foundry

Die Typografie ist identitätsstiftend. Schriftfamilien, Schnitte, variable Achsen, tatsächliche Font-Metadaten, Glyphen, Specimens und Lizenzinformationen zentral erfassen. Interaktiver Font Tester mit Live-Text, Größe und verfügbaren Achsen; statischer Fallback und reduzierte Bewegung. Kommerzielle Fonts, vollständige Desktop-Fontdateien, Quellformate und lizenzierte Assets nicht automatisch im öffentlichen Git-Repository ablegen. Öffentlich vorgesehene Webfont-Subsets nach Lizenz und technischer Notwendigkeit getrennt behandeln. Keine eigenen Schriftachsen oder Lizenzen erfinden.

### Persönliche Projekte und GitHub

Pro Projekt eine kuratierte Detailseite mit Zweck, Problemstellung, eigener Rolle, Funktionsumfang, Stack, Status, Screenshots/Demo, Repository-Link, Release-Link, Lizenz, Plattform und Dokumentation. Ein einheitliches Projektregister statt mehrfach gepflegter Hardcode-Listen. GitHub-Metadaten können optional beim Build über offizielle APIs bezogen und gecacht werden; redaktionelle Angaben bleiben maßgeblich. Keine Frontend-API-Keys. Offline-Build beziehungsweise dokumentierter Fallback bei API-Fehlern. Nicht jedes Repository muss öffentlich gezeigt werden. Projekte mit kommerziellen Einschränkungen oder privaten Daten nur nach Freigabe aufnehmen. Downloads vorzugsweise über überprüfte GitHub Releases oder bewusst veröffentlichte Dateien, nicht über beliebige interne Build-Archive.

### Unveränderte Tools

Listing Desk, Job-Profil und Musik-Scanner bleiben eigenständige, geschützte Teilprojekte. Sie dürfen nach Freigabe als Projekte im Portfolio beschrieben und verlinkt werden, aber nicht technisch verändert werden. Die Aufnahme in ein öffentliches Portfolio bedeutet weder Freigabe des Quellcodes noch der App-Daten. Erreichbarkeit, Scope-Konflikte und Deployment-Grenzen dürfen lesend geprüft werden, ohne Zugriffsschutz zu umgehen. Bei Konflikten mit dem gemeinsamen Root-Service-Worker oder Serverregeln: dokumentieren, isolierte Lösung für das Portfolio entwerfen, keine App-Modifikation ohne gesonderten Auftrag.

## 5. Designsystem — SHAYE UI (Arbeitstitel)

Vor einem Redesign: vorhandene visuelle Sprache anhand der vollständigen Seiten, Screenshots, Fonts, CSS und Interaktionen inventarisieren. Identitätsstiftende Gestaltung von historisch bedingten Workarounds trennen. Auszug aus bestehenden CSS-Farbwerten: Dark `#121212` Hintergrund, `#323237` Oberfläche, `#e0e0e0` Text, `#fedb43` Akzent, `#4e7b96` Sekundär, `#808080` Neutral, `#8ac070` Grün; Light `#e0e0e0` Hintergrund, `#f9f9f9` Oberfläche, `#2c2c2e` Text/Akzent, `#407db3` Sekundär. Kontrast und Semantik prüfen, nicht jeden historischen Wert unkritisch übernehmen.

Zentralisierte Foundations: semantische Farb-Tokens, Fonts, Typografieskalen, Layout-Raster, Abstände, Radien, Linien, Schatten, Z-Index, Motion und responsive Regeln. Komponenten: Header/Sidebar, Navigation, Breadcrumbs, Section Navigation, Footer, ProjectCard, ArticleCard, PhotoCard, TypefaceCard, GitHubProjectCard, MediaGallery, ResponsiveImage, Video/Embed, Lightbox, FontTester, Carousel, ThemeSwitch, Filter, Kontakt-CTA, Status-/Fehlerzustände. Layouts: Home, Case Study, Editorial, Galerie, Typeface, Softwareprojekt, Standardseite. Varianten statt Duplikate.

Fullscreen-Inszenierungen bleiben als gestalterisches Mittel erhalten. Natürlicher Dokumentfluss ist Standard; optional CSS Scroll Snap (`proximity` prüfen), `min-height` statt erzwungener Höhe, `svh`/`dvh` bewusst einsetzen, IntersectionObserver und gezielte Animationen. Inhalt muss ohne JS, bei Zoom und bei kleinen Höhen erreichbar bleiben. Kein erzwungener Scroll-Hijack für die gesamte Website. Custom Cursor optional auf geeigneten Geräten; keine Beeinträchtigung der nativen Bedienung. Fokus, Tastatur, Reduced Motion, Touch und echte Links von Anfang an berücksichtigen.

## 6. Technisches Zielbild

**Bevorzugte Architektur (zu qualifizieren):** Astro als statischer Generator mit Content Collections, Markdown/MDX für redaktionelle Inhalte, JSON/YAML für strukturierte Datensätze, natives CSS mit Design Tokens und Cascade Layers, TypeScript und ES-Module für gezielte Interaktionen. Grid, Flexbox, `clamp()`, Container Queries und wenige inhaltsbezogene Breakpoints. Kein pauschales React-/SPA-Framework und keine obligatorische Datenbank, solange kein belastbarer Bedarf besteht. Alternative Eleventy oder serverseitige PHP-Templates bei abweichenden Hosting-/Content-Anforderungen prüfen. Die bestehende Infrastruktur darf nicht ohne Entscheidung geändert werden.

```text
SHAYE-Portfolio/                  # separates, geprüftes Entwicklungsrepository
├── Arbeitsvorbereitung/         # intern; öffentliche Freigabe je Dokument prüfen
├── src/
│   ├── components/
│   │   ├── navigation/
│   │   ├── cards/
│   │   ├── media/
│   │   ├── typography/
│   │   └── interactive/
│   ├── layouts/
│   ├── pages/
│   ├── content/                 # Projects, Articles, Photos, Typefaces, Software
│   ├── styles/                  # Tokens, Base, Themes, Typography, Motion
│   ├── scripts/
│   └── assets/                 # freigegebene, build-relevante Medien
├── public/                     # nur bewusst öffentliche statische Dateien
├── config/
├── docs/                       # Architektur, Content-Pflege, Deployment
├── tests/
├── migration/                  # bereinigte URL- und Migrationsdaten
├── .github/workflows/
├── .gitignore
├── README.md
├── package.json
├── Lockdatei
└── dist/                       # generierter Output; nicht manuell bearbeiten
```

Private Sicherungen, vollständiger Original-Webroot, Rohmedien und produktive Tool-Verzeichnisse liegen außerhalb dieses Repositorys. Arbeitsvorbereitung und Migrationsdaten dürfen nur in die öffentliche Git-Historie, wenn deren Inhalt ebenfalls freigegeben ist; andernfalls separat privat halten. Keine Entwicklung direkt in einem synchronisierten Produktionswebroot. Content-Schemas validieren, Routendaten als Single Source of Truth für Sitemap, Navigation und Empfehlungen nutzen. Metadaten/OG-Bilder und Breadcrumbs aus den Daten ableiten. Unabhängige Seitentemplates mit flexiblen Inhaltsblöcken, keine Mehrfach-DOM-Strukturen für Mobil/Tablet/Desktop.

## 7. GitHub- und Veröffentlichungsstrategie

**Empfehlung:** Neues, zunächst privates Repository `shaye-portfolio` (Name als Vorschlag). Nach dokumentiertem Audit und ausdrücklicher Freigabe öffentlich machen. Öffentliches Repository ist möglich, aber für Arbeiten an mehreren Computern nicht erforderlich; private Repositories funktionieren dafür ebenfalls. Bestehendes Hosting zunächst beibehalten. GitHub als Versionsverwaltung und CI, nicht automatisch als Webhost.

### Vor dem ersten Push

- Vollständige lokale Sicherung außerhalb des Git-Verzeichnisses; Hash-/Wiederherstellungsprüfung. Ein neues, bereinigtes Repository aus freigegebenen Dateien statt ungeprüftem `git add .` im alten Webroot.
- Versteckte Dateien, Archive, alte Backups, `.env`, `.htaccess`, Server-/FTP-Zugangsdaten, API-Keys, private Schlüssel, SQL-/DB-Dateien, Protokolle, Nutzer-/Bewerbungsdaten, Kundendaten, interne Dokumente und Medienrechte prüfen. Keine Geheimnisse im Frontend oder in der Historie. Auch Inhalte ohne Geschäftsgeheimnisse können personenbezogene Daten oder fremde Rechte betreffen.
- Geschützte Apps und alle privaten/ungeprüften Dateien aus der Importliste ausschließen. `.gitignore` ist nur eine zusätzliche Schutzschicht; bereits getrackte Dateien werden dadurch nicht aus der Historie entfernt.
- Secret-Scanning (z. B. Gitleaks) für Arbeitsbaum und vorhandene Git-Historie, Prüfung getrackter Dateien, Asset-/Lizenzregister, gegebenenfalls Metadatenbereinigung. Ergebnisse ohne Geheimniswerte protokollieren.
- Bei aufgedeckten Zugangsdaten: nicht pushen; betroffene Secrets rotieren und gegebenenfalls Historie bereinigen. Ein späteres Löschen macht bereits veröffentlichte Kopien nicht rückgängig.
- Vollständige Quell-/Desktop-Fonts, RAW-Bilder, hochauflösende Master, nicht freigegebene Kundenarbeiten und fremdlizenzierte Bibliotheken gesondert beurteilen. Auch die Lizenz von fullPage.js und sonstigen Abhängigkeiten prüfen.
- Lizenzentscheidung bewusst treffen. Öffentlich sichtbar ist nicht gleich Open Source. Ohne eigene Open-Source-Lizenz gelten grundsätzlich die Urheberrechte fort; GitHub-Nutzungsbedingungen erlauben jedoch insbesondere das Ansehen und Forken öffentlicher Repositories. Eine eigene Code-Lizenz und getrennte Asset-/Content-Lizenzen sind nur nach Freigabe und Kompatibilitätsprüfung einzuführen. Keine pauschale MIT-Lizenz über alle Schriften, Fotografien und Kundenarbeiten legen.

### Arbeitsablauf auf mehreren PCs

Ein Repository pro eigenständigem Teilprojekt; Portfolio separat. `main` für geprüfte Stände, kurzlebige `feature/...`-Branches, optional `develop`/`entwicklung` falls tatsächlich benötigt. Pull Requests und automatisierte Checks auch bei Einzelarbeit. Keine direkten Änderungen an produktiven Dateien als Ersatz für Git. Versions-/Runtime-Pinning und Lockdatei für reproduzierbare Builds. Je Gerät einmal klonen, Node-Version und Abhängigkeiten entsprechend README einrichten; vor Arbeitsbeginn aktualisieren, nach Abschluss committen und pushen. Uncommittete Änderungen sind nicht automatisch auf anderen Geräten verfügbar. Keine parallelen unkoordinierten Änderungen am selben Branch. Branch-Schutz/Rulesets und Actions-Verfügbarkeit abhängig vom GitHub-Tarif prüfen. Tags/Releases für freigegebene Stände.

Beispiel nach der Repository-Erstellung und dem sicheren ersten Import (Platzhalter ersetzen, keine Zugangsdaten in URLs):

```bash
git clone https://github.com/<account>/shaye-portfolio.git
cd shaye-portfolio
git switch main
git pull --ff-only
git switch -c feature/portfolio-architecture
# Entwicklung und Tests gemäß README
git status
git diff
git add <gepruefte-dateien>
git diff --cached
git commit -m "Establish portfolio architecture"
git push -u origin feature/portfolio-architecture
```

### Hosting und Deployment

Die Website kann mit statischem Astro-Build per FTP/SFTP auf den vorhandenen Webspace ausgeliefert werden. SFTP/FTPS bevorzugen, sofern verfügbar. Das Portfolio-Deployment muss eine explizite Datei-/Pfad-Allowlist und Ausschlussregeln für produktive Tools haben. Niemals den gesamten bisherigen Webroot durch `dist/` ersetzen oder pauschale Remote-Lösch-/Sync-Operationen anwenden. Erst Vorschau/Staging, geprüfte URL-Matrix, Release-Backup und Rollback; produktiver Upload nur nach expliziter Freigabe. DNS, SSL, Mail und Subdomains unverändert lassen, bis ihr tatsächlicher Aufbau bekannt ist. GitHub Actions optional für Build, Tests und später freigegebene Deployments; Secrets ausschließlich geschützt verwalten.

GitHub Pages kann ein rein statisches Portfolio inklusive eigener Domain hosten, ist aber keine PHP-Laufzeit und nicht der pauschale Ersatz für bestehende Tools oder einen kommerziell ausgerichteten Store. GitHub Pages hat Nutzungsbeschränkungen, insbesondere für primär kommerzielle Transaktionen und SaaS. Ein möglicher Wechsel ist gesondert zu prüfen; bis dahin keine DNS-Änderung. Große Fotografiebestände nicht ungeprüft in Git aufnehmen; optimierte öffentliche Exporte, externe Medienablage oder geeignete LFS-/Hosting-Strategie nach tatsächlicher Dateigröße und Kosten.

## 8. Arbeitsplan und Abnahme-Gates

| Phase | Aufgabe | Ergebnis / Gate |
|---|---|---|
| 00 | Bestand sichern, Scope und geschützte Anwendungen definieren | Prüffähiges Backup, Root-Verzeichnis, keine Produktionsänderungen |
| 01 | Rekursives Audit aller relevanten Bereiche | Dateikatalog, Hashes, Abhängigkeitsgraph, URL-/Medieninventar, Lizenz-/Rechteübersicht, Blocker |
| 02 | Online-/Lokaldifferenz und visuelles Audit | Live-/lokale Screenshots, Browserfehler, Redirects, Unterschiede und reproduzierbare Referenzstände |
| 03 | GitHub-Qualifikation und Architekturentscheidung | Bereinigter Importplan, Secret-/Rechteprüfung, Architekturentscheidungsprotokoll (ADR), Freigabepunkte |
| 04 | Designsystem und Content-Modelle | Tokens, Komponenten-Katalog, Designreferenzen, Schemas, Navigationsentwurf |
| 05 | Repräsentativer vertikaler Prototyp | Home + Case Study + Galerie + Typeface + GitHub-Projekt; lokale Tests und visuelle Beurteilung vor Massenmigration |
| 06 | Bestandsmigration und neue Inhalte | Routenzuordnung, Content-/Medienmigration, dokumentierte Inhaltslücken und Veröffentlichungsfreigaben |
| 07 | Interaktionen und Integrationen | Navigation, Scroll, Themes, Font Tester, Galerien, optionale GitHub-Anbindung; PWA-Entscheidung |
| 08 | Gesamtqualifikation | Browser-/Viewport-/SEO-/Accessibility-/Performance-/Sicherheitstests, keine undokumentierten Verluste |
| 09 | Release und Pflege | Staging, Deployment-Allowlist, Rollback-Test, Release-Artefakt, Pflegeanleitung, Freigabe |

### Verbindliche Qualitätsziele

- Jeder relevante Altbestand ist inventarisiert und mit Entscheidung `migrate`, `retain`, `archive`, `exclude/protected` oder `blocked` versehen. Keine stillen Löschungen. Archive nicht als öffentliches Release ausliefern.
- Kein unbeabsichtigter Eingriff in Listing Desk, Job-Profil oder Musik-Scanner. Pfad-/Hash-Vergleich der geschützten Bereiche vor und nach Arbeiten, soweit zugänglich; Änderungen außerhalb des Portfolio-Scopes sind Release-Blocker.
- Alle veröffentlichten Inhalte haben nachvollziehbare Herkunft und Rechte-/Freigabestatus. Keine erfundenen Referenzen, Leistungen, Metriken oder KI-ergänzten Fakten.
- Alte öffentliche URLs erhalten oder über getestete Redirect-Matrix zuordnen; keine unerwarteten 404s oder Redirect-Schleifen. Subdomain- und Hosting-Spezifika beachten.
- Keine bekannten defekten internen Links und keine unbehandelten JS-Laufzeitfehler in vereinbarten Tests. Rechtsklick, Modifier-Klick, direkte URL, Browser-Historie und Tastatur funktionieren.
- Ein responsives Markup pro Komponente, keine inhaltsgleichen Viewport-Duplikate. Test ab 320 px bis 4K mit unterschiedlichen Höhen, Seitenverhältnissen, Orientierung und Zoom. Chromium, Firefox, WebKit; echte Safari-/Mobiltests ergänzen, nicht mit WebKit gleichsetzen.
- WCAG 2.2 AA als Ziel, automatisierte axe-Prüfung plus manuelle Tastatur-, Fokus-, Kontrast-, Zoom- und Screenreader-Stichproben; automatisierte Checks allein belegen keine Konformität.
- Performance-Ziele unter dokumentierten Testbedingungen: Lighthouse Performance ≥ 90 für repräsentative Seiten als Zielwert, LCP ≤ 2,5 s, CLS ≤ 0,1, INP ≤ 200 ms. INP-Felddaten erst bei ausreichender realer Nutzung bewertbar; Lab-Messungen nicht als echte Felddaten ausgeben. Medien-/JS-Budgets nach Baseline festlegen.
- Sicherheits-/Lizenzprüfung vor GitHub-Freigabe; keine Secrets, keine privaten Dateien, keine unfreigegebenen Fonts/Fotos im öffentlichen Baum oder Verlauf. Abhängigkeiten und CSP prüfen, nicht blind aktualisieren.
- Reproduzierbarer Build mit Lockdatei und dokumentierter Runtime; Tests mit CI und lokal identisch soweit möglich; Release-Artefakt und Rollback verifiziert. Service-Worker-Migration darf App-Caches nicht pauschal löschen.

## 9. Verbindlicher Startauftrag für den lokalen KI-Agenten

> Lies diese Startdatei vollständig sowie alle weiteren tatsächlich vorhandenen Unterlagen in `Arbeitsvorbereitung/`. Ermittle die aktuelle Projektwurzel und den gesamten relevanten lokalen Bestand. Arbeite als Senior Frontend/Software Architect, Design-System- und Content-Architekt mit Schwerpunkt Creative Direction, Accessibility, SEO, Security und QA. Berücksichtige alle Anforderungen dieses Dokuments; unterscheide bestätigte Nutzeranforderungen, bisher berichtete Befunde, deine reproduzierten Befunde und Empfehlungen. Ergänze fehlende Fakten nicht durch Vermutungen.
>
> Beginne mit Phase 00–03: Bestandssicherung, vollständiges lesendes Audit, Online-/Lokalabgleich, Komponenten- und Content-Inventar, Rechte-/Secret-Prüfung und GitHub-Importkonzept. Prüfe jede relevante Unterseite und jede Datei anhand ihrer tatsächlichen Referenzen, nicht allein anhand ihres Namens. Erfasse auch neue unveröffentlichte Komponenten und persönliche Projekte. Geschützte Tools Listing Desk, Job-Profil und Musik-Scanner bleiben unverändert; ihre geschützten Verzeichnisse nicht in das Portfolio-Repository übernehmen. Keine Zugangsdaten ausgeben, keine produktiven Änderungen und keine öffentliche Veröffentlichung.
>
> Dokumentiere Ergebnisse in einem separaten, nicht öffentlich bereitgestellten Arbeitsbereich. Erstelle einen konkreten Architekturvorschlag mit Alternativen, Aufwands-/Risikoklassifizierung, URL-Migrationsmatrix, Content-Schemas, Designsystem-Inventar und einem Test-/Deployment-Konzept. Lege eine nachvollziehbare Zuordnung der Altdateien an. Verifiziere die in Abschnitt 2 aufgeführten Stichprobenwerte; korrigiere Abweichungen anhand von Evidenz. Stelle die modernisierte Website nicht als generisches Standardportfolio dar.
>
> Arbeite nach dem Audit innerhalb eines separaten Entwicklungsverzeichnisses an einem kleinen repräsentativen Prototyp, sofern keine Schutz- oder Rechteblocker entgegenstehen. Keine Massenmigration, irreversible Löschungen, öffentliche GitHub-Freigabe, Produktionsdeployments oder DNS-Änderungen ohne die jeweils erforderliche explizite Freigabe. Für die spätere Umsetzung nutze die Roadmap und Abnahme-Gates. Melde tatsächliche Fehler, blockierte Bereiche, getroffene Annahmen und ausstehende Entscheidungen klar. Behaupte keine vollständige Abnahme, wenn Tests fehlen oder fehlschlagen.

### Erwartete erste Liefergegenstände

- `01_Bestandsaudit.md`: zusammenhängende technische, visuelle und inhaltliche Analyse inklusive Abweichungen zur Voranalyse.
- `02_Dateiinventar.json` oder CSV: Pfade, Hashes, Typ, Größe, Referenzen, Klassifizierung, Rechte- und Migrationsstatus (keine Secrets).
- `03_URL_Migrationsmatrix.csv`: alte URL, lokale Quelle, Live-Status, Ziel, Redirect, Prüfstatus.
- `04_Komponenten_Content_Inventar.md`: bestehende und neue Komponenten, Seitentypen, Datenmodelle, offene Inhalte.
- `05_Architekturentscheidung.md`: ADR, Stack, Hosting-Annahmen, Repository-Grenzen, Alternativen und Risiken.
- `06_GitHub_Importfreigabe.md`: geprüfte Allowlist, Ausschlüsse, Rechte-/Secret-Befunde, offene Freigaben; sensible Details privat halten.
- `07_Roadmap_Abnahmeplan.md`: priorisierte Arbeitspakete, Testmatrix, Gate-Status und konkrete nächste Schritte.

Dateinamen sind Vorschläge. Bestehende Projektkonventionen haben Vorrang, sofern sie die Nachvollziehbarkeit und Schutzregeln erfüllen. Kein unnötiges Dokumentationsduplikat erzeugen.

## 10. Offene Entscheidungen des Eigentümers

1. Welche aktuellen beruflichen Arbeiten und neuen Projekte dürfen für Bewerbungen öffentlich präsentiert werden?
2. Welche persönlichen GitHub-Repositories und Releases sollen in die kuratierte Auswahl aufgenommen werden?
3. Welche Foto-Serien, Bildrechte und Auflösungen sind freigegeben?
4. Welche Schriftprodukte sind frei zugänglich, welche lediglich als Web-Demo und welche kommerziell lizenziert?
5. Welche Sprache(n), Profilangaben, Lebenslauf- und Kontaktinformationen sollen veröffentlicht werden?
6. Bleiben die bestehenden Subdomains, der Store und die bisherige Hostingstruktur bestehen? Was ist deren tatsächliche technische Zuordnung?
7. Soll der Repository-Quellcode lediglich öffentlich einsehbar oder ausdrücklich Open Source sein? Welche separaten Medienlizenzen gelten?
8. Welche visuelle Entwicklung ist gewünscht: weitgehende Erhaltung des Bestands oder stärkerer gestalterischer Relaunch bei erhaltener Identität?

Diese Entscheidungen blockieren nicht die lesende Inventarisierung. Sie sind jedoch vor den jeweils betroffenen Veröffentlichungs- und Designfreigaben einzuholen.

## 11. Referenzen und Provenienz

- Eigentümervorgaben und vorausgegangene SHAYE-Analyse im Chat vom 26.12.2026; elf Beispieldateien und Finder-Screenshot. Lokale Originale haben bei abweichenden technischen Befunden Vorrang.
- GitHub Docs (abgerufen 26.12.2026): [Repository-Lizenzierung](https://docs.github.com/de/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository), [Entfernen sensibler Daten](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository), [GitHub Pages Limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), [Eigene Domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/about-custom-domains-and-github-pages), [Publishing Source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).
- Technische Referenzen zur lokalen Qualifikation: [Astro Docs](https://docs.astro.build/), [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [Web Vitals](https://web.dev/articles/vitals), [MDN CSS Scroll Snap](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_scroll_snap).

---

**Leitprinzip:** Ein gemeinsamer technischer Unterbau, eine eigenständige kreative Identität, mehrere klar kuratierte Disziplinen — ohne Verlust der bisherigen Arbeit und ohne Eingriff in eigenständige Tools.
