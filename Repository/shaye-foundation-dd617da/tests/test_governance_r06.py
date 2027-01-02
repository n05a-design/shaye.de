"""Mutation checks on disposable copies of the register, transfers and skill pairs."""

import json
import shutil
import tempfile
from pathlib import Path
from verify_glide_governance import check

root = Path(__file__).resolve().parents[1]
pin = "72bd35ac8e7b81dc9c6d91a443b3b4cf7b314d86"
with tempfile.TemporaryDirectory() as work:
    base = Path(work)
    for folder in (".agents", ".claude"):
        shutil.copytree(root / folder / "skills", base / folder / "skills")
    (base / "docs").mkdir()
    register = base / "docs/glide_sources.json"
    transfers = base / "docs/GLIDE_TRANSFER.csv"
    mirror = base / ".claude/skills/shaye-studio/SKILL.md"
    for f in (register, transfers):
        shutil.copyfile(root / "docs" / f.name, f)
    check(base, expected_pin=pin)
    source = json.loads(register.read_text())
    for file, old, new in [
        (register, pin, "0" * 40),
        (register, "G-S17", "G-S01"),
        (register, source["sources"][0]["blob_sha"], "invalid"),
        (register, "https://github.com", "https://example.invalid"),
        (register, "0.24.1", "0.24.0"),
        (transfers, "GT17", "GT16"),
        (transfers, "G-S15", "G-S99"),
        (transfers, "ADAPT", "IMPORT"),
        (mirror, "shaye-studio", "different"),
    ]:
        original = file.read_bytes()
        file.write_bytes(original.replace(old.encode(), new.encode(), 1))
        try:
            check(base, expected_pin=pin)
        except ValueError as exc:
            print("Rejected", str(exc))
        else:
            raise RuntimeError("Mutation accepted: " + old)
        finally:
            file.write_bytes(original)
    check(base, expected_pin=pin)
    print("PASS 9 governance mutations")
