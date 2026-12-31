"""Read-only review verification, optionally reconstructing a fresh private site."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parent


def require(condition, detail):
    if not condition:
        raise SystemExit("FAIL " + str(detail))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT / name).read_bytes())


def inventory(base):
    files = {}
    for p in base.rglob("*"):
        require(not p.is_symlink() and not p.is_junction(), p)
        if p.is_file():
            require(p.stat().st_nlink == 1, p)
            files[p.relative_to(base).as_posix()] = sha(p)
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--media", type=Path, help="Verified media directory with 606 originals")
    parser.add_argument("--dest", type=Path, help="New, unused directory outside the package")
    args = parser.parse_args()
    require(not args.dest or args.media, "--dest requires --media")
    tree = inventory(ROOT)
    tree.pop("SHA256SUMS")
    entries = (ROOT / "SHA256SUMS").read_text().splitlines()
    expected = {line[66:]:line[:64] for line in entries}
    require(len(entries)==len(expected) and tree==expected, "package inventory")
    a,b = [read(f"checks/manifest-{n}.json") for n in (1,2)]
    old = read("baseline.json")
    require(a==b and a["release"]=="HOLD" and a["profile"]=="PRIVATE_STATIC", "receipts")
    require(a["snapshot"]["uses"]==old["snapshot"]["uses"] and len(a["snapshot"]["uses"])==9324, "uses")
    require(len(a["outputs"])==656, "outputs")
    media = {k[6:]:v for k,v in a["outputs"].items() if k.startswith("media/")}
    require(len(media)==606 and media=={k[6:]:v for k,v in old["outputs"].items() if k.startswith("media/")}, "media")
    delta = read("delta.json")
    require(delta["changed"]==sorted(k for k,v in a["outputs"].items() if old["outputs"].get(k)!=v), "changed")
    require(delta["removed"]==sorted(set(old["outputs"])-set(a["outputs"])), "removed")
    bodies = inventory(ROOT/"product")
    require(bodies=={k:v for k,v in a["outputs"].items() if not k.startswith("media/")}, "non-media")
    for k,v in a["source"]["renderInputs"].items():
        if not k.startswith(".local/"):
            require(tree["source/"+k]==v,k)
    if args.media:
        require(inventory(args.media)==media, "original bytes")
        if args.dest:
            dest=args.dest.resolve()
            require(not dest.is_relative_to(ROOT) and not dest.exists(), "destination")
            dest.mkdir(mode=0o700)
            target=dest/"site-private"
            shutil.copytree(ROOT/"product",target)
            shutil.copytree(args.media,target/"media")
            require(inventory(target)==a["outputs"], "reconstructed bytes")
            shutil.copyfile(ROOT/"checks/manifest-1.json",dest/"manifest.json")
    print(json.dumps(dict(packageFiles=len(entries), productFiles=len(bodies), mediaFiles=len(media),
        originalBytesChecked=bool(args.media),release="HOLD",suite=read("checks/quality-register.json")["status"])))


if __name__ == "__main__":
    main()
