"""Synthetic unit & regression tests for scripts/import.py (R02, D19, D20, D21, D24, D31)."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import sys
import tempfile
from pathlib import Path

from PIL import Image

spec = importlib.util.spec_from_file_location(
    "shaye_import", Path(__file__).resolve().parents[1] / "scripts" / "import.py"
)
mod = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(mod)


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def expect_raises(label: str, fn) -> None:
    try:
        fn()
    except Exception:
        print(f"PASS {label}")
        return
    raise RuntimeError(f"Expected exception for: {label}")


def make_png(color: str, size: tuple[int, int] = (32, 32)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def main() -> None:
    passed = 0

    def ok(label: str) -> None:
        nonlocal passed
        passed += 1
        print(f"PASS {label}")

    with tempfile.TemporaryDirectory(prefix="shaye-import-test-") as tmp:
        d = Path(tmp)
        snap = d / "snap"
        snap.mkdir()
        out = d / "out"
        manifest = d / "cache_manifest.json"
        ext_cache = d / "ext"

        red = make_png("red", (32, 32))
        blue = make_png("blue", (32, 32))
        h_red = sha(red)
        h_blue = sha(blue)

        (snap / "a.png").write_bytes(red)
        (snap / "alias_good.png").write_bytes(red)
        (snap / "alias_bad.png").write_bytes(blue)  # tampered bytes claiming red's hash
        (snap / "wide.png").write_bytes(make_png("green", (2000, 1)))
        (snap / "tall.png").write_bytes(make_png("yellow", (1, 2000)))
        (snap / "badfmt.gif").write_bytes(b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")
        h_wide = sha((snap / "wide.png").read_bytes())
        h_tall = sha((snap / "tall.png").read_bytes())
        h_gif = sha((snap / "badfmt.gif").read_bytes())

        assets = {
            "a.png": {"sha256": h_red, "format": "png"},
            "alias_good.png": {"sha256": h_red, "format": "png"},
            "alias_bad.png": {"sha256": h_red, "format": "png"},
            "mismatch.png": {"sha256": h_blue, "format": "png"},
            "wide.png": {"sha256": h_wide, "format": "png"},
            "tall.png": {"sha256": h_tall, "format": "png"},
            "badfmt.gif": {"sha256": h_gif, "format": "gif"},
        }
        rights = {
            "a.png": {"sha256": h_red, "rights": "cleared"},
            "alias_good.png": {"sha256": h_red, "rights": "restricted"},
            "alias_bad.png": {"sha256": h_red, "rights": "unknown"},
            "mismatch.png": {"sha256": h_red, "rights": "unknown"},
            "wide.png": {"sha256": h_wide, "rights": "unknown"},
            "tall.png": {"sha256": h_tall, "rights": "unknown"},
            "badfmt.gif": {"sha256": h_gif, "rights": "unknown"},
        }
        (snap / "mismatch.png").write_bytes(red)

        # 1. D19 + D20: Every physical alias read & strictest rights win
        imp = mod.MediaImporter(snap, out, manifest, assets, rights, external_cache_dir=ext_cache)
        k1 = imp.image("a.png", "case-a")
        k2 = imp.image("alias_good.png", "case-b")
        require(k1 == k2, "alias should dedup to same key")
        require("a.png" in imp.verified_paths and "alias_good.png" in imp.verified_paths, "both aliases must be read")
        ok("D19 every physical alias verified before dedup")

        require(imp.media[k1]["rights"] == "restricted", f"expected restricted, got {imp.media[k1]['rights']}")
        require(len(imp.media[k1]["usages"]) == 2, "expected 2 per-use entries")
        ok("D20 strictest rights win and per-use entries preserved")

        # 2. D19: Tampered second alias with same claimed hash rejected
        expect_raises("D19 tampered alias rejected", lambda: imp.image("alias_bad.png", "case-c"))
        passed += 1

        # 3. D19: Register mismatch (asset_matrix vs rights_matrix) rejected
        expect_raises("D19 register SHA mismatch rejected", lambda: imp.image("mismatch.png", "case-d"))
        passed += 1

        # 4. D19: Truncated 20-hex ID collision rejected
        fake_sha_1 = "a" * 20 + "0" * 44
        fake_sha_2 = "a" * 20 + "1" * 44
        imp.register_id("m", fake_sha_1)
        expect_raises("D19 truncated 20-hex collision rejected", lambda: imp.register_id("m", fake_sha_2))
        passed += 1

        # 5. D20: cleared + unknown -> unknown (never overridden by cleared)
        rights_cu = {
            "a.png": {"sha256": h_red, "rights": "cleared"},
            "alias_good.png": {"sha256": h_red, "rights": "unknown"},
        }
        imp_cu = mod.MediaImporter(snap, out, manifest, assets, rights_cu)
        kcu = imp_cu.image("a.png", "u1")
        imp_cu.image("alias_good.png", "u2")
        require(imp_cu.media[kcu]["rights"] == "unknown", "unknown must override cleared")
        ok("D20 unknown overrides cleared")

        # 6. D21: Extreme aspect ratios 2000x1 and 1x2000 produce valid dimension >= 1
        kw = imp.image("wide.png", "pano")
        require(all(s["width"] >= 1 and s["height"] >= 1 for s in imp.media[kw]["sizes"]), "wide sizes must be >= 1")
        kt = imp.image("tall.png", "tower")
        require(all(s["width"] >= 1 and s["height"] >= 1 for s in imp.media[kt]["sizes"]), "tall sizes must be >= 1")
        ok("D21 extreme aspect ratios produce dimension >= 1")

        # 7. D21: Disallowed image format (GIF) rejected
        expect_raises("D21 disallowed format rejected", lambda: imp.image("badfmt.gif", "anim"))
        passed += 1

        # 8. R02: Valid wrong cached image (same dimensions, different pixels/hash) gets detected and rebuilt
        imp.finalize_cache(prune_orphans=True)
        size_entry = imp.media[k1]["sizes"][0]
        cached_path = out / Path(size_entry["url"]).name
        expected_out_sha = size_entry["sha256"]
        Image.new("RGB", (size_entry["width"], size_entry["height"]), "blue").save(cached_path, format="WEBP")
        require(mod.sha256_file(cached_path) != expected_out_sha, "tampered image should differ")

        imp2 = mod.MediaImporter(snap, out, manifest, assets, rights, external_cache_dir=ext_cache)
        k_re = imp2.image("a.png", "case-a")
        re_sha = imp2.media[k_re]["sizes"][0]["sha256"]
        require(re_sha == expected_out_sha and mod.sha256_file(cached_path) == expected_out_sha, "cache must heal tampered derivative")
        ok("R02 valid wrong cached image detected and rebuilt")

        # 9. R02: Clean reimport into fresh temp dir produces byte-identical output SHA
        out_fresh = d / "out_fresh"
        manifest_fresh = d / "manifest_fresh.json"
        imp_fresh = mod.MediaImporter(snap, out_fresh, manifest_fresh, assets, rights)
        kf = imp_fresh.image("a.png", "case-a")
        fresh_sha = imp_fresh.media[kf]["sizes"][0]["sha256"]
        require(fresh_sha == expected_out_sha, "clean reimport SHA mismatch")
        ok("R02 clean reimport produces identical output SHA-256")

        # 10. D31: Same basename in two different paths under same repo+commit do not collide
        img_1 = make_png("purple", (24, 24))
        img_2 = make_png("orange", (24, 24))
        commit = "1" * 40
        spec1 = {
            "repo": "n05a-design/fixture",
            "commit": commit,
            "path": "dir-a/screen.png",
            "blobSha": blob_sha1(img_1),
            "sha256": sha(img_1),
        }
        spec2 = {
            "repo": "n05a-design/fixture",
            "commit": commit,
            "path": "dir-b/screen.png",
            "blobSha": blob_sha1(img_2),
            "sha256": sha(img_2),
        }
        ext_cache.mkdir(parents=True, exist_ok=True)
        for sp, payload in [(spec1, img_1), (spec2, img_2)]:
            ck = mod.external_cache_key(sp["repo"], sp["commit"], sp["path"], sp["blobSha"])
            (ext_cache / f"{ck}.png").write_bytes(payload)
        ek1 = imp.external_screenshot(spec1, "fix-a")
        ek2 = imp.external_screenshot(spec2, "fix-b")
        require(ek1 != ek2, "distinct paths with same basename must not collide")
        ok("D31 external screenshot cache namespaced by repo+commit+path+blobSha")

        # 11. D31: Tampered external cache rejected
        ck1 = mod.external_cache_key(spec1["repo"], spec1["commit"], spec1["path"], spec1["blobSha"])
        (ext_cache / f"{ck1}.png").write_bytes(img_2)
        expect_raises("D31 tampered external cache rejected", lambda: imp.external_screenshot(spec1, "fix-a"))
        passed += 1

        # 12. D31: Missing external cache without --refresh-external fails closed (no silent network)
        spec_missing = {**spec1, "path": "dir-c/missing.png"}
        expect_raises("D31 cache miss fails closed without refresh flag", lambda: imp.external_screenshot(spec_missing, "fix-c"))
        passed += 1

    print(f"PASS {passed}/13 import integrity tests")


if __name__ == "__main__":
    main()
