"""Generate a 100% synthetic, runnable fixture catalog + assets for independent builds (R08).

Creates no private SHAYE media or personal data. Produces:
- Mini WebP images (Pillow)
- Mini WOFF2 variable font with wght/wdth/rift/FUTR/SRIF axes (fontTools)
- Mini silent VP8 WebM video (ffmpeg)
- Matching catalog.json and content/*.json files valid against src/lib/schema.ts
"""

from __future__ import annotations

import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._f_v_a_r import Axis, table__f_v_a_r
from PIL import Image


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def make_webp(color: str, size: tuple[int, int]) -> tuple[bytes, int, int]:
    im = Image.new("RGB", size, color)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=85)
    return buf.getvalue(), size[0], size[1]


def make_variable_woff2() -> tuple[bytes, str, dict[str, list[float]], list[int]]:
    glyphs = [".notdef", "space", "A", "B", "a", "b", "0", "1", "2", "3", "S", "H", "Y", "E", "R", "i", "f", "t"]
    cmap = {
        ord(" "): "space",
        **{ord(ch): ch for ch in glyphs[2:]},
    }
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(glyphs)
    fb.setupCharacterMap(cmap)
    pen = TTGlyphPen(None)
    pen.moveTo((50, 0))
    pen.lineTo((450, 0))
    pen.lineTo((450, 700))
    pen.lineTo((50, 700))
    pen.closePath()
    rect = pen.glyph()
    empty = TTGlyphPen(None).glyph()
    fb.setupGlyf({g: empty if g in (".notdef", "space") else rect for g in glyphs})
    fb.setupHorizontalMetrics({g: (500, 50) for g in glyphs})
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable({"familyName": "FixtureRift", "styleName": "Regular"})
    fb.setupOS2()
    fb.setupPost()
    fvar = table__f_v_a_r()
    axes_spec = [
        ("wght", 100.0, 400.0, 900.0),
        ("wdth", 0.0, 0.0, 100.0),
        ("rift", 0.0, 0.0, 100.0),
        ("FUTR", 0.0, 0.0, 100.0),
        ("SRIF", 0.0, 0.0, 100.0),
    ]
    for tag, lo, dflt, hi in axes_spec:
        ax = Axis()
        ax.axisTag = tag
        ax.minValue = lo
        ax.defaultValue = dflt
        ax.maxValue = hi
        fvar.axes.append(ax)
    fb.font["fvar"] = fvar
    buf = io.BytesIO()
    fb.font.flavor = "woff2"
    fb.font.save(buf)
    raw = buf.getvalue()
    with TTFont(io.BytesIO(raw)) as check:
        codes = sorted(cp for cp in check.getBestCmap() if chr(cp).isprintable() and not chr(cp).isspace())
    axes_map = {tag: [lo, dflt, hi] for tag, lo, dflt, hi in axes_spec}
    return raw, sha256_bytes(raw), axes_map, codes


def make_silent_webm(target_path: Path) -> tuple[bytes, str, float, str]:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=#121212:s=160x90:d=1.2",
            "-an",
            "-c:v",
            "libvpx",
            "-b:v",
            "100k",
            "-fflags",
            "+bitexact",
            "-f",
            "webm",
            str(target_path),
        ],
        check=True,
    )
    data = target_path.read_bytes()
    return data, sha256_bytes(data), 1.2, "vp8"


def build_fixture(dest: Path) -> None:
    pub_media = dest / "public" / "media"
    content_dir = dest / "content"
    pub_media.mkdir(parents=True, exist_ok=True)
    content_dir.mkdir(parents=True, exist_ok=True)

    # Create 2 synthetic images
    img1_bytes, w1, h1 = make_webp("#fedb43", (480, 320))
    img1_sha = sha256_bytes(img1_bytes)
    img1_id = "m-" + img1_sha[:20]
    img1_url = f"/media/{img1_id}-{w1}.webp"
    (pub_media / f"{img1_id}-{w1}.webp").write_bytes(img1_bytes)

    img2_bytes, w2, h2 = make_webp("#4e7b96", (480, 320))
    img2_sha = sha256_bytes(img2_bytes)
    img2_id = "m-" + img2_sha[:20]
    img2_url = f"/media/{img2_id}-{w2}.webp"
    (pub_media / f"{img2_id}-{w2}.webp").write_bytes(img2_bytes)

    # Create 1 synthetic variable WOFF2
    font_bytes, font_sha, font_axes, font_codes = make_variable_woff2()
    font_id = "f-" + font_sha[:20]
    (pub_media / f"{font_id}.woff2").write_bytes(font_bytes)

    # Create 1 synthetic silent WebM
    tmp_vid = dest / "_tmp.webm"
    vid_bytes, vid_sha, vid_dur, vid_codec = make_silent_webm(tmp_vid)
    vid_id = "v-" + vid_sha[:20]
    vid_url = f"/media/{vid_id}.webm"
    tmp_vid.replace(pub_media / f"{vid_id}.webm")

    def media_obj(mid: str, sha: str, w: int, h: int, url: str, raw_b: bytes, use: str):
        return {
            "id": mid,
            "sha256": sha,
            "original": f"fixture/{mid}.webp",
            "format": "webp",
            "uses": [use],
            "aliases": [f"fixture/{mid}.webp"],
            "usages": [{"use": use, "path": f"fixture/{mid}.webp", "sha256": sha, "rights": "unknown", "release": "HOLD"}],
            "rights": "unknown",
            "release": "HOLD",
            "sizes": [{"width": w, "height": h, "url": url, "sha256": sha, "bytes": len(raw_b)}],
        }

    catalog = {
        "pages": [
            {"id": "oase", "slug": "oase", "title": "Oase Fixture", "kind": "case", "summary": "Synthetischer Fallstudien-Test.", "stage": "normalized", "rights": "unknown", "images": [img1_id, img2_id], "source": "fixture/oase.html"},
            {"id": "architektur", "slug": "architektur", "title": "Architektur", "kind": "series", "summary": "Synthetische Fotoserie.", "stage": "normalized", "rights": "unknown", "images": [img1_id, img2_id], "source": "fixture/architektur.html"},
            {"id": "rift", "slug": "rift", "title": "Rift", "kind": "family", "summary": "Synthetische Schriftfamilie.", "stage": "normalized", "rights": "unknown", "images": [img1_id], "source": "fixture/rift.html"},
            {"id": "opaque", "slug": "opaque", "title": "Opaque", "kind": "family", "summary": "Zweite Schriftfamilie.", "stage": "normalized", "rights": "unknown", "images": [img2_id], "source": "fixture/opaque.html"},
            {"id": "blog-farbenlehre", "slug": "blog/farbenlehre", "title": "Farbenlehre", "kind": "post", "summary": "Synthetischer Journal-Beitrag.", "stage": "normalized", "rights": "unknown", "images": [img1_id], "source": "fixture/farbenlehre.html"},
            {"id": "tim", "slug": "tim", "title": "Fixture Profil", "kind": "profile", "summary": "Anonymisiertes Profil.", "stage": "normalized", "rights": "unknown", "images": [img2_id], "source": "fixture/tim.html"},
            {"id": "variable-font", "slug": "variable-font", "title": "Variable Font", "kind": "experiment", "summary": "Bewegungsstudie.", "stage": "normalized", "rights": "unknown", "images": [], "source": "fixture/variable-font.html"},
        ],
        "media": {
            img1_id: media_obj(img1_id, img1_sha, w1, h1, img1_url, img1_bytes, "oase"),
            img2_id: media_obj(img2_id, img2_sha, w2, h2, img2_url, img2_bytes, "architektur"),
        },
        "variants": [
            {"id": font_id, "parent": "rift", "name": "FixtureRiftVar", "original": "fixture/rift.woff2", "version": "1.0-fixture", "sha256": font_sha, "outputSha256": font_sha, "rights": "unknown", "release": "HOLD", "codes": font_codes, "axes": font_axes},
            {"id": font_id, "parent": "opaque", "name": "FixtureOpaqueRef", "original": "fixture/opaque.woff2", "version": "1.0-fixture", "sha256": font_sha, "outputSha256": font_sha, "rights": "unknown", "release": "HOLD", "codes": font_codes, "axes": font_axes},
        ],
        "downloads": [
            {"id": "fixture-demo", "name": "fixture_demo.rar", "bytes": 1024, "sha256": "0" * 64, "rights": "restricted"},
        ],
        "videos": [
            {"id": vid_id, "url": vid_url, "original": "fixture/clip.webm", "sha256": vid_sha, "outputSha256": vid_sha, "duration": vid_dur, "codec": vid_codec, "poster": img1_id, "rights": "unknown", "release": "HOLD"},
        ],
        "shots": {},
    }

    # Ensure unique variant IDs by generating a second distinct font for opaque
    font2_bytes, font2_sha, font2_axes, font2_codes = make_variable_woff2()
    # Add an extra glyph? Simply make a distinct second font with different nameTable.
    fb2 = FontBuilder(1000, isTTF=True)
    glyphs2 = [".notdef", "space", "O", "P", "A", "Q", "U", "E"]
    fb2.setupGlyphOrder(glyphs2)
    fb2.setupCharacterMap({ord(" "): "space", **{ord(c): c for c in glyphs2[2:]}})
    pen2 = TTGlyphPen(None)
    pen2.moveTo((100, 0)); pen2.lineTo((400, 0)); pen2.lineTo((400, 650)); pen2.lineTo((100, 650)); pen2.closePath()
    g_rect = pen2.glyph()
    g_empty = TTGlyphPen(None).glyph()
    fb2.setupGlyf({g: g_empty if g in (".notdef", "space") else g_rect for g in glyphs2})
    fb2.setupHorizontalMetrics({g: (500, 100) for g in glyphs2})
    fb2.setupHorizontalHeader(ascent=800, descent=-200)
    fb2.setupNameTable({"familyName": "FixtureOpaque", "styleName": "Regular"})
    fb2.setupOS2()
    fb2.setupPost()
    buf2 = io.BytesIO(); fb2.font.flavor = "woff2"; fb2.font.save(buf2)
    f2_bytes = buf2.getvalue()
    f2_sha = sha256_bytes(f2_bytes)
    f2_id = "f-" + f2_sha[:20]
    (pub_media / f"{f2_id}.woff2").write_bytes(f2_bytes)
    with TTFont(io.BytesIO(f2_bytes)) as ck2:
        f2_codes = sorted(cp for cp in ck2.getBestCmap() if chr(cp).isprintable() and not chr(cp).isspace())
    catalog["variants"][1] = {
        "id": f2_id, "parent": "opaque", "name": "FixtureOpaque", "original": "fixture/opaque.woff2",
        "version": "1.0-fixture", "sha256": f2_sha, "outputSha256": f2_sha, "rights": "unknown", "release": "HOLD",
        "codes": f2_codes, "axes": {},
    }

    (dest / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf8")

    files = {
        "projects.json": [
            {
                "id": "glide-to-do",
                "title": "Fixture App",
                "summary": "Synthetisches Softwareprojekt.",
                "tech": ["Python"],
                "license": "MPL-2.0",
                "url": "https://github.com/n05a-design/glide-to-do",
                "docs": "https://github.com/n05a-design/glide-to-do#readme",
                "release": [],
                "downloads": [],
                "screenshots": [],
                "head": "1" * 40,
                "created": "2026-01-01",
                "pushed": "2026-01-02",
                "status": "repository",
                "checked": "2026-12-26",
            }
        ],
        "software.json": {"glide-to-do": ["Fixture Planer", "Synthetischer Eintrag"]},
        "editorial.json": {
            "oase": {
                "label": "App-Konzept",
                "originStatus": "concept_unconfirmed",
                "roleConfirmed": False,
                "outcomeConfirmed": False,
                "sections": {"context": "Fixture Kontext.", "outcome": "Fixture Ergebnis."},
            }
        },
        "layouts.json": {
            "oase": {
                "tone": "cobalt",
                "modules": [
                    {"type": "split", "asset": img1_id, "crop": "contain"},
                    {"type": "overview"},
                    {"type": "video", "videos": [vid_id]},
                    {"type": "closing"},
                ],
            }
        },
        "journal.json": {"farbenlehre": ["Farbe", "Fixture"]},
        "plates.json": {"blog-farbenlehre": ["Tafel 1"]},
        "studies.json": {
            "variable-font": {"title": "Schrift in Bewegung", "label": "Kreatives Experiment", "mode": "type", "font": font_id}
        },
        "profile.json": {
            "name": "Fixture Person",
            "positioning": "Synthetisches Testprofil",
            "contact": {"email": "contact@example.invalid", "note": "Fixture Adresse"},
            "career": [], "education": [], "skills": [], "responsibilities": [],
            "cv": None, "portfolio": None,
        },
        "captions.json": {
            "oase": {img1_id: "Fixture Bild 1", img2_id: "Fixture Bild 2"},
            "architektur": {img1_id: "Fixture Architektur 1", img2_id: "Fixture Architektur 2"},
        },
        "site.json": {
            "defaultDisplayFont": {"id": font_id, "requiredAxes": ["wght", "wdth", "rift"]},
            "labMotionFont": {"id": font_id, "requiredAxes": ["wght", "FUTR", "SRIF"]},
            "heroSlides": [{"series": "architektur", "asset": img1_id, "alt": "Fixture Hero"}],
            "curatedCases": ["oase"],
            "curatedFoundry": "rift",
            "systemDemo": {"caseId": "oase", "seriesId": "architektur", "familyId": "rift"},
            "familyConfig": {
                "rift": {"primaryVariant": font_id, "pairedFamily": "opaque"},
                "opaque": {"primaryVariant": f2_id, "pairedFamily": "rift"},
            },
            "seriesCovers": {"architektur": img1_id},
            "postCovers": {"blog-farbenlehre": img1_id},
        },
        "publication.json": {"version": "0.9.0", "approvedRoutes": [], "approvedAssets": [], "approvedFiles": []},
    }
    for name, obj in files.items():
        (content_dir / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")

    print(f"Created synthetic fixture at {dest}")


def main() -> None:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else ".local/fixture")
    if target.exists():
        import shutil
        shutil.rmtree(target)
    build_fixture(target)


if __name__ == "__main__":
    main()
