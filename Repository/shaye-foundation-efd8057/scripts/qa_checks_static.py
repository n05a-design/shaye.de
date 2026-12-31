"""Static, media, font, SEO, metadata, JSON-LD, LLM, manifest, security, and CI checks (Q02-Q05, Q10-Q11, Q17-Q28, Q30)."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def run_cmd(cmd: list[str], cwd: Path = ROOT) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
    return p.returncode, (p.stdout + p.stderr).strip()


def check_q02_source_and_output(site_dir: Path) -> dict:
    rc_tsc, out_tsc = run_cmd(["npx", "--no-install", "tsc", "--noEmit"])
    rc_astro, out_astro = run_cmd(["npm", "run", "check", "--silent"])
    rc_ruff, out_ruff = run_cmd(["ruff", "check", "scripts/", "tests/", "variants/", "--select", "E9,F,B023,PLW1510", "--statistics"])
    rc_ruff_all, out_ruff_all = run_cmd(["ruff", "check", "scripts/", "tests/", "variants/", "--statistics"])

    json_errors: list[str] = []
    for p in list((ROOT / "content").glob("*.json")) + [ROOT / "package.json", ROOT / "tsconfig.json"]:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            json_errors.append(f"{p.name}: {exc}")

    xml_errors: list[str] = []
    if (site_dir / "sitemap.xml").is_file():
        try:
            ET.parse(site_dir / "sitemap.xml")
        except ET.ParseError as exc:
            xml_errors.append(f"sitemap.xml: {exc}")

    html_pages = sorted(site_dir.rglob("*.html")) if site_dir.is_dir() else []
    css_files = sorted(site_dir.rglob("*.css")) if site_dir.is_dir() else []
    js_files = sorted(site_dir.rglob("*.js")) if site_dir.is_dir() else []

    js_syntax_errors: list[str] = []
    for js in js_files:
        rc, out = run_cmd(["node", "--check", str(js)])
        if rc != 0:
            js_syntax_errors.append(f"{js.name}: {out}")

    return {
        "status": "PASS" if (rc_tsc == 0 and rc_astro == 0 and not json_errors and not xml_errors and not js_syntax_errors) else "FAIL",
        "tsc_ok": rc_tsc == 0,
        "astro_check_ok": rc_astro == 0,
        "ruff_critical_rc": rc_ruff,
        "ruff_critical_summary": out_ruff.splitlines()[-3:] if out_ruff else [],
        "ruff_all_summary": out_ruff_all.splitlines()[-1] if out_ruff_all else "clean",
        "json_errors": json_errors,
        "xml_errors": xml_errors,
        "js_syntax_errors": js_syntax_errors,
        "output_counts": {"html": len(html_pages), "css": len(css_files), "js": len(js_files)},
    }


def check_q03_code_quality(site_dir: Path) -> dict:
    # Inspect CSS sizes & !important counts across source stylesheets and built CSS
    css_sources = list((ROOT / "src/styles").glob("*.css")) + [ROOT / "variants/base.css", ROOT / "variants/E.css"]
    important_counts: dict[str, int] = {}
    for p in css_sources:
        if p.is_file():
            important_counts[p.relative_to(ROOT).as_posix()] = len(re.findall(r"!important", p.read_text(encoding="utf-8")))

    # JS bundle sizes in built output
    js_metrics = []
    if site_dir.is_dir():
        for p in sorted(site_dir.rglob("*.js")):
            js_metrics.append({"file": p.relative_to(site_dir).as_posix(), "bytes": p.stat().st_size})

    # Largest Python modules
    py_sizes = sorted(
        (
            {"file": p.relative_to(ROOT).as_posix(), "lines": len(p.read_text(encoding="utf-8").splitlines())}
            for p in list((ROOT / "scripts").glob("*.py")) + list((ROOT / "variants").glob("*.py"))
        ),
        key=lambda x: x["lines"],
        reverse=True,
    )[:8]

    return {
        "status": "PARTIAL",
        "important_counts": important_counts,
        "built_js": js_metrics,
        "largest_python_modules": py_sizes,
    }


def check_q05_static_gen(site_dir: Path) -> dict:
    html_files = sorted(site_dir.rglob("*.html")) if site_dir.is_dir() else []
    routes = sorted("/" + p.relative_to(site_dir).as_posix().removesuffix("index.html") for p in html_files)
    regular_routes = [r for r in routes if r != "/404.html"]
    has_404 = "/404.html" in routes
    has_robots = (site_dir / "robots.txt").is_file()
    has_sitemap = (site_dir / "sitemap.xml").is_file()
    total_files = sum(1 for p in site_dir.rglob("*") if p.is_file()) if site_dir.is_dir() else 0
    internal_leaks = [
        p.relative_to(site_dir).as_posix()
        for p in (site_dir.rglob("*") if site_dir.is_dir() else [])
        if p.is_file() and any(part in {"lab", "system", "variants", "studio", ".git", ".local"} for part in p.relative_to(site_dir).parts)
    ]
    ok = len(regular_routes) == 44 and has_404 and has_robots and has_sitemap and total_files == 656 and not internal_leaks
    return {
        "status": "PASS" if ok else "FAIL",
        "regular_routes": len(regular_routes),
        "has_404": has_404,
        "has_robots": has_robots,
        "has_sitemap": has_sitemap,
        "total_files": total_files,
        "internal_leaks": internal_leaks,
    }


def check_q10_media(site_dir: Path) -> dict:
    media_dir = site_dir / "media"
    webps = sorted(media_dir.glob("*.webp"))
    webms = sorted(media_dir.glob("*.webm"))
    exif_issues: list[str] = []
    decode_errors: list[str] = []
    icc_count = 0
    for p in webps:
        try:
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im2:
                if im2.getexif():
                    exif_issues.append(p.name)
                if im2.info.get("icc_profile"):
                    icc_count += 1
        except Exception as exc:  # noqa: BLE001
            decode_errors.append(f"{p.name}: {exc}")

    video_errors: list[str] = []
    video_info: list[dict] = []
    for v in webms:
        rc, out = run_cmd([
            "ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height:format=duration,bit_rate",
            "-of", "json", str(v),
        ])
        if rc != 0:
            video_errors.append(f"{v.name}: {out}")
            continue
        data = json.loads(out)
        streams = data.get("streams", [])
        if [s.get("codec_type") for s in streams] != ["video"]:
            video_errors.append(f"{v.name}: non-silent streams {streams}")
        video_info.append({
            "file": v.name,
            "bytes": v.stat().st_size,
            "codec": streams[0].get("codec_name") if streams else None,
            "width": streams[0].get("width") if streams else None,
            "height": streams[0].get("height") if streams else None,
            "duration_s": round(float(data.get("format", {}).get("duration", 0)), 2),
        })

    # Verify all media files are referenced from HTML/CSS
    all_text = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in list(site_dir.rglob("*.html")) + list(site_dir.rglob("*.css")))
    unreferenced = [p.name for p in list(webps) + list(webms) if f"/media/{p.name}" not in all_text]

    return {
        "status": "PASS" if (not exif_issues and not decode_errors and not video_errors and not unreferenced) else "FAIL",
        "webp_count": len(webps),
        "webp_bytes": sum(p.stat().st_size for p in webps),
        "webp_exif_issues": exif_issues,
        "webp_icc_profiles": icc_count,
        "webp_decode_errors": decode_errors,
        "webm_count": len(webms),
        "webm_bytes": sum(p.stat().st_size for p in webms),
        "webm_errors": video_errors,
        "videos": video_info,
        "unreferenced_media": unreferenced,
    }


def check_q11_fonts(site_dir: Path) -> dict:
    woff2s = sorted((site_dir / "media").glob("*.woff2"))
    font_errors: list[str] = []
    fonts: list[dict] = []
    for f in woff2s:
        try:
            tt = TTFont(f)
            axes = [a.axisTag for a in tt["fvar"].axes] if "fvar" in tt else []
            cmap = tt.getBestCmap() or {}
            gsub_features = []
            if "GSUB" in tt and tt["GSUB"].table.FeatureList:
                gsub_features = sorted({r.FeatureTag for r in tt["GSUB"].table.FeatureList.FeatureRecord})
            fonts.append({
                "file": f.name,
                "bytes": f.stat().st_size,
                "axes": axes,
                "glyph_count": tt["maxp"].numGlyphs,
                "cmap_codepoints": len(cmap),
                "gsub_features": gsub_features[:12],
            })
        except Exception as exc:  # noqa: BLE001
            font_errors.append(f"{f.name}: {exc}")

    return {
        "status": "PASS" if (len(woff2s) == 10 and not font_errors) else "FAIL",
        "woff2_count": len(woff2s),
        "woff2_bytes": sum(f.stat().st_size for f in woff2s),
        "font_errors": font_errors,
        "fonts": fonts,
    }


def check_q17_to_q21_seo_meta_jsonld_llm(site_dir: Path, origin: str = "https://preview.invalid") -> tuple[dict, dict, dict, dict, dict]:
    html_files = sorted(site_dir.rglob("*.html"))
    meta_rows: list[dict] = []
    meta_errors: list[str] = []
    jsonld_rows: list[dict] = []
    jsonld_errors: list[str] = []
    broken_links: list[str] = []

    sys_path_added = False
    import sys
    tests_dir = str(ROOT / "tests")
    if tests_dir not in sys.path:
        sys.path.insert(0, tests_dir)
        sys_path_added = True
    from verify_refs import verify_css_urls, verify_local_refs
    ref_errors = verify_local_refs(site_dir, origin=origin)
    css_errors = verify_css_urls(site_dir, origin=origin)
    if sys_path_added:
        sys.path.remove(tests_dir)

    sitemap_locs: list[str] = []
    if (site_dir / "sitemap.xml").is_file():
        sitemap_locs = [el.text for el in ET.parse(site_dir / "sitemap.xml").iter() if el.tag.endswith("}loc") and el.text]

    regular_routes: set[str] = set()
    titles: Counter[str] = Counter()
    descriptions: Counter[str] = Counter()

    for f in html_files:
        rel = f.relative_to(site_dir).as_posix()
        route = "/404.html" if rel == "404.html" else "/" + rel.removesuffix("index.html")
        if route != "/404.html":
            regular_routes.add(route)
        soup = BeautifulSoup(f.read_bytes(), "html.parser")
        title = soup.title.get_text(strip=True) if soup.title else ""
        desc_tags = soup.select('meta[name="description"]')
        desc = desc_tags[0].get("content", "").strip() if desc_tags else ""
        canon_tags = soup.select('link[rel="canonical"]')
        canon = canon_tags[0].get("href", "") if canon_tags else ""
        robots_tags = soup.select('meta[name="robots"]')
        robots = robots_tags[0].get("content", "") if robots_tags else ""
        theme_colors = [m.get("content", "") for m in soup.select('meta[name="theme-color"]')]
        og_title = (soup.select_one('meta[property="og:title"]') or {}).get("content", "")
        og_desc = (soup.select_one('meta[property="og:description"]') or {}).get("content", "")
        og_url = (soup.select_one('meta[property="og:url"]') or {}).get("content", "")
        og_img = (soup.select_one('meta[property="og:image"]') or {}).get("content", "")
        og_img_alt = (soup.select_one('meta[property="og:image:alt"]') or {}).get("content", "")
        tw_card = (soup.select_one('meta[name="twitter:card"]') or {}).get("content", "")
        lang = soup.html.get("lang", "") if soup.html else ""

        if route != "/404.html":
            titles[title] += 1
            descriptions[desc] += 1
            if canon != origin + route:
                meta_errors.append(f"{route}: bad canonical {canon}")
            if og_url != origin + route:
                meta_errors.append(f"{route}: bad og:url {og_url}")
        else:
            if canon or og_url or og_img:
                meta_errors.append("404.html has forbidden canonical/og:url/og:image")
        if len(desc_tags) != 1 or not desc:
            meta_errors.append(f"{route}: description count={len(desc_tags)}")
        if len(robots_tags) != 1 or "noindex" not in robots:
            meta_errors.append(f"{route}: missing noindex")
        if len(theme_colors) < 2:
            meta_errors.append(f"{route}: missing dark/light theme-color")
        if not title or not og_title or not og_desc or not tw_card or lang != "de":
            meta_errors.append(f"{route}: missing core metadata")

        meta_rows.append({
            "route": route,
            "title": title,
            "title_len": len(title),
            "description_len": len(desc),
            "lang": lang,
            "canonical": canon,
            "robots": robots,
            "theme_colors": theme_colors,
            "og_type": (soup.select_one('meta[property="og:type"]') or {}).get("content", ""),
            "og_image": og_img,
            "og_image_alt": og_img_alt,
            "twitter_card": tw_card,
        })

        # JSON-LD check
        scripts = soup.select('script[type="application/ld+json"]')
        if route == "/404.html":
            if scripts:
                jsonld_errors.append("404.html must not contain JSON-LD")
            jsonld_rows.append({"route": route, "types": [], "count": 0})
        else:
            if not scripts:
                jsonld_errors.append(f"{route}: missing JSON-LD")
                jsonld_rows.append({"route": route, "types": [], "count": 0})
            else:
                types: list[str] = []
                ids: list[str] = []
                for sc in scripts:
                    try:
                        parsed = json.loads(sc.string or "")
                        items = parsed if isinstance(parsed, list) else [parsed]
                        for it in items:
                            if it.get("@context") != "https://schema.org":
                                jsonld_errors.append(f"{route}: bad @context")
                            if "@type" not in it:
                                jsonld_errors.append(f"{route}: missing @type")
                            else:
                                types.append(str(it["@type"]))
                            if "@id" in it:
                                ids.append(str(it["@id"]))
                    except json.JSONDecodeError as exc:
                        jsonld_errors.append(f"{route}: invalid JSON-LD {exc}")
                jsonld_rows.append({"route": route, "types": types, "ids": ids, "count": len(types)})

    dup_titles = {k: v for k, v in titles.items() if v > 1}
    dup_descs = {k: v for k, v in descriptions.items() if v > 1}
    sitemap_paths = {urlsplit(u).path for u in sitemap_locs}
    sitemap_ok = sitemap_paths == regular_routes and len(sitemap_locs) == len(regular_routes)

    # Q20 Local LLM Semantic Extraction Test (pure HTML, no JS)
    def parse_page(r: str) -> BeautifulSoup:
        p = site_dir / (r.lstrip("/") + "index.html")
        return BeautifulSoup(p.read_bytes(), "html.parser")

    home_soup = parse_page("/")
    work_soup = parse_page("/work/")
    type_soup = parse_page("/type/")
    proj_soup = parse_page("/projects/")
    foto_soup = parse_page("/fotografie/")
    blog_soup = parse_page("/blog/")
    about_soup = parse_page("/about/")

    llm_extraction = {
        "status": "PASS",
        "no_js_html_extraction": True,
        "q1_what_is_shaye": home_soup.select_one('meta[name="description"]')["content"],
        "q2_disciplines": [" ".join(a.get_text().split()) for a in home_soup.select("#primary a") if a.get_text(strip=True)],
        "q3_selected_works": [" ".join(h.get_text().split()) for h in work_soup.select("main h2, main h3, .card strong")][:20],
        "q4_per_project_attribution_sample": [
            {"route": r, "h1": parse_page(r).h1.get_text(" ", strip=True), "has_jsonld": any(jr["route"] == r and jr["count"] > 0 for jr in jsonld_rows)}
            for r in ("/oase/", "/architektur/", "/rift/", "/projects/glide-to-do/", "/blog/farbenlehre/")
        ],
        "q5_font_families": [" ".join(a.get_text().split()) for a in type_soup.select("main a[href]") if a.get("href", "").startswith("/") and a.get("href") not in {"/type/", "/work/", "/"}],
        "q6_software_projects": [" ".join(a.get_text().split()) for a in proj_soup.select("main a[href^='/projects/']")],
        "q7_content_kinds": {
            "cases_on_work": len(work_soup.select(".card")),
            "series_on_fotografie": len(foto_soup.select(".card")),
            "articles_on_blog": len(blog_soup.select(".card, article")),
        },
        "q8_confirmed_vs_open": {
            "about_h1": about_soup.h1.get_text(" ", strip=True) if about_soup.h1 else "",
            "llms_txt_policy": "Deliberately omitted in PRIVATE_STATIC / HOLD; deterministic llms.txt candidate documented in docs/SEO-UND-KI-AUFFINDBARKEIT.md.",
        },
    }

    q17 = {
        "status": "PASS" if (sitemap_ok and not ref_errors and not css_errors and not broken_links) else "FAIL",
        "regular_routes": len(regular_routes),
        "sitemap_exact_match": sitemap_ok,
        "local_ref_errors": ref_errors,
        "css_url_errors": css_errors,
        "robots_txt": (site_dir / "robots.txt").read_text(encoding="utf-8") if (site_dir / "robots.txt").is_file() else "",
    }
    q18 = {
        "status": "PASS" if (not meta_errors and not dup_titles) else "FAIL",
        "pages_checked": len(meta_rows),
        "errors": meta_errors,
        "duplicate_titles": dup_titles,
        "duplicate_descriptions": dup_descs,
        "matrix": meta_rows,
    }
    q19 = {
        "status": "PASS" if not jsonld_errors else "FAIL",
        "pages_checked": len(jsonld_rows),
        "errors": jsonld_errors,
        "pages": jsonld_rows,
    }
    llm_extraction["status"] = "PARTIAL" if all(v for k,v in llm_extraction.items() if k.startswith("q")) else "FAIL"
    q21 = {
        "status": "PARTIAL" if q17["robots_txt"].strip() == "User-agent: *\nDisallow: /" else "FAIL",
        "private_robots": q17["robots_txt"].strip(),
        "crawler_matrix_policy": {
            "search_and_ai_search_allow_on_public_opt_in": ["Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot"],
            "user_initiated_fetch_documented": ["ChatGPT-User", "Claude-User"],
            "bulk_training_disallow": ["GPTBot", "Google-Extended", "ClaudeBot", "CCBot"],
        },
    }
    return q17, q18, q19, llm_extraction, q21


def check_q22_q26_q28_manifests_content_ci(site_dir: Path) -> tuple[dict, dict, dict]:
    # Q22 manifests
    manifest_file = site_dir.parent / "manifest.json"
    sums_file = site_dir.parent / "SHA256SUMS"
    manifest_data = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.is_file() else {}
    outputs = manifest_data.get("outputs", {})
    actual = {f.relative_to(site_dir).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
              for f in site_dir.rglob("*") if f.is_file()}
    q22 = {
        "status": "PASS" if (bool(actual) and actual == outputs and "manifest.json" not in actual and manifest_data.get("release") == "HOLD") else "FAIL",
        "private_manifest_exists": manifest_file.is_file(),
        "sha256sums_exists": sums_file.is_file(),
        "outputs_in_manifest": len(manifest_data.get("outputs", {})),
        "manifest_excluded_from_webroot": not (site_dir / "manifest.json").exists(),
        "webmanifest_decision": "No forced PWA/Service-Worker/invented-icons; minimal data-URI icon preserved.",
    }

    # Q26 content integrity
    rc_check, out_check = run_cmd(["node", "scripts/check.mjs"])
    rc_mig, out_mig = run_cmd(["npm", "run", "migration", "--silent"])
    q26 = {
        "status": "PASS" if (rc_check == 0 and rc_mig == 0) else "FAIL",
        "catalog_check_ok": rc_check == 0,
        "migration_check_ok": rc_mig == 0,
        "editorial_legal_blockers_separate": [
            "Impressum & Datenschutz legal texts (content/publication.json empty, HOLD)",
            "Owner media rights clearance for public release",
            "Missing editorial content documented in docs/CONTENT_COMPLETION.md",
        ],
    }

    # Q28 CI local workflow validation
    wf_dir = ROOT / ".github/workflows"
    wf_files = sorted(wf_dir.glob("*.yml")) if wf_dir.is_dir() else []
    wf_checks: list[dict] = []
    sha_pin_re = re.compile(r"uses:\s+[^@\s]+@([0-9a-f]{40})\b")
    for wf in wf_files:
        txt = wf.read_text(encoding="utf-8")
        uses_lines = [line.strip() for line in txt.splitlines() if "uses:" in line]
        unpinned = [u for u in uses_lines if not sha_pin_re.search(u)]
        has_min_perms = "contents: read" in txt
        no_prt = "pull_request_target" not in txt
        wf_checks.append({
            "file": wf.relative_to(ROOT).as_posix(),
            "uses_count": len(uses_lines),
            "unpinned_actions": unpinned,
            "has_minimal_contents_read": has_min_perms,
            "no_pull_request_target": no_prt,
        })
    q28 = {
        "status": "BLOCKED",
        "local_workflows_valid": bool(wf_files) and all(not c["unpinned_actions"] and c["has_minimal_contents_read"] and c["no_pull_request_target"] for c in wf_checks),
        "workflows": wf_checks,
        "historic_github_repo": "https://github.com/n05a-design/shaye.de (read-only audited, PUBLIC, distinct SHA-1 archive repo)",
        "reason_blocked": "Remote push and external GitHub Runner execution intentionally blocked without explicit owner authorization.",
    }
    if not q28["local_workflows_valid"]:
        q28["status"] = "FAIL"
    return q22, q26, q28
