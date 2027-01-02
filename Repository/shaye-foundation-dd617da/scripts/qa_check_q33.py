"""Q33 — Production Artifact Hygiene, Development Leakage & Provenance Integrity."""

from __future__ import annotations

import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import os
from bs4 import BeautifulSoup
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
HISTORIC_REPO = Path(os.environ.get("SHAYE_HISTORIC_REPO", str(Path.home() / "Library/CloudStorage/OneDrive-Persönlich/Github/shaye.de")))

ALLOWLIST_PATTERNS = [
    re.compile(r"^index\.html$"),
    re.compile(r"^[a-z0-9-]+(?:/[a-z0-9-]+)*/index\.html$"),
    re.compile(r"^404\.html$"),
    re.compile(r"^robots\.txt$"),
    re.compile(r"^sitemap\.xml$"),
    re.compile(r"^_astro/[A-Za-z0-9._-]+\.(?:css|js)$"),
    re.compile(r"^media/[A-Za-z0-9._-]+\.(?:webp|woff2|webm)$"),
]

FORBIDDEN_EXTS = {".map", ".md", ".log", ".yml", ".yaml", ".py", ".sh", ".ts", ".astro", ".zip"}
FORBIDDEN_DIRS = {"audit", "qa", "skills", "prompts", "system", "lab", "studio", "variants", ".git", ".agents", ".claude", ".local", "node_modules"}

DEV_AGENT_PATTERNS = [
    ("chatgpt", re.compile(r"\bChatGPT\b", re.IGNORECASE)),
    ("openai", re.compile(r"\bOpenAI\b", re.IGNORECASE)),
    ("codex", re.compile(r"\bCodex\b", re.IGNORECASE)),
    ("claude", re.compile(r"\bClaude\b", re.IGNORECASE)),
    ("anthropic", re.compile(r"\bAnthropic\b", re.IGNORECASE)),
    ("antigravity", re.compile(r"\bAntigravity\b", re.IGNORECASE)),
    ("gemini", re.compile(r"\bGemini\b", re.IGNORECASE)),
    ("copilot", re.compile(r"\bCopilot\b", re.IGNORECASE)),
    ("agents_md", re.compile(r"\bAGENTS\.md\b")),
    ("skill_md", re.compile(r"\bSKILL\.md\b")),
    ("audit_id", re.compile(r"\b(?:OA-RC1|REV-RC1|DF-0[1-4]|VR[1-4])\b")),
    ("sourcemap", re.compile(r"(?:sourceMappingURL|sourceURL)\s*=")),
    ("debug_stmt", re.compile(r"\bdebugger\b|<!--\s*(?:TODO|FIXME)\b")),
]

LOCAL_LEAK_PATTERNS = [
    ("abs_user_path", re.compile(r"(?:/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|C:\\Users\\)")),
    ("file_uri", re.compile(r"\bfile://")),
    ("localhost_ref", re.compile(r"\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0)\b")),
    ("private_ip", re.compile(r"\b(?:192\.168\.|10\.0\.|172\.1[6-9]\.)")),
]

EXTERNAL_AI_API_RE = re.compile(r"https?://(?:api\.openai\.com|api\.anthropic\.com|generativelanguage\.googleapis\.com|api\.github\.com)", re.IGNORECASE)

PLACEHOLDER_PATTERNS = [
    re.compile(r"\bLorem\s+ipsum\b", re.IGNORECASE),
    re.compile(r"\b(?:TODO|FIXME|TBD)\b"),
    re.compile(r"\b(?:Beispieltext|Platzhalter|coming\s+soon)\b", re.IGNORECASE),
    re.compile(r"test@example\.", re.IGNORECASE),
]


def _webp_riff_chunks(path: Path) -> list[str]:
    data = path.read_bytes()
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return ["INVALID_RIFF"]
    chunks: list[str] = []
    pos = 12
    while pos + 8 <= len(data):
        cid = data[pos : pos + 4].decode("ascii", errors="replace")
        sz = struct.unpack("<I", data[pos + 4 : pos + 8])[0]
        chunks.append(cid)
        pos += 8 + sz + (sz & 1)
    return chunks


def _is_allowlisted(rel: str) -> bool:
    parts = Path(rel).parts
    if any(p in FORBIDDEN_DIRS for p in parts):
        return False
    if Path(rel).suffix.lower() in FORBIDDEN_EXTS:
        return False
    return any(pat.match(rel) for pat in ALLOWLIST_PATTERNS)


def scan_distribution(site_dir: Path, profile: str = "PRIVATE_STATIC") -> dict:
    allowlist_violations: list[str] = []
    dev_leaks: list[dict] = []
    legitimate_refs: list[dict] = []
    local_leaks: list[dict] = []
    public_scope_leaks: list[dict] = []
    external_ai_calls: list[dict] = []
    generator_meta_tags: list[str] = []
    editorial_placeholders: list[dict] = []

    webp_stats = {"count": 0, "exif": 0, "xmp": 0, "iccp": 0, "comments": 0}
    webm_stats = {"count": 0, "tags": []}
    font_names = {}
    woff2_stats = {"count": 0, "licenses_preserved": 0, "path_leaks": []}

    files = sorted(p for p in site_dir.rglob("*") if p.is_file())
    for p in files:
        rel = p.relative_to(site_dir).as_posix()
        if not _is_allowlisted(rel):
            allowlist_violations.append(rel)

        ext = p.suffix.lower()
        if ext in {".html", ".css", ".js", ".xml", ".txt", ".json", ".svg", ".md", ".log", ".map"}:
            txt = p.read_text(encoding="utf-8", errors="replace")

            # Check AI/dev patterns
            for label, pat in DEV_AGENT_PATTERNS:
                for m in pat.finditer(txt):
                    # Allow explicit crawler policy names in robots.txt (public indexing)
                    if rel == "robots.txt" and label in {"openai", "claude"}:
                        legitimate_refs.append({"file": rel, "label": label, "match": m.group(0), "reason": "documented crawler policy"})
                        continue
                    # Allow legitimate software project description if present on /projects/
                    if rel.startswith("projects/") and label in {"openai", "claude", "gemini", "codex"}:
                        legitimate_refs.append({"file": rel, "label": label, "match": m.group(0), "reason": "software project description"})
                        continue
                    dev_leaks.append({"file": rel, "label": label, "match": m.group(0)})

            # Check local paths / IPs / localhost
            for label, pat in LOCAL_LEAK_PATTERNS:
                for m in pat.finditer(txt):
                    local_leaks.append({"file": rel, "label": label, "match": m.group(0)})

            # Check external AI/dev API URLs
            for m in EXTERNAL_AI_API_RE.finditer(txt):
                external_ai_calls.append({"file": rel, "url": m.group(0)})

            # Public profile strictness
            if profile == "SYNTHETIC_PUBLIC":
                for forbidden_pub in ("preview.invalid", "private-static", "decidedBy"):
                    if forbidden_pub in txt:
                        public_scope_leaks.append({"file": rel, "token": forbidden_pub})

            # HTML-specific checks
            if ext == ".html":
                soup = BeautifulSoup(txt, "html.parser")
                if soup.select_one('meta[name="generator"]'):
                    generator_meta_tags.append(rel)
                visible_text = soup.get_text(" ", strip=True)
                for pat in PLACEHOLDER_PATTERNS:
                    m = pat.search(visible_text)
                    if m:
                        editorial_placeholders.append({"file": rel, "match": m.group(0)})

        elif ext == ".webp":
            webp_stats["count"] += 1
            chunks = _webp_riff_chunks(p)
            if "EXIF" in chunks:
                webp_stats["exif"] += 1
            if "XMP " in chunks:
                webp_stats["xmp"] += 1
            if "ICCP" in chunks:
                webp_stats["iccp"] += 1
            with Image.open(p) as im:
                im.load()
                if im.getexif():
                    webp_stats["exif"] += 1
                if "comment" in im.info:
                    webp_stats["comments"] += 1

        elif ext == ".webm":
            webm_stats["count"] += 1
            out = subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format_tags:stream_tags", "-of", "json", str(p)],
                text=True,
            )
            parsed = json.loads(out)
            fmt_tags = parsed.get("format", {}).get("tags", {})
            str_tags = [s.get("tags", {}) for s in parsed.get("streams", [])]
            webm_stats["tags"].append({"file": rel, "format_tags": fmt_tags, "stream_tags": str_tags})
            raw_tags = json.dumps({"f": fmt_tags, "s": str_tags})
            if "/Users/" in raw_tags or "/home/" in raw_tags:
                local_leaks.append({"file": rel, "label": "video_tag_path", "match": raw_tags})

        elif ext == ".woff2":
            woff2_stats["count"] += 1
            tt = TTFont(p)
            names = [str(r) for r in tt["name"].names] if "name" in tt else []
            font_names[rel] = names
            tt.close()
            joined = " | ".join(names)
            if any(k in joined.lower() for k in ("copyright", "license", "shaye", "n05a", "rift", "opaque", "fraktur", "monolith")):
                woff2_stats["licenses_preserved"] += 1
            if "/Users/" in joined or "/home/" in joined:
                woff2_stats["path_leaks"].append(rel)

    metadata = {"webm": json.dumps(webm_stats["tags"]), "fonts": json.dumps(font_names, ensure_ascii=False)}
    receipt = site_dir.parent / "manifest.json"
    if receipt.is_file():
        metadata["manifest"] = receipt.read_text(encoding="utf-8")
    for source, value in metadata.items():
        for label, pattern in DEV_AGENT_PATTERNS + LOCAL_LEAK_PATTERNS:
            if pattern.search(value):
                dev_leaks.append(dict(file=source, label=label))
    clean = (
        bool(files) and
        not allowlist_violations
        and not dev_leaks
        and not local_leaks
        and not public_scope_leaks
        and not external_ai_calls
        and not generator_meta_tags
        and webp_stats["exif"] == 0
        and webp_stats["xmp"] == 0
        and webp_stats["comments"] == 0
        and not woff2_stats["path_leaks"]
    )
    return {
        "profile": profile,
        "clean": clean,
        "files_scanned": len(files),
        "manifest_scanned": "manifest" in metadata,
        "font_names": font_names,
        "allowlist_violations": allowlist_violations,
        "dev_agent_leaks": dev_leaks,
        "legitimate_product_or_policy_refs": legitimate_refs,
        "local_path_or_ip_leaks": local_leaks,
        "public_scope_leaks": public_scope_leaks,
        "external_ai_api_calls": external_ai_calls,
        "generator_meta_tags": generator_meta_tags,
        "editorial_placeholders": editorial_placeholders,
        "media_provenance": {
            "webp": webp_stats,
            "webm": webm_stats,
            "woff2": woff2_stats,
        },
    }


def audit_historic_github_repo() -> dict:
    """Read-only audit of historic public GitHub repository n05a-design/shaye.de (Q33 §7)."""
    if not HISTORIC_REPO.is_dir():
        return {"status": "UNVERIFIED", "reason": "Historic local clone not present"}

    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HISTORIC_REPO, text=True).strip()
    tracked = subprocess.check_output(["git", "ls-files"], cwd=HISTORIC_REPO, text=True).splitlines()
    untracked = subprocess.check_output(["git", "status", "--porcelain"], cwd=HISTORIC_REPO, text=True).splitlines()

    arbeitsvorbereitung = [f for f in tracked if f.startswith("Arbeitsvorbereitung/")]
    archiv = [f for f in tracked if f.startswith("Archiv/")]
    prompts_or_agents = [f for f in tracked if any(k in f.lower() for k in ("prompt", "codex", "agents.template", "owner_decisions", "audit"))]
    untracked_private_dirs = sorted({
        "/".join(u.split(None, 1)[1].split("/")[:2])
        for u in untracked
        if any(k in u for k in ("SHAYE-DF-01-04", "SHAYE-Perf-RC1"))
    })

    return {
        "repo_url": "https://github.com/n05a-design/shaye.de",
        "local_path": str(HISTORIC_REPO),
        "head": head,
        "visibility": "UNVERIFIED",
        "tracked_files_total": len(tracked),
        "exposed_categories": {
            "arbeitsvorbereitung_count": len(arbeitsvorbereitung),
            "archiv_count": len(archiv),
            "prompts_audit_owner_files_count": len(prompts_or_agents),
            "untracked_local_stand_warnings": untracked_private_dirs,
        },
        "owner_decisions": [
            "Decide whether historic public exchange repo n05a-design/shaye.de (a7490246) should be archived/made private or cleaned before public launch of shaye.de.",
            "Keep untracked Repository/SHAYE-DF-01-04 and Repository/SHAYE-Perf-RC1 out of public Git commits (NEVER git add/push them).",
            "Decide whether AI/dev-process documentation (Arbeitsvorbereitung/, Archiv/ reviews, 01_CODEX_STARTPROMPT.md, 04_OWNER_DECISIONS.md) should remain public or be restricted.",
        ],
    }


def run_q33(site_dir: Path, out_file: Path | None = None) -> dict:
    private_res = scan_distribution(site_dir, profile="PRIVATE_STATIC")

    # Also build & scan an isolated SYNTHETIC_PUBLIC distribution (deleted in finally)
    sys.path.insert(0, str(ROOT / "tests"))
    sys.path.insert(0, str(ROOT / "scripts"))
    import public_release as pr
    import test_public_release as tpr
    synth_site, _ = pr.render_pair(*pr.select(tpr.fixture(), tpr.PROFILE), public_profile=tpr.PROFILE)
    try:
        synth_res = scan_distribution(synth_site, profile="SYNTHETIC_PUBLIC")
    finally:
        shutil.rmtree(synth_site.parent.parent, ignore_errors=True)

    github_audit = audit_historic_github_repo()

    both_clean = private_res["clean"] and synth_res["clean"]
    # PARTIAL because product distributions are clean (PASS), while public historic GitHub repo exposure requires owner decision
    status = "PARTIAL" if both_clean and private_res["manifest_scanned"] else "FAIL"
    res = {
        "status": status,
        "reason_partial": "Local audit only. Remote visibility and historical exposure not verified.",
        "private_static": private_res,
        "synthetic_public": synth_res,
        "historic_github_audit": github_audit,
    }
    if out_file:
        out_file.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    return res


if __name__ == "__main__":
    site = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ.get("SHAYE_VERIFY_DIST", str(Path.home() / "SHAYE-Perf-RC1/site-private")))
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    print(json.dumps(run_q33(site, out), indent=2, ensure_ascii=False))
