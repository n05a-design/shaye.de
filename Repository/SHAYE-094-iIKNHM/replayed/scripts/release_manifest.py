"""A fresh build is pending until its checked receipt is committed."""
import json
import os
import tempfile
from pathlib import Path


def workspace(root, prefix):
    path = Path(tempfile.mkdtemp(dir=root / ".local", prefix=prefix))
    (path / "PENDING").write_text("HOLD: incomplete or unverified build\n", encoding="utf-8")
    return path


def commit(site, record):
    """Use a same-directory, no-overwrite commit on local APFS or NTFS."""
    from synthetic10 import digest, need, read_tree

    parent = site.parent
    target = parent / "manifest.json"
    pending = parent.parent / "PENDING"
    need(pending.is_file() and not pending.is_symlink(), "build state")
    need(record["outputs"] and record["outputs"] == {
        name: digest(body) for name, body in read_tree(site).items()
    }, "final bytes")
    data = json.dumps(record, sort_keys=True, indent=2, allow_nan=False).encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=parent, prefix=".manifest-", delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    try:
        need(temporary.read_bytes() == data and json.loads(data) == record, "receipt validation")
        # A hard link is atomic and refuses to replace even a concurrently created target.
        os.link(temporary, target)
    finally:
        temporary.unlink()
    # A crash before this point leaves the run ineligible even with a complete receipt.
    pending.unlink()


def indexing_policy(site, profile):
    """Only the explicit production decision may enable crawlers."""
    from bs4 import BeautifulSoup
    from synthetic10 import need

    enabled = profile.get("indexing", False)
    need(type(enabled) is bool and (not enabled or profile["origin"] == "https://shaye.de"), "indexing")
    for path in site.rglob("*.html"):
        doc = BeautifulSoup(path.read_bytes(), "html.parser")
        need(not doc.select("meta[name=robots]"), "unexpected robots metadata")
        rule = "index,follow" if enabled and path.name != "404.html" else "noindex,nofollow"
        doc.head.append(doc.new_tag("meta", attrs={"name": "robots", "content": rule}))
        path.write_text(str(doc), encoding="utf-8")
    if enabled:
        (site / "robots.txt").write_bytes(b"User-agent: *\nAllow: /\nSitemap: https://shaye.de/sitemap.xml\n")
