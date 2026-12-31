"""Synthetic public path. No access to owner authority or private content."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from public_release import check_grant, export, select, validate_output
from synthetic10 import PIN, ROOT, PROFILE, ROUTES, authorize, claims, digest, inputs, need, sha

SCOPE = "SYNTHETIC_PUBLIC_TEST"


def fixture():
    files = inputs()
    authorize(files, claims(files), json.loads(PIN.read_bytes())["authority"])
    db = json.loads(files["catalog.json"])
    content = {Path(k).stem: json.loads(v) for k, v in files.items() if k.startswith("content/")}
    assets = {k[6:]: v for k, v in files.items() if k.startswith("public/")}
    for page in db["pages"]:
        page.update(stage="published", rights="cleared")
    for item in [*db["media"].values(), *db["variants"], *db["videos"]]:
        item["rights"] = "cleared"
        for usage in item.get("usages", []):
            usage["rights"] = "cleared"
    for edit in content["editorial"].values():
        edit.update(originStatus="confirmed", roleConfirmed=True, outcomeConfirmed=True)
    project = content["projects"][0]
    shot = next(iter(db["media"].values()))
    db["shots"][project["id"]] = shot["id"]
    project["screenshots"] = [dict(repo="n05a-design/glide-to-do", commit=project["head"],
                                   path="fixture.png", blobSha=project["head"], sha256=shot["sha256"])]
    project["marketing"] = dict(editorial="approved", version="test", purpose="Fixture", audience="Fixture",
                                role="Fixture", short="Fixture", description="Fixture", limitations="Fixture",
                                materials=[shot["sha256"]], verifiedHead=project["head"],
                                screenshotVersion="test", linksChecked=True, linkEvidence="fixture")
    content["publication"] = dict(version="0.9.4", approvedRoutes=sorted(r.strip("/") for r in ROUTES),
        approvedFiles=sorted(r[1:]+"index.html" for r in ROUTES),
        approvedAssets=[dict(path=k[1:], sha256=digest(v), rights="cleared") for k,v in assets.items()])
    return db, content, assets, dict(lock=digest((ROOT/"package-lock.json").read_bytes()),
                                    fixture=sha(json.loads(PIN.read_bytes())))


if __name__ == "__main__":
    source = fixture()
    files, manifest = select(source, PROFILE)
    pin_file = ROOT/"tests/public-fixture.json"
    grant = json.loads(pin_file.read_bytes())
    pin = "69e2c32bcad070813b4793e62feb1fca6560f38c4974ad6b0bd8489fc832f2b1"
    refused = []

    def reject(name, fn):
        try:
            fn()
        except ValueError:
            refused.append(name)
            return
        raise RuntimeError(name)

    for name, change in (("expiry", {"expires":"2000-01-01"}), ("revoked", {"revoked":True}),
                         ("owner", {"owner":""}), ("scope", {"scope":"PUBLIC"}),
                         ("legal", {"profile":PROFILE | {"legal":{}}})):
        modified = grant | change
        reject(name, lambda *, modified=modified: check_grant(modified, sha(modified), SCOPE))
    reject("cross-scope", lambda: check_grant(grant, pin, "PUBLIC"))
    partial = grant | {"approved": dict(list(grant["approved"].items())[1:])}
    reject("missing-use", lambda: export(fixture, lambda: (partial, sha(partial)), SCOPE))
    reject("pin", lambda: check_grant(grant, "0"*64, SCOPE))
    reject("missing", lambda: check_grant({}, pin, SCOPE))
    for key in ("snapshot", "approved", "outputs"):
        modified = grant | {key:{}}
        reject(key, lambda *, modified=modified: export(fixture, lambda: (modified,sha(modified)), SCOPE))
    for key in ("approvedRoutes", "approvedAssets", "approvedFiles"):
        db, content, assets, evidence = fixture()
        content["publication"][key].pop()
        reject(key, lambda *, assets=assets, content=content, db=db, evidence=evidence: select((db,content,assets,evidence), PROFILE))
    for field in ("stage","rights"):
        db, content, assets, evidence = fixture()
        db["pages"][0][field] = "normalized" if field=="stage" else "unknown"
        reject(field, lambda *, assets=assets, content=content, db=db, evidence=evidence: select((db,content,assets,evidence), PROFILE))
    db, content, assets, evidence = fixture()
    content["publication"]["approvedRoutes"].append("system")
    reject("internal", lambda: select((db,content,assets,evidence), PROFILE))
    db, content, assets, evidence = fixture()
    assets[next(iter(assets))] = b"changed"
    reject("media", lambda: select((db,content,assets,evidence), PROFILE))
    db, content, assets, evidence = fixture()
    next(iter(db["media"].values()))["usages"][0]["rights"] = "unknown"
    reject("usage rights", lambda: select((db, content, assets, evidence), PROFILE))
    db, content, assets, evidence = fixture()
    content["editorial"]["oase"]["outcomeConfirmed"] = False
    reject("draft result", lambda: select((db, content, assets, evidence), PROFILE))
    site = export(fixture, lambda: (grant, pin), SCOPE)
    report = json.loads((site.parent/"manifest.json").read_bytes())
    need(report["release"]=="HOLD" and report["profile"]==SCOPE, "test scope")
    with patch("public_release.render_pair",return_value=(site,report)):
        authorities = iter([(grant,pin), (grant | {"revoked":True},pin)])
        reject("mid-run revocation", lambda: export(fixture,lambda: next(authorities),SCOPE))
    with patch("public_release.read_tree",return_value={"studio/index.html":b"private"}):
        reject("extra", lambda: validate_output(site,report,grant["outputs"]))
    with patch("public_release.read_tree", return_value={"studio/index.html": b"private"}):
        extra = {"studio/index.html": digest(b"private")}
        reject("private output even with hash", lambda: validate_output(
            site, report | {"outputs": extra}, extra))
    print("PASS",len(refused),refused,len(manifest["uses"]),"uses",len(report["outputs"]),"files")
    print(site)
