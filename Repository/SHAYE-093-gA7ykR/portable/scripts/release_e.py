"""Local E distribution, including an independently authorized public export."""
import json
import sys
from pathlib import Path

from synthetic10 import PIN, ROOT, build, digest, graph, need


def release(profile):
    local = ROOT / ".local"
    need(local.is_dir() and not local.is_symlink() and local.resolve() == local, "local root")
    if profile == "PUBLIC":
        from public_release import build_public
        try:
            print(build_public())
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
            print("BLOCKED: public authority or export validation:", error, file=sys.stderr)
            return 2
        return 0
    if profile not in ("SYNTHETIC_ONLY", "PRIVATE_STATIC"):
        print("BLOCKED: public export pipeline not yet authorized for real execution.", file=sys.stderr)
        return 2
    # Never accept a catalog, destination, origin or grant from arguments.
    if profile == "PRIVATE_STATIC":
        from private_static import build_private
        site = build_private()
        print(site)
        return 0
    site = build()
    result = graph(site)
    pin = json.loads(PIN.read_bytes())
    need(all(result[k] == pin[k] for k in result), "release bytes")
    manifest = dict(profile=profile, release="HOLD", design="E",
                    pin=digest(PIN.read_bytes()), **result)
    # Keep test evidence outside the static tree.
    with (site.parent / "manifest.json").open("x") as output:
        json.dump(manifest, output, sort_keys=True, indent=2)
    print(site)
    return 0


if __name__ == "__main__":
    sys.exit(release(sys.argv[1] if len(sys.argv) == 2 else "HOLD"))
