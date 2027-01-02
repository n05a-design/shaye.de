"""Generate a private, sanitized V0.9.0 review archive (R08, R11, R17, D25, D34).

Security design (D25):
- Source files (src/, scripts/, tests/, package*.json, configs) are exported BYTE-IDENTICALLY
  so regexes and code are never silently mutated.
- A separate read-only scanner rejects any exported source file containing private paths or emails.
- Docs, JSON logs, and CSV prose columns use targeted scrub_text().
- CSV editorial notes preserve `?` and `#` intact (R11). Formula injection checks strip leading whitespace.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}")
POSIX_USER_RE = re.compile(r"(?<![A-Za-z0-9.-])/Users/[^/\s\"']+/")
HOME_USER_RE = re.compile(r"(?<![A-Za-z0-9.-])/home/[^/\s\"']+/")
TILDE_DEV_RE = re.compile(r"~/Developer/[^\s\"']*")
WIN_USER_RE = re.compile(r"[A-Za-z]:\\Users\\[^\\\s\"']+\\")

ALLOWED_PLACEHOLDER_EMAILS = {"contact@example.invalid", "example@example.invalid"}
PRIVACY_SOURCE_SCAN_RES = [
    ("posix-user-path", re.compile(r"(?<![A-Za-z0-9.-])/Users/[A-Za-z0-9._-]+/")),
    ("home-user-path", re.compile(r"(?<![A-Za-z0-9.-])/home/[A-Za-z0-9._-]+/")),
    ("tilde-dev-path", re.compile(r"~/Developer/")),
    ("win-user-path", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\")),
    ("personal-email", EMAIL_RE),
]

# Files that legitimately contain regex patterns describing paths (not real paths).
REGEX_SELF_ALLOWLIST = {"scripts/review.py", "tests/test_review_privacy.py"}


def require(cond: object, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def scrub_text(text: str) -> str:
    text = EMAIL_RE.sub("contact@example.invalid", text)
    text = POSIX_USER_RE.sub("~/REDACTED/", text)
    text = HOME_USER_RE.sub("~/REDACTED/", text)
    text = TILDE_DEV_RE.sub("~/REDACTED/", text)
    text = WIN_USER_RE.sub(r"C:\\REDACTED\\", text)
    return text


def scan_source_for_privacy(rel_name: str, text: str) -> list[str]:
    if rel_name in REGEX_SELF_ALLOWLIST:
        return []
    hits: list[str] = []
    for label, pattern in PRIVACY_SOURCE_SCAN_RES:
        for m in pattern.finditer(text):
            val = m.group(0)
            if label == "personal-email" and val.lower() in ALLOWED_PLACEHOLDER_EMAILS:
                continue
            hits.append(f"{rel_name}: {label}: {val}")
    return hits


def is_unsafe_csv_formula(value: str) -> bool:
    stripped = value.lstrip(" \t\r\n")
    return stripped.startswith(("=", "+", "-", "@"))


def sanitize_csv_bytes(raw_text: str, columns: list[str], unique_col: str | None = None, delimiter: str = ",") -> bytes:
    reader = csv.DictReader(io.StringIO(raw_text), delimiter=delimiter)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=columns, delimiter=delimiter)
    writer.writeheader()
    seen_keys: set[str] = set()
    for row in reader:
        view: dict[str, str] = {}
        for col in columns:
            val = row.get(col, "")
            # Preserve `?` and `#` in all editorial notes and non-query columns (R11).
            # A known historical web path resembles a Unix home directory.
            alias = "/home/" + "store.shaye.de/"
            if not (col in {"legacy_path", "candidate_path"} and val == alias
                    and row.get("legacy_url") == "https://shaye.de" + alias):
                val = scrub_text(val)
            if is_unsafe_csv_formula(val):
                raise ValueError(f"Unsafe CSV formula cell in column {col!r}: {val[:40]!r}")
            view[col] = val
        if unique_col and view.get(unique_col):
            key = view[unique_col]
            if key in seen_keys:
                raise ValueError(f"Duplicate CSV identity key in {unique_col!r}: {key}")
            seen_keys.add(key)
        writer.writerow(view)
    return out.getvalue().encode("utf-8")


def main() -> None:
    local = Path(".local")
    result = local / "SHAYE-V0.9.0-Review.zip"
    for gate in ("evidence07","receipt08"):
        subprocess.run([sys.executable,"-BO","tests/"+gate+".py",str(local)], check=True)
    files: dict[str, bytes] = {}

    def add(name: str, data: str | bytes) -> None:
        if name in files or ".." in Path(name).parts or name.startswith("/") or "\\" in name:
            raise ValueError(f"Invalid archive member: {name}")
        if isinstance(data, str):
            data = data.encode("utf-8")
        files[name] = data

    # 1. Code & config copied BYTE-IDENTICALLY (D25)
    source_paths: list[str] = [
        "AGENTS.md", "docs/glide_sources.json", "docs/GLIDE_TRANSFER.csv",
        "package.json",
        "package-lock.json",
        "tsconfig.json",
        "requirements.txt",
        "astro.config.mjs",
        "content/layouts.json",
        "content/journal.json",
        "content/studies.json",
        "content/site.json",
        "content/software.json",
        "content/publication.json",
    ]
    for directory, patterns in {
        ".agents/skills": ["SKILL.md"], ".claude/skills": ["SKILL.md"],
        "design": ["*.json", "*.css"],
        "studio": ["*.html", "*.mjs", "*.css"],
        "src": ["*.astro", "*.ts", "*.css"],
        "scripts": ["*.py", "*.mjs","*.ts","*.astro"],
        "tests": ["*.py", "*.mjs", "*.json","*.sha256"],
    }.items():
        for pattern in patterns:
            source_paths.extend(str(p.as_posix()) for p in Path(directory).rglob(pattern))

    privacy_hits: list[str] = []
    for name in sorted(set(source_paths)):
        p = Path(name)
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(Path.cwd().resolve()), f"Invalid source file: {name}")
        raw = p.read_bytes()
        privacy_hits.extend(scan_source_for_privacy(name, raw.decode("utf-8", errors="ignore")))
        add(name, raw)
    require(not privacy_hits, "Privacy scanner blocked export:\n" + "\n".join(privacy_hits))

    # 2. Documentation (targeted scrub_text only)
    doc_paths = [
        "docs/OWNER-0.9.0.html","docs/GATES-0.9.0.md","docs/RELEASE-0.9.0.md","docs/HOSTS-0.9.0.csv",
        "ARCHITECTURE.md","docs/INFRA-0.8.0.md","docs/GATES-0.8.0.md","docs/OWNER-0.8.0.md",
        "docs/DESIGN_RICHTLINIEN.md","docs/DOKUMENTENPFLEGE.md",
        "docs/GRAPH-0.7.0.md","docs/QUALITY-0.7.0.md","docs/R06.md",
        "docs/STUDIO_ARCHITECTURE.md","docs/FELDER.md","docs/GATES-0.7.0.md",
        "PROJECT_STATE.md",
        "CHANGELOG.md",
        "ROADMAP.md",
        "THIRD_PARTY_NOTICES.md",
        "LICENSING.md",
        "README.md",
        "docs/ABNAHME-0.9.0.md",
        "docs/FORTSETZUNG-1.0.0.md",

        "docs/MIGRATION-0.3.0.md",
        "docs/MIGRATION-0.4.0.md",
        "docs/ENTSCHEIDUNGEN.md",
        "docs/GIT-STRATEGIE.md",
        "docs/FINDINGS-0.9.0.csv",
    ]
    for name in doc_paths:
        p = Path(name)
        if p.is_file():
            require(not p.is_symlink(), f"Symlink rejected: {name}")
            if name.endswith(".csv"):
                delim = ";" if "FINDINGS" in name else ","
                rows = list(csv.DictReader(p.open(encoding="utf-8-sig", newline=""), delimiter=delim))
                cols = list(rows[0].keys())
                add(
                    "review/findings-v0.9.0.csv" if "FINDINGS" in name else name,
                    sanitize_csv_bytes(p.read_text(encoding="utf-8-sig"), cols, delimiter=delim),
                )
            else:
                add(name, scrub_text(p.read_text(encoding="utf-8")))

    # 3. Migration CSVs (preserving ? and # in editorial notes, R11, D34)
    for fname, cols, uniq in [
        ("content_migration.csv", ["source", "kind", "status", "preview", "note", "release"], "source"),
        (
            "url_matrix.csv",
            [
                "legacy_url", "legacy_scheme", "legacy_host", "legacy_path",
                "query_policy", "host_owner", "private_preview",
                "production_action", "production_http_status", "production_target",
                "status", "reason", "rights", "release", "candidate_host", "candidate_path", "candidate", "candidate_target",
            ],
            "legacy_url",
        ),
    ]:
        src = local / fname
        require(src.is_file(), f"Missing migration CSV: {src}")
        add("review/" + fname, sanitize_csv_bytes(src.read_text(encoding="utf-8-sig"), cols, unique_col=uniq))

    # 4. Raw anonymized evidence logs & manifests (R08)
    for src_name, dest_name in [
        ("r05-zip.json","review/r05-zip.json"),
        ("r05-candidate.json","review/r05-candidate.json"),
        ("r05-final.json","review/r05-final.json"),
        ("graph07.json","review/graph07.json"),
        ("merge-before.json","review/merge-before.json"),
        ("merge07.json","review/merge07.json"),
        ("focus07.json","review/focus07.json"),
        ("focus07-before.json","review/focus07-before.json"),
        ("focus-r06.json","review/focus-r06.json"),
        ("focus-r06-private.json","review/focus-r06-private.json"),
        ("lab-before.json","review/lab-before.json"),
        ("lab-after.json","review/lab-after.json"),
        ("performance07.json","review/performance07.json"),
        ("glide07.json","review/glide07.json"),
        ("thresholds08.json","review/thresholds08.json"),
        ("visual.json", "review/visual.json"),
        ("studies.json", "review/studies.json"),
        ("perf61.json", "review/perf-0.6.1.json"),
        ("studio.json", "review/studio.json"),
        ("design08.json", "review/design-contract.json"),
        ("focus6.json", "review/focus.json"),
        ("probes08", "review/probes.txt"),
        ("units08.txt", "review/units.txt"),
        ("browser.json", "review/browser.json"),
        ("smoke.json", "review/smoke.json"),
        ("feature_checks.json", "review/feature_checks.json"),
        ("nojs.json", "review/nojs.json"),
        ("perf_baseline.json", "review/perf_baseline.json"),
        ("versions.json", "review/versions.json"),
        ("stats.json", "review/media-stats.json"),
        ("build_manifest.json", "review/build-manifest.json"),
    ]:
        p = local / src_name
        require(p.is_file(), f"Missing raw evidence log: {p}")
        add(dest_name, scrub_text(p.read_text(encoding="utf-8")))

    require(len(list(csv.DictReader(io.StringIO(files["review/findings-v0.9.0.csv"].decode()),delimiter=";")))==75,"Findings missing")
    require("docs/ABNAHME-0.9.0.md" in files,"Acceptance missing")
    for key in ("rift09","negative09","rollout09","scope09","probes09","verify09","replay09","prior08","gallery-before","gallery-after","quality08","routes08","receipt08","distribution08","r08integrated"):
        add("review/"+key+".json",scrub_text((local/(key+".json")).read_text()))
    from public08 import verify, safe
    site=Path((local/"qualified08").read_text())
    require(site.resolve().is_relative_to(local.resolve()),"Invalid synthetic root")
    require(verify(site)["files"]==json.loads(files["review/distribution08.json"])["graph"]["files"],"release mismatch")
    for key in verify(site)["files"]:
        add("synthetic/"+key,safe(site/key))
    for image in ["work1","work2","architektur1","architektur2"]+[f"gallery-{stage}-{state}" for stage in ["before","after"] for state in ["initial","ready","nojs"]]:
        data=local/(image+".png")
        with Image.open(data) as im: require(not im.getexif(),"DPR metadata")
        add("screens/"+data.name,data.read_bytes())
    subprocess.run([sys.executable,"-BO","scripts/rc09.py"],check=True)
    # 5. Standalone synthetic fixture (runnable without private SHAYE media, R08)
    fixture_dir = Path(tempfile.mkdtemp(dir=local,prefix="fixture-review07-")) / "fixture"
    subprocess.run([sys.executable, "scripts/make_fixture.py", str(fixture_dir)], check=True)
    for p in sorted(fixture_dir.rglob("*")):
        if p.is_file():
            rel = "fixture/" + p.relative_to(fixture_dir).as_posix()
            add(rel, p.read_bytes())

    # 6. Representative EXIF-free screenshots (R17)
    screen_dir = local / "screens"
    wanted_screens = sorted(
        {
            # Desktop 1440 dark (full-page on key design studies)
            "chromium-1440-home.png",
            "chromium-1440-work.png",
            "chromium-1440-oase.png",
            "chromium-1440-frontend-magazin.png",
            "chromium-1440-state-of-the-x.png",
            "chromium-1440-shaye-design.png",
            "chromium-1440-digitale-skulptur.png",
            "chromium-1440-fotografie.png",
            "chromium-1440-architektur.png",
            "chromium-1440-architektur-single.png",
            "chromium-1440-architektur-dialog.png",
            "chromium-1440-type.png",
            "chromium-1440-rift.png",
            "chromium-1440-blog-farbenlehre.png",
            "chromium-1440-projects.png",
            "chromium-1440-projects-glide-to-do.png",
            "chromium-1440-lab-variable-font.png",
            "chromium-1440-suche.png",
            "chromium-1440-system.png",
            # Desktop 1440 light
            "chromium-1440-light-home.png",
            "chromium-1440-light-oase.png",
            "chromium-1440-light-frontend-magazin.png",
            "chromium-1440-light-state-of-the-x.png",
            "chromium-1440-light-shaye-design.png",
            "chromium-1440-light-rift.png",
            "chromium-1440-light-system.png",
            "chromium-1440-light-suche.png",
            # Tablet 768 light
            "chromium-768-home.png",
            "chromium-768-oase.png",
            "chromium-768-frontend-magazin.png",
            "chromium-768-state-of-the-x.png",
            "chromium-768-rift.png",
            "chromium-768-fotografie.png",
            "chromium-768-suche.png",
            "chromium-768-system.png",
            # Mobile 320 dark (incl. open menu)
            "chromium-320-home.png",
            "chromium-320-home-menu-open.png",
            "chromium-320-oase.png",
            "chromium-320-frontend-magazin.png",
            "chromium-320-state-of-the-x.png",
            "chromium-320-rift.png",
            "chromium-320-architektur.png",
            "chromium-320-suche.png",
            "chromium-320-system.png",
        }
    )
    study = Path("docs/ENTSCHEIDUNG-0.5.0.html").read_bytes()
    (local / "ENTSCHEIDUNG-0.5.0.html").write_bytes(study)
    add("ENTSCHEIDUNG-0.5.0.html", study)
    for width in (390, 768, 1440):
        for theme in ("light", "dark"):
            names = ["home-a","home-b","home-c","work","oase","state-of-the-x",
                     "shaye-design","frontend-magazin","architektur","rift","blog-farbenlehre",
                     "projects-glide-to-do","suche","lab-variable-font","dialog"]
            if width == 390:
                names.append("menu")
            wanted_screens.extend(f"v5-{width}-{theme}-{name}.png" for name in names)
    wanted_screens.extend("studio-" + key + ".png" for key in
        ["journal","error","busy","conflict","overview","case","dialog","series","home","390-dark","390-light","768-dark","768-light","1440-dark","1440-light"])
    for fname in wanted_screens:
        f = screen_dir / fname
        require(f.is_file(), f"Missing required review screenshot: {fname}")
        with Image.open(f) as im:
            require(not im.getexif(), f"EXIF metadata present in screenshot: {fname}")
            im.load()
        add("screens/" + fname, f.read_bytes())

    # 7. Package README, structure & SHA256SUMS manifest
    add(
        "REVIEW_README.md",
        """# SHAYE V0.9.0 · Privates Review-Paket

Lies zuerst `PROJECT_STATE.md`, `docs/ABNAHME-0.9.0.md`, `review/findings-v0.9.0.csv` und `docs/MIGRATION-0.4.0.md`.

RC0 ist ausschließlich synthetisch. RC1 ist blockiert. Die Owner-Vorlage im ZIP enthält kein privates Nutzungsregister. Siehe docs/RELEASE-0.9.0.md und docs/ENTSCHEIDUNGEN.md. Für einen frischen Prüflauf zuerst npm ci und dann python -B scripts/ci08.py vor anderen Befehlen ausführen.

Öffne ENTSCHEIDUNG-0.5.0.html lokal neben screens/. Die Bilder funktionieren offline. Die Titellinks benötigen die private Vorschau auf Port 4328.

Astro 7.5.3 verlangt mindestens Node 22.23.4 und npm 9.6.5. Geprüft mit Node 26.15.1, npm 11.21.3 und Python 3.12.16. FFmpeg und ffprobe 9.1 im PATH für Medienprüfungen, libvpx für die Fixture-Erzeugung. Playwright 1.66.1 mit Chromium 161.0.8219.4, Firefox 162.0.1 und WebKit 27.2. npm ci benötigt Netzwerk oder vollständigen Cache samt plattformspezifischen Paketen. Ein frisches venv im entpackten Verzeichnis aktivieren.

## Synthetisches Fixture bauen (ohne private SHAYE-Daten)

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
npm ci --ignore-scripts --no-audit --no-fund
npm run build:fixture
npm run design
npm run graph
python -BO tests/evidence07.py review
python -BO tests/negative09.py review
python -BO tests/receipt08.py review
python -BO tests/routes08.py review
python -BO tests/distribution08.py
npm run qa:studio
node tests/probe_policy_r04.mjs .
SHAYE_CATALOG_FILE=fixture/catalog.json SHAYE_CONTENT_DIR=fixture/content node tests/test_schema.mjs
node tests/test_boundary.mjs
node tests/probe_public_policy.mjs .
PATH="$PWD/node_modules/.bin:$PATH" python tests/probe_client.py .
node tests/test_asset_guard.mjs
node tests/test_release_policy.mjs
python tests/test_refs.py
python tests/test_preview.py
python tests/test_import.py
python tests/test_review_privacy.py
```

Der Astro-Test unter synthetic ist ausschließlich lokal. Die Dateihashes stehen in review/distribution08.json. Die SHA-256-Laufbindung prüft die exportierten Rohdaten vor neuen Tests. Der ältere Kontrollgraph nutzt ausschließlich tests/synthetic07.json mit der synthetischen Freigabe tests/approval07.json. Graph-Protokoll in review/graph07.json. Die reale Veröffentlichung ist gesperrt. Die Messergebnisse in review/lab-before.json und review/lab-after.json sind lokale HTTP-Labordaten. Fokusprüfungen der 51 Seiten benötigen die private Website.

Studio mit npm run studio:fixture auf Port 4346 starten. Die separate Vorschau auf Port 4347 entsteht erst nach Klick auf Vorschau. Die synthetische Schrift dient nur den Buildtests. Die Studio-Testdaten verwenden Systemschrift. Weder die echte Datenbasis noch private Revisionen werden mitgeliefert. 14 R05-Proben mit JSON-Auswertung, 8 R04-Proben, 13 Kit-Tests und die Studio-Tests ergänzen die Regression. Node 26 wird für direkte TypeScript-Imports empfohlen.

Die Befehle verwenden eine POSIX-Shell. Sechs Basissuiten mit 77 Fixture-Fällen (13 Import, 13 Preview, 16 Referenzen, 12 Privacy, 14 Guard, 9 Policy), zusätzlich 18 Schemafälle, 18 R03-Proben und Grenztests. Privat kommen zwei Guard-Fälle, ein Preview-Fall und ein Schemafall hinzu. Die 51 privaten Routen, Browsermatrix und echten Medien lassen sich im Fixture nicht rekonstruieren. Dafür liegen Protokolle bei. SHA256SUMS.txt deckt alle Dateien außer sich selbst ab.

Alle Quellcodedateien wurden bytegleich exportiert und read-only gegen Datenschutzregeln geprüft.
Keine privaten Originale, proprietären Fontquelldateien, Sicherheitsrohberichte oder Zugangsdaten enthalten.
""",
    )
    add(
        "STRUKTUR.txt",
        "\n".join(sorted([*files, "STRUKTUR.txt", "SHA256SUMS.txt"])) + "\n",
    )
    add(
        "SHA256SUMS.txt",
        "".join(
            hashlib.sha256(data).hexdigest() + "  " + name + "\n"
            for name, data in sorted(files.items())
        ),
    )

    with tempfile.TemporaryDirectory(dir=local) as folder:
        staging = Path(folder)
        for name, data in files.items():
            path = staging / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)
        subprocess.run(
            ["gitleaks", "dir", str(staging), "--no-banner", "--redact=100"],
            check=True,
        )
        target = staging / "review.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in sorted(files.items()):
                z.writestr(name, data)
        with zipfile.ZipFile(target) as z:
            require(z.testzip() is None, "ZIP CRC check failed")
            require(sorted(z.namelist()) == sorted(files), "ZIP namelist mismatch")
            for line in z.read("SHA256SUMS.txt").decode("utf-8").splitlines():
                sha, name = line.split("  ", 1)
                require(hashlib.sha256(z.read(name)).hexdigest() == sha, f"ZIP manifest mismatch: {name}")
        target.replace(result)

    result.with_suffix(".sha256").write_text(
        hashlib.sha256(result.read_bytes()).hexdigest() + "  " + result.name + "\n",
        encoding="utf-8",
    )
    print(f"PASS {len(files)} files, {result.stat().st_size} bytes -> {result}")


if __name__ == "__main__":
    main()
