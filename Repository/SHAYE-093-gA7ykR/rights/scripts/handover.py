"""Private, read-only inventory. Never load a supplied path from a peer manifest."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import unicodedata


def git(root, *args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-C", str(root), *args], text=True
    ).strip()


def selected(name):
    if re.fullmatch(r"studio-(private|fixture)-\d+", name):
        return False  # --test uses port-specific directories
    return (name.startswith(("studio-private", "studio-intake-", "backup-", "intake-",
                             "owner-", "attribution-", "Beleggruppen-", "SHAYE-Belege-",
                             "SHAYE-Entscheidungsentwurf", "preview-"))
            or name in {"inbox", "register", "living", "public", "external_cache",
                        "catalog.json", "raw.json", "cache_manifest.json", "media_registry.json",
                        "asset_disposition.csv", "url_matrix.csv", "content_migration.csv",
                        "scope09.json", "uses09.json", "Owner-Decision-Center.html",
                        "delta-rights.json", "studio-recovery.lock"})


def inventory(root):
    root = root.resolve(strict=True)
    if not (root / ".git").is_dir() or git(root, "rev-parse", "--show-object-format") != "sha256":
        raise ValueError("Expected standalone SHA-256 checkout")
    if json.loads((root / "package.json").read_bytes())["name"] != "shaye-foundation":
        raise ValueError("Wrong project")
    head = git(root, "rev-parse", "HEAD")
    records, seen = {}, set()

    def visit(path):
        key = unicodedata.normalize("NFC", path.relative_to(root).as_posix())
        if key.casefold() in seen or path.is_symlink() or path.is_junction():
            raise ValueError(f"Collision or link: {key}")
        seen.add(key.casefold())
        if path.is_dir():
            records[key] = "directory"
            for child in sorted(path.iterdir()):
                if child.name != ".DS_Store":
                    visit(child)
        elif path.is_file():
            with path.open("rb") as stream:
                records[key] = hashlib.file_digest(stream, "sha256").hexdigest()
        else:
            raise ValueError(f"Unsupported entry: {key}")

    visit(root / "content")
    local = root / ".local"
    if local.is_symlink() or local.is_junction():
        raise ValueError("Linked private root")
    for entry in sorted(local.iterdir()):
        if selected(entry.name):
            visit(entry)
    if git(root, "rev-parse", "HEAD") != head:
        raise ValueError("HEAD changed")
    return dict(schema=1, head=head, branch=git(root, "branch", "--show-current"),
                status=git(root, "status", "--porcelain", "-uall"),
                created=datetime.now(timezone.utc).isoformat(), files=records)


def differences(current, peer):
    if peer.get("schema") != 1 or not isinstance(peer.get("files"), dict):
        raise ValueError("Invalid manifest")
    a, b = current["files"], peer["files"]
    return dict(onlyHere=sorted(a.keys() - b.keys()), onlyPeer=sorted(b.keys() - a.keys()),
                changed=sorted(k for k in a.keys() & b.keys() if a[k] != b[k]),
                gitChanged=any(current[k] != peer[k] for k in ("head", "branch", "status")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    root = args.root.resolve()
    if output.is_relative_to(root) or any((p / ".git").exists() for p in output.parents):
        parser.error("Choose a private destination outside Git")
    result = inventory(root)
    if args.compare:
        result["comparison"] = differences(result, json.loads(args.compare.read_bytes()))
    with os.fdopen(os.open(output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600),
                   "w", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print("Private inventory", len(result["files"]), "entries. HOLD.")
    if any(result.get("comparison", {}).values()):
        raise SystemExit(2)
