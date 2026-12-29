import sys, tempfile, hashlib, zipfile, stat
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from archive09 import unpack

with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    for case in (
        "ok",
        "missing",
        "extra",
        "traversal",
        "link",
        "case",
        "hash",
        "duplicate",
        "backslash",
    ):
        files = {
            k: b"{}"
            for k in (
                "package.json",
                "package-lock.json",
                "review/receipt08.json",
                "scripts/ci08.py",
                "fixture/catalog.json",
                "synthetic/index.html",
            )
        }
        files["STRUKTUR.txt"] = "\n".join(
            [*files, "STRUKTUR.txt", "SHA256SUMS.txt"]
        ).encode()
        files["SHA256SUMS.txt"] = "".join(
            hashlib.sha256(v).hexdigest() + "  " + k + "\n" for k, v in files.items()
        ).encode()
        if case == "missing":
            del files["package.json"]
        if case == "hash":
            files["package.json"] = b"bad"
        if case == "extra":
            files["unexpected"] = b"x"
        if case == "traversal":
            files["../escape"] = b"x"
        if case == "backslash":
            files["a\\b"] = b"x"
        if case == "case":
            files["PACKAGE.JSON"] = b"x"
        if case == "duplicate":
            files["SHA256SUMS.txt"] *= 2
        src = root / (case + ".zip")
        with zipfile.ZipFile(src, "w") as z:
            for name, v in files.items():
                i = zipfile.ZipInfo(name)
                if name == "package.json" and case == "link":
                    i.external_attr = stat.S_IFLNK << 16
                z.writestr(i, v)
        try:
            unpack(src, root / case)
        except ValueError:
            if case == "ok":
                raise
        else:
            if case != "ok":
                raise RuntimeError(case)
print("PASS 8 rejected archive mutations")
