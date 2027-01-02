"""Reconcile private inventory, hosts, URL matrix, and generated routes (R10, D34, D24).

Sole owner of:
- .local/content_migration.csv
- .local/asset_disposition.csv
- .local/url_matrix.csv
- .local/stats.json
"""

from __future__ import annotations

import collections
import csv
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


def require(condition: object, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def read_rows(f: Path) -> list[dict[str, str]]:
    with f.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def write_rows(local: Path, name: str, data: list[dict[str, str]]) -> None:
    require(bool(data), f"Refusing to write empty CSV: {name}")
    fieldnames = list(dict.fromkeys(k for row in data for k in row))
    with (local / name).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


HOST_OWNERS = {
    "shaye.de": "SHAYE Hauptdomain",
    "www.shaye.de": "SHAYE Alias-Subdomain (www)",
    "m.shaye.de": "SHAYE Kurzlink-Redirector",
    "blog.shaye.de": "SHAYE Blog-Subdomain",
    "kontakt.shaye.de": "SHAYE Kontakt-Subdomain",
    "tim.shaye.de": "SHAYE Profil-Subdomain",
    "sitemap.shaye.de": "SHAYE Sitemap-Subdomain",
    "impressum.shaye.de": "SHAYE Recht-Subdomain (Impressum)",
    "datenschutz.shaye.de": "SHAYE Recht-Subdomain (Datenschutz)",
    "moodboard.shaye.de": "SHAYE Moodboard-Subdomain (HOLD)",
    "global.shaye.de": "SHAYE Archiv-Subdomain",
    "showcase.shaye.de": "SHAYE Archiv-Subdomain",
    "fonts.n05a.de": "N05A Type Foundry Subdomain",
    "store.shaye.de": "GESCHÜTZTE GRENZE (Store)",
}

# Explicit classification of the 16 previously "Noch nicht migriert" legacy URLs (R10, D34).
EXPLICIT_LEGACY_DECISIONS: dict[str, tuple[str, str, str, str, str]] = {
    # url: (status, private_preview, production_action, production_target, reason)
    "https://shaye.de/sitemap.xml": (
        "Technischer Endpunkt",
        "/sitemap.xml",
        "review_keep_generated_sitemap",
        "",
        "Generierte private Sitemap vorhanden; öffentliche Sitemap nur nach Freigabe",
    ),
    "https://shaye.de/sitemap/sitemap.xml": (
        "Technischer Endpunkt",
        "",
        "review_301_or_410_legacy_sitemap",
        "",
        "Historischer Sitemap-Unterpfad; Entscheidung 301->/sitemap.xml oder 410 offen",
    ),
    "https://shaye.de/robots.txt": (
        "Technischer Endpunkt",
        "",
        "review_generate_robots",
        "",
        "Eigene robots.txt erst für öffentlichen Release definieren",
    ),
    "https://shaye.de/branding": (
        "Historischer Blog-Alias",
        "/blog/branding/",
        "review_301_blog_alias",
        "",
        "Alte Kurz-URL ohne /blog/; 301-Kandidat nur nach Eigentümerfreigabe",
    ),
    "https://shaye.de/marketing": (
        "Historischer Blog-Alias",
        "/blog/marketing/",
        "review_301_blog_alias",
        "",
        "Alte Kurz-URL ohne /blog/; 301-Kandidat nur nach Eigentümerfreigabe",
    ),
    "https://shaye.de/farbenlehre": (
        "Historischer Blog-Alias",
        "/blog/farbenlehre/",
        "review_301_blog_alias",
        "",
        "Alte Kurz-URL ohne /blog/; 301-Kandidat nur nach Eigentümerfreigabe",
    ),
    "https://shaye.de/design-thinking": (
        "Historischer Blog-Alias",
        "/blog/design-thinking/",
        "review_301_blog_alias",
        "",
        "Alte Kurz-URL ohne /blog/; 301-Kandidat nur nach Eigentümerfreigabe",
    ),
    "https://shaye.de/hierarchie": (
        "Historischer Blog-Alias",
        "/blog/hierarchie/",
        "review_301_blog_alias",
        "",
        "Alte Kurz-URL ohne /blog/; 301-Kandidat nur nach Eigentümerfreigabe",
    ),
    "https://shaye.de/balance": (
        "Historischer Blog-Alias",
        "/blog/balance/",
        "review_301_blog_alias",
        "",
        "Alte Kurz-URL ohne /blog/; 301-Kandidat nur nach Eigentümerfreigabe",
    ),
    "https://shaye.de/merch/": (
        "Eingestellt / zu klären",
        "",
        "review_410_or_archive",
        "",
        "Kein migrierter Merch-Bereich; kein Pauschalredirect auf Home",
    ),
    "https://shaye.de/nftfaces/": (
        "Eingestellt / zu klären",
        "",
        "review_410_or_archive",
        "",
        "Kein migrierter NFT-Inhalt; kein Pauschalredirect auf Home",
    ),
    "https://shaye.de/schrift-anatomie/": (
        "Redaktionell offen",
        "",
        "review_new_page_or_410",
        "",
        "Kein lokales Original erhalten; Entscheidung ob Neubetrag oder 410",
    ),
    "https://shaye.de/home/store.shaye.de/": (
        "Fehlerhafter Alt-Link",
        "",
        "invalid_legacy_href_410",
        "",
        "Relativer Host-Tippfehler im Alt-HTML; Store-Schutzgrenze wahren",
    ),
    "https://shaye.de/home/kontakt.shaye.de": (
        "Fehlerhafter Alt-Link",
        "",
        "invalid_legacy_href_410",
        "",
        "Relativer Host-Tippfehler im Alt-HTML; kein pauschaler Redirect",
    ),
    "https://shaye.de/sitemap/store.shaye.de/": (
        "Fehlerhafter Alt-Link",
        "",
        "invalid_legacy_href_410",
        "",
        "Relativer Host-Tippfehler im Alt-HTML; Store-Schutzgrenze wahren",
    ),
    "https://shaye.de/sitemap/kontakt.shaye.de": (
        "Fehlerhafter Alt-Link",
        "",
        "invalid_legacy_href_410",
        "",
        "Relativer Host-Tippfehler im Alt-HTML; kein pauschaler Redirect",
    ),
}


def main() -> None:
    local = Path(".local")
    q = Path(
        sys.argv[1]
        if len(sys.argv) > 1
        else (local / "source").read_text(encoding="utf8").strip()
    )
    expectations = json.loads(Path("tests/expectations.json").read_text(encoding="utf8"))
    db = json.loads((local / "catalog.json").read_text(encoding="utf8"))
    layouts = json.loads(Path("content/layouts.json").read_text(encoding="utf8"))
    by_path = {p["source"]: p for p in db["pages"]}
    lab = json.loads(Path("content/studies.json").read_text(encoding="utf8"))

    routes = {
        "/"
        + p.parent.relative_to("dist").as_posix().strip(".")
        + ("/" if p.parent != Path("dist") else "")
        for p in Path("dist").rglob("index.html")
    }

    full, partial, missing, duplicate, experiment, edit, legal, external, archive = [
        "Bereits vollständig migriert",
        "Teilweise migriert",
        "Noch nicht migriert",
        "Duplikat oder alternative Darstellung",
        "Historisches Experiment",
        "Redaktionell zu ergänzen",
        "Rechtlich zu prüfen",
        "Externes oder geschütztes Teilprojekt",
        "Bewusst archiviert",
    ]

    def classify(path: str) -> tuple[str, str, str]:
        if path.endswith("offline.html"):
            return archive, "", "Alte Offline-Kopie ohne Übernahme von Cache und Service Worker"
        if path.startswith("error/"):
            return archive, "", "Historische Serverantwort, kein Produktivrouting"
        if path in by_path:
            x = by_path[path]
            k = x["id"]
            target = "/" + x["slug"] + "/"
            if k in lab:
                mode = lab[k]["mode"]
                return experiment, "/lab/" + (k + "/" if mode != "archive" else ""), lab[k]["label"]
            if k == "blog-styleguide":
                return edit, target, "Baustellentext, fünf Bildziele (8–12) fehlen"
            if x["kind"] == "series":
                return full, target, "Archivtext und deduplizierte Serie, keine Koordinaten"
            if x["kind"] == "family":
                return partial, target, "Typografie-First-Probe und Bildtafeln, Lizenz und Shop offen"
            if x["kind"] == "post":
                return partial, target, "Vorhandener Einstieg und Bildtafeln, keine erfundenen Langtexte"
            if x["kind"] == "profile":
                return partial, target, "Quelltext und Bildauswahl, Laufbahn unbestätigt"
            return partial, target, f"Typisierte Module ({len(layouts[k]['modules'])}), Rolle und Freigabe offen"
        slug = path.split("/", maxsplit=1)[0]
        if slug in ["home", "instagram", "n05a", "n05a-type"]:
            return duplicate, "/" if slug == "home" else "/type/", "Alternative Präsenz oder Store-Ansicht"
        if slug in ["global", "musik", "switch"]:
            return archive, "", "Baustelle oder technische Altansicht"
        if slug in ["datenschutz", "lizenz", "urheberrecht", "impressum"]:
            return legal, "/recht/", "Rechtstext getrennt prüfen; kein Produktionsredirect"
        if slug in ["portfolio", "moodboard", "preset", "von-trostorff"]:
            return legal, "", "Dokument- oder Personenrechte ungeklärt"
        if slug == "sitemap":
            return partial, "/suche/", "Neue Suche und generierte Sitemap"
        if slug in ["index.html", "kontakt", "blog"]:
            return partial, "/" if slug == "index.html" else "/" + slug + "/", "Neuer Einstieg mit bestehendem Inhalt"
        raise ValueError(f"Unclassified inventory path: {path}")

    matrix: list[dict[str, str]] = []

    def add_content(source: str, kind: str, status: str, target: str, note: str) -> None:
        require(not target or target in routes, f"Preview target missing in dist: {target}")
        matrix.append(
            {
                "source": source,
                "kind": kind,
                "status": status,
                "preview": target,
                "note": note,
                "release": "HOLD",
            }
        )

    lookup: dict[str, tuple[str, str, str]] = {}
    for item in read_rows(q / "component_inventory.csv"):
        path = item["path"]
        decision = classify(path)
        add_content(path, item["category"], *decision)
        lookup["/" + path.removesuffix("index.html")] = decision
    require(len(matrix) == expectations["htmlInventoryRows"], f"Expected {expectations['htmlInventoryRows']} HTML rows, got {len(matrix)}")
    for slug in ["Store", "dev", "mail", "Listing Desk", "Job-Profil", "Musik-Scanner"]:
        add_content(slug, "boundary", external, "", "Nur Schutzgrenze, keine Inhaltsübernahme")
    write_rows(local, "content_migration.csv", matrix)

    # Build fresh URL matrix from immutable url-source.json with separated preview & production fields.
    source_urls = json.loads((local / "url-source.json").read_text(encoding="utf8"))
    url_rows: list[dict[str, str]] = []
    mapped_routes: set[str] = set()

    for src in source_urls:
        legacy_url = src["legacy_url"]
        u = urlsplit(legacy_url)
        host = (u.hostname or "").lower()
        p = u.path or "/"
        if not Path(p).suffix and not p.endswith("/"):
            p += "/"
        query_policy = "strip_tracking_only_hold" if u.query else "exact_no_query"
        host_owner = HOST_OWNERS.get(host, f"UNBEKANNTER HOST ({host})")
        private_preview = ""
        prod_action = "hold"
        prod_status = "TBD"
        prod_target = ""
        status = missing
        reason = "Offene Einzelprüfung"

        if host == "shaye.de" and p in routes:
            mapped_routes.add(p)

        if legacy_url in EXPLICIT_LEGACY_DECISIONS:
            status, private_preview, prod_action, prod_target, reason = EXPLICIT_LEGACY_DECISIONS[legacy_url]
        elif host != "shaye.de" or src.get("disposition") == "exclude":
            status = external
            prod_action = "boundary_exclude" if host == "store.shaye.de" else "host_review_separate"
            reason = "Host oder Schutzgrenze separat prüfen"
        elif p in lookup:
            status, private_preview, reason = lookup[p]
            if status == legal:
                prod_action = "hold_legal_separate_page"
                prod_target = ""
            elif status == archive:
                prod_action = "archive_410_candidate"
            elif status == duplicate:
                prod_action = "review_duplicate_canonical"
            elif status == full:
                prod_action = "keep_candidate_after_clearance"
            else:
                prod_action = "review_after_editorial_clearance"
        elif p.endswith((".rar", ".pdf")):
            status = legal
            prod_action = "hold_download_rights"
            reason = "Keine Weitergabe ohne Lizenz- und Dateiprüfung"
        elif p in routes:
            private_preview = p
            status = partial
            prod_action = "review_after_editorial_clearance"
            reason = "Lokale Entsprechung vorhanden, Produktivaktion offen"

        url_rows.append(
            {
                "legacy_url": legacy_url,
                "legacy_scheme": u.scheme,
                "legacy_host": host,
                "legacy_path": u.path or "/",
                "query_policy": query_policy,
                "host_owner": host_owner,
                "private_preview": private_preview,
                "production_action": prod_action,
                "production_http_status": prod_status,
                "production_target": prod_target,
                "status": status,
                "reason": reason,
                "rights": src.get("rights", "HOLD"),
                "release": "HOLD",
            }
        )

    for key in sorted(routes - mapped_routes):
        url_rows.append(
            {
                "legacy_url": "",
                "legacy_scheme": "",
                "legacy_host": "",
                "legacy_path": "",
                "query_policy": "new_route",
                "host_owner": "SHAYE Hauptdomain (neu)",
                "private_preview": key,
                "production_action": "hold_new_private_route",
                "production_http_status": "TBD",
                "production_target": "",
                "status": "Neue Route",
                "reason": "Privater Entwurf ohne Alt-URL",
                "rights": "HOLD",
                "release": "HOLD",
            }
        )

    require(len(url_rows) == expectations["urlMatrixRows"], f"URL matrix rows {len(url_rows)} != {expectations['urlMatrixRows']}")
    for row in url_rows:
        source = urlsplit(row["legacy_url"])
        path = (source.path or "/") if row["legacy_url"] else row["private_preview"]
        action = row["production_action"]
        preview = row["private_preview"]
        target = ""
        if action in {"boundary_exclude", "hold_download_rights", "hold_legal_separate_page"} or preview == "/system/" or (row["legacy_host"] == "shaye.de" and path == "/store/"):
            decision = "PROTECTED"
        elif action == "host_review_separate":
            decision = "EXTERNAL"
        elif action in {"archive_410_candidate","invalid_legacy_href_410","review_410_or_archive","review_new_page_or_410"}:
            decision = "410"
        else:
            target = { "review_301_or_410_legacy_sitemap":"/sitemap.xml", "review_generate_robots":"/robots.txt" }.get(action,preview)
            require(target in routes or target in {"/sitemap.xml","/robots.txt"}, f"Ungültiges Kandidatenziel {target}")
            decision = "301" if path != target or source.scheme == "http" else "KEEP"
        require(row["production_http_status"]=="TBD" and row["release"]=="HOLD","Unapproved action")
        row.update(candidate_host=row["legacy_host"] or "shaye.de",candidate_path=path,
                   candidate=decision,candidate_target=target)
    decisions = {}
    for row in url_rows:
        key = (row["legacy_scheme"] or "https", row["candidate_host"], row["candidate_path"], row["query_policy"])
        proposed = (row["candidate"],row["candidate_target"])
        require(decisions.setdefault(key,proposed)==proposed, "Contradictory candidate")
    write_rows(local, "url_matrix.csv", url_rows)

    used = {x["sha256"]: x["id"] for x in [*db["media"].values(), *db["variants"]]}
    used.update({x["sha256"]: x["id"] for x in db["videos"]})
    assets = read_rows(q / "asset_matrix.csv")
    register = []
    for a in assets:
        key = used.get(a["sha256"], "")
        state = (
            duplicate
            if a["duplicate_of"]
            else partial
            if key
            else legal
            if a["kind"] in ("archive", "document", "font", "source")
            else missing
        )
        register.append(
            {
                "path": a["path"],
                "kind": a["kind"],
                "sha256": a["sha256"],
                "target": key,
                "status": state,
                "release": "HOLD",
            }
        )
    write_rows(local, "asset_disposition.csv", register)

    hosts = sorted({r["legacy_host"] for r in url_rows if r["legacy_host"]})
    stats = {
        "html": dict(collections.Counter(x["status"] for x in matrix[: expectations["htmlInventoryRows"]])),
        "routes": len(routes),
        "urls": len(url_rows),
        "legacyUrls": sum(1 for r in url_rows if r["legacy_url"]),
        "newRoutes": sum(1 for r in url_rows if r["status"] == "Neue Route"),
        "hosts": len(hosts),
        "explicitlyClassifiedLegacyOpen": len(EXPLICIT_LEGACY_DECISIONS),
        "urlStatuses": dict(collections.Counter(r["status"] for r in url_rows)),
        "typedCaseModules": sum(len(v["modules"]) for v in layouts.values()),
        "historicAssets": len(assets),
        "uniqueMedia": len(db["media"]),
        "renditions": sum(len(x["sizes"]) for x in db["media"].values()),
        "videos": len(db["videos"]),
        "woff2": len(db["variants"]),
        "photos": sum(len(x["images"]) for x in db["pages"] if x["kind"] == "series"),
    }
    (local / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf8")
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
