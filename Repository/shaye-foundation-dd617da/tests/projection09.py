import sys, copy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from projection09 import project, sha, need

uses = {}
ds = []
for k, v in [
    ("route", "case"),
    ("title", "Form"),
    ("image", "blue"),
    ("private", "absent"),
]:
    a = dict(
        route="/test/",
        subjectId="study",
        role=k,
        assetId="media" if k == "image" else "",
        sourceHash=sha(v),
        contentHash=sha(v),
    )
    uses[k] = dict(a, value=v, rights="cleared")
    if k != "private":
        ds.append(
            dict(
                a,
                decisionId=k,
                useId=k,
                scope="local-rc1",
                decision="APPROVED",
                decidedBy="fixture",
                decidedAt="2020-01-01",
                rightsholder="fixture",
                conditions="fixture",
                revocation="fixture",
                evidenceRef="fixture",
            )
        )
plan = dict(routes=["/test/"], uses=["route", "title", "image"])
need("absent" not in str(project(uses, ds, plan)), "leak")
for name in [
    "empty",
    "duplicate",
    "missing",
    "scope",
    "date",
    "rights",
    "hash",
    "stale",
    "route",
    "role",
    "unknown",
    "evidence",
    "protected",
]:
    u, d, p = copy.deepcopy((uses, ds, plan))
    if name == "empty":
        p["routes"] = []
    if name == "duplicate":
        d.append(d[0])
    if name == "missing":
        d.pop()
    if name == "scope":
        d[0]["scope"] = "public"
    if name == "date":
        d[0]["decidedAt"] = "3000-01-01"
    if name == "rights":
        u["image"]["rights"] = "unknown"
    if name == "hash":
        d[0]["sourceHash"] = "bad"
    if name == "stale":
        u["title"]["value"] = "bad"
    if name == "route":
        d[0]["route"] = "/other/"
    if name == "role":
        d[0]["role"] = "download"
    if name == "unknown":
        p["uses"][0] = "unknown"
    if name == "evidence":
        d[0]["evidenceRef"] = ""
    if name == "protected":
        p["routes"][0] = "/studio/"
    try:
        project(u, d, p)
    except ValueError:
        continue
    raise RuntimeError(name)
print("PASS pre-render selection + 13 rejection cases")
