"""Explicit, read-only GitHub refresh. Review before accepting content changes."""

from __future__ import annotations

import base64
import datetime
import hashlib
import json
import pathlib
import subprocess


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def api(path: str):
    return json.loads(
        subprocess.check_output(["gh", "api", "repos/n05a-design/" + path], text=True)
    )


def fetch_screenshot_spec(repo_slug: str, commit: str, rel_path: str) -> dict[str, str]:
    repo = f"n05a-design/{repo_slug}"
    meta = api(f"{repo_slug}/contents/{rel_path}?ref={commit}")
    blob_sha = meta["sha"]
    if not meta.get("content"):
        meta = api(f"{repo_slug}/git/blobs/{blob_sha}")
    data = base64.b64decode(meta["content"])
    sha256 = hashlib.sha256(data).hexdigest()
    algo = "sha256" if len(blob_sha) == 64 else "sha1"
    computed_blob = hashlib.new(algo, f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    require(computed_blob == blob_sha, f"Blob SHA mismatch for {repo}@{commit}:{rel_path}")
    return {
        "repo": repo,
        "commit": commit,
        "path": rel_path,
        "blobSha": blob_sha,
        "sha256": sha256,
    }


def main() -> None:
    screens = {
        "glide-to-do": "01_Repository/Glide/assets/marketing/1.4/glide-1.4-tag-en-dark.webp",
        "chess-and-chains": "marketing/screenshots/2026-11-26/main-cobalt-original.png",
    }
    rows = []
    for slug, title in [
        ("glide-to-do", "Glide"),
        ("keyless", "Keyless"),
        ("chess-and-chains", "Chess & Chains"),
        ("steps", "STEPS"),
    ]:
        repo = api(slug)
        require(not repo["private"], f"Refusing private repository: {slug}")
        names = [f["name"] for f in api(slug + "/contents")]
        releases = [
            r for r in api(slug + "/releases") if not r["draft"] and not r["prerelease"]
        ]
        head = api(slug + "/commits/" + repo["default_branch"])["sha"]
        screenshot = screens.get(slug)
        screenshots = (
            [fetch_screenshot_spec(slug, head, screenshot)] if screenshot else []
        )
        rows.append(
            {
                "id": slug,
                "title": title,
                "summary": repo["description"],
                "url": repo["html_url"],
                "tech": list(api(slug + "/languages")),
                "license": (repo["license"] or {}).get("spdx_id"),
                "docs": repo["html_url"] + "#readme" if "README.md" in names else None,
                "release": [r["html_url"] for r in releases],
                "downloads": [r["html_url"] for r in releases if r["assets"]],
                "head": head,
                "created": repo["created_at"][:10],
                "pushed": repo["pushed_at"][:10],
                "screenshots": screenshots,
                "status": "archived" if repo["archived"] else "repository",
                "checked": str(datetime.date.today()),
            }
        )
    pathlib.Path("content/projects.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    main()
