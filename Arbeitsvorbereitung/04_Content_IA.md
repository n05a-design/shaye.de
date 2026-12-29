# Informationsarchitektur und Content-Modell

## Empfohlene Navigation
Home · Selected Work · Journal · N05A Type Foundry · Photography · Projects · About · Contact. Lab optional als Unterbereich von Projects bis ausreichend eigenständiger Inhalt vorhanden ist. Store/Downloads kontextuell, rechtliche Seiten im Footer. Deutsch/Englisch konsistent; Kategorienamen sind Vorschläge. Alte URLs möglichst erhalten; neue URLs nur nach Mapping und Redirect-Tests.

| Bereich | Zielroute (Vorschlag) | Aufgaben |
|---|---|---|
| Home | / | klare Positionierung, 3–6 kuratierte Arbeiten, kurze Vorstellung, Kontakt |
| Selected Work | /work/ | Case Studies, Filter nach Disziplin, Rollen/Prozess/Wirkung |
| Journal | /blog/ | Artikel, Kategorien, Datum, Quellen und Related Content |
| N05A | /type/ | Schriftübersicht, Specimens, Tester, Lizenz/Download |
| Photography | /photography/ | Serien, kuratierte Galerie, Foto-Details/Lightbox |
| Projects | /projects/ | persönliche Software, GitHub, Releases, Demo, Dokumentation |
| Lab (optional) | /lab/ | Experimente, digitale Kunst, Prototypen |
| About | /about/ | nachweisbares Profil, Kompetenzen, Werdegang, freigegebener CV |
| Contact | /contact/ | direkte professionelle Kontaktmöglichkeit |

## Inhaltstypen und Pflichtdaten
Gemeinsam: id, slug, title, summary, locale, status(draft/review/published/archived), rights(unknown/cleared/restricted), legacyUrls, featured, tags, media, SEO. Nur published + cleared in Public-Build, mit expliziter Ausnahme für rechtlich qualifizierte externe Verweise. Unbekannte Rechte führen zu draft. Historische Quellen vermerken; keine falschen Datumswerte oder „lastmod“ automatisch für unveränderte Inhalte.

- Work: challenge, context, role, responsibilities, research, strategy, creativeDirection, designSystem, execution, outcome, evidence, collaborators (optional). Fehlendes nicht fabrizieren. Art Direction und eigener Beitrag klar vom Teambeitrag unterscheiden.
- Journal: body, publishedAt, updatedAt, author, references, topic. Keine automatisch generierten Behauptungen als alte Originaltexte.
- Type: family, version, specimen, axes mit min/default/max, formats, supportedLanguages, license, downloadPolicy, storeLink. Keine Freigabe allein wegen eines öffentlich geladenen Webfonts.
- Photography: series, cover, images, caption, alt, aspectRatio, order, rights, publishLocation (optional/grob), takenAt optional. RAW, Originale, EXIF-Privatdaten außerhalb Repo. Serien: Architektur, Landschaft, Tierfotografie, Streetart, Portrait aus Altbestand; neue Serien kuratieren.
- Projects: repositoryUrl, projectStatus, ownRole, problem, approach, techStack, demoUrl, releaseUrl, docsUrl, license, version, checkedAt. Nur tatsächlich bestehende, freigegebene GitHub-Repositories und Releases. Keine star counts/Versionsangaben erfinden; optional build-time öffentlich abrufen mit lokalem Cache und Fallback; niemals Token in Clientbundle. Tools können als neutrale Showcase-Verweise erscheinen, werden nicht verändert.
- Lab: hypothesis, experiment, learnings, demo, fallback. Unvollständige Experimente nicht als Produktion darstellen.

## Migrationsregeln
Jeden Altinhalt genau einer Hauptkategorie zuordnen; Crosslinks/Tags statt Duplikate. Work/Project/Fotografie darf über mehrere Kategorien auffindbar sein, besitzt jedoch eine kanonische Detailseite. Rohinhalte originalgetreu extrahieren, Änderungen nachvollziehbar protokollieren. Neue Komponenten aus lokalem Bestand im gleichen Inventar ergänzen. Bereits vorhandene URLs als Seeds in `Daten/URL_Seed.csv` und `Daten/Content_Seed.csv`. Der Seed ist keine Veröffentlichungsliste.

## Release 1 Content Minimum (Ziel, keine erfundenen Projekte)
Home mit freigegebenen 3–6 Arbeiten, je ein belastbarer repräsentativer Seitentyp für Work, Blog, Type, Fotografie, Projects, About/Contact; alle übrigen historischen URLs bleiben erhalten oder werden explizit und getestet weitergeleitet. Ist ein Inhalt nicht freigegeben, dokumentiere eine alternative sichere Behandlung, kein stilles Entfernen. Keine indexierbaren Platzhalter als finales Release.
