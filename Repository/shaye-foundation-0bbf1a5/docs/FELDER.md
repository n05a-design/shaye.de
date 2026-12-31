# Feldabdeckung · Overlay 1

Führende Typen und Referenzprüfungen in src/lib/schema.ts. Der Schreibvertrag in studio/domain.mjs bildet ausschließlich die folgenden editierbaren Teilmengen ab. Die Quellen bleiben privat und unverändert. Anzeige einzelner Felder erfolgt teils nur in der erzeugten Vorschau. Rechte und Freigaben sind immer gesperrt.

| Quelle und Felder | Typ und Zugriff | Sicht und Beleg |
|---|---|---|
| layouts.json · tone, modules.type, title, caption, crop, focal, videos | CaseModule, lesend. Modulreihenfolge und vorhandene asset oder assets per registrierter Medien-ID editierbar, Hero zuerst | Case, Card, test_schema, studio |
| editorial.json · label, originStatus, roleConfirmed, outcomeConfirmed, sections | Status lesend. Vorhandene Abschnittstexte außer role und outcome editierbar, 1 bis 4096 UTF-16-Einheiten | Case, studio_browser |
| captions.json · Seiten-ID und Medien-ID | Texte aller Serien editierbar, übrige Zuordnungen lesend | Gallery, studio_browser |
| site.json · curatedCases | 1 bis 5 eindeutige Fall-IDs in gewählter Reihenfolge | HomeView und WorkIndexView, studio |
| site.json · defaultDisplayFont, labMotionFont, heroSlides, curatedFoundry, systemDemo, familyConfig, seriesCovers, postCovers | Registrierte IDs und Konfiguration nur lesend | HomeView, Foundry, Lab, Card, test_schema |
| journal.json, plates.json | Themen und Grafik lesend. Kapitelbezeichnung je vorhandener Beitrag-ID und Tafel-Medien-ID editierbar | JournalPostView, recovery.py |
| projects.json, software.json | Repository-Metadaten, Lizenz, Releases und Merkmale lesend | Software, test_schema |
| profile.json | Name, Positionierung, Kontakt, Laufbahn, Ausbildung, Kenntnisse, Verantwortung, CV und Portfolio lesend | Profil, verify |
| studies.json | Modus, Titel und Referenzen lesend | Lab, test_schema |
| publication.json | Leere Freigabelisten und Version außerhalb des Editors | release, test_release_policy |
| catalog.pages | id, slug, title, kind, summary, images, stage, rights, source nur lesend, Quelle intern | Katalog, test_schema |
| catalog.media | id, sha256, original, format, uses, aliases, usages mit use/path/sha256/rights/release, sizes, rights und release nur lesend | Media und registrierte Miniaturen, asset_guard |
| catalog.variants | id, codes, parent, name, original, sha256, outputSha256, axes, version, rights, release nur lesend | Foundry, browser |
| catalog.downloads | id, name, bytes, sha256, rights gesperrt | Downloads, test_schema |
| catalog.videos und shots | Video-ID, URL, Original, Hashes, Dauer, Codec, Poster, Rechte, Status und Screenshot-Zuordnung lesend | Case und Software, studies |
| Entwurf v1 | version, cases mit modules.key und Bild-IDs sowie sections, series, home.cases, home.study a/b/c, optional journal[postId][mediaId] | Vier Editoren, studio und studio_browser |

Migration erfolgt virtuell beim Lesen. Aus unveränderter Case-ID, Typ und Digest des ursprünglichen Modulobjekts entsteht ein stabiler Schlüssel ohne Positionsindex. Er bleibt bei Reihenfolge- und Bildänderungen im Entwurf bestehen. Neue Quellstände benötigen einen bewussten Abgleich. Unverändertes Zurückspielen des Overlays wird tief gegen die Quellen geprüft. Unbekannte Quellfelder bleiben in der Kopie erhalten, unbekannte Entwurfsfelder werden abgelehnt. Die Studie steuert das Fragment des Vorschaulinks. Sie ändert keine Eigentümerentscheidung. Änderungen am Feldvertrag erfordern den Skill shaye-studio und beide Testpfade.

0.7.0 ändert keine editierbaren Inhaltsfelder. Die strengere Prüfung der Übernahmeparameter und die separate adoption.json sind im Studio-Vertrag beschrieben. URL-Kandidaten, Prüfgraph und Freigabeentscheidungen sind keine Studio-Felder.

R10 ergänzt nur private Owner-Entwürfe gemäß RELEASE-0.9.0.md. Gruppenfelder, Zuordnung und Ausnahme je useId sind keine Studio-Overlay-Felder. Beobachtungen und Herkunft bleiben schreibgeschützt.

## Delta · ergänzende Quelldaten, Overlay weiterhin v1
- Seite · weight optional, absteigend, Gleichstand in Eingabereihenfolge. professional bündelt employer, period, context, role, contribution, team/result, audience, editorial, confidentialityChecked und employerEvidence. Bewerbungsansicht über /work/#professional bei Bestand.
- Software · marketing mit editorial, version, purpose, audience, role, short, description, limitations, materials, verifiedHead, screenshotVersion, linksChecked und linkEvidence. Freigabe und tatsächliche Screenshots separat prüfen.
- Fotos · series.json bestimmt Reihenfolge, selected, title, summary, tags, alt, caption und rightsBasis je nach Ebene. Nur bestehende Serienbeschriftungen im Studio editierbar. Weitere Metadaten über Quellen und neue Aufnahme. Keine Rechteänderung im Overlay.
