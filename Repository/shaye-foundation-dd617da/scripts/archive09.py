"""Exact membership before extraction. No links, aliases, dot segments or overwrite."""

from pathlib import Path
import hashlib, stat, sys, zipfile, unicodedata, re


def check(ok):
    if not ok:
        raise ValueError("unsafe or incomplete review")


def canonical(path):
    check(
        path == unicodedata.normalize("NFC", path)
        and not re.search(r"[\\:\x00-\x1f]", path)
    )
    for segment in path.split("/"):
        check(
            segment
            and not segment.endswith((" ", "."))
            and not re.fullmatch(
                r"(?i)(con|aux|nul|prn|com[1-9]|lpt[1-9])(\..*)?", segment
            )
        )
    return path.casefold()


def manifest(raw):
    entries = {}
    identities = set()
    for line in raw.decode().splitlines():
        sha, name = line.split("  ", 1)
        key = canonical(name)
        check(key not in identities and re.fullmatch("[a-f0-9]{64}", sha))
        entries[name] = sha
        identities.add(key)
    check(
        "SHA256SUMS.txt" not in entries
        and {
            "package.json",
            "package-lock.json",
            "review/receipt08.json",
            "synthetic/index.html",
            "scripts/ci08.py",
            "fixture/catalog.json",
            "STRUKTUR.txt",
        }
        <= entries.keys()
    )
    return entries


def validate(root):
    expected = manifest((root / "SHA256SUMS.txt").read_bytes())
    actual = set()
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if rel.parts[0] == "node_modules":
            continue
        check(not p.is_symlink())
        if p.is_dir():
            check(any(name.startswith(rel.as_posix() + "/") for name in expected))
            continue
        check(p.is_file() and p.stat().st_nlink == 1)
        actual.add(rel.as_posix())
    check(actual == set(expected) | {"SHA256SUMS.txt"})
    for key, h in expected.items():
        check(hashlib.sha256((root / key).read_bytes()).hexdigest() == h)


def unpack(src, target):
    check(not target.exists() and not target.is_symlink())
    with zipfile.ZipFile(src) as z:
        names = z.namelist()
        check(
            len(names) == len({canonical(n) for n in names})
            and sum(i.file_size for i in z.infolist()) < 250000000
        )
        for i in z.infolist():
            check(
                stat.S_IFMT(i.external_attr >> 16) in (0, stat.S_IFREG)
                and i.orig_filename == i.filename
            )
        entries = manifest(z.read("SHA256SUMS.txt"))
        check(
            set(names) == set(entries) | {"SHA256SUMS.txt"}
            and set(z.read("STRUKTUR.txt").decode().splitlines()) == set(names)
        )
        for k, h in entries.items():
            check(hashlib.sha256(z.read(k)).hexdigest() == h)
        target.mkdir()
        for n in names:
            p = target / n
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("xb") as f:
                f.write(z.read(n))
    validate(target)
    print("PASS archive", len(entries))


if __name__ == "__main__":
    unpack(Path(sys.argv[1]), Path(sys.argv[2]))
