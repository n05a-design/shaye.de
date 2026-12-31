"""Static build verification for private SHAYE builds (D23, D24, R02).

Uses explicit exceptions (never Python assert) so all quality & security gates remain
fully active under `python -O`.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_refs import verify_css_urls, verify_local_refs


def require(condition: object, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    root = Path(os.environ.get("SHAYE_VERIFY_DIST", "dist")).resolve()
    catalog_path = Path(os.environ.get("SHAYE_CATALOG_FILE", ".local/catalog.json"))
    expectations_path = Path(os.environ.get("SHAYE_EXPECTATIONS", "tests/expectations.json"))
    policy_path = Path(os.environ.get("SHAYE_POLICY_FILE", "content/publication.json"))
    base = "https://preview.invalid"

    require(root.is_dir(), f"Build output directory missing: {root}")
    db = json.loads(catalog_path.read_text(encoding="utf8"))
    expectations = json.loads(expectations_path.read_text(encoding="utf8"))

    # 1. HTML structure, metadata, canonical, noindex, unique IDs, alt/width/height
    seen: set[str] = set()
    for f in sorted(root.rglob("*.html")):
        route = "/" + f.relative_to(root).as_posix().removesuffix("index.html")
        s = BeautifulSoup(f.read_text(encoding="utf8"), "html.parser")
        require(bool(s.title and s.title.text.strip()), f"Missing title on {route}")
        desc = s.select_one("meta[name=description]")
        require(bool(desc and desc.get("content", "").strip()), f"Missing description on {route}")
        canonical = s.select_one("link[rel=canonical]")
        require(bool(canonical and canonical.get("href") == base + route), f"Bad canonical on {route}")
        robots = s.select_one("meta[name=robots]")
        require(bool(robots and "noindex" in str(robots.get("content", ""))), f"Missing noindex on {route}")
        require(len(s.select("main")) == 1, f"Expected exactly 1 <main> on {route}")
        require(len(s.select("h1")) == 1, f"Expected exactly 1 <h1> on {route}")
        ids = [x["id"] for x in s.select("[id]")]
        require(len(ids) == len(set(ids)), f"Duplicate DOM id on {route}")
        for img in s.select("img[src]"):
            require(img.has_attr("alt"), f"Image missing alt on {route}: {img.get('src')}")
            require(bool(img.get("width") and img.get("height")), f"Image missing dimensions on {route}")
        for key, value in {"og:url":base+route,"og:type":"website","og:title":None,"og:description":None}.items():
            tags=s.select(f'meta[property="{key}"]')
            require(len(tags)==1 and tags[0].get('content','').strip() and (not value or tags[0]['content']==value), f"Social metadata {key} {route}")
        require(s.html.get("lang")=="de" and not s.select("[hreflang]"),f"Language {route}")
        seen.add(route)

    # 2. Local references, cross-page fragments, posters, object[data], srcset, CSS url(...)
    ref_errors = verify_local_refs(root, origin=base)
    require(not ref_errors, f"Local reference errors: {json.dumps(ref_errors, ensure_ascii=False)}")
    css_errors = verify_css_urls(root, origin=base)
    require(not css_errors, f"CSS url() errors: {json.dumps(css_errors, ensure_ascii=False)}")

    # 3. Sitemap matches built routes exactly
    require((root/"robots.txt").read_text()=="User-agent: *\nDisallow: /\n","Private robots policy")
    locs=[x.text for x in ET.parse(root/"sitemap.xml").iter() if x.tag.endswith("}loc")]
    require(sorted(locs)==sorted(base+r for r in seen), "Private sitemap origin or duplicate")
    sitemap_paths = {
        urlsplit(x.text).path
        for x in ET.parse(root / "sitemap.xml").iter()
        if x.tag.endswith("}loc") and x.text
    }
    require(seen == sitemap_paths, f"Sitemap mismatch: diff={seen ^ sitemap_paths}")

    # 4. Media allowlist, exact SHA-256 verification, dimensions, EXIF absence, silent video streams
    expected_media: set[str] = set()
    for a in db["media"].values():
        require(a["release"] == "HOLD", f"Non-HOLD media in private catalog: {a['id']}")
        for d in a["sizes"]:
            file_path = root / d["url"].lstrip("/")
            require(file_path.is_file() and not file_path.is_symlink(), f"Missing/symlink media: {d['url']}")
            with Image.open(file_path) as im:
                require(not im.getexif(), f"EXIF present in {d['url']}")
                require((im.width, im.height) == (d["width"], d["height"]), f"Dimension mismatch: {d['url']}")
            actual_sha = sha256_file(file_path)
            require(actual_sha == d["sha256"], f"Image output SHA mismatch for {d['url']}")
            expected_media.add(d["url"])

    for font in db["variants"]:
        require(font["release"] == "HOLD", f"Non-HOLD font in private catalog: {font['id']}")
        require(bool(font["codes"]), f"Empty cmap for font {font['id']}")
        font_url = f"/media/{font['id']}.woff2"
        file_path = root / font_url.lstrip("/")
        require(file_path.is_file() and not file_path.is_symlink(), f"Missing font: {font_url}")
        require(sha256_file(file_path) == font["sha256"], f"Font SHA mismatch: {font['id']}")
        expected_media.add(font_url)

    for video in db["videos"]:
        require(video["release"] == "HOLD", f"Non-HOLD video in private catalog: {video['id']}")
        vid_url = video["url"]
        file_path = root / vid_url.lstrip("/")
        require(file_path.is_file() and not file_path.is_symlink(), f"Missing video: {vid_url}")
        require(sha256_file(file_path) == video["outputSha256"], f"Video output SHA mismatch: {vid_url}")
        streams = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=codec_type",
                    "-of",
                    "json",
                    str(file_path),
                ],
                text=True,
            )
        )
        require(
            [s["codec_type"] for s in streams["streams"]] == ["video"],
            f"Video must have single silent video stream: {vid_url}",
        )
        expected_media.add(vid_url)

    actual_media = {"/media/" + f.name for f in (root / "media").iterdir()}
    require(expected_media == actual_media, f"Media inventory mismatch: {expected_media ^ actual_media}")

    # 5. Versioned expectation checks (no scattered magic numbers)
    require(len(seen) == expectations["htmlRoutes"], f"Route count {len(seen)} != {expectations['htmlRoutes']}")
    require(len(db["videos"]) == expectations["videos"], "Video count mismatch")
    require(len({x["id"] for x in db["variants"]}) == expectations["variants"], "Variant count mismatch")
    for kind, expected_count in expectations["collectionCounts"].items():
        actual_count = sum(x["kind"] == kind for x in db["pages"])
        require(actual_count == expected_count, f"Collection count mismatch for {kind}: {actual_count} != {expected_count}")
    series_photos = sum(len(x["images"]) for x in db["pages"] if x["kind"] == "series")
    require(series_photos == expectations["seriesPhotos"], f"Series photo count {series_photos} != {expectations['seriesPhotos']}")

    # 6. Publication policy remains empty
    policy = json.loads(policy_path.read_text(encoding="utf8"))
    require(
        not policy.get("approvedFiles") and not policy.get("approvedRoutes") and not policy.get("approvedAssets"),
        "Private preview publication policy must remain empty",
    )

    # 7. Refresh local media_registry.json (url_matrix.csv is managed solely by scripts/migration.py)
    if catalog_path.parent.name == ".local":
        (catalog_path.parent / "media_registry.json").write_text(
            json.dumps(
                {"images": db["media"], "fonts": db["variants"], "videos": db["videos"]},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf8",
        )

    print(
        f"PASS {len(seen)} routes, HTML+CSS refs, cross-page fragments, media SHA-256, "
        f"silent videos ({len(db['videos'])}), expectations ({expectations['version']}), release policy"
    )


if __name__ == "__main__":
    main()
