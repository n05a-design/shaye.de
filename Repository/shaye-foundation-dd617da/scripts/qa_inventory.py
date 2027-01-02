"""Full 15-category file inventory, Q01 repo integrity audit, and Q04 CycloneDX 1.5 SBOM."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import subprocess
import sys
import unicodedata
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HISTORIC_REPO = Path(os.environ.get("SHAYE_HISTORIC_REPO", str(Path.home() / "Library/CloudStorage/OneDrive-Persönlich/Github/shaye.de")))

ROOT_CONFIGS = {
    "package.json",
    "package-lock.json",
    "astro.config.mjs",
    "tsconfig.json",
    "requirements.txt",
    ".gitignore",
    ".gitattributes",
}
ROOT_DOCS = {
    "AGENTS.md",
    "ARCHITECTURE.md",
    "CHANGELOG.md",
    "DEPLOYMENT.md",
    "LICENSING.md",
    "PROJECT_STATE.md",
    "README.md",
    "ROADMAP.md",
    "SHAYE_BEDIENUNG_UND_WARTUNG.md",
    "THIRD_PARTY_NOTICES.md",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def classify_repo_file(rel: str) -> tuple[str, str]:
    p = Path(rel)
    parts = p.parts
    top = parts[0] if parts else ""
    if rel in ROOT_CONFIGS or rel.startswith(".github/"):
        return "09_config", "configuration"
    if rel in ROOT_DOCS or top == "docs":
        if rel.startswith("docs/hosting/"):
            return "09_config", "hosting-config"
        return "13_documentation", "documentation"
    if top in {"src", "variants", "studio"}:
        return "01_dev_sources", f"{top}-source"
    if top == "dist":
        return "02_generated_dev", "astro-dist"
    if rel == ".local/catalog.json" or rel.startswith(".local/cache/"):
        return "02_generated_dev", "media-catalog-or-cache"
    if rel.startswith("public/media/"):
        if rel.endswith(".woff2"):
            return "06_webfonts", "webfont"
        if rel.endswith(".webm"):
            return "07_videos", "video"
        return "05_media_derivatives", "image-derivative"
    if top in {"content", "fixture"} or rel == "public/favicon.svg":
        return "08_content_and_fixtures", "content-or-fixture"
    if top == "scripts":
        return "10_build_and_release_scripts", "script"
    if top == "tests":
        return "11_tests", "test"
    if top in {".agents", ".claude"}:
        return "12_agent_skills", "skill"
    if top == "design":
        return "01_dev_sources", "design-token-source"
    return "09_config", "other"


def scan_repo_integrity(site_dir: Path, scratch_dir: Path | None) -> dict:
    """Run Q01 checks across the development repository."""
    symlinks: list[str] = []
    embedded_git: list[str] = []
    temp_junk: list[str] = []
    non_nfc: list[str] = []
    lower_map: dict[str, list[str]] = defaultdict(list)
    large_files: list[dict] = []

    skip_top = {"node_modules", ".git", ".astro", ".ruff_cache", ".local"}
    for root, dirs, files in os.walk(ROOT, followlinks=False):
        rel_root = Path(root).relative_to(ROOT)
        if rel_root.parts and rel_root.parts[0] in skip_top:
            dirs[:] = []
            continue
        for d in list(dirs):
            p = Path(root) / d
            rel = p.relative_to(ROOT).as_posix()
            if p.is_symlink():
                symlinks.append(rel)
                dirs.remove(d)
                continue
            if d == ".git" and rel != ".git":
                embedded_git.append(rel)
                dirs.remove(d)
                continue
            if d in {"node_modules", ".astro", ".ruff_cache", ".local"}:
                dirs.remove(d)
                continue
            lower_map[rel.lower()].append(rel)
            if unicodedata.normalize("NFC", rel) != rel:
                non_nfc.append(rel)
        for fn in files:
            p = Path(root) / fn
            rel = p.relative_to(ROOT).as_posix()
            if p.is_symlink():
                symlinks.append(rel)
                continue
            lower_map[rel.lower()].append(rel)
            if unicodedata.normalize("NFC", rel) != rel:
                non_nfc.append(rel)
            if fn == ".DS_Store" or fn.endswith((".tmp", ".bak", ".swp", "~")):
                temp_junk.append(rel)
            else:
                sz = p.stat().st_size
                if sz >= 5 * 1024 * 1024:
                    large_files.append({"path": rel, "bytes": sz})

    case_collisions = [paths for paths in lower_map.values() if len(paths) > 1]

    fsck_proc = subprocess.run(
        ["git", "fsck", "--full"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    status_proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    submodules_exists = (ROOT / ".gitmodules").exists()

    gitleaks_status = "UNVERIFIED"
    gitleaks_findings: list[dict] = []
    if subprocess.run(["which", "gitleaks"], capture_output=True, check=False).returncode == 0:
        gl = subprocess.run(
            ["gitleaks", "detect", "--source", str(ROOT), "--no-banner", "--redact=100", "--report-format", "json", "--report-path", "-", "--exit-code", "1"],
            capture_output=True,
            text=True,
            check=False,
        )
        gitleaks_status = "PASS" if gl.returncode == 0 else "FAIL"
        try:
            gitleaks_findings = json.loads(gl.stdout) if gl.stdout.strip().startswith("[") else []
        except json.JSONDecodeError:
            gitleaks_findings = []

    return {
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "git_branch": subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip(),
        "git_object_format": subprocess.check_output(["git", "rev-parse", "--show-object-format"], cwd=ROOT, text=True).strip(),
        "git_fsck_ok": fsck_proc.returncode == 0,
        "git_dirty_entries": [line for line in status_proc.stdout.splitlines() if line.strip()],
        "submodules_present": submodules_exists,
        "symlinks": symlinks,
        "embedded_git": embedded_git,
        "case_collisions": case_collisions,
        "non_nfc_paths": non_nfc,
        "temp_junk_untracked_ok": temp_junk,
        "large_files_ge_5mb": large_files,
        "gitleaks_status": gitleaks_status,
        "gitleaks_findings_count": len(gitleaks_findings),
        "site_dir_exists": site_dir.is_dir(),
        "scratch_dir_exists": bool(scratch_dir and scratch_dir.is_dir()),
    }


def build_inventory(site_dir: Path, scratch_dir: Path | None) -> dict:
    entries: list[dict] = []
    by_hash: dict[str, list[str]] = defaultdict(list)

    def add_entry(path: Path, rel: str, category: str, role: str, status: str = "VERIFIED", checks: list[str] | None = None, exclusion: str | None = None) -> None:
        digest = sha256_file(path)
        size = path.stat().st_size
        ext = path.suffix.lower().lstrip(".") or path.name
        entries.append({
            "path": rel,
            "category": category,
            "type": ext,
            "bytes": size,
            "sha256": digest,
            "role": role,
            "status": status,
            "checks": checks or [],
            "issues": [],
            "exclusion_reason": exclusion,
        })
        by_hash[digest].append(rel)

    # 1..13 from repo (excluding node_modules, .git, .astro, .ruff_cache, transient .local except catalog & cache)
    skip_dirs = {"node_modules", ".git", ".astro", ".ruff_cache", ".local"}
    for root, dirs, files in os.walk(ROOT, followlinks=False):
        rel_root = Path(root).relative_to(ROOT)
        if rel_root.parts and rel_root.parts[0] in skip_dirs:
            dirs[:] = []
            continue
        dirs[:] = sorted(d for d in dirs if d not in skip_dirs)
        for fn in sorted(files):
            if fn == ".DS_Store":
                continue
            p = Path(root) / fn
            if p.is_symlink():
                continue
            rel = p.relative_to(ROOT).as_posix()
            cat, role = classify_repo_file(rel)
            add_entry(p, rel, cat, role)

    # Generated .local/catalog.json and .local/cache
    cat_file = ROOT / ".local/catalog.json"
    if cat_file.is_file():
        add_entry(cat_file, ".local/catalog.json", "02_generated_dev", "media-catalog")
    cache_dir = ROOT / ".local/cache"
    if cache_dir.is_dir():
        for p in sorted(cache_dir.rglob("*")):
            if p.is_file() and not p.is_symlink():
                add_entry(p, p.relative_to(ROOT).as_posix(), "02_generated_dev", "media-cache")

    # 03: Productive static outputs
    if site_dir.is_dir():
        for p in sorted(site_dir.rglob("*")):
            if p.is_file() and not p.is_symlink():
                rel = f"site-private/{p.relative_to(site_dir).as_posix()}"
                add_entry(p, rel, "03_productive_static_output", "static-e-output")

    # 04: Protected original media metadata (never copies bytes; references catalog original sha256)
    if cat_file.is_file():
        catalog = json.loads(cat_file.read_text(encoding="utf-8"))
        for mid, media in sorted(catalog.get("media", {}).items()):
            entries.append({
                "path": f"protected-original://{mid}",
                "category": "04_original_media",
                "type": "source-image-ref",
                "bytes": 0,
                "sha256": media.get("sha256", ""),
                "role": f"original-media-ref ({media.get('release', 'HOLD')})",
                "status": "EXCLUDED_PROTECTED",
                "checks": ["sha256-catalog-binding"],
                "issues": [],
                "exclusion_reason": "Protected original media kept outside public/repo outputs; verified via catalog sha256 binding.",
            })

    # 14: Private QA evidence
    if scratch_dir and scratch_dir.is_dir():
        for p in sorted(scratch_dir.rglob("*")):
            if p.is_file() and p.name != "file-inventory.json":
                add_entry(p, f"qa-evidence/{p.relative_to(scratch_dir).as_posix()}", "14_private_qa_evidence", "qa-artifact")

    # 15: External historic repo reference (metadata summary only)
    if HISTORIC_REPO.is_dir():
        hist_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HISTORIC_REPO, capture_output=True, text=True, check=False).stdout.strip()
        entries.append({
            "path": str(HISTORIC_REPO),
            "category": "15_external_historic",
            "type": "git-repo-ref",
            "bytes": 0,
            "sha256": hist_head,
            "role": "historic-github-exchange-repo (n05a-design/shaye.de)",
            "status": "READ_ONLY_EXTERNAL",
            "checks": ["git-head-read-only"],
            "issues": [],
            "exclusion_reason": "Separate historic SHA-1 exchange repository; read-only audited, never modified.",
        })

    # Duplicate content across non-excluded repo files (informative)
    dup_groups = [
        {"sha256": h, "paths": paths}
        for h, paths in by_hash.items()
        if len(paths) > 1 and any(not p.startswith(("site-private/", "dist/")) for p in paths)
    ]

    summary: dict[str, dict[str, int]] = defaultdict(lambda: {"count": 0, "bytes": 0})
    for e in entries:
        summary[e["category"]]["count"] += 1
        summary[e["category"]]["bytes"] += e["bytes"]

    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "root": str(ROOT),
        "site_dir": str(site_dir),
        "total_entries": len(entries),
        "by_category": dict(sorted(summary.items())),
        "duplicate_hash_groups_sample": dup_groups[:30],
        "duplicate_hash_groups_total": len(dup_groups),
        "entries": entries,
    }


def build_sbom() -> dict:
    """Generate CycloneDX 1.5 SBOM separating build/dev dependencies from 0 product runtime deps."""
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))
    direct_prod = set(pkg.get("dependencies", {}))
    direct_dev = set(pkg.get("devDependencies", {}))

    components: list[dict] = []
    for pkg_path, meta in sorted(lock.get("packages", {}).items()):
        if not pkg_path:
            continue
        name = pkg_path.removeprefix("node_modules/").split("node_modules/")[-1]
        is_dev = bool(meta.get("dev"))
        scope_label = "build-time-framework" if name in direct_prod else ("dev-tooling" if name in direct_dev or is_dev else "transitive-build")
        comp: dict = {
            "type": "library",
            "bom-ref": f"pkg:npm/{name}@{meta.get('version', '0.0.0')}",
            "name": name,
            "version": meta.get("version", "0.0.0"),
            "purl": f"pkg:npm/{name}@{meta.get('version', '0.0.0')}",
            "scope": "excluded" if is_dev else "required",
            "properties": [
                {"name": "shaye:ecosystem", "value": "npm"},
                {"name": "shaye:lifecycle", "value": scope_label},
                {"name": "shaye:shipped-in-static-output", "value": "false"},
            ],
        }
        if meta.get("license"):
            comp["licenses"] = [{"license": {"id": meta["license"]}}]
        if meta.get("integrity"):
            comp["hashes"] = [{"alg": "SHA-512", "content": meta["integrity"]}]
        components.append(comp)

    for dist in sorted(importlib.metadata.distributions(), key=lambda d: d.metadata["Name"].lower()):
        name = dist.metadata["Name"]
        version = dist.version
        components.append({
            "type": "library",
            "bom-ref": f"pkg:pypi/{name}@{version}",
            "name": name,
            "version": version,
            "purl": f"pkg:pypi/{name}@{version}",
            "scope": "excluded",
            "properties": [
                {"name": "shaye:ecosystem", "value": "python-venv"},
                {"name": "shaye:lifecycle", "value": "build-and-qa-tooling"},
                {"name": "shaye:shipped-in-static-output", "value": "false"},
            ],
        })

    npm_audit = subprocess.run(["npm", "audit", "--json"], cwd=ROOT, capture_output=True, text=True, check=False)
    audit_meta = {}
    try:
        audit_meta = json.loads(npm_audit.stdout).get("metadata", {}).get("vulnerabilities", {})
    except json.JSONDecodeError:
        pass

    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(UTC).isoformat(),
            "component": {
                "type": "application",
                "name": "shaye.de",
                "version": pkg.get("version", "0.9.4"),
                "description": "SHAYE static portfolio distribution (zero runtime dependencies)",
                "properties": [
                    {"name": "shaye:product-runtime-dependencies", "value": "0"},
                    {"name": "shaye:build-dev-components", "value": str(len(components))},
                    {"name": "shaye:npm-audit-vulnerabilities", "value": json.dumps(audit_meta)},
                ],
            },
        },
        "components": components,
    }


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/shaye-inv")
    site_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(os.environ.get("SHAYE_VERIFY_DIST", str(Path.home() / "SHAYE-Perf-RC1/site-private")))
    out_dir.mkdir(parents=True, exist_ok=True)
    q01 = scan_repo_integrity(site_dir, out_dir)
    inv = build_inventory(site_dir, out_dir)
    sbom = build_sbom()
    (out_dir / "q01-integrity.json").write_text(json.dumps(q01, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "file-inventory.json").write_text(json.dumps(inv, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "sbom.cdx.json").write_text(json.dumps(sbom, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "q01_fsck": q01["git_fsck_ok"],
        "q01_gitleaks": q01["gitleaks_status"],
        "q01_symlinks": len(q01["symlinks"]),
        "q01_case_collisions": len(q01["case_collisions"]),
        "inventory_total": inv["total_entries"],
        "by_category": inv["by_category"],
        "sbom_components": len(sbom["components"]),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
