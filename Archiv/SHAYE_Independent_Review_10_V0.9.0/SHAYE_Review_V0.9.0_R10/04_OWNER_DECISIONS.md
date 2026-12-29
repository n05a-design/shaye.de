# SHAYE — Eigentümerentscheidungen zur Erstveröffentlichung
Privat ausfüllen. Keine Zugangsdaten hier oder in GitHub/Review-Paketen speichern. Eine Entscheidung zu Design oder Umfang ist keine Rechtefreigabe, Staging- oder Deployment-Erlaubnis.

## O01 — Umfang (bereits entschieden)
Gesamtes Portfolio als Ziel. Alle vorgesehenen Portfolio-Arbeiten, Fotografie, N05A Foundry, Journal und persönliche Projekte erhalten. Studio, Systembibliothek, interne Studien und geschützte Anwendungen bleiben ausgeschlossen, soweit nicht separat ein öffentlicher redaktioneller Auftritt ausgewählt und belegt wurde. Keine pauschale Freigabe der 51 privaten Routen.

## O02 — Home
- A: Selected Work First (Empfehlung: direkter Einstieg für Creative Direction)
- B: Typographic Manifesto (starke Schriftidentität)
- C: Photographic Signature (historische Bildsprache)
- Kombination: A mit gezielten B-/C-Elementen, genaue Auswahl definieren.
Entscheidung: OFFEN. Beleg: evidence/home-comparison.jpg und lokaler Live-Stand.

## O03 — Kuratierung
Alle zwölf Arbeiten bleiben Zielumfang; die Home-Auswahl ist unabhängig davon. Vorgeschlagene erste Reihenfolge: Oase, State of the Unknown, SHAYE Design, Frontend Magazin, Rift (typografisches Highlight). Rift ist ein Foundry-Projekt; falls ausschließlich Case Studies kuratiert werden, einen getrennten Foundry-Slot benutzen und nicht die Inhaltsstruktur verfälschen.
Gewählte 3–5 Hauptarbeiten/Reihenfolge: OFFEN.

## O04 — Inhalt und öffentliche Angaben
- Profil: gewünschte Berufsbezeichnung, Kurzprofil, nachweisbare Kompetenzen, Werdegang/CV und Sprachen.
- Case Studies: Rolle, Auftrag/Studie/Teamkontext, tatsächliche Verantwortlichkeiten und belegte Ergebnisse für alle zwölf Arbeiten; keine erfundenen Erfolge.
- Journal: Tafeln 8–12 Styleguide nachliefern oder Lücke transparent redaktionell behandeln; Alttexte/Transkriptionen nach Originalen.
- Kontakt: freigegebene Angaben.
- Recht: zutreffendes Impressum und Datenschutzhinweise anhand des späteren Betriebs (Hosting, Kontakt, Fonts, externe Dienste, Logs etc.) erstellen und freigeben. Keine Blindübernahme historischer Texte.

## O05 — Hosting
Anbieter/Tarif, tatsächlicher Webserver, Hauptdomain/Subdomains und DocumentRoots, Übertragungsart, Zugriffsschutz, TLS, MIME/Range, Kompression/Caches, Redirect-/Fehlerregeln, Backup/Restore und mögliche Aktivierungsstrategie. Angaben separat bereitstellen. Keine Anmeldedaten im Chat oder GitHub; keine Berechtigung zum Serverzugriff implizieren.

## O06 — Rechte, Herkunft, Nutzung
Die lokale Datenbasis muss verwendet werden. `python -B scripts/owner09.py` erzeugt das private `uses09.json` nach dem privaten Build. Der mitgelieferte Gruppierungshelfer kann aus diesem Register eine private `DRAFT/HOLD`-Entscheidungsübersicht erzeugen (neue Zieldatei, niemals ins öffentliche Repo).

Beleggruppen:
- Eigene Fotografien und andere eigene Arbeiten: Urheber-/Rechteposition bestätigen, Rechte abgebildeter Personen/Objekte oder Dritter und vertragliche Einschränkungen gesondert prüfen.
- Auftrags-/Teamarbeiten: Rolle, Präsentationsrecht, Auftraggeber-/Fremdmaterial und Namensnennung klären.
- N05A/SHAYE: Webfont-Nutzung, Varianten und separate Demo-/Downloadrechte; keine automatischen Weiterverbreitungsrechte.
- Software: eigene Repositories, Screenshots, Drittmaterial und jeweilige Lizenz/Veröffentlichungsgrenzen.
- Journal: Texte, Grafiken, Zitate, Drittinhalte, Quellen.
- Generierte Derivate: Herkunft und Hash an Original und konkrete Verwendung binden.
Eine gemeinsame Rechtsgrundlage kann für mehrere Nutzungen gelten, wenn tatsächliche Identität und Umfang nachgewiesen sind. `preview-*` und `origin-*` sind Beobachtungen/Herkunft, keine direkten Approval-IDs. `use-*` sind Kandidaten, nicht automatisch freigegeben. Widersprüche, fehlende Nachweise und abweichende Hashes blockieren.
Pro Beleg festhalten: Rechteinhaber, Belegreferenz (privat), konkrete erlaubte Nutzungen, Bedingungen, Entscheidende, Datum, Gültigkeit/Widerruf, Hash und Ausnahmen. Expliziter Entwurf → fachlich geprüfte Einzelzuordnung → Freigabe. Kein Recht aus O01 ableiten.

## O07 — getrennte technische Entscheidungen
- Erzeugung eines realen lokalen RC1 nach bestätigten Belegen.
- Private GitHub-Ablage und CI (separat von Website-Publikation).
- Zugriffsgeschütztes Staging und tatsächliche Serverzugriffe.
- Produktiver Rollout, DNS/Weiterleitungen, späteres Monitoring.
Jede Berechtigung separat, explizit und nachvollziehbar erteilen; bis dahin HOLD. Kein globaler 'alles erlauben'-Schalter.
