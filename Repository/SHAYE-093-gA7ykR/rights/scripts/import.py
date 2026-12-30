"""Private, read-only snapshot adapter. No discovery outside registered paths.

V0.4.0 hardening:
- Explicit fail-closed checks (no Python assert gates, D24)
- Cross-register hash agreement and per-physical-path verification before dedup (D19)
- Truncated 20-hex ID collision detection (D19)
- Per-use and per-alias rights tracking; strictest rights win (restricted > unknown > cleared, D20)
- Minimum derivative dimension >= 1, format allowlist, pixel limit, first-frame policy (D21)
- Versioned, output-hash-verified, atomic derivative cache with manifest (R02)
- Versioned external screenshot cache keyed by repo+commit+full-path+blobSha, no silent network (D31)
"""

from __future__ import annotations

import base64
import csv
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup
from fontTools.ttLib import TTFont
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = 50_000_000

RIGHTS_RANK = {"cleared": 0, "unknown": 1, "restricted": 2}
ALLOWED_IMAGE_FORMATS = {"WEBP", "PNG", "JPEG"}
MAX_PIXELS = 50_000_000

IMAGE_PIPELINE = {
    "version": "v2",
    "widths": [480, 960, 1800],
    "format": "WEBP",
    "quality": 88,
    "method": 4,
    "resampling": "LANCZOS",
    "exif_transpose": True,
    "strip_metadata": True,
    "frame_policy": "first",
    "min_dimension": 1,
    "max_pixels": MAX_PIXELS,
}
VIDEO_PIPELINE = {
    "version": "v2",
    "container": "webm",
    "video_codec": "copy",
    "audio": "none",
    "strip_metadata": True,
    "fflags": "+bitexact",
    "seekable_output": True,
    "poster_sec": "0.5",
}
FONT_PIPELINE = {
    "version": "v2",
    "format": "woff2",
    "validate_fvar": True,
    "extract_cmap": True,
}


def canonical_hash(obj: Any) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


IMAGE_PIPELINE_HASH = canonical_hash(IMAGE_PIPELINE)
VIDEO_PIPELINE_HASH = canonical_hash(VIDEO_PIPELINE)
FONT_PIPELINE_HASH = canonical_hash(FONT_PIPELINE)


def require(condition: Any, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha(data: bytes, digest: str = "sha1") -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    h = hashlib.new(digest)
    h.update(header)
    h.update(data)
    return h.hexdigest()


def strictest_rights(*values: str) -> str:
    result = "cleared"
    for val in values:
        require(val in RIGHTS_RANK, f"Invalid rights value: {val!r}")
        if RIGHTS_RANK[val] > RIGHTS_RANK[result]:
            result = val
    return result


def external_cache_key(repo: str, commit: str, path: str, blob_sha: str) -> str:
    return sha256_bytes(f"{repo}@{commit}:{path}:{blob_sha}".encode("utf-8"))


def atomic_write_bytes(target: Path, data: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp-", dir=str(target.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, target)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def atomic_write_json(target: Path, obj: Any) -> None:
    data = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8")
    atomic_write_bytes(target, data)


def load_cache_manifest(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"version": "v2", "entries": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("version") == "v2" and isinstance(data.get("entries"), dict):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return {"version": "v2", "entries": {}}


def compute_resized_dimensions(width: int, height: int, target_width: int) -> tuple[int, int]:
    require(width > 0 and height > 0, f"Invalid image dimensions: {width}x{height}")
    w = max(1, min(width, target_width))
    h = max(1, round(height * w / width))
    return w, h


def check_no_symlink_components(root: Path, rel_path: str) -> Path:
    parts = PurePathParts(rel_path)
    cur = root
    for part in parts:
        cur = cur / part
        if cur.is_symlink():
            raise ValueError(f"Symlink component rejected: {rel_path}")
    resolved = cur.resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes snapshot root: {rel_path}")
    return resolved


def PurePathParts(rel_path: str) -> list[str]:
    require(bool(rel_path) and not rel_path.startswith("/") and "\\" not in rel_path and "\0" not in rel_path, f"Invalid relative path: {rel_path!r}")
    parts = rel_path.split("/")
    require(all(p and p not in (".", "..") for p in parts), f"Unsafe path segments: {rel_path!r}")
    return parts


class MediaImporter:
    def __init__(
        self,
        root: Path,
        out: Path,
        cache_manifest_path: Path,
        assets: dict[str, dict[str, str]],
        rights: dict[str, dict[str, str]],
        fonts: dict[str, dict[str, str]] | None = None,
        sources: dict[str, dict[str, str]] | None = None,
        external_cache_dir: Path | None = None,
    ) -> None:
        self.root = root.resolve()
        self.out = out.resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        self.cache_manifest_path = cache_manifest_path
        self.cache_manifest = load_cache_manifest(cache_manifest_path)
        self.new_cache_entries: dict[str, dict[str, Any]] = {}
        self.assets = assets
        self.rights = rights
        self.fonts = fonts or {}
        self.sources = sources or {}
        self.external_cache_dir = external_cache_dir
        self.media: dict[str, dict[str, Any]] = {}
        self.id_to_sha256: dict[str, str] = {}
        self.verified_paths: dict[str, tuple[str, str]] = {}
        self.written_files: set[str] = set()

    def register_id(self, prefix: str, full_sha: str) -> str:
        require(bool(re.fullmatch(r"[0-9a-f]{64}", full_sha)), f"Invalid SHA-256: {full_sha!r}")
        ident = f"{prefix}-{full_sha[:20]}"
        prev = self.id_to_sha256.get(ident)
        if prev is not None and prev != full_sha:
            raise ValueError(f"Truncated ID collision for {ident}: {prev} != {full_sha}")
        self.id_to_sha256[ident] = full_sha
        return ident

    def verify_register_agreement(self, rel_path: str) -> tuple[str, str]:
        require(rel_path in self.rights, f"Path missing from rights_matrix: {rel_path}")
        r_sha = self.rights[rel_path]["sha256"]
        r_val = self.rights[rel_path]["rights"]
        require(r_val in RIGHTS_RANK, f"Invalid rights value for {rel_path}: {r_val!r}")
        if rel_path in self.assets:
            a_sha = self.assets[rel_path]["sha256"]
            require(a_sha == r_sha, f"Register SHA mismatch (asset vs rights) for {rel_path}: {a_sha} != {r_sha}")
        if rel_path in self.fonts:
            f_sha = self.fonts[rel_path]["sha256"]
            require(f_sha == r_sha, f"Register SHA mismatch (font vs rights) for {rel_path}: {f_sha} != {r_sha}")
        if rel_path in self.sources:
            s_sha = self.sources[rel_path]["sha256"]
            require(s_sha == r_sha, f"Register SHA mismatch (source vs rights) for {rel_path}: {s_sha} != {r_sha}")
        return r_sha, r_val

    def read_verified(self, rel_path: str) -> tuple[bytes, str, str]:
        expected_sha, right = self.verify_register_agreement(rel_path)
        target = check_no_symlink_components(self.root, rel_path)
        require(target.is_file(), f"Missing or non-file source: {rel_path}")
        data = target.read_bytes()
        actual_sha = sha256_bytes(data)
        require(actual_sha == expected_sha, f"Snapshot SHA mismatch for {rel_path}: {actual_sha} != {expected_sha}")
        self.verified_paths[rel_path] = (actual_sha, right)
        return data, actual_sha, right

    def _validate_image_bytes(self, data: bytes, label: str) -> tuple[Image.Image, str]:
        with Image.open(BytesIO(data)) as probe:
            fmt = (probe.format or "").upper()
            require(fmt in ALLOWED_IMAGE_FORMATS, f"Disallowed image format {fmt!r} for {label}")
            width, height = probe.size
            require(width > 0 and height > 0, f"Invalid image size {width}x{height} for {label}")
            require(width * height <= MAX_PIXELS, f"Image exceeds max pixel limit ({width}x{height}) for {label}")
            probe.verify()
        im = Image.open(BytesIO(data))
        if getattr(im, "is_animated", False) or getattr(im, "n_frames", 1) > 1:
            im.seek(0)
        im = ImageOps.exif_transpose(im).convert("RGBA")
        im.info.clear()
        return im, fmt

    def _is_valid_cached_webp(self, file_path: Path, rel_key: str, source_sha: str, expected_w: int, expected_h: int) -> dict[str, Any] | None:
        if file_path.is_symlink() or not file_path.is_file():
            return None
        entry = self.cache_manifest["entries"].get(rel_key)
        if not entry:
            return None
        if entry.get("source_sha256") != source_sha or entry.get("pipeline_hash") != IMAGE_PIPELINE_HASH:
            return None
        actual_sha = sha256_file(file_path)
        if actual_sha != entry.get("output_sha256"):
            return None
        try:
            with Image.open(file_path) as check_im:
                if (check_im.format or "").upper() != "WEBP":
                    return None
                if check_im.getexif():
                    return None
                if check_im.size != (expected_w, expected_h):
                    return None
                check_im.load()
        except Exception:
            return None
        return entry

    def _is_valid_cached_blob(self, file_path: Path, rel_key: str, source_sha: str, pipeline_hash: str) -> dict[str, Any] | None:
        if file_path.is_symlink() or not file_path.is_file():
            return None
        entry = self.cache_manifest["entries"].get(rel_key)
        if not entry:
            return None
        if entry.get("source_sha256") != source_sha or entry.get("pipeline_hash") != pipeline_hash:
            return None
        actual_sha = sha256_file(file_path)
        if actual_sha != entry.get("output_sha256"):
            return None
        return entry

    def image(self, p: str, use: str, data: bytes | None = None, source_rights: str | None = None) -> str:
        # Always verify every distinct physical source path before any deduplication (D19).
        if data is None:
            raw_bytes, actual_sha, right = self.read_verified(p)
            fmt_hint = self.assets[p]["format"] if p in self.assets else Path(p).suffix.lstrip(".")
        else:
            raw_bytes = data
            actual_sha = sha256_bytes(data)
            right = source_rights if source_rights is not None else "unknown"
            require(right in RIGHTS_RANK, f"Invalid rights value: {right!r}")
            fmt_hint = Path(p).suffix.lstrip(".")

        key = self.register_id("m", actual_sha)
        usage_entry = {
            "use": use,
            "path": p,
            "sha256": actual_sha,
            "rights": right,
            "release": "HOLD",
        }

        if key not in self.media:
            im, detected_fmt = self._validate_image_bytes(raw_bytes, p)
            sizes = []
            widths = sorted({max(1, min(im.width, v)) for v in IMAGE_PIPELINE["widths"]})
            for w in widths:
                rw, rh = compute_resized_dimensions(im.width, im.height, w)
                name = f"{key}-{rw}.webp"
                rel_key = f"media/{name}"
                dest = self.out / name
                cached = self._is_valid_cached_webp(dest, rel_key, actual_sha, rw, rh)
                if cached is not None:
                    out_sha = cached["output_sha256"]
                    out_bytes = cached["bytes"]
                    self.new_cache_entries[rel_key] = cached
                else:
                    buf = BytesIO()
                    resized = im.resize((rw, rh), Image.Resampling.LANCZOS)
                    resized.save(
                        buf,
                        format="WEBP",
                        quality=IMAGE_PIPELINE["quality"],
                        method=IMAGE_PIPELINE["method"],
                    )
                    webp_bytes = buf.getvalue()
                    out_sha = sha256_bytes(webp_bytes)
                    out_bytes = len(webp_bytes)
                    atomic_write_bytes(dest, webp_bytes)
                    self.new_cache_entries[rel_key] = {
                        "kind": "image",
                        "source_sha256": actual_sha,
                        "pipeline_hash": IMAGE_PIPELINE_HASH,
                        "output_sha256": out_sha,
                        "bytes": out_bytes,
                        "width": rw,
                        "height": rh,
                        "format": "WEBP",
                    }
                self.written_files.add(name)
                sizes.append(
                    {
                        "width": rw,
                        "height": rh,
                        "url": "/media/" + name,
                        "sha256": out_sha,
                        "bytes": out_bytes,
                    }
                )
            self.media[key] = {
                "id": key,
                "sha256": actual_sha,
                "original": p,
                "format": detected_fmt.lower() or fmt_hint.lower(),
                "uses": [],
                "aliases": [],
                "usages": [],
                "sizes": sizes,
                "rights": right,
                "release": "HOLD",
            }
        else:
            require(
                self.media[key]["sha256"] == actual_sha,
                f"SHA mismatch on deduplicated key {key}: {self.media[key]['sha256']} != {actual_sha}",
            )

        item = self.media[key]
        if use not in item["uses"]:
            item["uses"].append(use)
        if p not in item["aliases"]:
            item["aliases"].append(p)
        if usage_entry not in item["usages"]:
            item["usages"].append(usage_entry)
        item["rights"] = strictest_rights(item["rights"], right)
        return key

    def font(self, rel_path: str, parent: str, name: str) -> dict[str, Any]:
        raw_bytes, actual_sha, right = self.read_verified(rel_path)
        require(rel_path in self.fonts, f"Font missing from font_registry: {rel_path}")
        meta = self.fonts[rel_path]
        require(meta["sha256"] == actual_sha, f"Font registry SHA mismatch: {rel_path}")
        fid = self.register_id("f", actual_sha)
        file_name = f"{fid}.woff2"
        rel_key = f"media/{file_name}"
        dest = self.out / file_name
        cached = self._is_valid_cached_blob(dest, rel_key, actual_sha, FONT_PIPELINE_HASH)
        if cached is not None:
            out_sha = cached["output_sha256"]
            self.new_cache_entries[rel_key] = cached
        else:
            atomic_write_bytes(dest, raw_bytes)
            out_sha = actual_sha
            self.new_cache_entries[rel_key] = {
                "kind": "font",
                "source_sha256": actual_sha,
                "pipeline_hash": FONT_PIPELINE_HASH,
                "output_sha256": out_sha,
                "bytes": len(raw_bytes),
                "format": "WOFF2",
            }
        self.written_files.add(file_name)
        with TTFont(dest) as tt:
            cmap = sorted(
                cp
                for cp in tt.getBestCmap()
                if chr(cp).isprintable() and not chr(cp).isspace()
            )
            actual_axes = (
                {
                    v.axisTag: [v.minValue, v.defaultValue, v.maxValue]
                    for v in tt["fvar"].axes
                }
                if "fvar" in tt
                else {}
            )
            expected_axes = json.loads(meta["axes"])
            require(actual_axes == expected_axes, f"Axis mismatch for {name}: {actual_axes} != {expected_axes}")
        return {
            "id": fid,
            "codes": cmap,
            "parent": parent,
            "name": name,
            "original": rel_path,
            "sha256": actual_sha,
            "outputSha256": out_sha,
            "axes": expected_axes,
            "version": meta["version"],
            "rights": right,
            "release": "HOLD",
        }

    def video(self, rel_path: str, use: str) -> tuple[dict[str, Any], str]:
        raw_bytes, actual_sha, right = self.read_verified(rel_path)
        vid = self.register_id("v", actual_sha)
        file_name = f"{vid}.webm"
        rel_key = f"media/{file_name}"
        dest = self.out / file_name
        cached = self._is_valid_cached_blob(dest, rel_key, actual_sha, VIDEO_PIPELINE_HASH)
        if cached is not None and cached.get("duration", 0) > 0 and cached.get("codec"):
            out_sha = cached["output_sha256"]
            duration = float(cached["duration"])
            codec = str(cached["codec"])
            # Still verify stream list on cache hit via ffprobe
            probe = self._probe_video(dest)
            require(probe["codec_types"] == ["video"], f"Cached video streams invalid for {file_name}: {probe['codec_types']}")
            self.new_cache_entries[rel_key] = cached
        else:
            fd, tmp_name = tempfile.mkstemp(prefix=".tmp-", suffix=".webm", dir=str(self.out))
            os.close(fd)
            tmp_path = Path(tmp_name)
            try:
                subprocess.run(
                    [
                        "ffmpeg",
                        "-y",
                        "-loglevel",
                        "error",
                        "-i",
                        "pipe:0",
                        "-map",
                        "0:v:0",
                        "-an",
                        "-map_metadata",
                        "-1",
                        "-c:v",
                        "copy",
                        "-fflags",
                        "+bitexact",
                        "-f",
                        "webm",
                        str(tmp_path),
                    ],
                    input=raw_bytes,
                    check=True,
                )
                probe = self._probe_video(tmp_path)
                require(probe["codec_types"] == ["video"], f"Video streams invalid for {file_name}: {probe['codec_types']}")
                duration = float(probe["duration"])
                codec = str(probe["codec"])
                require(duration > 0, f"Video duration must be > 0 for {file_name}")
                out_bytes = tmp_path.stat().st_size
                out_sha = sha256_file(tmp_path)
                os.replace(tmp_path, dest)
            except Exception:
                tmp_path.unlink(missing_ok=True)
                raise
            self.new_cache_entries[rel_key] = {
                "kind": "video",
                "source_sha256": actual_sha,
                "pipeline_hash": VIDEO_PIPELINE_HASH,
                "output_sha256": out_sha,
                "bytes": out_bytes,
                "duration": duration,
                "codec": codec,
                "format": "WEBM",
            }
        self.written_files.add(file_name)
        frame = subprocess.check_output(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-i",
                "pipe:0",
                "-ss",
                VIDEO_PIPELINE["poster_sec"],
                "-frames:v",
                "1",
                "-f",
                "image2pipe",
                "-vcodec",
                "png",
                "pipe:1",
            ],
            input=raw_bytes,
        )
        poster = self.image(rel_path + ".png", use, frame, source_rights=right)
        return (
            {
                "id": vid,
                "url": "/media/" + file_name,
                "original": rel_path,
                "sha256": actual_sha,
                "outputSha256": out_sha,
                "duration": round(duration, 3),
                "codec": codec,
                "poster": poster,
                "rights": right,
                "release": "HOLD",
            },
            poster,
        )

    @staticmethod
    def _probe_video(file_path: Path) -> dict[str, Any]:
        info = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=codec_type,codec_name:format=duration",
                    "-of",
                    "json",
                    str(file_path),
                ],
                text=True,
            )
        )
        streams = info.get("streams", [])
        codec_types = [s.get("codec_type") for s in streams]
        codec = streams[0].get("codec_name", "") if streams else ""
        dur_raw = info.get("format", {}).get("duration")
        duration = float(dur_raw) if dur_raw is not None else 0.0
        return {"codec_types": codec_types, "codec": codec, "duration": duration}

    def external_screenshot(
        self,
        spec: dict[str, str],
        slug: str,
        refresh_external: bool = False,
        legacy_cache_dir: Path | None = None,
    ) -> str:
        require(self.external_cache_dir is not None, "external_cache_dir not configured")
        repo = spec["repo"]
        commit = spec["commit"]
        rel_path = spec["path"]
        expected_blob = spec["blobSha"]
        expected_sha256 = spec["sha256"]
        require(bool(re.fullmatch(r"[0-9a-f]{40,64}", commit)), f"Invalid commit SHA: {commit}")
        require(bool(re.fullmatch(r"[0-9a-f]{40,64}", expected_blob)), f"Invalid blob SHA: {expected_blob}")
        require(bool(re.fullmatch(r"[0-9a-f]{64}", expected_sha256)), f"Invalid screenshot SHA-256: {expected_sha256}")
        blob_algo = "sha256" if len(expected_blob) == 64 else "sha1"

        self.external_cache_dir.mkdir(parents=True, exist_ok=True)
        ext = Path(rel_path).suffix.lower() or ".bin"
        key = external_cache_key(repo, commit, rel_path, expected_blob)
        cache_file = self.external_cache_dir / f"{key}{ext}"

        if cache_file.exists():
            require(not cache_file.is_symlink() and cache_file.is_file(), f"Invalid external cache file: {cache_file}")
            data = cache_file.read_bytes()
        elif legacy_cache_dir is not None and (legacy_cache_dir / f"{commit}-{Path(rel_path).name}").is_file():
            legacy_file = legacy_cache_dir / f"{commit}-{Path(rel_path).name}"
            data = legacy_file.read_bytes()
            require(sha256_bytes(data) == expected_sha256, f"Legacy external cache SHA mismatch: {legacy_file.name}")
            require(git_blob_sha(data, blob_algo) == expected_blob, f"Legacy external cache blob mismatch: {legacy_file.name}")
            self._validate_image_bytes(data, rel_path)
            atomic_write_bytes(cache_file, data)
        elif refresh_external:
            meta = json.loads(
                subprocess.check_output(
                    ["gh", "api", f"repos/{repo}/contents/{rel_path}?ref={commit}"],
                    text=True,
                )
            )
            require(meta.get("sha") == expected_blob, f"Remote blob SHA mismatch for {repo}:{rel_path}")
            if not meta.get("content"):
                meta = json.loads(
                    subprocess.check_output(
                        ["gh", "api", f"repos/{repo}/git/blobs/{meta['sha']}"],
                        text=True,
                    )
                )
            data = base64.b64decode(meta["content"])
            require(sha256_bytes(data) == expected_sha256, f"Downloaded SHA mismatch for {repo}:{rel_path}")
            require(git_blob_sha(data, blob_algo) == expected_blob, f"Downloaded blob mismatch for {repo}:{rel_path}")
            self._validate_image_bytes(data, rel_path)
            atomic_write_bytes(cache_file, data)
        else:
            raise ValueError(
                f"External screenshot cache miss for {repo}@{commit}:{rel_path} (run with --refresh-external to fetch)"
            )

        actual_sha = sha256_bytes(data)
        actual_blob = git_blob_sha(data, blob_algo)
        require(actual_sha == expected_sha256, f"External cache SHA mismatch for {repo}@{commit}:{rel_path}")
        require(actual_blob == expected_blob, f"External cache blob mismatch for {repo}@{commit}:{rel_path}")
        self._validate_image_bytes(data, rel_path)

        source_url = f"https://github.com/{repo}/blob/{commit}/{rel_path}"
        return self.image(source_url, slug, data, source_rights="unknown")

    def finalize_cache(self, prune_orphans: bool = True) -> None:
        if prune_orphans:
            for existing in list(self.out.iterdir()):
                if existing.name not in self.written_files:
                    existing.unlink()
        atomic_write_json(
            self.cache_manifest_path,
            {"version": "v2", "entries": dict(sorted(self.new_cache_entries.items()))},
        )


def table(q: Path, name: str) -> list[dict[str, str]]:
    with (q / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main(argv: list[str] | None = None) -> None:
    args = list(sys.argv[1:] if argv is None else argv)
    refresh_external = "--refresh-external" in args
    args = [a for a in args if a != "--refresh-external"]

    local = Path(os.environ.get("SHAYE_LOCAL_DIR", ".local"))
    local.mkdir(parents=True, exist_ok=True)
    q = Path(args[0] if args else (local / "source").read_text(encoding="utf8").strip()).resolve()
    root = q / "snapshot/2026-12-25"
    out = local / "public/media"
    out.mkdir(parents=True, exist_ok=True)

    assets = {x["path"]: x for x in table(q, "asset_matrix.csv")}
    rights = {x["path"]: x for x in table(q, "rights_matrix.csv")}
    fonts = {x["path"]: x for x in table(q, "font_registry.csv")}
    sources = {x["path"]: x for x in table(q, "component_inventory.csv")}
    edges = json.loads((q / "dependency_graph.json").read_text(encoding="utf8"))["edges"]
    refs = {(e[0], e[3]) for e in edges if e[4] == "resolved"}

    importer = MediaImporter(
        root=root,
        out=out,
        cache_manifest_path=local / "cache_manifest.json",
        assets=assets,
        rights=rights,
        fonts=fonts,
        sources=sources,
        external_cache_dir=local / "external_cache",
    )

    raw: dict[str, Any] = {}
    pages: list[dict[str, Any]] = []
    variants: list[dict[str, Any]] = []
    downloads: list[dict[str, Any]] = []

    def load_page(slug: str, title: str, kind: str, prefix: str) -> None:
        path = slug + "/index.html"
        require(path in sources, f"Source page missing from component_inventory: {path}")
        html_bytes, _, page_right = importer.read_verified(path)
        soup = BeautifulSoup(html_bytes.decode("utf-8-sig"), "html.parser")
        raw[slug] = {
            "source": path,
            "sha256": sources[path]["sha256"],
            "blocks": list(
                dict.fromkeys(
                    x.get_text(" ", strip=True) for x in soup.select("h1,h2,h3,p")
                )
            ),
        }
        intro = soup.select_one("p")
        text = " ".join(intro.get_text(" ", strip=True).split()) if intro else ""
        # Preserve the source in raw.json, normalise legacy font substitutions only for display.
        text = (
            text.replace("Schriƒentwicklung", "Schriftentwicklung")
            .replace("Anmutun g", "Anmutung")
            .replace(" ,", ",")
        )
        if slug == "oase":
            text = text.removesuffix("Hier ausprobieren.").strip()
        text = text.removesuffix("Jetzt hier ausprobieren.").strip()
        pics: list[str] = []
        for tag in soup.select("img[src]"):
            p = posixpath.normpath(slug + "/" + tag["src"])
            if not re.fullmatch(prefix + r"\d*\.webp", Path(p).name):
                continue
            if (path, p) not in refs:
                print("Excluded unresolved", p)
                continue
            key = importer.image(p, slug)
            if key not in pics:
                pics.append(key)
        pages.append(
            {
                "id": slug.replace("/", "-"),
                "slug": slug,
                "title": title,
                "kind": kind,
                "summary": text,
                "images": pics,
                "stage": "normalized",
                "rights": page_right,
                "source": path,
            }
        )

    for slug, title, p in [
        ("jennifer-subke", "Jennifer Subke", "jenny"),
        ("walk-on", "Walk On", "walk-on"),
        ("digitale-skulptur", "Digitale Skulptur", "unused"),
        ("alarmstufe-brot", "Alarmstufe Brot", "brot"),
        ("frontend-magazin", "Frontend Magazin", "frontend-magazin"),
        ("kinderbuch", "Shai · Kinderbuch", "kinderbuch"),
        ("poster-und-prints", "Poster und Prints", "(?:print|poster)"),
        ("logos", "Logos", "logo"),
        ("shaye", "Die Bedeutung von Shai", "shaye"),
        ("shaye-design", "SHAYE Design", "shaye-design"),
        ("oase", "Oase", "oase"),
        ("state-of-the-x", "State of the Unknown", "sotx"),
    ]:
        load_page(slug, title, "case", p)

    for slug in ["architektur", "landschaft", "portrait", "streetart", "tierfotografie"]:
        load_page(slug, slug.capitalize(), "series", slug)

    for slug, title, names in [
        ("rift", "Rift", ["se-rift-variable", "rift", "rift-animation"]),
        ("opaque", "Opaque", ["se-opaque-regular"]),
        ("frontend", "Frontend", ["se-frontend-regular"]),
        (
            "ulmer-fraktur",
            "Ulmer Fraktur",
            [
                "UlmerFraktur",
                "UlmerFraktur-Regular",
                "UlmerFraktur-Bold",
                "UlmerFraktur-Contrast",
                "UlmerFraktur-Filled",
            ],
        ),
    ]:
        load_page(slug, title, "family", slug)
        for name in names:
            p = next(
                k
                for k in fonts
                if k.endswith("/" + name + ".woff2")
                and (
                    k.startswith("css/")
                    or k.startswith("products/shaye_ulmer_fraktur_demo/")
                )
            )
            variants.append(importer.font(p, slug, name))

    for p, a in assets.items():
        if p.startswith("products/") and p.endswith(".rar"):
            _, right = importer.verify_register_agreement(p)
            downloads.append(
                {
                    "id": Path(p).stem.replace("_", "-"),
                    "name": Path(p).name,
                    "bytes": int(a["bytes"]),
                    "sha256": a["sha256"],
                    "rights": strictest_rights(right, "restricted"),
                }
            )

    for slug in [
        "branding",
        "balance",
        "design-thinking",
        "farbenlehre",
        "hierarchie",
        "marketing",
        "styleguide",
    ]:
        load_page("blog/" + slug, slug.replace("-", " ").title(), "post", slug)

    load_page("tim", "Tim von Trostorff", "profile", "tim")

    for slug in [
        "c01-fullpage-mit-buttons",
        "c01-fullpage-mit-text",
        "c03-fullpage",
        "c05-picture-fullscreen-test",
        "variable-font",
        "showcase",
        "live",
    ]:
        load_page(slug, slug.replace("-", " "), "experiment", "unused")

    def item(slug: str) -> dict[str, Any]:
        return next(x for x in pages if x["slug"] == slug)

    supplements = {
        "streetart": ["streetart14", "streetart17", "streetart", "bild4"],
        "tierfotografie": ["tierfotografie14"],
    }
    for slug, names in supplements.items():
        for name in names:
            key = importer.image("webp/" + name + ".webp", slug)
            if key not in item(slug)["images"]:
                item(slug)["images"].append(key)

    videos: list[dict[str, Any]] = []
    for n in ["", 1, 2, 3, 4, 5, 6]:
        p = f"digitale-skulptur/webm/digitale-skulptur{n}.webm"
        if ("digitale-skulptur/index.html", p) not in refs:
            continue
        vid_entry, poster = importer.video(p, "digitale-skulptur")
        if poster not in item("digitale-skulptur")["images"]:
            item("digitale-skulptur")["images"].append(poster)
        videos.append(vid_entry)

    shots: dict[str, str] = {}
    for project in json.loads(Path("content/projects.json").read_text(encoding="utf8")):
        for spec in project["screenshots"]:
            slug = project["id"]
            require(slug in ("glide-to-do", "chess-and-chains"), f"Unexpected screenshot project: {slug}")
            require(isinstance(spec, dict), f"Screenshot spec must be structured object for {slug}")
            shots[slug] = importer.external_screenshot(
                spec,
                slug,
                refresh_external=refresh_external,
                legacy_cache_dir=local,
            )

    importer.finalize_cache(prune_orphans=True)

    atomic_write_json(local / "raw.json", raw)
    atomic_write_json(
        local / "catalog.json",
        {
            "pages": pages,
            "media": importer.media,
            "variants": variants,
            "downloads": downloads,
            "videos": videos,
            "shots": shots,
        },
    )
    atomic_write_json(local / "url-source.json", table(q, "url_matrix.csv"))
    (local / "source").write_text(str(q), encoding="utf8")

    print(
        len(importer.media),
        "images",
        len(variants),
        "fonts",
        len(videos),
        "videos",
        len(importer.verified_paths),
        "verified source paths",
    )


if __name__ == "__main__":
    main()
