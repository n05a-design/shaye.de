# SHAYE Content Desk · Roadmap ab V2.5

Leitmotiv: **Editorial Precision × Creative Workspace**. Capture. Curate. Compose. Deliver. Local-first, ein versioniertes Entwurfsmodell, keine automatische Veröffentlichung. Ziel bleibt ein vorgelagertes Intake-Werkzeug, kein CMS und kein Ersatz für Studio/Foundation. Die Roadmap ist der vorgeschlagene Entwicklungsplan; späteren Meilensteinen wird durch diese Datei keine Freigabe oder Implementierung unterstellt.

| Version | Status | Kernziel | Abnahmetor |
|---|---|---|---|
| V1.1 Foundation | Referenz, eingefroren | 10 Profile, 16 Module, Medienmanifest, Rechtehinweise, JSON/Markdown | Referenzdatei unverändert; SHA-256 bestätigt |
| V1.2 Editorial Experience | Implementiert; synthetisch qualifiziert / Gesamtstatus PARTIAL | 3-Spalten-Workspace, 8 Bereiche, Eingabetiefen, Inspector und Review-Navigation, Bestandsschutz | 22/22 Prüfgruppen und 7/7 Revisionsprüfungen; offene native Browser/realer Praxistest |
| V1.3 Project Workspace | Implementiert; synthetisch qualifiziert / Gesamtstatus PARTIAL | Mehrere Entwürfe, Dashboard, Suche/Filter, Duplizieren, Archivierung, Wiederherstellung, ausdrücklich aktivierte und manuell gesicherte Browserablage, versionierter Routeninventarimport, getrenntes FTP-Paket | Projektisolierung und Recovery synthetisch geprüft; native Browserablage, aktuelle Foundation, Geräte und Hosting offen |
| V1.4 Media Library | Implementiert; synthetisch qualifiziert / Gesamtstatus PARTIAL | Galerie/Liste, Mehrfachauswahl, Stapelbearbeitung, Drag & Drop, Wiederverbinden, Hash/Dubletten, Metadaten, Fokuspunkte | 53/53 Prüfgruppen; 1000 Referenzen und 70 echte synthetische PNG-Dateien; stabile IDs, bytebezogene Prüfung, keine stillen Rechteübernahmen; native Abnahme offen |
| V1.5 Composition Builder | Implementiert; synthetisch qualifiziert / Gesamtstatus PARTIAL | 16 visuelle Module, Reihenfolge, Medienzuordnung, Inspector, drei additive Vorlagen, Desktop/Mobile/Kompakt-Vorschau | 65/65 Prüfgruppen, V1.4-Migration und Referenzvergleich; aktuelle Foundation-Verträge und reale Abnahme offen |
| V1.6 Review & Delivery | Implementiert, synthetisch qualifiziert / Gesamtstatus PARTIAL | Vertieftes Review, private Master- und bereinigte KI-Exporte, Paketmanifest, Allowlist und Integrität, Konflikte, Agentenprofile | Fail-closed Export, konkrete Vorschau der Ausgabebytes, Wiederherstellung und Abgrenzung vertraulicher Inhalte |
| V2.0 Product Qualification | Implementiert; 91/91 synthetische Prüfgruppen PASS; Gesamtstatus PARTIAL / HOLD | Durchgängige redaktionelle Arbeitsabläufe und Produktreife, keine unnötigen neuen Features | Reale Aufnahmen je relevanter Kategorie, Browser-/Geräte-/Accessibility-Qualifikation, Wiederherstellung, persönliche Designabnahme und aktuelle Foundation-Integration |

## V1.2: umgesetzter Umfang

CD120-01 Drei Regionen; CD120-02 acht Arbeitsbereiche; CD120-03 kontextbezogener Projektkopf/Inspector und profilabhängige Editorial-Felder (keine dynamisch wechselnden Navigationspositionen, damit Orientierung und Bestandsschutz erhalten bleiben); CD120-04 Schnell/Standard/Experte; CD120-05 Gruppierung und optionales Ein-/Ausblenden; CD120-06 Inspector; CD120-07 direkte Feldnavigation; CD120-08 Profilerhalt; CD120-09/10 Design-Tokens, bestehende Controls und neue gemeinsame UI-Komponenten; CD120-11 Dirty-Status; CD120-12 responsive Layouts und grundlegende Tastaturbedienung; CD120-13 V1.0-/V1.1-Importvertrag (V1.0 nur synthetisch geprüft).

Nicht vorgezogen: Projekt-Dashboard, automatische Speicherung, visueller Medien-/Modulbuilder, bereinigte Übergabepakete. Keine funktionslosen Navigationsziele dafür. Die aktuellen Bereiche Medien, Komposition und Übergabe enthalten die bereits funktionsfähigen Vorgänge der V1.1. Die modularen Quelldateien schaffen Erweiterungspunkte, ohne ein Framework einzuführen.

## V1.3: umgesetzter Umfang

CD130-01 Dashboard mit Aktiv-/Archiv-/Versionszähler und Projektinspector; CD130-02 unabhängige Entwürfe, stabile Workspace-lokale Projekt-IDs und importierte Einzelentwürfe als neue Projekte; CD130-03 Duplikat mit erneuter Rechteprüfung und Archivierung ohne Datenlöschung; CD130-04 Suche/Bestands-/Typfilter; CD130-05 manuelle Versionen, Wiederherstellung mit Schutzversion, Gesamtbackup; CD130-06 optional aktivierte, ausdrücklich ausgelöste Browserablage, Erkennung bereits geänderter Tab-Bestände, keine automatische Speicherung; CD130-07 versionierter lokaler Routeninventarimport; CD130-08 Auswahl/Suche bestehender Zielpfade durch aktualisierte Datalist und Warnungen. Kein direkter Foundation-Katalogzugriff. Zusätzlich FTP-Handover mit identischen Offline-/Hostingbytes und kontrolliertem Update/Rollback. Keine zentrale Synchronisierung oder direkte Server-Datenhaltung.

Nicht vorgezogen: Mediendateibytes, Medienwiederverbindung, visuelle Modulkomposition, bereinigte KI-Pakete und Server-Backend. Nutzerabnahme der V1.2 wurde nicht belegt; V1.3 wurde aufgrund ausdrücklichen Weiterentwicklungsauftrags begonnen.

## V1.4: umgesetzter Umfang

CD140-01 Galerie- und Listenansicht, 60 Kacheln pro Seite; CD140-02 Mehrfachauswahl und Datei-Drop, visuelle Umordnung und Tastaturalternative über Pfeil-Buttons; CD140-03 Einzelinspector mit sämtlichen 15 Medienfeldern und Kontext im rechten Inspector; CD140-04 bestätigte Stapelbearbeitung inkl. restriktiver Rechte-/KI-Änderungen; CD140-05 Suche und Filter; CD140-06 lokale Streaming-SHA-256-Berechnung und Hash-Dublettenerkennung; CD140-07 Wiederverbindung mit Größen-/Namens-/Hash-Abgleich, Legacy-Bestätigung und sitzungsgebundene File-Handles; CD140-08 visueller Fokuspunkt mit textueller Alternative; CD140-09 browserlesbare Bild-/Videometadaten und Font-Header (keine vollständige Schriftanalyse); CD140-10 paginierte Referenzliste, synthetische Belastungsprüfung mit 1000 Referenzen und 70 Bilddateien. Ein Gesamtpaket mit separat abgegrenztem FTP-Verzeichnis. Keine serverseitige Speicherung, kein Backend, kein Upload, kein direkter Katalogzugriff.

## V1.5: umgesetzter Umfang

CD150-01 Bibliothek aller 16 RC1-Modultypen; CD150-02 visuelle Sequenz mit lokalen Bildvorschauen, Kompaktmodus und fokussiertem Editor; CD150-03 gefilterte Medienzuordnung über M-IDs mit Suche und Seiten, bestätigter Austausch bei Einzelreferenzen; CD150-04 Drag & Drop und Tastatur-Pfeilbuttons; CD150-05 Modul-Inspector mit allen fünf vorhandenen Feldern, interner Medienreihenfolge, Duplikat und bestätigtem Entfernen; CD150-06 schematische Desktop-/Mobile-Vorschau mit Fit, Fokus und geeignetem Video-Poster; CD150-07 drei additive Vorlagen und bestehende Grundfolge; CD150-08 unveränderte RC1-Komponentenverträge und bestehende Validierung, aktueller Foundation-Vertrag nicht verfügbar. Kein universeller Website-Baukasten, keine neuen persistenten Modulattribute. V1.4-Backup-Migration geprüft.

## V1.6: umgesetzter Umfang

CD160-01/02 getrennte Prüfdimensionen erhalten, zusätzliche Übergabesperren und Review-Sprung; CD160-03 lokale Masterberichte immer LOKAL, ausdrückliche Auswahl zulässiger Daten je Feld/Medium/Modul; CD160-04 konkrete Textausgabedaten und Medienhashes vor Bestätigung; CD160-05/06 versioniertes ZIP STORE, explizite Feld-/Pfad-Allowlist und Byteprüfung, 64-MiB-Grenze, Empfangsverifier; CD160-07 Codex/ChatGPT/Antigravity/anderer Dienst; CD160-08 Zielroute gegen Referenzinventar prüfen, konkrete Änderungsbeschreibung erforderlich, keine tatsächliche Foundation-Konfliktanalyse; CD160-09 lokaler Import eines manifestgebundenen Agentenberichts zum letzten Paket der Sitzung, keine persistenten Freigaben. Download-Projekte, SVG, Dokumente, Archive und sonstige Dateitypen bleiben konservativ lokal; keine automatische Anonymisierung, Signatur oder Agentenverbindung. Keine Änderung des RC1-Inhaltsvertrags.

## V2.0: Product Qualification – konsolidierter privater Kandidat

CD200-01 UX/UI-Audit und Konsolidierung: bestehendes System und alle neun Arbeitsbereiche erhalten; sichtbare Arbeitsablaufhilfe, Auswahlzähler, benannter Empfänger, Manifest-Hash und Tastatur-Sprungziel korrigiert/ergänzt. 90 Theme-/Breiten-/Bereichskombinationen geprüft. Keine gestalterische Eigentümerabnahme.
CD200-02 Bestandsschutz: unverändertes V1.6-Datenschema trotz Programmversion 2.0, realer synthetischer Backup-Roundtrip zwischen den beiden Programmdateien, strengere Import- und Speichergrenzen.
CD200-03 Sicherheitsrevision: Empfängerwechsel setzt positive KI-Angaben zurück, exakte Dienstnamen, kodierte Pfade, CSP-Hashbindung des Scripts, unabhängiger Paketverifier mit Feld-/Format-/Modulprüfung und optionalem externem Manifest-Hash. Keine digitale Signatur oder automatische Anonymisierung.
CD200-04 Funktionale Regression und Produktkette: 81 bisherige + 10 zusätzliche Prüfgruppen PASS. Synthetisches Fotoprojekt über alle Arbeitsschritte inkl. Wiederherstellung und identischem erneutem Manifest; keine reale Foundation-Verarbeitung. Kapazitätstests 1000 Referenzen, 300 Module, 70 synthetische Bilder; keine garantierte Laufzeit auf Zielhardware.
CD200-05 Native/physische Browserabnahme: Chromium-Dokumentkontext PASS; direkte `file://`- und localhost-Navigation administrativ BLOCKED; Firefox/WebKit-Binaries nicht installiert; native Speicher-, Screenreader- und Geräteabnahme UNVERIFIED.
CD200-06 Foundation: GitHub main per Lesezugriff bestätigt, README beschreibt ausgeschlossene Recovery-Bestände; erwartete Foundation-Dateien an Root-Pfaden nicht vorhanden (404). Aktueller lokaler HEAD, Branch, Skills und Feldvertrag bleiben BLOCKED. RC1-Referenz unverändert.
CD200-07 Betrieb: statisches FTP-Verzeichnis, Paket-Allowlist, reproduzierbarer Build, lokale Update-/Rollback-Simulation; produktives Hosting UNVERIFIED, kein Upload. Eine einzige Gesamtlieferung.

## V2.0.1 – Independent Review & Hardening

Implementiert: PR-001 (Routeninventar-Provenienz und manifestgebundener Hash), PR-002 (private vs. exportierbare Mindestangaben), PR-003 (generierter Empfängervertrag und semantische Prüfung), Nutzungsrahmen-/Recovery-Hardening und negative Regressionstests. V2.0 bleibt unveränderte Referenz. Entwurf 1.6 und Workspace 1 bleiben kompatibel, Intake wird auf `/2` versioniert. Reale Abnahme weiterhin PARTIAL/HOLD; kein neuer aktueller Foundation-Vertrag behauptet.

## V2.1 – Foundation Integration: Implementierung der vorgeschalteten Bridge

CD210-01 lesende Untersuchung des historischen Foundation-Standes `5711d7e` (AGENTS, Schema, Redaktion, Studio-Architektur, Routen, Foto-Intake). Aktueller lokaler Stand weiterhin BLOCKED.
CD210-02 lokale Snapshot- und Inventarerzeugung: HEAD, Branch, sauberer Arbeitsbaum, Hash der ausgewählten Vertragsdateien, des Katalogs und der HTML-Routen; keine aktive Verbindung aus dem Browser.
CD210-03 Intake /2 plus unabhängig übermittelter Manifest-Hash; Prüfung gegen neu ermittelten Snapshot, kollidierende IDs/Routen/Sprungziele und Medienidentitäten einschließlich Original-/Derivathashes; keinerlei automatische Rechteübernahme.
CD210-04 deterministischer privater JSON-Änderungsvorschlag und escaped HTML-Planvorschau, ohne Foundation-Mutation. Keine tatsächliche Website-Vorschau.
CD210-05 separater Foto-Eingang mit historischem series.json-Vertrag, expliziter privater Rechtegrundlage, Plan- und Rechte-Dateihash, vollständiger Bilddecoder-Prüfung; bestehender nativer Import bleibt einziges Integrationswerkzeug.
CD210-06 12/12 Bridge-Prüfgruppen und 102/102 Bestandsprüfgruppen PASS. Unveränderte Draft-/Workspace-/Intake-Formate. Native Foundation, Build, Studio und persönliche Abnahme weiterhin UNVERIFIED. Gesamtstatus PARTIAL / HOLD.

## V2.2 – Project Lifecycle & Recovery (implementiert / PARTIAL)

CD220-01 Gesamt-/Einzelprojektarchiv Recovery /1 mit Medienblobs nach SHA-256 dedupliziert, strikten Größen- und Feldgrenzen, unabhängiger Hashprüfung und Bestätigung bei fehlenden Medien. Einzelprojekt als neuer Arbeitsstand mit neuer lokaler ID, ohne Überschreiben des Altbestands.
CD220-02 sitzungsbezogene Wiederverbindung verifizierter Medien bei Versionsrückkehr und optionales, ausdrücklich ausgelöstes IndexedDB-Recovery mit separater Ablage und transaktionalem Vergleich gegen den zuletzt geöffneten Wert. Native Speicherung BLOCKED; kontrollierte Fehlerbehandlung PASS.
CD220-03 Versionsvergleich (Felder, Medien und Module), bestehende Schutzversion und 20-Versionen-Grenze; kein automatisches Löschen.
CD220-04 persistente Übergabehistorie (Manifest, Downloadstart, Agentenbericht, Plan- und Staging-Quittungsreferenz). Keine persistente Rechte- oder Veröffentlichungsfreigabe; ZIP/Originalbelege separat.
CD220-05 neun manuell setzbare redaktionelle Zustände getrennt von Archivflag und Veröffentlichung; keine automatische Integration, keine automatische persönliche Abnahme.
CD220-06 114/114 bisherige und 10/10 neue synthetische Prüfgruppen; historische V2.1-HTML bytegleich. Native und reale Qualifikation offen. Kein neuer Foundation-Vertrag.

## V2.3 – Editorial Productivity (implementiert / PARTIAL)

CD230-01 Zehn profilspezifische Leitfäden mit bestehenden Pflichtgruppen, Empfehlungen und direkten Feldsprüngen. Keine neue verbindliche Inhaltsstruktur.
CD230-02 Leere Profilvorlagen und optional übernommene Modultypen/Reihenfolge aus einem bestehenden Projekt desselben Profils; keine Medien, Texte oder Freigaben kopiert.
CD230-03 Editorial Dashboard über aktive Projekte mit Filter für offene Kerngruppen, ausgewählte Medien ohne Hash und fehlende historische Übergabe; keine gemessenen Fertigstellungsprozente.
CD230-04 Lokale Wiederverwendung explizit gewählter Textbausteine mit Vorschau, Bestätigung und Ausschluss als eingeschränkt markierter Quellen. Keine externe Bibliothek oder Cloud.
CD230-05 Content Delta Editor für Aktualisierung/Ergänzung inventarisierter Zielrouten; manuelle Quelle, Ausgangs- und Zieltext, Vergleich und veraltete Vorschläge sperren. Übergabe über vorhandenes `targetDetail` und Inhaltsfeld; native Umsetzung bleibt getrennt.
CD230-06 Unveränderte Draft-/Workspace-/Recovery-/Intake-Verträge und Foundation Bridge; historische V2.2-HTML unverändert. Reale Zeitersparnis und redaktionelle Nutzbarkeit noch nicht nachgewiesen.

## V2.4 – Creative Workspace (implementiert / PARTIAL)

CD240-01 Private Kompositionsstudien mit Modul- und Medienreferenzen, asymmetrischen Rastern, Seitenverhältnissen, Bildabständen, Fit und Dark-/Light- sowie Desktop-/Mobile-Studien. Bestehende Modulnotizen bewusst ergänzen; keine zweite native Renderer-Pipeline.
CD240-02 Kontaktbogen mit Suche, Seiten, Kuratierung und M-ID-Reihenfolge; ausschließlich bestehende Mehrbildmodule, Schutzversion vor bestätigtem Ersetzen, keine verdeckte Referenzauflösung.
CD240-03 Lokaler FontFace-Tester (TTF/OTF/WOFF/WOFF2, soweit Browser unterstützt), fvar-Achsen für unkomprimierte SFNT-Fonts, Dark-/Light-Probe; im Foundry-Profil bewusste Übernahme in fontSpecimens. Keine Rift- oder Fontdatei ausgeliefert.
CD240-04 Lokale Video-Wiedergabe und Seek, Clip-/Posterzeiten, bestehende Posterreferenz, expliziter privater PNG-Frame-Download. Keine Transkodierung, Schnitt- oder Range-Request-Garantie.
CD240-05 Historische system.css-Farbwerte aus 5711d7e, optionaler lokal erzeugter Token-Auszug mit Git- und Digest-Prüfung. Getrennter Vergleich zweier lokal bereitgestellter Renderbilder, kein ausführbares fremdes HTML. Native Komponenten, aktuelle Rift-Gestaltung und reale Abnahme bleiben offen.
CD240-06 Unveränderte Draft-/Workspace-/Recovery-/Intake-Verträge, Bridge und Verifier; bestätigte Übernahmen im Altformat, reale V2.4↔V2.3-Recovery- und Intake-Prüfung. Native Plattformen offen.

## V2.5 – Daily Driver Qualification (implementiert / PARTIAL)

CD250-01 Bestandsregression aller Inhalts-, Medien-, Creative- und Delivery-Verträge; keine neue Laufzeitarchitektur.
CD250-02 Datenintegrität: Arbeitsstands- und tatsächliche Dateiidentität bei asynchronem Import, Recovery und transaktionaler Speicherung; blockierte Öffnung räumt verspätete Handles auf; Schutzversionen bei Editorial-Übernahmen.
CD250-03 Synthetisches Medienvolumen mit realem Download und Reimport; 100-Projekt-/20-Versionen-Grenzfall; unveränderte Schutzgrenzen. Kein Produktions-SLA.
CD250-04 UX: explizite Medien-/Metadaten-Abgrenzung, Statusansage ohne unnötige Wiederholung, konsistente Programmkennzeichnung. Vollständige manuelle Accessibility offen.
CD250-05 Native Prüfprogramme für Datei-/HTTP-Aufruf, IndexedDB und Mehrtab-Konflikt; nicht ausführbare Engines und Origins BLOCKED. Dateibasierter Recovery-Rundlauf mit V2.4 nachgewiesen.
CD250-06 Aktuelle native Foundation-/Studio-, Geräte-, private HTTPS- und persönliche Abnahme bleiben verbindliche externe Tore. Keine produktive Freigabe und kein V3.0-Start vor diesen Nachweisen.

## V2.5.1 – Real Environment Hardening (implementiert / PARTIAL)

CD251-01 Metadatenbackup darf Medien nicht als gesichert darstellen; Schutzsignal bleibt erhalten.
CD251-02 Versionswiederherstellung aggregiert aktuelle Einschränkungen anhand ID und SHA-256 statt nur erster Übereinstimmung.
CD251-03 Recovery-Dekodierung ohne zeichenweisen Mapping-Callback, unveränderte Integritätsprüfung. Kein gemessener End-to-End-Performancegewinn.
CD251-04 Portabler Host-Prüflauf inklusive temporärer persistenter Browserprofile und Neustartprobe; vollständige lokale native Ausführung auf Zielgeräten offen.
CD251-05 160/160 synthetische Prüfgruppen, V2.5-Rollback, unveränderte Verträge. Veröffentlichung HOLD.

## Empfohlene nächste Produktmeilensteine (nicht automatisch beauftragt)

| Version | Produktziel | Abnahmetor |
|---|---|---|
| V2.1 – verbleibendes Abnahmetor | Bridge vorhanden; Integration auf tatsächlicher Foundation und vorhandener Studio-Generation | Aktueller lokaler HEAD/Branch/Arbeitsbaum, AGENTS und Skills prüfen; ein reales autorisiertes Projekt bis private Website-Vorschau, native Tests und Git-Diff; kein Deployment |
| V2.2 – verbleibendes Abnahmetor | Recovery auf tatsächlichen Zielgeräten, große reale Projekte und private Origin-Speicherung | Native IndexedDB-Persistenz, Mehrtab-/Quota-Konflikt, Browser-Neustart, Plattformmatrix, reale Archivwiederherstellung; Originale geschützt |
| V2.3 – verbleibendes Abnahmetor | Profilspezifische Workflows, wiederverwendbare Inhalte und gezielte Updates | Reale Redaktionsaufgaben, nachvollziehbarer Zeitvergleich, Feld-/Quellenprüfung und persönliche Abnahme; kein zweites verbindliches CMS |
| V2.4 – verbleibendes Abnahmetor | Kreativstudien vorhanden; reale Font-, Foto-, Video- und Rendervergleiche | Aktueller lokaler Token-Auszug, private native Rift-/Variante-E-Ausgabe, reale Medien, manuelle Gestaltung und Accessibility prüfen |
| V2.5 – verbleibendes Abnahmetor | Daily-Driver-Hardening und synthetischer Nachweis implementiert | Vollständige reale Testkette und persönliche Abnahme; V2.5.1 korrigiert zwei reproduzierte Befunde; reale Abnahme weiterhin offen |
| V2.5.2 – nur bei Befund | Native Zielsysteme und realer Foundation-Durchlauf, konkrete Korrekturen | Aktueller Host-Bericht plus autorisierte reale Arbeitsdaten; keine künstliche Versionsiteration |
| V3.0 – optional | Private geräteübergreifende Synchronisierung nur bei belegtem Bedarf | Separat autorisiertes Betriebs- und Sicherheitskonzept |

P0-Nachweise wie native Browserablage, Firefox/WebKit, aktuelle Foundation, echte Agentenintegration und persönliche Abnahme jetzt auf den tatsächlichen Zielsystemen nachholen. V3.0 bleibt zurückgestellt. Keine Veröffentlichung ohne Eigentümerfreigabe. Die Foundation bleibt verbindliche Inhaltsquelle; Content Desk bleibt optional und unabhängig.

## V2.5.2 – Native Product Acceptance (Vorbereitung / PARTIAL)

- CD252-01 Host-Nachweis /2 mit unabhängiger Empfängerprüfung, vollständiger Allowlist, Revisionen, Statuskonsistenz, Exit-Codes und OS-Selbstauskunft.
- CD252-02 Stärkerer nativer Metadatenprobe: tatsächlicher Inhalt, Bytes, Reload und Löschkontrolle. Fehlender/fehlstartender Browser wird als BLOCKED getrennt vom Fehler im gestarteten Browser ausgewiesen.
- CD252-03 Reproduzierbare Bestandsregression und V2.5.2 ↔ V2.5.1-Rücklauf; Anwendungslogik unverändert.
- CD252-04 Tatsächliche macOS-/Windows-Berichte, echte Medien, Safari/Screenreader, Foundation/Studio und persönliche Abnahme weiterhin offene Tore. Keine weitere künstliche Funktionsiteration; V3.0 bis zu realer Abnahme zurückgestellt.
