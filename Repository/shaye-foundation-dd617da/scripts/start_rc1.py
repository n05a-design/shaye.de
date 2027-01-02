"""Start the sealed private copy only. No package installation or working tree required."""
import hashlib
import sys
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parent


def verify():
    entries = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = ROOT / name
        if (not path.is_file() or path.resolve() != path or not path.is_relative_to(ROOT)
                or ".." in path.parts or path in entries
                or hashlib.sha256(path.read_bytes()).hexdigest() != digest):
            raise ValueError(f"Integritätsfehler bei {name}")
        entries.add(path)
    for name in ("serve_rc1.py", "start_rc1.py", "site-private/index.html",
                 "preview/E/system/index.html", "preview/R/index.html", "proof/reference.json"):
        if ROOT / name not in entries:
            raise ValueError(f"Pflichtdatei fehlt im Siegel – {name}")
    for folder in ("site-private", "preview", "proof"):
        for path in (ROOT / folder).rglob("*"):
            if path.is_symlink() or (path.is_file() and path not in entries):
                raise ValueError(f"Ungeprüfte Datei – {path.relative_to(ROOT)}")
    print(f"{len(entries)} Prüfsummen bestätigt", flush=True)


def main():
    if sys.version_info < (3, 9):
        raise SystemExit("Python ab 3.9 erforderlich")
    verify()
    if sys.argv[1:] == ["--check"]:
        return
    if sys.argv[1:]:
        raise SystemExit("Aufruf mit python3 start_rc1.py [--check]")
    sys.dont_write_bytecode = True
    from serve_rc1 import make_server

    # Bind both sockets before serving either root.
    with make_server(ROOT / "site-private", 4396) as site, make_server(
        ROOT / "preview/E", 4397, ROOT / "preview/R"
    ) as preview:
        Thread(target=preview.serve_forever, daemon=True).start()
        print("http://127.0.0.1:4396/  ·  http://127.0.0.1:4397/system/  ·  Ctrl+C beendet beide", flush=True)
        try:
            site.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            preview.shutdown()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Start abgebrochen – Dateien und Ports 4396/4397 prüfen. {exc}") from exc
