# SHAYE.DE — Deep Repository Audit V1.2.0

Stand: 26.12.2026 | Klassifizierung: PRIVAT / Arbeitsvorbereitung | Status: A0 FAIL — keine öffentliche Release-Freigabe

## 0. Managemententscheidung und Geltungsbereich
Dieses Audit ersetzt den Befundstand V1.1.1, nicht die fachlichen Eigentümervorgaben der Arbeitsvorbereitung V1.1.0. Es ist ein abgeschlossener lesender Remote-Delta- und statischer Kandidatenbestandsaudit mit expliziten offenen lokalen Prüfungen. Keine Sicherheitszertifizierung, kein Rechtsgutachten, kein Deployment. Kein Remote-Write. Die drei eigenständigen Anwendungen Listing Desk, Job-Profil und Musik-Scanner bleiben unverändert. Store, Misa, WordPress, SSL und Hosting-Dateien sind getrennt zu behandeln. Ein Ausschluss aus dem Portfolio ist keine Löschung aus Produktion oder privater Sicherung.

## 1. Reproduzierbare Basis
Repository https://github.com/n05a-design/shaye.de; main; Public; MPL-2.0; SHA-256 anhand Objekt-IDs. Abgerufener HEAD `f4bba7f6fa3298069304dbb495245d7653d5298eadbb7ad1178a1b58e944642e` (26.12.2026 02:08:52 MEZ). Vorgänger `a6085fd2fbcb78f67c1773cbe56498b2719c0677619032ba1ae232fa3d34952a`; Initialcommit `9b5920fd3aaf97c5658739303f8c2d99293c3e3d8e9054eaa4beafae862b7990`. 3 Commits, ein Branch, keine Pull Requests, keine Actions-Runs, keine Releases, keine Rulesets laut abgerufener Liste. Branch-Metadatum protected=false, kein Homepage-Link. Tags- und Workflow-Listen nicht über den verfügbaren Connector abrufbar; keine Aussage über administrative Einstellungen oder alle historischen versteckten Referenzen. Remote-Push-Berechtigung nicht gegeben bzw. nicht genutzt.

Beide rekursiven Bäume wurden mit truncated=false abgerufen und über Pfad/Blob-ID verglichen. Eindeutigkeit bezeichnet Git-Blobs, nicht semantische Gleichheit. Volumen = Summe der Blob-Größen je Pfad, nicht Packfile oder Transfergröße. 0 widersprüchliche Größen für gleiche Blob-ID laut aktuellem Gesamtbaum. Keine NFC/case-insensitiven Pfadkollisionen im abgegrenzten Kandidatenbestand festgestellt (kein vollständiger Windows-Checkout-Test).

| Kennzahl | V1.1.1 | V1.2.0 | Delta |
|---|---:|---:|---:|
| Dateipfade | 35.704 | 22.995 | -12.709 |
| Verzeichnisse | 2.762 | 1.369 | -1.393 |
| Logische Bytes | 1.299.377.857 | 1.012.251.844 | -287.126.013 |
| Eindeutige Blobs | 8.784 | 7.631 | -1.153 |
| Eindeutige Bytes | 415.551.875 | 342.161.663 | -73.390.212 |
| Zusätzliche identische Pfade | 26.920 | 15.364 | -11.556 |
| Rechnerisch redundante Bytes | 883.825.982 | 670.090.181 | -213.735.801 |

Delta: 0 neue und 0 inhaltlich veränderte Dateien, 12.709 entfernte Pfade (35,6 % des vorherigen Bestands). Commit-Titel nennt nur SSL; tatsächliche Entfernung: Store 7.779 Pfade/155.904.817 B; Misa 4.923/131.211.829 B; SSL 3/4.313 B; Auktionshaus 2/2.527 B; WordPress 2/2.527 B. Store verbleibt mit 8.260 Pfaden/170.568.554 B. Kein Hinweis auf neue Frontend-Implementierung. Keine Änderung der Produktionswebsite aus einer Git-Löschung ableiten.

## 2. A0 — Veröffentlichungsschutz (P0, FAIL)
- Der aktuelle Stand enthält kein ssl/-Verzeichnis mehr. Die drei früheren Dateien sind durch den Vorgängercommit weiterhin historisch erreichbar. Beim vorherigen Audit keine üblichen PEM-Private-Key-Header erkannt; Klassifizierung bleibt offen.
- Im aktuellen Baum existiert eine wp-config.php. Redigierte erneute Inhaltsprüfung bestätigt literale Nicht-Platzhalterwerte für DB_NAME, DB_USER, DB_PASSWORD, AUTH_KEY, SECURE_AUTH_KEY, LOGGED_IN_KEY, NONCE_KEY. Keine Werte wurden ausgegeben. Gültigkeit nicht geprüft. Drei derartige Konfigurationen im Vorgängercommit, der weiterhin direkter Vorfahr ist. Keine Behauptung tatsächlicher missbräuchlicher Nutzung.
- Public, Historie nicht bereinigt, Rotation nicht belegt. Keine Null-Fork-Angabe als Beleg für fehlende externe Kopien werten. Keine Tests gegen produktive Datenbanken oder aktive Zugangsdaten.
- Root-.gitignore ist unverändert. Bereits getrackte Dateien werden durch Ignore-Regeln nicht aus Historie entfernt. Ausschlussregeln für historische Serverbestände, private Medien, Konfigurationen und geschützte Anwendungen sind erforderlich; Positivliste für Release-Artefakte wichtiger als reine Negativliste.

**Eigentümermaßnahmen in dieser Reihenfolge:** Repository privat stellen; alle potenziell gültigen offengelegten Credentials/WordPress-Salts rotieren bzw. widerrufen (Hosting/Verantwortliche, Auswirkungen auf Sessions und Dienste berücksichtigen); SSL klassifizieren; private gesicherte Referenzkopie außerhalb Webroot/Git erstellen; sichere neue Historie mit expliziter Allowlist oder qualifizierte Historienbereinigung nach Freigabe; alle Arbeitsplätze/Clones auf bereinigten Stand umstellen, alte Historie nicht zurückmergen. GitHub-Support für verbleibende Referenzen bei Bedarf nach offizieller Anleitung; fremde Kopien nicht rückholbar. Keine automatische Force-Push-, Repo-Delete- oder Passwortänderung durch Codex. Secret-Scan im privaten lokalen Umfeld mit redigierter Ausgabe über alle freigegebenen historischen Refs; keine Datenwerte im Bericht. Prüfung der geschützten Tools nur als Abgrenzung, sensible Konfigurationen durch Eigentümer/autorisierten Betreiber. Freigabe erst bei dokumentierter Rotation/Entkräftung aller Befunde, bestätigter sauberer Historie/Allowlist, Rechteprüfung und Eigentümerfreigabe.

Quelle: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository

## 3. Abgegrenzter Website-Kandidatenbestand
Filter: unter 2026-12-25/, außer den direkten Unterverzeichnissen store, misa, wordpress, auktionshaus, listing-tool, job-profil, musik-scanner, ssl. Kein endgültig freigegebener Publikationsumfang; dev/mail und weitere Verzeichnisse noch zu qualifizieren. 14.646 Pfade, 840.129.421 B, 562 Blobs, 190.992.153 B eindeutiger Inhalt, 14.084 zusätzliche identische Pfade (96,16 %), 649.137.268 B rechnerische Redundanz. Seit V1.1.1 unverändert. Die geschützten drei Tools umfassen unverändert 85 Pfade (1.502.490 B). Store bleibt getrennt.

| Dateifamilie | Pfade | eindeutige Blobs |
|---|---:|---:|
| HTML gesamt | 122 | 62 |
| index.html | 58 | 52 |
| CSS gesamt | 116 | 40 |
| stylesheet.css | 58 | 37 |
| fonts.css | 58 | 3 |
| JavaScript gesamt | 233 | 6 |
| jquery-3.6.0.js | 58 | 1 |
| fullpage.js | 58 | 1 |
| f-ly.js | 58 | 1 |
| cursor.js | 1 | 1 |
| sw.js | 58 | 2 |
| Manifest | 60 | 2 |
| offline.html | 58 | 4 |
| WebP | 11.748 | 338 |
| Fontdateien einschließlich Glyphs-Quellen | 1.870 | 44 |

WebP: 444.805.394 B logisch, 14.962.100 B eindeutige Inhalte, 429.843.294 B rechnerische Redundanz. Fontdateien: 117.969.700 B logisch, 2.341.265 B eindeutige Inhalte, 115.628.435 B rechnerische Redundanz. Diese beiden Familien stellen rund 84 % der rechnerischen Redundanz im Kandidatenbestand. Nicht blind löschen: jeder Pfad kann eine gültige Referenz, eine Lizenz- oder Deployment-Grenze darstellen. Ein einzelnes aktuelles Repo-Asset liegt über 50 MiB; Medienbudget/Git-LFS oder externe Ablage prüfen. Keine Migration von Font-Quelldateien ohne Rechteentscheidung.

## 4. Vertiefte HTML-Qualifikation
Methode: alle 62 vom Baum gemeldeten eindeutigen HTML-Blobs des Kandidatenbereichs in vier Batches abgerufen, SHA-Angaben gegen Baum geprüft, statisch mit regulären Ausdrücken auf Markup-Merkmale untersucht. Relative/Root-relative erste URL-Attribute ausgewählter Tags pro Pfadkontext gegen aktuellen Baum aufgelöst. Nicht vollständig semantischer Parser; kein Browser, keine vollständigen srcset-/JS-/CSS-URL- oder Subdomain-Auflösung. Alias-Verzeichnisse als separate Pfadkontexte berücksichtigt. Keine absolute Online-URL als lokale Datei gewertet. Kandidatenfehlstellen sind keine bestätigten HTTP-404s. Ausgaben der API werden im lokalen Lauf mit Git-Objekten und HTML-Parser nachgeprüft; insbesondere Aggregationsdaten über Medienformate nicht unkritisch als endgültige Inventare verwenden.

- Alle 62 Varianten ohne erkennbares natives main-Element; alle 62 enthalten Service-Worker-Registrierung. 58 Varianten referenzieren fullPage.js, vier Offline-Varianten nicht. In den statischen Suchmustern alle 62 mit Canonical, Viewport und lang-Attribut. Das ist keine Aussage über deren Richtigkeit.
- Neun Varianten ohne H1 (u.a. Home, Kontakt, mehrere Demos und Sitemap); kein Automatismus, der H1 ohne redaktionelle Prüfung ergänzt.
- Mehrfach-IDs in vier Varianten: Home (1 zusätzliche), Datenschutz (1), Digitale Skulptur (50), Ulmer Fraktur (10). Wiederholte ID-Vorkommen können z. B. SVG betreffen; konkrete Kollisionen und Browserfolgen per Parser/DOM prüfen.
- Ein IMG ohne explizites alt in Startseite; andere statisch geprüfte Varianten ohne erkannten fehlenden alt-Attributwert. Aussage über semantische Qualität, leere Alt-Texte und dekorative Bilder bleibt offen.
- 273 nicht im Baum aufgelöste Referenzvorkommen in 71 HTML-Pfadkontexten nach heuristischer Stichwort-/Attributprüfung; besonders Offline-Kopien (83+109+2+3=197 Vorkommen), Blog-Übersicht (37), Styleguide (9), Fehlerseiten (je 3, 7 Varianten), Startseite (2), Global (3), Musik (3), Kinderbuch (1). Zahlen sind Vorkommen, keine eindeutigen defekten URLs. Vollständige lokale Referenzauflösung inklusive Hosting-Zuordnung bleibt Pflicht.
- 15 zusätzlich ausgewählte Indexseiten, einschließlich Store, wurden separat hinsichtlich Titel, Bilder, ID, Semantik und Referenzen untersucht. Alle mit Fullpage- und SW-Verweis, keine mit main. Store bleibt aus dem Modernisierungsumfang ausgeschlossen.
- Fotografie besitzt keinen eigenen Index; Galerien unter Architektur, Landschaft, Portrait, Streetart und Tierfotografie bleiben Migrationsquellen. Portfolio/Preset sind PDF-Integrationen, nicht automatisch leere Seiten. Dev/Foundry-Verwandtschaft und echte Alias-Ziele anhand URL- und Inhaltssystem prüfen.

## 5. Vertiefte CSS- und JavaScript-Qualifikation
Alle 40 eindeutigen CSS-Varianten (37 Stylesheets, 3 Fontdateien) in drei Batches abgerufen; SHA-Metadatum jeweils passend zum Baum. Statische Token-/Regelzählung, kein CSS-Parser und keine berechneten Browser-Styles. Alle 37 Stylesheets: 13 @media, 98–113 `position:absolute`-Vorkommen, 27–31 `!important`. Alle 40 Varianten: globale Overflow-Sperrmuster und user-select:none gefunden, kein prefers-reduced-motion gefunden. Fontdefinitionen: 3–4 @font-face je geprüfter Variante. Damit ist der zuvor an der Startseite identifizierte Problemtyp im gesamten abgegrenzten CSS-Variantenbestand nachgewiesen. Erst gemeinsame Regelbasis und Komponenten-Sonderfälle ermitteln, nicht 37 Dateien zeilenweise unabhängig umbauen.

Sechs eindeutige JS-Blobs sind aus dem bekannten Bestand ableitbar: jQuery, fullPage.js, f-ly.js, cursor.js, zwei SW-Varianten. Root-Quellen und die bisherige lokale Stichprobe bleiben unverändert (0 geänderte Blobs im Delta). Die frühere Syntaxprüfung meldete cursor.js FAIL, andere vier Root-JS PASS. Das beweist keine Runtime-Funktion. f-ly.js: Math.round(Math.random()*28) bei 28 Einträgen, Index 28 möglich; alle 58 Kopien identisch. fullPage.js 3.1.2: GPLv3/kommerzieller Header; jQuery 3.6.0. SW-Strategie/Scope zentralisieren, aber niemals originweit Caches anderer Anwendungen löschen. Die zweite SW-Variante ist im lokalen Lauf separat zu prüfen. Aus tatsächlichen Komponentenanforderungen natives CSS Scroll Snap proximity, natürliche Scrollbarkeit, optional immersive Sections, ES-Module, IntersectionObserver, progressive Enhancement entwickeln. Kein globaler Scroll-Lock.

## 6. Live-Web-Abgleich und SEO
Startseite erneut über Web-Abruf gelesen (Crawl heute gemeldet): historische Positionierung und mehrfach präsentierte Projekt-/Font-/Fotografie-Karten weiterhin erkennbar. Kein Beleg für neuen Modernisierungsstand live. Direkter Abruf robots.txt und sitemap.xml im verfügbaren Web-Werkzeug nicht erfolgreich; daraus weder 404 noch Fehlen ableiten. Die früheren lokalen Sitemap/robots-Dateien sind durch den reinen Löschdelta unverändert. Die 33 XML-Einträge von 2022 sind keine aktuelle Vollinventarisierung. Live-Crawl sämtlicher Domains, HTTP-Status, Redirect-Ketten, Canonicals und Hostingzuordnung bleiben lokal zu messen. Keine pauschale Aktivierung der historisch `.htacces` genannten Dateien. Produktive Einstellungen, Header und DNS nicht verändern.

## 7. Rechte, Git und Governance
MPL-2.0 liegt im Root-LICENSE, GitHub klassifiziert es entsprechend. Nicht als generelle Freigabe aller Fotografien/Schriften/Marken behandeln; Umfang tatsächlicher Lizenzgewährungen und vorhandene Fremdrechte rechtlich klären. MPL-Notice für eigene freigegebene Softwaredateien und klare Ausnahmen/Verzeichnisse; bei bereits wirksam gewährten Rechten keine rückwirkende Aufhebung behaupten. N05A-Demo-Lizenz von 2021 mit Einschränkungen für gewerbliche Nutzung und Vervielfältigung; GPLv3/kommerzielle fullPage-Lizenz prüfen und Drittanbieterhinweise erhalten. GitHub SHA-256 bleibt, Kompatibilität aller Git-Clients, CI und GUI lokal qualifizieren. Root README weiterhin nur 105 B. Keine V1.1.0-Arbeitsvorbereitung, AGENTS.md, Astro-Konfiguration oder Workflow im geprüften Kandidatenbaum erkannt. 0 Actions-Runs belegen nicht, dass alle denkbaren administrativen Einstellungen geprüft sind. Branch-Strategie, CI, technische README und Release-Prozess erst in bereinigtem Entwicklungsrepo etablieren.
Quelle: https://www.mozilla.org/en-US/MPL/2.0/FAQ/ und https://www.mozilla.org/en-US/MPL/2.0/.

## 8. Umsetzungsstrategie und priorisierte Risiken
| ID | Befund | Priorität | Abnahme/Nachweis |
|---|---|---|---|
| SEC-01 | Aktuelle und historische potenzielle Credentials | P0 | Rotation/Entkräftung + private Arbeitsablage + redigierte lokale Vollprüfung |
| SEC-02 | Historie enthält entfernte Serverdateien | P0 | geprüfte bereinigte Historie bzw. clean-room Repo, keine Rückimporte |
| LIC-01 | MPL-Grenzen, Fontrechte, Fremdlizenzen | P0 vor Public | Lizenzregister und explizite Rechtefreigabe |
| GOV-01 | Repo-/Hosting-/Tool-Grenzen nicht getrennt | P1 | Allowlist, geschützte Pfade, Rücksicherung und Test-Deployment lokal |
| ARCH-01 | 37 Stylesheetvarianten, globale Locks | P1 | gemeinsame Tokens, Komponenten, responsive Layouts; natürliche Bedienung |
| REF-01 | statisch nicht aufgelöste Referenzen | P1 | geparster Graph + tatsächliche HTTP/Browser-Tests |
| JS-01 | Cursor-Syntax und Zufallsindex | P1 | native isolierte Module, Unit-/E2E-Tests |
| PWA-01 | 58 SW-Pfade und Offline-Varianten | P1 | Scope-/Update-/Offline-Tests ohne Tool-Kollisionen |
| A11Y-01 | fehlendes main, IDs, H1, Bewegung | P1 | semantisches HTML, Tastatur, Zoom, Axe + manuelle Prüfung |
| MEDIA-01 | massiver WebP-/Font-Duplikatbestand | P1 | referenzbasierte Medienregistry und Rechte-/Derivatnachweis |
| CONTENT-01 | Creative-Director-Positionierung nicht implementiert | P1 | Content-Schemas, kuratierte Case Studies und tatsächliche Rollen |
| GOV-02 | fehlende CI/AGENTS/Build | P1 | reproduzierbarer Build, CI-Prüfungen, Release-Manifest |
| SEO-01 | alte Sitemap, URL-Verwaltung | P2 | URL-Matrix, Canonical, Sitemap, Redirects, reale Statuschecks |

## 9. Zielarchitektur und Abnahme-Gates
A0 FAIL: s. Abschnitt 2. A (Bestandsschutz) BLOCKED für Publikation, lokal zu prüfen: Rücksicherung, vollständige nicht gepushte Dateien, geschützte App-Grenzen. B (Audit): Remote-Dateibaum, Delta, 62 HTML-/40 CSS-Varianten strukturell geprüft; lokaler Vollscan, vollständiger Graph, Rechte, Binärinhalte, Hosting, Browser NOT RUN. C (Architektur/POC) NOT RUN. D (Migration) NOT RUN. E (QA) NOT RUN. F (Release) BLOCKED. Keine künstliche Fortschrittsquote für Projektentwicklung.

Zielarchitektur bevorzugt Astro Static-first (ADR noch erforderlich). Source of truth für Content/Route/Media Registry, einmaliges DOM pro Inhalt. Semantische Tokens, Container Queries, Grid/Flex, clamp, rem. Bestehende Rift-Schrift und immersive Ästhetik erhalten, freie Scrollbarkeit und Reduced Motion. Editorial- und Immersive-Layouts; öffentliche Seiten: Home, Selected Work, Journal, Foundry, Fotografie, Projects/GitHub, Lab, About, Contact; Store/Downloads als klar abgegrenzte Funktion; eigenständige Tools unverändert. Keine neuen Fachdaten erfinden. Bestehende URLs möglichst erhalten; Redirect-Mapping vor Deployment. Content- und Medienfreigabe pro Objekt; Galerien mit Serien/Alt/Caption/Rechten/optimierten Derivaten. GitHub-Projektkatalog kuratiert und öffentliche Releases verlinkt, kein Tool-Backend kopieren.

## 10. Konkrete nächste Ausführung
1. Eigentümer: Sichtbarkeit/Rotation/Historie nach A0; sichere Kopie des Altbestands. Nicht über GitHub weitere private Serverdaten austauschen.
2. Codex: tatsächlichen lokalen und Remote-HEAD sowie SHA-256-Format verifizieren, keine bestehenden Änderungen überschreiben. `Werkzeuge/deep_audit.py` im privaten Clone ausführen, Report außerhalb des Repos. Original-Inventarwerkzeug nur in qualifiziertem Portfolio-Kandidatenroot verwenden; Pfad-Exclusions beachten. Beide Werkzeuge ersetzen keinen Secret-Scanner. Fehlende/abweichende Dateien und neue Komponenten zusätzlich erfassen.
3. Referenzgraph mit HTML-Parser, CSS-Parser, srcset, JS-Imports, Fonts, Hashes, Routing, Hosting-Base und Archive-Referenzen vervollständigen. Keine secret values oder geschützte App-Inhalte in Reports. Medien und Font-Archive nur nach Rechteprüfung öffnen/übernehmen. Erstelle private Datei-/Lizenz-/URL-/Migrationsmatrix und Prüfnachweis.
4. Browser-Baseline in Chromium, Firefox, WebKit (real Safari ergänzend), 320–3840px, Zoom, Tastatur, Reduced Motion, JS-off, Touch, Links, SW Scope, CSP, Konsole, Performance. Nutze lokale isolierte Umgebung, keine produktiven privaten Anwendungen starten.
5. Nach A/B und sicherer lokaler Trennung: ADR Astro vs. Eleventy/PHP, isolierter POC mit neutralen bzw. ausdrücklich freigegebenen Assets. Danach Migration in kleinen reviewbaren Schritten mit CI, Tests, privaten Audit-Nachweisen und kontrolliertem Release-Manifest. Öffentliche Freigabe ausschließlich nach A0 und Eigentümerentscheidung.

## 11. Prüfgrenzen und Quellen
Remote-Tree vollständig abgefragt, nicht sämtliche 22.995 Dateiinhalte gelesen. Vollständige statische Prüfung bezieht sich auf die 62 eindeutigen HTML- und 40 CSS-Varianten im definierten Kandidatenbereich; JS, Manifest, SEO, weitere Serverdateien nur gezielt bzw. über unveränderte frühere Stichprobe. Kein eigenständiger vollständiger Secret-Scan aller historischen Objekte, keine binäre Medienprüfung, kein Build/Browser-Test, keine produktive Hostingprüfung. Dateigrößen/Hash-Angaben aus GitHub-API, lokale Reproduktion erforderlich. Einzelne separate Medienaggregationen der API sind nicht als endgültige Pfad-/Hash-Registry verlässlich genug, daher bewusst keine vollständigen Formatdetailtabellen. Keine vollständige Prüfung des lokalen Dateisystems oder nicht gepushter Arbeit. Keine Änderungen durchgeführt.

- https://github.com/n05a-design/shaye.de
- https://github.com/n05a-design/shaye.de/commit/f4bba7f6fa3298069304dbb495245d7653d5298eadbb7ad1178a1b58e944642e
- https://api.github.com/repos/n05a-design/shaye.de/git/trees/f4bba7f6fa3298069304dbb495245d7653d5298eadbb7ad1178a1b58e944642e?recursive=1
- https://github.com/n05a-design/shaye.de/commit/a6085fd2fbcb78f67c1773cbe56498b2719c0677619032ba1ae232fa3d34952a
- https://shaye.de/
- https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- https://www.mozilla.org/en-US/MPL/2.0/FAQ/
- Arbeitsvorbereitung V1.1.0, Audit V1.1.1 (lokale Dokumente)
