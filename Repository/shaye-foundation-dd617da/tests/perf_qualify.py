#!/usr/bin/env python3
"""Reproducible performance, CWV, interaction, build, and static inventory qualifier."""

from __future__ import annotations

import argparse
import brotli
import gzip
import hashlib
import json
import os
import platform
import posixpath
import re
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from email.utils import formatdate
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CWV_ROUTES = [
    "/",
    "/oase/",
    "/suche/",
    "/architektur/",
    "/rift/",
    "/digitale-skulptur/",
    "/kontakt/",
]
OUTLIER_ROUTES = [
    "/ulmer-fraktur/",
    "/work/",
    "/blog/farbenlehre/",
    "/projects/glide-to-do/",
    "/about/",
]

MIME = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".webp": "image/webp",
    ".webm": "video/webm",
    ".woff2": "font/woff2",
}


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stats_summary(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "median": None, "min": None, "max": None, "iqr": None, "values": []}
    s = sorted(values)
    n = len(s)
    med = round(statistics.median(s), 2)
    q1 = statistics.quantiles(s, n=4)[0] if n >= 4 else s[0]
    q3 = statistics.quantiles(s, n=4)[2] if n >= 4 else s[-1]
    return {
        "n": n,
        "median": med,
        "min": round(s[0], 2),
        "max": round(s[-1], 2),
        "iqr": round(q3 - q1, 2),
        "values": [round(v, 2) for v in values],
    }


def make_hosting_server(root: Path, port: int, csp=None):
    """Hosting-near static server: Brotli/Gzip, ETag/304, Cache-Control, Range 206/416, 404.html."""
    cache: dict[Path, dict] = {}

    def entry_for(p: Path) -> dict:
        if p not in cache:
            raw = p.read_bytes()
            st = p.stat()
            ext = p.suffix.lower()
            compressible = ext in {".html", ".css", ".js", ".xml", ".txt", ".json"}
            gz = gzip.compress(raw, compresslevel=6) if compressible else None
            br = brotli.compress(raw, quality=5) if compressible else None
            cache[p] = {
                "raw": raw,
                "gz": gz,
                "br": br,
                "etag": f'"{sha256_bytes(raw)[:16]}"',
                "mtime": formatdate(st.st_mtime, usegmt=True),
                "ctype": MIME.get(ext, "application/octet-stream"),
                "ext": ext,
                "rel": p.relative_to(root).as_posix(),
            }
        return cache[p]

    class HostingHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def handle(self):
            try:
                super().handle()
            except (BrokenPipeError, ConnectionResetError):
                return

        def log_message(self, fmt, *args):
            return

        def _send_404(self, head_only: bool):
            err = root / "404.html"
            body = err.read_bytes() if err.is_file() else b"404 Not Found\n"
            ctype = "text/html; charset=utf-8" if err.is_file() else "text/plain; charset=utf-8"
            self.send_response(404)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if not head_only:
                self.wfile.write(body)

        def _serve(self, head_only: bool):
            raw_path = unquote(urlsplit(self.path).path)
            norm = posixpath.normpath(raw_path)
            if not norm.startswith("/"):
                norm = "/" + norm
            rel = norm.lstrip("/")
            cand = (root / rel).resolve()
            if not (cand == root.resolve() or cand.is_relative_to(root.resolve())):
                return self._send_404(head_only)
            if cand.is_dir():
                if not raw_path.endswith("/"):
                    self.send_response(301)
                    self.send_header("Location", raw_path + "/")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                cand = cand / "index.html"
            if cand.is_symlink() or not cand.is_file():
                return self._send_404(head_only)

            meta = entry_for(cand)
            ext = meta["ext"]
            cc = (
                "public, max-age=0, must-revalidate"
                if ext in {".html", ".xml", ".txt"}
                else "public, max-age=31536000, immutable"
                if cand.name == f'composition.{sha256_bytes(meta["raw"])[:8]}.css'
                else "public, max-age=2592000"
            )

            weights = {}
            for item in self.headers.get("Accept-Encoding", "").lower().split(","):
                token, sep, param = item.strip().partition(";")
                match = re.fullmatch(r"\s*q\s*=\s*(0(?:\.\d{0,3})?|1(?:\.0{0,3})?)", param)
                weights[token.strip()] = float(match[1]) if match else (0 if sep else 1)
            wildcard = weights.get("*", 0)
            choices = [(weights.get(k, wildcard), k, meta[field])
                       for k, field in (("br", "br"), ("gzip", "gz")) if meta[field] is not None]
            choices.append((weights.get("identity", 0 if weights.get("*") == 0 else 0.001), None, meta["raw"]))
            q, enc, body = max(choices, key=lambda x: x[0])
            if not q:
                return self.send_error(406)
            tag = '"' + sha256_bytes(body) + '"'
            tags = self.headers.get("If-None-Match")
            status = 200
            content_range = None
            if (tags and any(t.strip().removeprefix("W/") in ("*", tag) for t in tags.split(","))) or (
                tags is None and self.headers.get("If-Modified-Since") == meta["mtime"]
            ):
                status = 304
            rng = self.headers.get("Range", "")
            match = re.fullmatch(r"bytes=(\d{0,19})-(\d{0,19})", rng.strip())
            if (status == 200 and not head_only and match and any(match.groups())
                    and self.headers.get("If-Range", tag) in (tag, meta["mtime"])):
                size = len(body)
                a, b = match.groups()
                start = int(a) if a else max(0, size - int(b))
                end = min(int(b), size - 1) if a and b else size - 1
                if start > end:
                    status, content_range, body = 416, f"bytes */{size}", b""
                else:
                    status, content_range = 206, f"bytes {start}-{end}/{size}"
                    body = body[start:end+1]
            self.send_response(status)
            if content_range:
                self.send_header("Content-Range", content_range)
            self.send_header("Content-Type", meta["ctype"])
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Cache-Control", cc)
            self.send_header("ETag", tag)
            if csp:
                self.send_header("Content-Security-Policy", csp)
            self.send_header("Last-Modified", meta["mtime"])
            if meta["br"] is not None:
                self.send_header("Vary", "Accept-Encoding")
            if enc and status != 416:
                self.send_header("Content-Encoding", enc)
            if status != 304:
                self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not head_only and status != 304:
                self.wfile.write(body)

        def do_GET(self):
            self._serve(False)

        def do_HEAD(self):
            self._serve(True)

    srv = ThreadingHTTPServer(("127.0.0.1", port), HostingHandler)
    return srv


def system_info() -> dict:
    def run(cmd):
        return subprocess.check_output(cmd, text=True).strip()

    pkg = json.loads((ROOT / "package.json").read_text())
    lock = json.loads((ROOT / "package-lock.json").read_text())
    reqs = [l.strip() for l in (ROOT / "requirements.txt").read_text().splitlines() if l.strip()]
    return {
        "os": f"{platform.system()} {platform.mac_ver()[0]} ({platform.machine()})",
        "cpu": run(["sysctl", "-n", "machdep.cpu.brand_string"]),
        "cpuCores": os.cpu_count(),
        "ramBytes": int(run(["sysctl", "-n", "hw.memsize"])),
        "node": run(["node", "-v"]),
        "npm": run(["npm", "-v"]),
        "python": platform.python_version(),
        "astro": pkg["dependencies"]["astro"],
        "zod": pkg["dependencies"]["zod"],
        "nodeDeps": len(pkg["dependencies"]),
        "nodeDevDeps": len(pkg["devDependencies"]),
        "lockPackages": len(lock.get("packages", {})),
        "pythonReqs": len(reqs),
        "gitHead": run(["git", "-C", str(ROOT), "rev-parse", "HEAD"]),
        "gitBranch": run(["git", "-C", str(ROOT), "branch", "--show-current"]),
    }


def static_inventory(site: Path) -> dict:
    by_ext: dict[str, dict] = {}
    total_raw = 0
    total_files = 0
    for p in sorted(site.rglob("*")):
        if not p.is_file():
            continue
        total_files += 1
        raw = p.read_bytes()
        sz = len(raw)
        total_raw += sz
        ext = p.suffix.lower() or p.name
        row = by_ext.setdefault(ext, {"count": 0, "rawBytes": 0, "gzipBytes": 0, "brotliBytes": 0})
        row["count"] += 1
        row["rawBytes"] += sz
        if ext in {".html", ".css", ".js", ".xml", ".txt", ".json"}:
            row["gzipBytes"] += len(gzip.compress(raw, compresslevel=9))
            row["brotliBytes"] += len(brotli.compress(raw, quality=11))

    def max_depth(el, depth=0):
        children = [c for c in el.children if getattr(c, "name", None)]
        return max([depth] + [max_depth(c, depth + 1) for c in children])

    html_routes = {}
    total_inline_style = 0
    total_inline_script = 0
    total_dom_nodes = 0
    dup_ids_total = 0
    for f in sorted(site.rglob("*.html")):
        rel = f.relative_to(site).as_posix()
        route = "/404.html" if rel == "404.html" else "/" + rel.removesuffix("index.html")
        raw = f.read_bytes()
        txt = raw.decode("utf-8")
        soup = BeautifulSoup(txt, "html.parser")
        styles = soup.select("style")
        comp_style = sum(len(s.text.encode("utf-8")) for s in styles if "composition" in (s.get("class") or []))
        all_style = sum(len(s.text.encode("utf-8")) for s in styles)
        non_ld_scripts = [s for s in soup.select("script:not([src])") if s.get("type") != "application/ld+json"]
        all_script = sum(len(s.text.encode("utf-8")) for s in non_ld_scripts)
        total_inline_style += all_style
        total_inline_script += all_script
        nodes = len(soup.find_all(True))
        total_dom_nodes += nodes
        ids = [el["id"] for el in soup.select("[id]")]
        dup_ids = len(ids) - len(set(ids))
        dup_ids_total += dup_ids
        imgs = soup.select("img")
        html_routes[route] = {
            "rawBytes": len(raw),
            "gzipBytes": len(gzip.compress(raw, 9)),
            "brotliBytes": len(brotli.compress(raw, quality=11)),
            "inlineStyleBytes": all_style,
            "inlineCompositionBytes": comp_style,
            "inlineScriptBytes": all_script,
            "domNodes": nodes,
            "domMaxDepth": max_depth(soup.html) if soup.html else 0,
            "duplicateIds": dup_ids,
            "images": len(imgs),
            "eagerImages": sum(1 for i in imgs if i.get("loading") != "lazy"),
            "fetchPriorityHigh": sum(1 for i in imgs if i.get("fetchpriority") == "high"),
            "videos": len(soup.select("video")),
            "preloads": len(soup.select('link[rel="preload"]')),
            "extCss": len(soup.select('link[rel="stylesheet"]')),
            "extJs": len(soup.select("script[src]")),
            "fontsDeclared": len(set(re.findall(r"/media/f-[a-f0-9]{20}\.woff2", txt))),
        }

    return {
        "totalFiles": total_files,
        "totalRawBytes": total_raw,
        "byExtension": by_ext,
        "totalInlineStyleBytes": total_inline_style,
        "totalInlineScriptBytes": total_inline_script,
        "totalDuplicateIds": dup_ids_total,
        "routes": html_routes,
    }


def measure_cwv_suite(origin: str, routes: list[str], *, mobile: bool, warm: bool, throttle: bool, runs: int) -> dict:
    results = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for route in routes:
                lcp_vals, fcp_vals, cls_vals, longTaskExcess_vals, ttfb_vals, load_vals = [], [], [], [], [], []
                transfer_vals, req_counts = [], []
                lcp_tag = None
                samples = []
                if warm:
                    ctx = browser.new_context(
                        viewport={"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900},
                        device_scale_factor=2 if mobile else 1,
                        is_mobile=mobile,
                        has_touch=mobile,
                    )
                    page = ctx.new_page()
                    page.goto(origin + route, wait_until="load")
                    page.wait_for_load_state("networkidle")
                    page.wait_for_timeout(550)
                for _ in range(runs):
                    if not warm:
                        ctx = browser.new_context(
                            viewport={"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900},
                            device_scale_factor=2 if mobile else 1,
                            is_mobile=mobile,
                            has_touch=mobile,
                        )
                        page = ctx.new_page()
                    cdp = ctx.new_cdp_session(page)
                    cdp.send("Network.enable")
                    network, cached, workers, revalidated = set(), set(), set(), set()
                    cdp.on("Network.requestServedFromCache", lambda e, cached=cached: cached.add(e["requestId"]))
                    cdp.on("Network.responseReceivedExtraInfo", lambda e, network=network, revalidated=revalidated: (
                        network.add(e["requestId"]),
                        revalidated.add(e["requestId"]) if e["statusCode"] == 304 else None))
                    def response(event, cached=cached, workers=workers):
                        if event["response"].get("fromDiskCache"):
                            cached.add(event["requestId"])
                        if event["response"].get("fromServiceWorker"):
                            workers.add(event["requestId"])
                    cdp.on("Network.responseReceived", response)
                    if throttle:
                        cdp.send("Network.enable")
                        if mobile:
                            cdp.send("Network.emulateNetworkConditions", {
                                "offline": False,
                                "latency": 150,
                                "downloadThroughput": 1.6 * 1024 * 1024 / 8,
                                "uploadThroughput": 750 * 1024 / 8,
                            })
                            cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
                        else:
                            cdp.send("Network.emulateNetworkConditions", {
                                "offline": False,
                                "latency": 40,
                                "downloadThroughput": 10 * 1024 * 1024 / 8,
                                "uploadThroughput": 5 * 1024 * 1024 / 8,
                            })

                    if not warm or _ == 0:
                        page.add_init_script("""
                        window.__cwv = { lcp: 0, lcpEl: null, cls: 0, fcp: 0, longTaskExcess: 0 };
                        new PerformanceObserver((list) => {
                            for (const e of list.getEntries()) {
                                window.__cwv.lcp = e.startTime;
                                window.__cwv.lcpEl = e.element ? (e.element.tagName + (e.element.className ? '.' + String(e.element.className).split(' ')[0] : '')) : null;
                            }
                        }).observe({ type: 'largest-contentful-paint', buffered: true });
                        new PerformanceObserver((list) => {
                            for (const e of list.getEntries()) {
                                if (e.hadRecentInput) continue;
                                const w = window.__cwv;
                                if (!w.session || e.startTime-w.last >= 1000 || e.startTime-w.first >= 5000) {
                                    w.first = e.startTime; w.session = 0;
                                }
                                w.last = e.startTime;
                                w.session += e.value;
                                w.cls = Math.max(w.cls, w.session);
                            }
                        }).observe({ type: 'layout-shift', buffered: true });
                        new PerformanceObserver((list) => {
                            for (const e of list.getEntries()) {
                                if (e.name === 'first-contentful-paint') window.__cwv.fcp = e.startTime;
                            }
                        }).observe({ type: 'paint', buffered: true });
                        new PerformanceObserver((list) => {
                            for (const e of list.getEntries()) {
                                if (e.duration > 50) window.__cwv.longTaskExcess += (e.duration - 50);
                            }
                        }).observe({ type: 'longtask', buffered: true });
                    """)
                    page.goto(origin + route, wait_until="load")
                    page.wait_for_load_state("networkidle")
                    page.wait_for_timeout(550)
                    # Trigger LCP finalization via pointerdown/keydown-free visibility or read buffered
                    data = page.evaluate("""() => {
                        const nav = performance.getEntriesByType('navigation')[0];
                        const res = performance.getEntriesByType('resource');
                        const totalEncoded = (nav ? nav.encodedBodySize : 0) + res.reduce((a, r) => a + (r.encodedBodySize || 0), 0);
                        return {
                            lcp: window.__cwv.lcp,
                            lcpEl: window.__cwv.lcpEl,
                            cls: window.__cwv.cls,
                            fcp: window.__cwv.fcp,
                            longTaskExcess: window.__cwv.longTaskExcess,
                            ttfb: nav ? (nav.responseStart - nav.requestStart) : 0,
                            load: nav ? nav.loadEventEnd : 0,
                            encodedBodySize: totalEncoded,
                            transferSize: [nav,...res].reduce((a,r)=>a+r.transferSize,0),
                            decodedBodySize: [nav,...res].reduce((a,r)=>a+r.decodedBodySize,0),
                            resources: [nav,...res].map(({name,transferSize,encodedBodySize,decodedBodySize,responseStatus,deliveryType,startTime,responseEnd}) =>
                                ({name,transferSize,encodedBodySize,decodedBodySize,responseStatus,deliveryType,startTime,responseEnd})),
                            observedUntil: performance.now(),
                            requests: 1 + res.length,
                        };
                    }""")
                    cdp.detach()
                    data.update(networkRequests=len(network), browserCacheHits=len(cached-network),
                                serviceWorkerResponses=len(workers), revalidated304=len(revalidated))
                    samples.append(data)
                    lcp_vals.append(data["lcp"])
                    fcp_vals.append(data["fcp"])
                    cls_vals.append(data["cls"])
                    longTaskExcess_vals.append(data["longTaskExcess"])
                    ttfb_vals.append(data["ttfb"])
                    load_vals.append(data["load"])
                    transfer_vals.append(data["transferSize"])
                    req_counts.append(data["networkRequests"])
                    lcp_tag = data["lcpEl"]
                    if not warm:
                        ctx.close()
                if warm:
                    ctx.close()
                results[route] = {
                    "lcpMs": stats_summary(lcp_vals),
                    "fcpMs": stats_summary(fcp_vals),
                    "cls": stats_summary(cls_vals),
                    "longTaskExcessMs": stats_summary(longTaskExcess_vals),
                    "ttfbMs": stats_summary(ttfb_vals),
                    "loadMs": stats_summary(load_vals),
                    "transferBytes": stats_summary(transfer_vals),
                    "networkRequests": stats_summary(req_counts),
                    "samples": samples, "browser": browser.version,
                    "profile": dict(mobile=mobile, warm=warm, throttle=throttle),
                    "lcpElement": lcp_tag,
                }
        finally:
            browser.close()
    return results


def measure_interactions(origin: str) -> dict:
    out = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        cdp.send("Performance.enable")

        def cdp_metrics():
            return {m["name"]: m["value"] for m in cdp.send("Performance.getMetrics")["metrics"]}

        # 1. Home: Index open/close 10x, Theme toggle 10x, Hero slider 4x
        page.goto(origin + "/", wait_until="load")
        page.wait_for_timeout(150)

        m0 = cdp_metrics()
        lat_index = []
        for _ in range(10):
            t = page.evaluate("""() => new Promise(r => {
                const t0 = performance.now();
                document.querySelector('#menu').click();
                requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0)));
            })""")
            lat_index.append(t)
            page.evaluate("() => document.querySelector('#menu').click()")
        m1 = cdp_metrics()
        out["indexOpenClose10x"] = {
            "openLatencyMs": stats_summary(lat_index),
            "layoutCountDelta": int(m1["LayoutCount"] - m0["LayoutCount"]),
            "recalcStyleDelta": int(m1["RecalcStyleCount"] - m0["RecalcStyleCount"]),
            "nodesDelta": int(m1["Nodes"] - m0["Nodes"]),
            "listenersDelta": int(m1["JSEventListeners"] - m0["JSEventListeners"]),
            "heapDeltaBytes": int(m1["JSHeapUsedSize"] - m0["JSHeapUsedSize"]),
        }

        m0 = cdp_metrics()
        lat_theme = []
        for _ in range(10):
            t = page.evaluate("""() => new Promise(r => {
                const t0 = performance.now();
                document.querySelector('#theme').click();
                requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0)));
            })""")
            lat_theme.append(t)
        m1 = cdp_metrics()
        out["themeToggle10x"] = {
            "latencyMs": stats_summary(lat_theme),
            "layoutCountDelta": int(m1["LayoutCount"] - m0["LayoutCount"]),
            "recalcStyleDelta": int(m1["RecalcStyleCount"] - m0["RecalcStyleCount"]),
            "heapDeltaBytes": int(m1["JSHeapUsedSize"] - m0["JSHeapUsedSize"]),
        }

        lat_hero = []
        for _ in range(4):
            t = page.evaluate("""() => new Promise(r => {
                const t0 = performance.now();
                document.querySelector('.hero [data-slide="1"]').click();
                requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0)));
            })""")
            lat_hero.append(t)
        out["heroSlider4x"] = {"latencyMs": stats_summary(lat_hero)}

        # 2. Search (/suche/): filter typing 5x + reset
        page.goto(origin + "/suche/", wait_until="load")
        page.wait_for_timeout(150)
        m0 = cdp_metrics()
        lat_search = []
        for q in ["rift", "oase", "python", "typografie", ""]:
            t = page.evaluate("""(q) => new Promise(r => {
                const inp = document.querySelector('.finder input');
                const t0 = performance.now();
                inp.value = q;
                inp.dispatchEvent(new Event('input', { bubbles: true }));
                requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0)));
            })""", q)
            lat_search.append(t)
        m1 = cdp_metrics()
        out["searchFilter5x"] = {
            "latencyMs": stats_summary(lat_search),
            "layoutCountDelta": int(m1["LayoutCount"] - m0["LayoutCount"]),
            "recalcStyleDelta": int(m1["RecalcStyleCount"] - m0["RecalcStyleCount"]),
        }

        # 3. Gallery & Lightbox (/architektur/)
        page.goto(origin + "/architektur/", wait_until="load")
        page.wait_for_timeout(150)
        m0 = cdp_metrics()
        lat_mode = []
        for _ in range(4):
            for mode in ("0", "1"):
                t = page.evaluate("""(m) => new Promise(r => {
                    const t0 = performance.now();
                    document.querySelector(`button[data-mode="${m}"]`).click();
                    requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0)));
                })""", mode)
                lat_mode.append(t)
        lat_lb = []
        for _ in range(5):
            t = page.evaluate("""() => new Promise(r => {
                const t0 = performance.now();
                document.querySelector('.gallery figure a').click();
                requestAnimationFrame(() => {
                    const openMs = performance.now() - t0;
                    document.querySelector('dialog [data-step="1"]').click();
                    document.querySelector('dialog [data-close]').click();
                    r(openMs);
                });
            })""")
            lat_lb.append(t)
        m1 = cdp_metrics()
        out["galleryModeAndLightbox"] = {
            "modeSwitchMs": stats_summary(lat_mode),
            "lightboxOpenMs": stats_summary(lat_lb),
            "layoutCountDelta": int(m1["LayoutCount"] - m0["LayoutCount"]),
            "listenersDelta": int(m1["JSEventListeners"] - m0["JSEventListeners"]),
        }

        # 4. Font tester (/rift/)
        page.goto(origin + "/rift/", wait_until="load")
        page.wait_for_timeout(150)
        m0 = cdp_metrics()
        lat_tester = []
        for val in range(400, 900, 25):
            t = page.evaluate("""(v) => new Promise(r => {
                const f = document.querySelector('.tester');
                const w = f.querySelector('input[name="wght"]');
                const t0 = performance.now();
                w.value = String(v);
                f.dispatchEvent(new Event('input', { bubbles: true }));
                requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0)));
            })""", val)
            lat_tester.append(t)
        m1 = cdp_metrics()
        out["riftTester20Ticks"] = {
            "latencyMs": stats_summary(lat_tester),
            "layoutCountDelta": int(m1["LayoutCount"] - m0["LayoutCount"]),
            "recalcStyleDelta": int(m1["RecalcStyleCount"] - m0["RecalcStyleCount"]),
        }

        # 5. Video preload=none check (/digitale-skulptur/)
        page.goto(origin + "/digitale-skulptur/", wait_until="load")
        page.wait_for_timeout(200)
        vid_reqs = page.evaluate("""() => performance.getEntriesByType('resource').filter(r => r.name.endsWith('.webm')).length""")
        out["digitaleSkulpturVideoReqsOnLoad"] = vid_reqs

        # 6. Kontakt (/kontakt/)
        page.goto(origin + "/kontakt/", wait_until="load")
        page.wait_for_timeout(100)
        lat_kontakt = page.evaluate("""() => new Promise(r => {
            const p = document.querySelector('.contact-pill');
            const t0 = performance.now();
            p.dispatchEvent(new PointerEvent('pointerenter'));
            requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0)));
        })""")
        out["kontaktHoverMs"] = round(lat_kontakt, 2)

        browser.close()
    return out


def measure_builds_and_import() -> dict:
    out = {}
    with tempfile.TemporaryDirectory(prefix="shaye-astro-bench-") as tmp:
        env = os.environ.copy()
        env["SHAYE_OUT_DIR"] = tmp
        env["ASTRO_TELEMETRY_DISABLED"] = "1"
        t0 = time.perf_counter()
        subprocess.run(["node", "scripts/build.mjs"], cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
        t1 = time.perf_counter()
        subprocess.run(["node", "scripts/build.mjs"], cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
        t2 = time.perf_counter()
        out["astroBuildColdSec"] = round(t1 - t0, 3)
        out["astroBuildWarmSec"] = round(t2 - t1, 3)

    # Full PRIVATE_STATIC build (measure time, clean up workspace after)
    t0 = time.perf_counter()
    res = subprocess.check_output(
        [sys.executable, "-B", "scripts/release_e.py", "PRIVATE_STATIC"],
        cwd=ROOT,
        text=True,
    )
    t1 = time.perf_counter()
    site_path = Path(res.strip().splitlines()[-1])
    workspace_dir = site_path.parent.parent
    out["privateStaticBuildSec"] = round(t1 - t0, 3)
    shutil.rmtree(workspace_dir)

    # Synthetic media import cold vs warm (against fixture, into temp dir)
    with tempfile.TemporaryDirectory(prefix="shaye-import-bench-") as tmp:
        tmp_path = Path(tmp)
        local_tmp = tmp_path / "local"
        local_tmp.mkdir()
        t0 = time.perf_counter()
        # Run import on a single small synthetic image roundtrip via MediaImporter
        subprocess.run([
            sys.executable, "-B", "-c",
            f"""
import importlib, pathlib, json
from PIL import Image
import io
imp = importlib.import_module("import")
root = pathlib.Path({str(local_tmp)!r})
buf = io.BytesIO()
Image.new("RGB", (1920, 1080), (40, 90, 140)).save(buf, format="PNG")
raw = buf.getvalue()
for label in ("cold", "warm"):
    m = imp.MediaImporter(root, root/"pub", root/"cache.json", {{}}, {{}})
    m.image("bench/sample.png", "bench", data=raw, source_rights="unknown")
    m.finalize_cache(True)
"""
        ], cwd=ROOT / "scripts", env={**os.environ, "PYTHONPATH": str(ROOT / "scripts")}, check=True)
        t1 = time.perf_counter()
        out["syntheticMediaImportColdPlusWarmSec"] = round(t1 - t0, 3)
    return out


def media_compression_study() -> list[dict]:
    samples = [
        ("hero-photo", "m-7f07ee71de687c0a4bb0-1050.webp"),
        ("type-specimen", "m-f5f7d35b68b39866ce12-1000.webp"),
        ("software-ui", "m-fd65fe8dafaf4b81c56c-1800.webp"),
        ("graphic-plate", "m-86ad9cbcd24bc36f62a7-1800.webp"),
    ]
    media_dir = ROOT / ".local/public/media"
    results = []
    with tempfile.TemporaryDirectory(prefix="shaye-media-study-") as tmp:
        tdir = Path(tmp)
        for label, fname in samples:
            src = media_dir / fname
            png = tdir / f"{label}.png"
            webp82 = tdir / f"{label}-q82.webp"
            avif60 = tdir / f"{label}.avif"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), str(png)], check=True)
            subprocess.run(["cwebp", "-quiet", "-q", "82", "-m", "4", str(png), "-o", str(webp82)], check=True)
            subprocess.run(["avifenc", "-q", "60", "--speed", "6", str(png), str(avif60)], check=True, stdout=subprocess.DEVNULL)
            ssim_webp82 = subprocess.check_output(
                ["ffmpeg", "-i", str(src), "-i", str(webp82), "-lavfi", "ssim", "-f", "null", "-"],
                stderr=subprocess.STDOUT, text=True
            )
            ssim_avif = subprocess.check_output(
                ["ffmpeg", "-i", str(src), "-i", str(avif60), "-lavfi", "ssim", "-f", "null", "-"],
                stderr=subprocess.STDOUT, text=True
            )
            m1 = re.search(r"All:([0-9.]+)", ssim_webp82)
            m2 = re.search(r"All:([0-9.]+)", ssim_avif)
            results.append({
                "label": label,
                "file": fname,
                "currentWebpQ88Bytes": src.stat().st_size,
                "webpQ82Bytes": webp82.stat().st_size,
                "webpQ82SsimVsCurrent": float(m1.group(1)) if m1 else None,
                "avifQ60Bytes": avif60.stat().st_size,
                "avifQ60SsimVsCurrent": float(m2.group(1)) if m2 else None,
            })
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--with-build", action="store_true")
    ap.add_argument("--with-media-study", type=Path)
    args = ap.parse_args()

    site = args.site.resolve()
    report = {
        "site": str(site),
        "system": system_info(),
        "inventory": static_inventory(site),
        "lighthouse": "separate qa_lighthouse.py report",
    }

    # 1. Local preview server (serve_rc1.py)
    sys.path.insert(0, str(ROOT / "scripts"))
    from serve_rc1 import make_server as make_preview_server
    p_port = free_port()
    p_srv = make_preview_server(site, p_port)
    p_thread = threading.Thread(target=p_srv.serve_forever, daemon=True)
    p_thread.start()
    try:
        report["previewServerDesktopCold"] = measure_cwv_suite(
            f"http://127.0.0.1:{p_port}", CWV_ROUTES, mobile=False, warm=False, throttle=False, runs=args.runs
        )
        report["interactions"] = measure_interactions(f"http://127.0.0.1:{p_port}")
    finally:
        p_srv.shutdown()
        p_srv.server_close()

    # 2. Hosting-near static server (Brotli/Gzip, ETag/304, Cache-Control)
    h_port = free_port()
    h_srv = make_hosting_server(site, h_port)
    h_thread = threading.Thread(target=h_srv.serve_forever, daemon=True)
    h_thread.start()
    try:
        h_origin = f"http://127.0.0.1:{h_port}"
        report["hostingDesktopCold"] = measure_cwv_suite(
            h_origin, CWV_ROUTES, mobile=False, warm=False, throttle=True, runs=args.runs
        )
        report["hostingDesktopWarm"] = measure_cwv_suite(
            h_origin, CWV_ROUTES, mobile=False, warm=True, throttle=True, runs=args.runs
        )
        report["hostingMobileCold"] = measure_cwv_suite(
            h_origin, CWV_ROUTES, mobile=True, warm=False, throttle=True, runs=args.runs
        )
        report["hostingMobileWarm"] = measure_cwv_suite(
            h_origin, CWV_ROUTES, mobile=True, warm=True, throttle=True, runs=args.runs
        )
    finally:
        h_srv.shutdown()
        h_srv.server_close()

    if args.with_build:
        report["builds"] = measure_builds_and_import()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")

    if args.with_media_study:
        study = media_compression_study()
        args.with_media_study.write_text(json.dumps(study, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Wrote {args.with_media_study}")


if __name__ == "__main__":
    main()
