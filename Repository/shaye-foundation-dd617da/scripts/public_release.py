"""Owner-authorized E export. No grant creation, deployment or test switch."""
import json
import os
import stat
import re
from datetime import date
from pathlib import Path

from private_static import read_source
from snapshot import plan, render_pair
from synthetic10 import ROOT, digest, need, read_tree, sha


def read_authority(pin, grant):
    # The POSIX mode check is not a Windows ACL check. Fail closed there.
    need(os.name == "posix", "owner authority requires verified POSIX permissions")
    for path in (pin, grant):
        info = path.lstat()
        need(path.resolve() == path and stat.S_ISREG(info.st_mode) and info.st_nlink == 1
             and info.st_uid == os.getuid() and info.st_mode & 0o077 == 0, "private authority file")
        parent = path.parent.stat()
        need(parent.st_uid == os.getuid() and parent.st_mode & 0o022 == 0, "authority directory")
    return json.loads(grant.read_bytes()), pin.read_text().strip()


def owner_authority():
    directory = Path.home() / ".config" / "shaye"
    pin = directory / "public.sha256"
    grant = ROOT / ".local" / "public-release.json"
    return read_authority(pin, grant)

def check_grant(grant, pin, scope):
    need(scope in {"PUBLIC", "SYNTHETIC_PUBLIC_TEST"} and sha(grant) == pin, "authority pin")
    need(set(grant) == {"scope", "owner", "evidence", "expires", "revoked",
                        "profile", "snapshot", "approved", "outputs"}
         and grant["scope"] == scope and grant["revoked"] is False
         and all(isinstance(grant[k], str) and grant[k].strip() for k in ("owner", "evidence"))
         and date.fromisoformat(grant["expires"]) >= date.today(), "authority")
    profile = grant["profile"]
    origin = "https://shaye.de" if scope == "PUBLIC" else "https://portfolio.invalid"
    fields = {"distribution", "origin", "legal"}
    if scope == "PUBLIC":
        fields.add("indexing")
        need(type(profile.get("indexing")) is bool, "explicit indexing decision")
    need(set(profile) == fields and profile["distribution"] is True
         and profile["origin"] == origin and set(profile["legal"]) == {"imprint", "privacy"}
         and all(isinstance(v, str) and v.strip() for v in profile["legal"].values()), "origin or legal")
    if scope == "PUBLIC":
        need(not any("synthetisch" in v.lower() for v in profile["legal"].values()), "fixture legal")


def select(source, profile):
    catalog, content, assets, evidence = source
    policy = content["publication"]
    need(policy.get("version") == "0.9.4" and set(policy) == {"version", "approvedRoutes", "approvedAssets", "approvedFiles"}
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
    from release_manifest import commit
    commit(site, record)
    return site


def verify_public(site):
    """Revalidate the active grant and every byte before any separate handoff."""
    from synthetic10 import graph
    need(not (site.parent.parent / "PENDING").exists(), "incomplete build")
    record = json.loads((site.parent / "manifest.json").read_bytes())
    grant, pin = owner_authority()
    check_grant(grant, pin, "PUBLIC")
    _, manifest = select(read_source(), grant["profile"])
    need(grant["snapshot"] == sha(manifest) and grant["approved"] == manifest["uses"], "snapshot or use")
    result = graph(site, set(manifest["routes"]), public_origin=grant["profile"]["origin"],
                   indexing=grant["profile"]["indexing"])
    validate_output(site, result, grant["outputs"])
    need(record == dict(profile="PUBLIC", release="AUTHORIZED", design="E",
                        snapshot=manifest, authority=pin, **result), "receipt mismatch")


def build_public():
    return export(read_source, owner_authority, "PUBLIC")
