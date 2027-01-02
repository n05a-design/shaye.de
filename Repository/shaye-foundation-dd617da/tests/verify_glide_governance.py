#!/usr/bin/env python3
"""Read-only SHAYE/Glide governance gate. No fetch, no writes, no upstream execution."""

import argparse, csv, json, re, subprocess, sys
from pathlib import Path, PurePosixPath

SKILLS = {"shaye-design", "shaye-studio", "shaye-governance", "shaye-qa"}
HEX = re.compile(r"[0-9a-f]{40}")


def require(value, message):
    if not value:
        raise ValueError(message)


def git(repo, *args):
    return subprocess.check_output(
        ["git", "--no-lazy-fetch", "-C", str(repo), *args],
        stderr=subprocess.DEVNULL,
        text=True,
    ).strip()


def check(root, glide=None, expected_pin=None):
    register = json.loads(
        (root / "docs/glide_sources.json").read_text(encoding="utf-8")
    )
    commit = register["commit"]
    require(
        register["repository"] == "n05a-design/glide-to-do"
        and isinstance(commit, str)
        and HEX.fullmatch(commit),
        "Invalid source pin",
    )
    require(
        register["branch"] == "entwicklung"
        and register["system_version_reported"] == "V1.141.39"
        and register["shell"] == "0.24.1"
        and register["bento"] == "0.12.0",
        "Unexpected reference versions",
    )
    if expected_pin is not None:
        require(commit == expected_pin, "Unexpected reference commit")
    require(
        register["reference_status"] == "inspected_development_not_consumer_release",
        "Reference status missing or unqualified",
    )
    ids, paths = set(), set()
    for row in register["sources"]:
        identity, path, digest = row["id"], row["path"], row["blob_sha"]
        require(
            re.fullmatch(r"G-S[0-9]{2,}", identity) and identity not in ids,
            "Duplicate or invalid source ID",
        )
        require(
            path
            and not PurePosixPath(path).is_absolute()
            and not any(p in ("..", ".") for p in path.split("/"))
            and "\\" not in path
            and path not in paths,
            "Invalid source path",
        )
        require(
            isinstance(digest, str) and HEX.fullmatch(digest),
            "Missing or invalid blob SHA: " + identity,
        )
        require(
            row["url"]
            == f"https://github.com/{register['repository']}/blob/{commit}/{path}",
            "Reference URL/pin mismatch",
        )
        ids.add(identity)
        paths.add(path)
        if glide is not None:
            require(
                git(glide, "rev-parse", f"{commit}:{path}") == digest,
                "Upstream blob drift: " + identity,
            )
            require(
                git(glide, "cat-file", "-t", digest) == "blob",
                "Not a blob: " + identity,
            )
    require({f"G-S{i:02}" for i in range(1, 18)} <= ids, "Required source missing")
    transfers = list(
        csv.DictReader(
            (root / "docs/GLIDE_TRANSFER.csv").open(encoding="utf-8", newline=""),
            delimiter=";",
        )
    )
    keys = set()
    for row in transfers:
        require(row["id"] not in keys, "Duplicate transfer ID")
        require(
            row["decision"] in {"ADAPT", "DEFER", "DO_NOT_COPY"},
            "Invalid transfer decision",
        )
        require(set(row["sources"].split(",")) <= ids, "Unknown source reference")
        keys.add(row["id"])
    require({f"GT{i:02}" for i in range(1, 18)} <= keys, "Required transfer missing")
    for parent in (".agents", ".claude"):
        require(
            {p.parent.name for p in (root / parent / "skills").glob("*/SKILL.md")}
            == SKILLS,
            "Skill set mismatch: " + parent,
        )
    for name in sorted(SKILLS):
        a = root / ".agents" / "skills" / name / "SKILL.md"
        b = root / ".claude" / "skills" / name / "SKILL.md"
        require(a.read_bytes() == b.read_bytes(), "Skill mirror drift: " + name)
        require(
            a.read_text(encoding="utf-8").startswith(f"---\nname: {name}\n"),
            "Invalid skill metadata",
        )
    return {
        "structure": "PASS",
        "pin": commit,
        "source_count": len(ids),
        "transfer_count": len(keys),
        "skill_pairs": len(SKILLS),
        "local_upstream_blob_check": "PASS" if glide is not None else "NOT_RUN",
        "upstream_freshness": "NOT_CHECKED",
        "runtime_qualification": "NOT_RUN",
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--foundation", type=Path, default=Path(__file__).resolve().parents[1]
    )
    p.add_argument("--glide", type=Path)
    p.add_argument("--expected-pin")
    a = p.parse_args()
    try:
        print(json.dumps(check(a.foundation, a.glide, a.expected_pin), indent=2))
        return 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as e:
        print("FAIL: " + str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
