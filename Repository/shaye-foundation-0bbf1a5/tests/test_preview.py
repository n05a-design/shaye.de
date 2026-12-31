"""Synthetic + real smoke/regression tests for scripts/serve.mjs (R06, D24).

Uses explicit checks (no Python assert) so tests remain active under `python -O`.
"""

from __future__ import annotations

import http.client
import json
import os
import shutil
import socket
import subprocess
import tempfile
import time
from pathlib import Path


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def find_free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def request(port: int, method: str, url: str, headers: dict[str, str] | None = None):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        c.request(method, url, headers=headers or {})
        r = c.getresponse()
        return r.status, {k.lower(): v for k, v in r.getheaders()}, r.read()
    finally:
        c.close()


def wait_ready(port: int) -> None:
    for _ in range(50):
        try:
            request(port, "GET", "/")
            return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("Preview server failed to start")


def main() -> None:
    source = Path(__file__).resolve().parents[1] / "scripts" / "serve.mjs"
    passed = 0

    with tempfile.TemporaryDirectory(prefix="shaye-preview-test-") as d:
        p = Path(d)
        (p / "dist/media").mkdir(parents=True)
        (p / "dist/route").mkdir()
        (p / "dist/index.html").write_text("<h1>fixture</h1>", encoding="utf8")
        (p / "dist/route/index.html").write_text("route", encoding="utf8")
        (p / "dist/media/fixture.webm").write_bytes(b"0123456789")
        (p / "outside.html").write_text("private fixture", encoding="utf8")
        try:
            (p / "dist/leak.html").symlink_to(p / "outside.html")
            symlink = True
        except OSError:
            symlink = False
        shutil.copyfile(source, p / "serve.mjs")
        port = find_free_port()
        proc = subprocess.Popen(
            ["node", "serve.mjs"],
            cwd=p,
            env={**os.environ, "SHAYE_PREVIEW_PORT": str(port), "SHAYE_PREVIEW_ROOT": "dist"},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            wait_ready(port)
            cases = [
                ("GET", "/", {}, 200, b"<h1>fixture</h1>"),
                ("GET", "/route?x=1", {}, 308, b""),
                ("GET", "/route/", {}, 200, b"route"),
                ("GET", "/media/fixture.webm", {"Range": "bytes=2-5"}, 206, b"2345"),
                ("GET", "/media/fixture.webm", {"Range": "bytes=7-"}, 206, b"789"),
                ("GET", "/media/fixture.webm", {"Range": "bytes=-3"}, 206, b"789"),
                ("GET", "/media/fixture.webm", {"Range": "bytes=50-60"}, 416, b""),
                ("GET", "/media/fixture.webm", {"Range": "bytes=1-2,4-5"}, 416, b""),
                ("HEAD", "/media/fixture.webm", {}, 200, b""),
                ("POST", "/", {}, 405, b""),
                ("GET", "/package.json", {}, 404, b""),
                ("GET", "/", {"Host": "example.invalid"}, 404, b""),
            ]
            if symlink:
                cases.append(("GET", "/leak.html", {}, 404, b""))
            for method, url, headers, status, body in cases:
                got, h, data = request(port, method, url, headers)
                require((got, data) == (status, body), f"{method} {url}: got {(got, data)}, expected {(status, body)}")
                require(h.get("x-content-type-options") == "nosniff", "missing nosniff header")
                require("noindex" in h.get("x-robots-tag", ""), "missing noindex header")
                require(h.get("referrer-policy") == "no-referrer", "missing referrer-policy header")
                if status == 206:
                    require(
                        h["content-range"].startswith("bytes ") and int(h["content-length"]) == len(body),
                        f"bad 206 headers: {h}",
                    )
                if method == "HEAD":
                    require(h["content-length"] == "10", f"bad HEAD content-length: {h}")
                if status == 308:
                    require(h["location"] == "/route/?x=1", f"bad 308 location: {h}")
                if status == 405:
                    require(h["allow"] == "GET, HEAD", f"bad 405 allow: {h}")
                passed += 1
                print(f"PASS {method} {url} {status}")
        finally:
            proc.terminate()
            proc.communicate(timeout=5)

    # Optional real dist/ video range check
    real_dist = Path(__file__).resolve().parents[1] / "dist"
    real_catalog = Path(__file__).resolve().parents[1] / ".local" / "catalog.json"
    if real_dist.is_dir() and real_catalog.is_file():
        db = json.loads(real_catalog.read_text(encoding="utf8"))
        if db.get("videos"):
            vid_url = db["videos"][0]["url"]
            vid_file = real_dist / vid_url.lstrip("/")
            if vid_file.is_file():
                port = find_free_port()
                proc = subprocess.Popen(
                    ["node", str(source)],
                    env={**os.environ, "SHAYE_PREVIEW_PORT": str(port), "SHAYE_PREVIEW_ROOT": str(real_dist)},
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                try:
                    wait_ready(port)
                    got, h, data = request(port, "GET", vid_url, {"Range": "bytes=0-1023"})
                    expected_len = min(1024, vid_file.stat().st_size)
                    require(got == 206 and len(data) == expected_len, f"real video range failed: {got}, {len(data)}")
                    require(h.get("content-range", "").startswith(f"bytes 0-{expected_len - 1}/"), f"bad real Content-Range: {h}")
                    passed += 1
                    print(f"PASS real dist Range 206 {vid_url}")
                finally:
                    proc.terminate()
                    proc.communicate(timeout=5)

    print(f"PASS {passed} preview server tests")


if __name__ == "__main__":
    main()
