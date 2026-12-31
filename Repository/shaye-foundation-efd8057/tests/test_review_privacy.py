"""Unit tests for scripts/review.py privacy & CSV sanitization (D25, R11, D34)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "shaye_review", Path(__file__).resolve().parents[1] / "scripts" / "review.py"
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


def main() -> None:
    passed = 0

    def ok(label: str) -> None:
        nonlocal passed
        passed += 1
        print(f"PASS {label}")

    # 1. D25: scrub_text handles POSIX, /home, ~/Developer, Windows paths, and emails
    s = r"See /Users/alice/dev/app and /home/bob/work and ~/Developer/shaye and C:\Users\charlie\proj and alice@domain.test"
    out = mod.scrub_text(s)
    for leaked in ("/Users/alice/", "/home/bob/", "~/Developer/shaye", r"C:\Users\charlie\\", "alice@domain.test"):
        require(leaked not in out, f"Leaked {leaked!r} in {out!r}")
    ok("D25 scrub_text masks POSIX, /home, ~/Developer, Windows paths and emails")

    # 2. D25: source privacy scanner catches real paths/emails but allows contact@example.invalid
    hits = mod.scan_source_for_privacy("src/example.ts", 'const p = "/Users/alice/secret"; const e = "tim@real.example";')
    require(len(hits) == 2, f"Expected 2 privacy hits, got {hits}")
    ok("D25 source scanner flags private path and personal email")

    clean_hits = mod.scan_source_for_privacy("src/ok.ts", 'const e = "contact@example.invalid";')
    require(len(clean_hits) == 0, f"Expected 0 hits, got {clean_hits}")
    ok("D25 source scanner allows placeholder email")

    # 3. R11: CSV preserves `?` and `#` inside editorial notes
    raw_csv = 'source,note\na.html,"Ist dies vollständig? Nein # ergänzen"\n'
    out_csv = mod.sanitize_csv_bytes(raw_csv, ["source", "note"], unique_col="source").decode("utf-8")
    require("Ist dies vollständig? Nein # ergänzen" in out_csv, f"Editorial note truncated: {out_csv!r}")
    ok("R11 CSV editorial note preserves '?' and '#'")

    # 4. D25/R11: Formula injection rejected even with leading whitespace/tab
    for bad in ("=SUM(A1)", "  =1+1", "\t+cmd", " -2+3", "\r\n@evil"):
        csv_bad = f'source,note\na.html,"{bad}"\n'
        expect_raises(f"CSV formula rejected ({bad!r})", lambda c=csv_bad: mod.sanitize_csv_bytes(c, ["source", "note"]))
        passed += 1

    # 5. D34: Duplicate CSV identity keys rejected
    csv_dup = "legacy_url,reason\nhttps://shaye.de/a,one\nhttps://shaye.de/a,two\n"
    expect_raises("Duplicate CSV identity key rejected", lambda: mod.sanitize_csv_bytes(csv_dup, ["legacy_url", "reason"], unique_col="legacy_url"))
    passed += 1

    # 6. D25: legacy URLs containing /home/ are preserved while real /home/<user>/ paths are scrubbed
    legacy_url = "https://shaye.de/home/store.shaye.de/"
    require(mod.scrub_text(legacy_url) == legacy_url, f"Legacy URL mutated: {mod.scrub_text(legacy_url)!r}")
    require(mod.scan_source_for_privacy("scripts/migration.py", legacy_url) == [], "False positive on legacy URL")
    ok("D25 legacy URL /home/ preserved without false positive")

    # 7. D25: scripts/review.py keeps its own regex literal intact
    review_src = (Path(__file__).resolve().parents[1] / "scripts" / "review.py").read_text(encoding="utf-8")
    require('(?<![A-Za-z0-9.-])/Users/[^/\\s\\"\']+/' in review_src, "review.py regex literal corrupted")
    ok("D25 scripts/review.py regex literal intact")

    print(f"PASS {passed}/{passed} review privacy & CSV tests")


if __name__ == "__main__":
    main()
