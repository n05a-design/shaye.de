# Historische Migration · Arbeitsfassung 0.4.0

Die Migrationslogik liegt ausschließlich in `scripts/migration.py` (getrennt von `tests/verify.py`). Alle Zahlen sind gegen `tests/expectations.json` und `.local/stats.json` abgeglichen.

## Inhalts- & Modulebene

| Bereich | Umfang | Status / Abgrenzung |
|---|---:|---|
| Historische HTML-Inventarzeilen | 118 | 5 vollständig (Serien), 27 teilweise (12 Arbeiten, 7 Journal inkl. 1 Lücke, 4 Schriftfamilien, Profil, Einstiege), 7 Experimente, 4 Duplikate, 8 rechtlich, 66 archiviert |
| Geschützte Grenzen | 6 | `Store`, `dev`, `mail`, `Listing Desk`, `Job-Profil`, `Musik-Scanner` — keine Übernahme |
| Typisierte Case-Module | 50 | Alle 12 Arbeiten mit expliziten Asset-/Video-IDs in `content/layouts.json`; keine Array-Index-Auswahl |
| Fotografische Serien | 5 / 70 | Dedizierte Cover-IDs in `content/site.json`, keine Koordinaten in der Darstellung |
| Schriftfamilien / WOFF2 | 4 / 10 | Hash-gebundene IDs, `fvar`- und `cmap`-Prüfung, Demo-Archive gesperrt |
| Bewegte Plakate (Videos) | 7 | Stumme suchbare VP8/VP9-WebMs mit geprüfter Dauer & Poster-ID |
| Externe Software-Screenshots | 2 | `glide-to-do`, `chess-and-chains` per `repo+commit+path+blobSha`; `steps`/`keyless` ohne bestätigte Screenshots |

## Hostbasierte URL-Matrix (`R10`, `D34`)

`url_matrix.csv` trennt strikt **lokale Vorschau** (`private_preview`) von **produktiven Aktionen** (`production_action`, `production_http_status`, `production_target`). Insgesamt **263 Zeilen**: **246 historische URLs** über **14 Hostnamen** + **17 neue private Routen**.

- **7 rechtlich offene Altadressen** (`/impressum`, `/datenschutz`, `/lizenz`, `/urheberrecht` inkl. Varianten): zeigen ggf. nur als private Vorschau auf `/recht/`, führen aber `production_action = hold_legal_separate_page` und `production_target = ""` (kein pauschaler Redirect!).
- **14 Hostnamen** mit explizitem `host_owner` (`shaye.de`: 202, `m.shaye.de`: 17, `blog.shaye.de`: 8, `store.shaye.de`: 2 geschützte Grenze, sowie weitere Subdomains mit je 1–2 Einträgen).

## Differenzierte Einordnung der 16 zuvor offenen Alt-URLs

| Gruppe | Anzahl | URLs | Produktivaktion (Entwurf) |
|---|---:|---|---|
| Technische Endpunkte | 3 | `/sitemap.xml`, `/sitemap/sitemap.xml`, `/robots.txt` | `review_keep_generated_sitemap`, `review_301_or_410_legacy_sitemap`, `review_generate_robots` |
| Historische Blog-Aliase | 6 | `/branding`, `/marketing`, `/farbenlehre`, `/design-thinking`, `/hierarchie`, `/balance` | `review_301_blog_alias` (Kandidaten `/blog/<slug>/`, Freigabe offen) |
| Eingestellt / zu klären | 2 | `/merch/`, `/nftfaces/` | `review_410_or_archive` (kein Pauschalredirect auf Home) |
| Redaktionell offen | 1 | `/schrift-anatomie/` | `review_new_page_or_410` (kein lokales Original erhalten) |
| Fehlerhafte Alt-Links | 4 | `/home/store.shaye.de/`, `/home/kontakt.shaye.de`, `/sitemap/store.shaye.de/`, `/sitemap/kontakt.shaye.de` | `invalid_legacy_href_410` (Store-Schutzgrenze gewahrt) |

Keine dieser Regeln aktiviert automatische Redirects. Alle Entscheidungen bleiben auf `HOLD`, bis der Eigentümer die produktive Zuordnung freigibt.
