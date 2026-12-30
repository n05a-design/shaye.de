"""Owner-authorized E export. No grant creation, deployment or test switch."""
import json
import re
from datetime import date
from pathlib import Path

from private_static import read_source
from snapshot import plan, render_pair
from synthetic10 import ROOT, digest, need, read_tree, sha


def owner_authority():
    directory = Path.home() / ".config" / "shaye"
    pin = directory / "public.sha256"
    grant = ROOT / ".local" / "public-release.json"
    for path in (pin, grant):
        need(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1
             and path.stat().st_mode & 0o077 == 0, "private authority file")
    return json.loads(grant.read_bytes()), pin.read_text().strip()


def check_grant(grant, pin, scope):
    need(scope in {"PUBLIC", "SYNTHETIC_PUBLIC_TEST"} and sha(grant) == pin, "authority pin")
    need(set(grant) == {"scope", "owner", "evidence", "expires", "revoked",
                        "profile", "snapshot", "approved", "outputs"}
         and grant["scope"] == scope and grant["revoked"] is False
         and all(isinstance(grant[k], str) and grant[k].strip() for k in ("owner", "evidence"))
         and date.fromisoformat(grant["expires"]) >= date.today(), "authority")
    profile = grant["profile"]
    origin = "https://shaye.de" if scope == "PUBLIC" else "https://portfolio.invalid"
    need(set(profile) == {"distribution", "origin", "legal"} and profile["distribution"] is True
         and profile["origin"] == origin and set(profile["legal"]) == {"imprint", "privacy"}
         and all(isinstance(v, str) and v.strip() for v in profile["legal"].values()), "origin or legal")
    if scope == "PUBLIC":
        need(not any("synthetisch" in v.lower() for v in profile["legal"].values()), "fixture legal")


def select(source, profile):
    catalog, content, assets, evidence = source
    policy = content["publication"]
    need(policy.get("version") == "0.9.3" and set(policy) == {"version", "approvedRoutes", "approvedAssets", "approvedFiles"}
         and all(isinstance(policy[k], list) for k in ("approvedRoutes", "approvedAssets", "approvedFiles")),
         "publication policy")
    slugs = policy["approvedRoutes"]
    need(all(isinstance(s, str) and not re.search(
        r"(^|/)(listing-desk|job-profil|musik-scanner|wordpress|dev|mail|audit|review|studio|store|lab|system|variants)(/|$)", s)
        for s in slugs), "protected route")
    routes = ["/" + slug + "/" if slug else "/" for slug in slugs]
    need("/recht/" in routes and "/kontakt/" in routes, "mandatory routes")
    files, manifest = plan(catalog, content, routes, assets, public_profile=profile)
    expected = {r[1:] + "index.html" for r in routes}
    need(len(policy["approvedFiles"]) == len(expected)
         and set(policy["approvedFiles"]) == expected, "page allowlist")
    selected = {name[7:]: digest(body) for name, body in files.items() if name.startswith("public/")}
    approved = policy["approvedAssets"]
    need(len(approved) == len(selected) and all(set(a) == {"path", "sha256", "rights"}
         and a["rights"] == "cleared" for a in approved)
         and {a["path"]: a["sha256"] for a in approved} == selected, "asset allowlist")
    manifest["sourceEvidence"] = evidence
    return files, manifest


def validate_output(site, result, expected):
    outputs = result["outputs"]
    need(outputs == expected, "output authorization")
    need({k: digest(v) for k, v in read_tree(site).items()} == outputs, "output drift")
    referenced = {url[1:] for targets in result["edges"].values() for url in targets}
    pages = {r[1:] + "index.html" for r in result["edges"] if r != "/404.html"}
    pages.add("404.html")
    need(all(name in pages or name in {"robots.txt", "sitemap.xml"} or
             (name in referenced and re.fullmatch(r"(?:media/[a-z0-9-]+\.(?:webp|webm|woff2)|"
                                                  r"_astro/[a-zA-Z0-9_.-]+\.(?:js|css))", name))
             for name in outputs), "foreign file")


def export(source, authority, scope):
    grant, pin = authority()
    check_grant(grant, pin, scope)
    files, manifest = select(source(), grant["profile"])
    need(isinstance(grant["outputs"], dict) and grant["outputs"]
         and all(re.fullmatch(r"[a-f0-9]{64}", value) for value in grant["outputs"].values()),
         "output hashes")
    need(grant["snapshot"] == sha(manifest) and grant["approved"] == manifest["uses"], "snapshot or use")
    site, result = render_pair(files, manifest, public_profile=grant["profile"])
    need(select(source(), grant["profile"])[1] == manifest, "source changed")
    current, current_pin = authority()
    check_grant(current, current_pin, scope)
    need(current_pin == pin, "authority changed")
    validate_output(site, result, grant["outputs"])
    record = dict(profile=scope, release="HOLD" if scope != "PUBLIC" else "AUTHORIZED",
                  design="E", snapshot=manifest, authority=pin, **result)
    with (site.parent / "manifest.json").open("x", encoding="utf-8") as output:
        json.dump(record, output, sort_keys=True, indent=2)
    return site


def build_public():
    return export(read_source, owner_authority, "PUBLIC")
