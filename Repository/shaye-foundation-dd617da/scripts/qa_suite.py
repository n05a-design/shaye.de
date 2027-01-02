"""SHAYE Full-Spectrum Web Quality Suite (Q01-Q33) CLI Orchestrator."""

from __future__ import annotations

import argparse
import os
import tempfile
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SITE = Path(os.environ.get("SHAYE_SITE", str(Path.home() / "SHAYE-Perf-RC1/site-private")))
_HOME_REF = Path.home() / "SHAYE-DF-01-04/site-private"
DEFAULT_REF = Path(
    os.environ.get(
        "SHAYE_REF",
        str(_HOME_REF if _HOME_REF.is_dir() else Path.home() / "Library/CloudStorage/OneDrive-Persönlich/Github/shaye.de/Repository/SHAYE-DF-01-04/site-private"),
    )
)
def _run_py(script: Path, *args: str) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(script), *args], cwd=ROOT, capture_output=True, text=True, check=False)
    return p.returncode, (p.stdout + p.stderr).strip()


def _run_node(args: list[str]) -> tuple[int, str]:
    p = subprocess.run(["node", *args], cwd=ROOT, capture_output=True, text=True, check=False)
    return p.returncode, (p.stdout + p.stderr).strip()


def _check_109_anchors(site_dir: Path) -> dict:
    from bs4 import BeautifulSoup
    plate_pairs: set[tuple[str, str]] = set()
    for p in site_dir.rglob("*.html"):
        rel = p.relative_to(site_dir).as_posix()
        soup = BeautifulSoup(p.read_bytes(), "html.parser")
        for el in soup.select("[id^='tafel-']"):
            plate_pairs.add((rel, el["id"]))
    return {"status": "PASS" if len(plate_pairs) >= 109 else "FAIL", "tafel_ids_found": len(plate_pairs)}


def main() -> int:
    parser = argparse.ArgumentParser(description="SHAYE Full-Spectrum Web Quality Suite")
    parser.add_argument("--profile", choices=["quick", "standard", "full", "performance", "security", "release"], default="quick")
    parser.add_argument("--site", type=Path, default=DEFAULT_SITE)
    parser.add_argument("--ref", type=Path, default=DEFAULT_REF)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--lighthouse", default="lighthouse")
    parser.add_argument("--metrics", type=Path, help="Local measurements bound to the exact output receipt")
    parser.add_argument("--fixture", action="store_true", help="Run fixture-safe subset for CI without private media.")
    args = parser.parse_args()
    if args.metrics and not args.metrics.is_file():
        parser.error("Complete the metrics run before importing it")

    out_dir = args.out or Path(tempfile.mkdtemp(prefix="SHAYE-QA-", dir=Path.home()))
    if out_dir.resolve().is_relative_to(ROOT):
        raise ValueError("private evidence must remain outside Git")
    out_dir.mkdir(parents=True, exist_ok=True)
    if (out_dir / "quality-register.json").exists():
        raise FileExistsError("Use a fresh evidence folder")
    (out_dir / "quality-register.json").write_text(json.dumps(dict(status="INCOMPLETE", release_status="HOLD")))
    site_dir: Path = (ROOT / "dist-fixture") if args.fixture else args.site
    ref_dir: Path | None = None if args.fixture else (args.ref if args.ref.is_dir() else None)

    sys.path.insert(0, str(ROOT / "tests"))
    sys.path.insert(0, str(ROOT / "scripts"))
    import qa_inventory as qi
    import qa_checks_static as qs
    import qa_checks_runtime as qr

    profile = args.profile
    from qa_product import identity, real_pair, validate_metrics
    if profile == "full" and not args.fixture:
        site_dir = real_pair(out_dir)
    q01 = qi.scan_repo_integrity(site_dir, out_dir)
    inv = qi.build_inventory(site_dir, out_dir)
    sbom = qi.build_sbom()
    (out_dir / "q01-integrity.json").write_text(json.dumps(q01, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "file-inventory.json").write_text(json.dumps(inv, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "sbom.cdx.json").write_text(json.dumps(sbom, indent=2, ensure_ascii=False), encoding="utf-8")

    q02 = qs.check_q02_source_and_output(site_dir)
    q03 = qs.check_q03_code_quality(site_dir)
    if q02["ruff_critical_rc"]:
        q03["status"] = "FAIL"
    audit = subprocess.run(["npm", "audit", "--json"], cwd=ROOT, capture_output=True, check=False)
    (out_dir / "audit.json").write_bytes(audit.stdout)
    q04 = {
        "status": "PARTIAL" if audit.returncode == 0 else "FAIL",
        "reason_partial": "See audit.json, CycloneDX and any separately available pip-audit results.",
        "sbom_components": len(sbom["components"]),
    }

    if profile in ("full","security","release") and not args.fixture:
        import shutil
        if shutil.which("pip-audit"):
            pip = subprocess.run(["pip-audit","--disable-pip","--no-deps","-r","requirements.txt",
                                  "-f","json","-o",str(out_dir/"pip-audit.json")],
                                 cwd=ROOT, capture_output=True, check=False)
            (out_dir / "pip-audit.log").write_bytes(pip.stderr)
            if pip.returncode:
                q04["status"] = "FAIL"
    if args.fixture:
        if not (site_dir / "index.html").is_file():
            raise ValueError("fixture output missing")
        register = {
            "generated_at": datetime.now(UTC).isoformat(),
            "profile": f"{profile} (fixture)",
            "commit": q01["git_head"],
            "checks": {"Q01": "PASS" if q01["git_fsck_ok"] else "FAIL", "Q02": q02["status"], "Q03": q03["status"], "Q04": q04["status"]},
        }
        (out_dir / "quality-register.json").write_text(json.dumps(register, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(register, indent=2, ensure_ascii=False))
        return 0 if all(v in {"PASS", "PARTIAL"} for v in register["checks"].values()) else 1

    from test_perf_budget import check_distribution
    budget = check_distribution(site_dir)
    (out_dir / "budgets.json").write_text(json.dumps(budget, indent=2))
    binding = identity(site_dir)
    (out_dir / "binding.json").write_text(json.dumps(dict(identity=binding, git=q01["git_head"],
        dirty=q01["git_dirty_entries"]), indent=2))
    q05 = qs.check_q05_static_gen(site_dir)
    q10 = qs.check_q10_media(site_dir)
    q11 = qs.check_q11_fonts(site_dir)
    q17, q18, q19, q20, q21 = qs.check_q17_to_q21_seo_meta_jsonld_llm(site_dir)
    q22, q26, q28 = qs.check_q22_q26_q28_manifests_content_ci(site_dir)
    q27_anchors = _check_109_anchors(site_dir)

    (out_dir / "metadata-matrix.json").write_text(json.dumps(q18, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "jsonld-report.json").write_text(json.dumps(q19, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "llm-extraction.json").write_text(json.dumps(q20, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "manifest-audit.json").write_text(json.dumps(q22, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "ci-qualification.json").write_text(json.dumps(q28, indent=2, ensure_ascii=False), encoding="utf-8")

    # Release gates (Q30)
    rc_hold, hold_log = _run_node(["scripts/release.mjs"])
    rc_pub, pub_log = _run_node(["scripts/release.mjs", "--public"])
    rc_tpr, tpr_log = _run_py(ROOT / "tests/test_public_release.py")
    rc_idx, idx_log = _run_py(ROOT / "tests/indexing_policy.py")
    rc_atom, atom_log = _run_py(ROOT / "tests/release_atomic.py")
    (out_dir / "release-checks.json").write_text(json.dumps({
        "hold":[rc_hold,hold_log], "public":[rc_pub,pub_log], "fixture":[rc_tpr,tpr_log],
        "indexing":[rc_idx,idx_log], "atomic":[rc_atom,atom_log]}, indent=2))
    q30_ok = (rc_hold == 2 and rc_pub == 2 and rc_tpr == 0 and rc_idx == 0 and rc_atom == 0)

    # Runtime / Playwright / Hosting / Repro / Scale
    runtime_res = {}
    repro_scale = {}
    q25 = {"status": "UNVERIFIED"}
    q33 = {"status": "UNVERIFIED"}
    mut_res = {"status": "UNVERIFIED", "total": 24, "detected": 0}
    df_ok = True
    if profile in {"full", "release"}:
        from concurrent.futures import ThreadPoolExecutor
        from qa_regression import regress
        executor = ThreadPoolExecutor(max_workers=1)
        regression = executor.submit(regress, site_dir, out_dir)

    if profile in {"full", "security", "release"}:
        import qa_check_q33 as q33_mod
        q33 = q33_mod.run_q33(site_dir, out_file=out_dir / "q33-hygiene-provenance.json")

    if profile in {"full", "performance", "standard", "security"}:
        q25 = qr.check_q25_http_hosting(site_dir)

    if profile == "full":
        from qa_output import verify
        if not verify(site_dir, out_dir / "semantic-priority.json"):
            q18["status"] = "FAIL"
            (out_dir / "metadata-matrix.json").write_text(json.dumps(q18, indent=2, ensure_ascii=False))
    if profile in {"full", "performance"}:
        full_routes = profile == "full"
        runtime_res = qr.check_q08_q09_q12_q13_q14_q15_q16_q23_q24_q29(
            site_dir,
            ref_dir if profile == "full" else None,
            full_routes=full_routes,
            perf_runs_core=0 if args.metrics else 5,
            perf_runs_rest=0 if args.metrics else (3 if profile == "full" else 1),
        )
        from qa_lighthouse import audit as lighthouse
        perf = runtime_res["q08_performance"]
        if args.metrics:
            imported = json.loads(args.metrics.read_bytes())
            measured = imported["identity"]
            if measured != binding:
                # The receipt can include changed QA scripts. Require exact product and input snapshots.
                from synthetic10 import need, digest
                original = args.metrics.parent / "measured-manifest.json"
                need(digest(original.read_bytes()) == measured["manifest"], "measurement receipt")
                need(json.loads(original.read_bytes())["outputs"] == json.loads((site_dir.parent / "manifest.json").read_bytes())["outputs"],
                     "different measured bytes")
                need(all(measured[k] == binding[k] for k in ("snapshot","content","output","files")), "different snapshot")
                perf["measuredIdentity"] = measured
            validate_metrics(site_dir, dict(imported, identity=binding))
            perf.update(routes=imported["routes"], routes_measured=len(imported["routes"]))
        perf.update(identity=binding, git=q01["git_head"])
        if full_routes:
            validate_metrics(site_dir, perf)
        if not lighthouse(site_dir, out_dir / "lighthouse", args.lighthouse):
            perf["status"] = "FAIL"
        (out_dir / "optimized-full.json").write_text(json.dumps(runtime_res["q08_performance"], indent=2, ensure_ascii=False), encoding="utf-8")
        (out_dir / "browser-a11y-responsive.json").write_text(
            json.dumps({
                k: runtime_res[k]
                for k in ("q09_interactions", "q12_browsers", "q13_responsive", "q14_accessibility", "q15_functional", "q16_nojs")
            }, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (out_dir / "visual-regression-full.json").write_text(json.dumps(runtime_res["q29_visual_regression"], indent=2, ensure_ascii=False), encoding="utf-8")

    if profile in {"full", "release"}:
        repro_scale = qr.check_q06_q07_q31_q32_build_repro_scale_portability()
        (out_dir / "build-repro-scale.json").write_text(json.dumps(repro_scale, indent=2, ensure_ascii=False), encoding="utf-8")

        import test_qa_mutations as tqm
        mut_res = tqm.run_mutations(site_dir=site_dir, out_file=out_dir / "mutations-report.json")

        df_ok = regression.result()
        executor.shutdown()
        pq = subprocess.run([sys.executable, "tests/test_pq_contracts.py"], cwd=ROOT,
            env=dict(os.environ, SHAYE_VERIFY_DIST=str(site_dir)), capture_output=True, check=False)
        (out_dir / "contracts.log").write_bytes(pq.stdout + pq.stderr)
        q30_ok = q30_ok and mut_res["status"] == "PASS" and pq.returncode == 0 and df_ok

    # Security summary (Q23 + Q24)
    sec_summary = {
        "q01_gitleaks": q01["gitleaks_status"],
        "q23_privacy": runtime_res.get("q23_privacy", {"status": "UNVERIFIED"}),
        "q24_csp_compatibility": runtime_res.get("q24_csp", {"status": "UNVERIFIED"}),
        "q30_release_hold_verified": q30_ok,
    }
    (out_dir / "security-summary.json").write_text(json.dumps(sec_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build Q01..Q32 Machine-Readable Register (Section 5)
    commit = q01["git_head"]
    snap = binding["snapshot"]

    def entry(qid: str, goal: str, status: str, evidence: str, rel_rel: str = "REQUIRED") -> dict:
        return {
            "id": qid,
            "goal": goal,
            "subject": str(site_dir),
            "method": "SHAYE Full-Spectrum QA Suite",
            "expected": "Zero defects within Design Freeze & HOLD boundaries",
            "actual": status,
            "affected": "44 regular routes + /404.html + repo sources",
            "tool_version": "qa_suite.py 1.0",
            "commit": commit,
            "snapshot": snap,
            "evidence_ref": evidence,
            "impl_status": "IMPLEMENTED",
            "evidence_status": status,
            "release_relevance": rel_rel,
            "status": status,
        }

    q12_status = "UNVERIFIED"
    if "q12_browsers" in runtime_res:
        b_ok = all(v["status"] == "PASS" for v in runtime_res["q12_browsers"].values())
        q12_status = "PARTIAL" if b_ok else "FAIL"

    q07_status = "UNVERIFIED"
    if profile == "full" and (ROOT / "tests/recovery.py").is_file():
        rc_rec, recovery = _run_py(ROOT / "tests/recovery.py")
        (out_dir / "recovery.log").write_text(recovery)
        q07_status = "PASS" if rc_rec == 0 and mut_res["status"] == "PASS" else "FAIL"

    q29_status = "UNVERIFIED"
    if "q29_visual_regression" in runtime_res:
        q29_status = "PASS" if (runtime_res["q29_visual_regression"]["status"] == "PASS" and df_ok) else "FAIL"

    register_items = [
        entry("Q01", "Repo & File Integrity (git fsck, gitleaks, symlinks, case, NFC)", "PASS" if (q01["git_fsck_ok"] and q01["gitleaks_status"] == "PASS" and not q01["symlinks"] and not q01["case_collisions"]) else "FAIL", "q01-integrity.json"),
        entry("Q02", "Full Source & Output Syntax/Type Validation", q02["status"], "quality-register.json"),
        entry("Q03", "Code Quality, Complexity & Maintainability", q03["status"], "quality-register.json"),
        entry("Q04", "Dependencies, SBOM & Supply Chain (npm audit, CycloneDX)", q04["status"], "sbom.cdx.json"),
        entry("Q05", "Full Static Generation (44+1 routes, 656 outputs, 0 leaks)", q05["status"], "file-inventory.json"),
        entry("Q06", "Reproducible Builds across distinct paths & TZ", repro_scale.get("q06_reproducibility", {}).get("status", "UNVERIFIED"), "build-repro-scale.json"),
        entry("Q07", "Build Robustness, Cache & Recovery", q07_status, "mutations-report.json"),
        entry("Q08", "Full Website Performance (44+1 routes Desktop+Mobile; local Lighthouse)", runtime_res.get("q08_performance", {}).get("status", "UNVERIFIED"), "optimized-full.json"),
        entry("Q09", "Interaction & Rendering Performance", runtime_res.get("q09_interactions", {}).get("status", "UNVERIFIED"), "browser-a11y-responsive.json"),
        entry("Q10", "Full Media Audit (589 WebPs + 7 silent WebMs)", q10["status"], "file-inventory.json"),
        entry("Q11", "Full Font & Typography Audit (10 WOFF2s)", q11["status"], "file-inventory.json"),
        entry("Q12", "Browser Compatibility (Chromium/Firefox/WebKit; native Safari/devices unverified)", q12_status, "browser-a11y-responsive.json"),
        entry("Q13", "Responsive Qualification (320-2560px + landscape; physical devices unverified)", runtime_res.get("q13_responsive", {}).get("status", "UNVERIFIED"), "browser-a11y-responsive.json"),
        entry("Q14", "Accessibility & WCAG 2.2 AA (90 axe runs; manual/screenreader unverified)", runtime_res.get("q14_accessibility", {}).get("status", "UNVERIFIED"), "browser-a11y-responsive.json"),
        entry("Q15", "Full Functional & Composite Interactions", runtime_res.get("q15_functional", {}).get("status", "UNVERIFIED"), "browser-a11y-responsive.json"),
        entry("Q16", "Progressive Enhancement & No-JS (44+1 routes)", runtime_res.get("q16_nojs", {}).get("status", "UNVERIFIED"), "browser-a11y-responsive.json"),
        entry("Q17", "Technical SEO & Sitemap/Ref Integrity", q17["status"], "metadata-matrix.json"),
        entry("Q18", "Full Metadata Matrix (45 pages)", q18["status"], "metadata-matrix.json"),
        entry("Q19", "Structured Data (JSON-LD Schema.org)", q19["status"], "jsonld-report.json"),
        entry("Q20", "LLM, AI Search & Local Semantic Extraction", q20["status"], "llm-extraction.json"),
        entry("Q21", "Robots, Crawlers & AI Usage Policy Matrix", q21["status"], "quality-register.json"),
        entry("Q22", "Manifests (Private, Build, SBOM, Webmanifest policy)", q22["status"], "manifest-audit.json"),
        entry("Q23", "Privacy & External Dependencies (0 cookies, 0 3rd-party reqs)", runtime_res.get("q23_privacy", {}).get("status", "UNVERIFIED"), "security-summary.json"),
        entry("Q24", "Web Security & CSP Compatibility", runtime_res.get("q24_csp", {}).get("status", "UNVERIFIED"), "security-summary.json"),
        entry("Q25", "Hosting & Network Qualification (Local HTTP/Gzip/Brotli/Range; live Alfahosting unverified)", q25["status"], "quality-register.json"),
        entry("Q26", "Content & Data Integrity (editorial/legal blockers separated)", q26["status"], "docs/CONTENT_COMPLETION.md"),
        entry("Q27", "URL Migration (263 URLs, 14 hosts) & 109 #tafel-* Anchors", q27_anchors["status"] if q26["migration_check_ok"] else "FAIL", "quality-register.json"),
        entry("Q28", "GitHub CI Workflows (SHA-pinned locally; live runner BLOCKED)", q28["status"], "ci-qualification.json"),
        entry("Q29", "Full Design Regression vs Design Freeze + DF-01..04", q29_status, "visual-regression-full.json"),
        entry("Q30", "Release Security & Publication HOLD Gates", "PASS" if q30_ok else "FAIL", "mutations-report.json"),
        entry("Q31", "Scalability (1x, 2x, 5x, 10x synthetic projection)", repro_scale.get("q31_scalability", {}).get("status", "UNVERIFIED"), "build-repro-scale.json"),
        entry("Q32", "Maintainability, Space/Unicode Portability & Recovery", repro_scale.get("q32_portability", {}).get("status", "UNVERIFIED"), "build-repro-scale.json"),
        entry("Q33", "Production Artifact Hygiene, Dev Leakage & Provenance Integrity", q33.get("status", "UNVERIFIED"), "q33-hygiene-provenance.json"),
    ]

    if profile == "full":
        from private_static import input_identity
        recorded = json.loads((site_dir.parent / "manifest.json").read_bytes())["source"]["renderInputs"]
        if recorded != {k:v[0] for k,v in input_identity().items()}:
            raise RuntimeError("source changed during qualification")
    if identity(site_dir) != binding:
        raise RuntimeError("site changed")
    counts = {}
    for item in register_items:
        counts[item["status"]] = counts.get(item["status"], 0) + 1

    register = {
        "generated_at": datetime.now(UTC).isoformat(),
        "profile": profile,
        "commit": commit,
        "snapshot": snap,
        "release_status": "HOLD",
        "counts": counts,
        "status": "FAIL" if counts.get("FAIL") else ("INCOMPLETE" if any(k != "PASS" for k in counts) else "PASS"),
        "q01_to_q33": register_items,
        "details": {"q04": q04, "q02": q02, "q03": q03, "q05": q05, "q10": q10, "q11": q11, "q17": q17, "q21": q21, "q25": q25, "q26": q26, "q27_anchors": q27_anchors, "q30_ok": q30_ok},
    }
    (out_dir / "quality-register.json").write_text(json.dumps(register, indent=2, ensure_ascii=False), encoding="utf-8")

    coverage = {
        "generated_at": datetime.now(UTC).isoformat(),
        "inventory_entries": inv["total_entries"],
        "routes_total": 45,
        "routes_checked_runtime": len(runtime_res.get("q08_performance", {}).get("routes", {})),
        "media_webp_checked": q10["webp_count"],
        "media_webm_checked": q10["webm_count"],
        "fonts_woff2_checked": q11["woff2_count"],
        "browsers_emulated": ["chromium", "firefox", "webkit"] if "q12_browsers" in runtime_res else [],
        "browsers_unverified_native": ["native-safari", "native-edge", "physical-ios", "physical-android"],
        "axe_runs": runtime_res.get("q14_accessibility", {}).get("runs", 0),
        "visual_comparisons": runtime_res.get("q29_visual_regression", {}).get("comparisons", 0),
        "mutation_controls": f"{mut_res.get('detected', 0)}/{mut_res.get('total', 15)}",
        "requirements_counts": counts,
    }
    (out_dir / "coverage-report.json").write_text(json.dumps(coverage, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps({"profile": profile, "counts": counts, "mutations": f"{mut_res.get('detected', 0)}/{mut_res.get('total', 15)}"}, indent=2))
    if counts.get("FAIL"):
        return 1
    return 2 if profile in ("full","release") and register["status"] != "PASS" else 0


if __name__ == "__main__":
    sys.exit(main())
