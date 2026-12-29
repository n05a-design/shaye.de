# Architektur und Designsystem

## ADR-Entwurf: static first
Astro ist der bevorzugte Kandidat: statische HTML-Ausgabe, Komponenten, Content Collections, optionale isolierte Interaktivität. Kein dauerhafter Node-Server für statischen Build; Hosting und benötigte Weiterleitungen lokal qualifizieren. Eleventy ist eine schlanke Alternative, PHP-Templates eine Alternative bei notwendigem serverseitigem Betrieb. Next/SvelteKit nur bei nachweisbarem dynamischem Bedarf. Keine Framework-Entscheidung allein aus Hype. Abhängigkeiten nach aktueller offizieller Dokumentation und Lockfile pinnen; nicht blind Versionsnummern aus früheren Chats übernehmen.

## Ziel-Ordner (im geprüften, separaten Portfolio-Repo)
```
AGENTS.md
README.md
LICENSE (nur freigegebener Stand)
LICENSING.md
THIRD_PARTY_NOTICES.md
src/components/{navigation,cards,media,type,interaction}/
src/layouts/
src/pages/
src/content/{work,journal,type,photography,projects,lab}/
src/styles/{tokens,base,typography,themes,layout,motion}.css
src/assets/                 # freigegebene Build-Assets
public/                     # nur freigegebene öffentliche Dateien
scripts/                    # Build-/Validierungswerkzeuge
tests/
docs/adr/
dist/                       # generierter Output; nicht manuell bearbeiten
```
Bestand, Backups, private Fotos, Originalfonts, Tools und Arbeitsvorbereitung außerhalb des öffentlichen Repositorys. Keine Symlinks aus public in private Verzeichnisse.

## Visuelles System (Bestandswerte als Ausgangspunkt)
- Dark: Hintergrund #121212, Surface #323237, Text #e0e0e0, Akzent #fedb43, sekundär #4e7b96, neutral #808080, grün #8ac070. Light: Hintergrund #e0e0e0, Surface #f9f9f9, Text/Akzent #2c2c2e, sekundär #407db3. Kontrast einzeln testen; nicht alle Kombinationen sind automatisch AA.
- Rift und eigene Schriftachsen erhalten, mit überprüfter Font Registry und lesbarer Fallback-Schrift. Semantische Tokens, typografische Skala mit rem/clamp, Spacing-Skala, Radien, Fokus, Motion und z-index. Variable Achsen anhand tatsächlicher Font-Metadaten prüfen.
- Art Direction: editorial/typografisch, großformatige Medien, kontrollierte Akzente, flexible asymmetrische Raster. Vermeide generische SaaS-Dashboard-Ästhetik, übermäßige Karten-Rundungen, dekorative Animation ohne Nutzen.
- Responsive ein DOM pro Inhalt. Grid/Flex, intrinsische Größen, Container Queries wo sinnvoll. Breakpoints nach Inhalt; Testbreiten nicht als 13 neue CSS-Breakpoints interpretieren.
- Immersive Sections mit natürlichem Scrollen als Basis, optional scroll-snap proximity und min-block-size mit geeigneten Viewport-Units; kein globales overflow:hidden. Editorial Layout für Text und Galerien. Reduced Motion und ohne JS erreichbar.
- Komponenten: BaseLayout, Header/Nav/Sidebar, Footer, SkipLink, ThemeSwitch, SectionHero, ProjectCard, WorkGrid, EditorialBlock, ResponsiveImage, Gallery/Lightbox, FontSpecimen/Tester, RelatedContent, DownloadLink, ExternalEmbed, Status/404. Ein gemeinsamer Datenbestand. Echte `<a href>` für Links, `<button>` für Aktionen; Modifier-/Middleclick nicht abfangen.
- Font Tester: echte Achsen, Eingabe frei editierbar, Reset, Presets, Keyboard, keine Auslieferung privater Originaldateien.
- Galerie: responsive Bildgrößen, dimensions/ratio zur CLS-Vermeidung, Lazy Loading außerhalb Viewport, zugänglicher Dialog/Lightbox, Escape und Fokus-Rückgabe, Previous/Next, Alt-Texte, EXIF/GPS-Freigabe, keine externen Originale ungeprüft veröffentlichen.

## Technische Maßnahmen in Reihenfolge
P0: sichere Abgrenzung, Rechte/Secrets, SW-Scope, native Navigation. P1: zentrale Daten, Layout und CSS; jQuery/fullPage erst nach Abhängigkeitsmigration entfernen. P2: Galerien/Font-Tester/Project pages und Progressive Enhancement. P3: SEO, Build, Test, kontrollierter Cache-Übergang. Keine PWA-Neuimplementierung vor Kernstabilität; root SW kann geschützte App-Pfade kontrollieren. Alte Caches nur gezielt behandeln; kein Clear-Site-Data über den gesamten Origin ohne Freigabe.

## Hosting
Statischer Build in Staging; veröffentlichte Pfade mit Allowlist und expliziter Exclude-Liste. Deployment-Manifest (Datei/Hash/Ziel), keine globalen rsync --delete oder FTP-Spiegel-Löschungen im gemeinsamen Webroot. Serverkonfiguration, Redirects, MIME, HTTPS, Cache und CSP erst nach Hostingprüfung. Keine Änderung an fremden Subdomains.
