"""Additional evidence-consistency gate for the frozen 0.7.0 scope.
Not proof of actual execution or a substitute for trusted runner logs.
Run: python verify_evidence_candidate.py /path/to/review
Update the separately reviewed contract only when the intended test scope changes.
"""

import itertools, json, math, sys
from pathlib import Path
from statistics import median

CONTRACT = Path(__file__).with_name("evidence_contract_070.json")


def req(ok, msg):
    if not ok:
        raise ValueError(msg)


def number(v):
    return type(v) in (int, float) and math.isfinite(v) and v >= 0


def strict(value):
    if isinstance(value, dict):
        for k, v in value.items():
            req(k not in ("skip", "skipped", "pending") or v is False, "skip")
            if k in ("result", "status", "verdict"):
                req(
                    v not in ("SKIP", "NOT_RUN", "BLOCKED", "SKIPPED", "FAIL"),
                    "invalid status",
                )
            if k == "axe":
                req(v == [] or v is None, "axe violation")
            strict(v)
    elif isinstance(value, list):
        for v in value:
            strict(v)
    elif type(value) is float:
        req(math.isfinite(value), "nonfinite")
    return value


def verify(folder):
    c = json.loads(CONTRACT.read_text())
    load = lambda n: strict(json.loads((folder / (n + ".json")).read_text()))
    summary = {}
    for n, s in c.items():
        if not isinstance(s, dict) or "fields" not in s:
            continue
        d = load(n)
        rows = (
            d["routes"]
            if n == "nojs"
            else d["rows"]
            if n.startswith("focus-r06")
            else d
        )
        keys = [json.dumps([r[k] for k in s["fields"]], sort_keys=True) for r in rows]
        expected = [json.dumps(x, sort_keys=True) for x in s["keys"]]
        req(
            len(keys) == len(expected)
            and len(set(keys)) == len(keys)
            and set(keys) == set(expected),
            n + ": missing, duplicate or unknown cases",
        )
        for r in rows:
            if n in ("browser", "smoke", "feature_checks", "nojs"):
                req(r["result"] == "PASS", n + ": status")
            if n in ("browser", "smoke", "nojs"):
                req(number(r["overflow"]) and r["overflow"] == 0, n + ": overflow")
                if n != "nojs":
                    req(
                        all(
                            r[k] == []
                            for k in ("errors", "consoleErrors", "requestFailed")
                        ),
                        n + ": error list",
                    )
                if n != "browser":
                    req(r["status"] == 200, n + ": HTTP status")
                if (
                    n == "browser"
                    and r["engine"] == "chromium"
                    and r["viewport"][0] in (320, 1440)
                    and r["theme"] == "dark"
                ):
                    req(r["axe"] == [], n + ": axe violations")
            if n in ("visual", "merge07"):
                req(r["pass"] is True, n + ": pass")
            if n == "r05-final":
                req(r["expected_met"] is True, n + ": expectation")
            if n.startswith("focus"):
                g = r["geometry"]
                req(
                    r["ok"] is True
                    and g["focus"] is True
                    and g["clear"] is True
                    and number(g["ring"])
                    and g["ring"] > 0
                    and len(g["gaps"]) == 4
                    and all(number(x) for x in g["gaps"]),
                    n + ": focus geometry",
                )
                req(
                    g["theme"]
                    == (
                        "rgb(224, 224, 224)"
                        if r["theme"] == "light"
                        else "rgb(18, 18, 18)"
                    ),
                    n + ": resolved theme",
                )
        summary[n] = len(rows)
    d = load("nojs")
    x = d["privateExclusions"]
    req(
        d["javaScriptEnabled"] is False
        and d["allPassed"] is True
        and d["routesChecked"] == 51,
        "nojs metadata",
    )
    req(
        sorted(a["path"] for a in x) == sorted(c["private_exclusions"])
        and all(a["status"] == 404 and a["result"] == "PASS" for a in x),
        "private exclusions",
    )
    d = load("studio")
    ed = [r for r in d if "editor" in r]
    ro = [r for r in d if r.get("scope") == "readonly"]
    g = [r for r in d if "surface" in r]
    req(
        len(d) == 39
        and sorted(r["scope"] for r in ed) == ["fixture", "private-copy"]
        and all(
            r["editor"] == "PASS"
            and r["previews"] == 3
            and r["conflict"] is True
            and r["restore"] is True
            for r in ed
        )
        and ro == [{"scope": "readonly", "api": "PASS"}],
        "studio editor/readonly",
    )
    keys = [(r["engine"], r["width"], r["theme"]) for r in g]
    expected = set(
        itertools.product(
            ("chromium", "firefox", "webkit"),
            (320, 390, 768, 1024, 1440, 1920),
            ("light", "dark"),
        )
    )
    req(
        len(keys) == 36
        and set(keys) == expected
        and all(
            r["surface"]
            == ("rgb(224, 224, 224)" if r["theme"] == "light" else "rgb(18, 18, 18)")
            for r in g
        ),
        "studio geometry",
    )
    summary["studio"] = 39
    g = load("graph07")
    req(
        sorted(g["blocked"]) == sorted(c["graph_blocked"])
        and g["actual"] == c["graph_expected"],
        "graph contract or cases",
    )
    summary["graph07"] = 18
    metrics = ("transferSize", "encodedBodySize", "lcp", "cls", "themeFrameMs")
    groups = {}
    profiles = {"mobile": [390, 844, 4, 10, 60], "desktop": [1440, 900, 2, 30, 20]}
    keys = {tuple(k) for k in c["performance07"]["keys"]}
    browsers = []
    for stage in ("before", "after"):
        d = load("lab-" + stage)
        browsers.append(d["chromium"])
        req(d["profiles"] == profiles, "lab profiles")
        groups[stage] = {k: [] for k in keys}
        for r in d["rows"]:
            k = tuple(r[i] for i in ("profile", "route", "cache"))
            req(k in keys, "unexpected lab case")
            req(all(number(r[m]) for m in metrics), "invalid lab metric")
            res = r["resources"]
            req(
                r["count"] == len(res)
                and all(len(a) == 3 and number(a[1]) and number(a[2]) for a in res),
                "invalid lab resources",
            )
            req(
                sum(a[1] for a in res) == r["transferSize"]
                and sum(a[2] for a in res) == r["encodedBodySize"],
                "lab resource totals",
            )
            groups[stage][k].append(r)
        req(
            all(
                sorted(r["repeat"] for r in rs) == [0, 1, 2]
                for rs in groups[stage].values()
            ),
            "lab repeats",
        )
    req(browsers[0] == browsers[1], "lab browser differs")
    for r in load("performance07"):
        k = tuple(r[i] for i in ("profile", "route", "cache"))
        limits = {
            "transferSize": 10000
            if k[2] == "warm"
            else (420000 if k[0] == "mobile" else 650000),
            "lcp": 1500,
            "cls": 0.1,
            "themeFrameMs": 120,
        }
        for stage in ("before", "after"):
            computed = {m: median(x[m] for x in groups[stage][k]) for m in metrics}
            req(r[stage] == computed, "median mismatch: " + str(k))
        req(
            r["limits"] == limits
            and not r["missing"]
            and not r["exceeded"]
            and all(r["after"][m] <= v for m, v in limits.items()),
            "budget exceeded: " + str(k),
        )
    summary["lab_measurements"] = 120
    return summary


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), indent=2))
