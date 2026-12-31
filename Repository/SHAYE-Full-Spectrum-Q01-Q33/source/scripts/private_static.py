"""Build the real, local HOLD edition from the registered portfolio.

The manifest is evidence of a private rendering, never a publication grant.
"""
import json
import subprocess
from pathlib import Path

from snapshot import plan, render_pair
from synthetic10 import ROOT, digest, need, read_tree, sha


def input_identity():
    """Capture bytes and replacement metadata before selection and after rendering."""
    import os
    result = {}
    paths = [ROOT / f for f in ("package.json", "package-lock.json", "astro.config.mjs",
                                "tsconfig.json", ".local/catalog.json")]
    for directory in ("src", "scripts", "variants", "content", ".local/public"):
        base = ROOT / directory
        need(base.is_dir() and not base.is_symlink() and not base.is_junction(), directory)
        for folder, dirs, names in os.walk(base, onerror=lambda e: need(False, str(e))):
            for name in dirs:
                d = Path(folder) / name
                need(not d.is_symlink() and not d.is_junction(), str(d))
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            paths.extend(Path(folder) / name for name in names)
    local = ROOT / ".local"
    need(not local.is_symlink() and not local.is_junction(), "local alias")
    for path in sorted(paths):
        before = path.stat(follow_symlinks=False)
        need(path.is_file() and not path.is_symlink() and before.st_nlink == 1, str(path))
        key = path.relative_to(ROOT).as_posix()
        value = digest(path.read_bytes())
        after = path.stat(follow_symlinks=False)
        need((before.st_ino, before.st_ctime_ns) == (after.st_ino, after.st_ctime_ns), key)
        result[key] = (value, before.st_ino, before.st_ctime_ns)
    return result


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
    initial = input_identity()
    catalog, content, assets, evidence = read_source()
    evidence["identity"] = initial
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


def verify_source_unchanged(expected_evidence):
    need(input_identity() == expected_evidence["identity"], "source changed during build")


def build_private():
    files, manifest, evidence = read_snapshot()
    site, result = render_pair(files, manifest, private_static=True)
    verify_source_unchanged(evidence)
    evidence["renderInputs"] = {k:v[0] for k,v in evidence.pop("identity").items()}
    selected = {name[7:] for name in files if name.startswith("public/")}
    outputs = result["outputs"]
    need({name for name in outputs if name.startswith("media/")} == selected, "media closure")
    referenced = {url[1:] for targets in result["edges"].values() for url in targets}
    need(all(name.endswith(".html") or name in {"sitemap.xml", "robots.txt"} or
             name in selected or (name in referenced and name.startswith("_astro/") and
                                  name.endswith((".css", ".js"))) for name in outputs), "unexpected output")
    record = dict(profile="PRIVATE_STATIC", release="HOLD", design="E",
                  snapshot=manifest, source=evidence, **result)
    from release_manifest import commit
    commit(site, record)
    return site
