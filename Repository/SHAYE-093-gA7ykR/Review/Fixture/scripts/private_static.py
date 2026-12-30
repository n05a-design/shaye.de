"""Build the real, local HOLD edition from the registered portfolio.

The manifest is evidence of a private rendering, never a publication grant.
"""
import json
import subprocess
from pathlib import Path

from snapshot import plan, render_pair
from synthetic10 import ROOT, digest, need, read_tree, sha


def read_source():
    local = ROOT / ".local"
    catalog_file = local / "catalog.json"
    need(not catalog_file.is_symlink() and catalog_file.stat().st_nlink == 1, "catalog path")
    catalog_bytes = catalog_file.read_bytes()
    catalog = json.loads(catalog_bytes)
    content_bytes = read_tree(ROOT / "content")
    need(all(name.endswith(".json") and "/" not in name for name in content_bytes), "content scope")
    content = {Path(key).stem: json.loads(data) for key, data in content_bytes.items()}
    # Keep the existing path, inventory, SHA-256 and HOLD guard.
    subprocess.run(["node", "--input-type=module", "-e", """
        import {validatePrivateAssets, verifyAssetHashes} from './scripts/asset-guard.mjs';
        import {readFileSync} from 'node:fs';
        const db=JSON.parse(readFileSync(0,'utf8'));
        validatePrivateAssets(db,'.local/public');
        verifyAssetHashes(db,'.local/public');
    """], cwd=ROOT, input=catalog_bytes, check=True)
    assets = {"/" + name: body for name, body in read_tree(local / "public").items()}
    evidence = dict(catalog=digest(catalog_bytes),
                    content={key:digest(value) for key,value in content_bytes.items()},
                    media={key:digest(value) for key,value in assets.items()},
                    lock=digest((ROOT/"package-lock.json").read_bytes()),
                    snapshot=None)
    return catalog, content, assets, evidence


def read_snapshot():
    catalog, content, assets, evidence = read_source()
    policy = content["publication"]
    need(set(policy) == {"version", "approvedRoutes", "approvedAssets", "approvedFiles"} and
         all(policy[k] == [] for k in ("approvedRoutes", "approvedAssets", "approvedFiles")),
         "expected empty publication policy")
    # The catalog validator independently checks the exact selected route set.
    model = json.loads(subprocess.check_output(
        ["node", str(ROOT / "scripts/inventory.mjs")],
        input=json.dumps(dict(db=catalog, content=content)).encode()))
    routes = ["/" + r["slug"] + "/" if r["slug"] else "/" for r in model["routes"]]
    files, manifest = plan(catalog, content, routes, assets, private_static=True)
    evidence["snapshot"] = sha(manifest)
    return files, manifest, evidence


def build_private():
    files, manifest, evidence = read_snapshot()
    site, result = render_pair(files, manifest, private_static=True)
    need(read_snapshot()[2] == evidence, "snapshot changed during build")
    selected = {name[7:] for name in files if name.startswith("public/")}
    outputs = result["outputs"]
    need({name for name in outputs if name.startswith("media/")} == selected, "media closure")
    referenced = {url[1:] for targets in result["edges"].values() for url in targets}
    need(all(name.endswith(".html") or name in {"sitemap.xml", "robots.txt"} or
             name in selected or (name in referenced and name.startswith("_astro/") and
                                  name.endswith((".css", ".js"))) for name in outputs), "unexpected output")
    record = dict(profile="PRIVATE_STATIC", release="HOLD", design="E",
                  snapshot=manifest, source=evidence, **result)
    with (site.parent / "manifest.json").open("x", encoding="utf-8") as f:
        json.dump(record, f, sort_keys=True, indent=2)
    return site
