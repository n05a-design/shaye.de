"""Round-trip synthetic photography through a disposable Studio and preview."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import Request, urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from intake import intake, need


def prepare(local):
    source = local / "inbox" / "test"
    source.mkdir(parents=True)
    photos = []
    for i in range(3):
        name = f"test{i}.png"
        Image.new("RGB", (800, 480), (50, i * 80, 50)).save(source / name)
        photos.append(dict(file=name, alt=f"Motiv {i}", caption=f"Bild {i}",
                           rightsBasis="fixture", selected=True))
    spec = dict(id="test-aufnahme", title="Aufnahme", summary="Test", photos=photos)
    (source / "series.json").write_text(json.dumps(spec))
    key = intake("test", fixture=True, test_root=local)["key"]
    sheet = local / ("intake-" + key) / "selection.html"
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto(sheet.as_uri())
        need(page.locator("img").count() == 3, "thumbnails")
        page.locator("input").last.uncheck()
        with page.expect_download() as save:
            page.click("button")
        edited = json.loads(save.value.path().read_bytes())
        need([a["selected"] for a in edited["photos"]] == [True, True, False], "selection")
        browser.close()
    (source / "series.json").write_text(json.dumps(edited))
    return intake("test", fixture=True, test_root=local)["key"]


def exercise(work, key):
    # The test directory inherits the installed packages from the project root.
    for folder in ("scripts", "src", "studio", "design"):
        shutil.copytree(ROOT / folder, work / folder, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("package.json", "astro.config.mjs", "tsconfig.json"):
        shutil.copyfile(ROOT / name, work / name)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("STUDIO_", "SHAYE_"))}
    env.update(SHAYE_INTAKE=key, STUDIO_PORT=str(port))

    def request(route, data=None, token=None):
        headers = {"X-Studio-Read": "1"}
        if token:
            headers.update({"Content-Type": "application/json", "Origin": url, "X-Studio": token})
        body = json.dumps(data).encode() if data else None
        with urlopen(Request(url + "/" + route, headers=headers, data=body), timeout=60) as response:
            return json.load(response)

    for restart in (False, True):
        server = subprocess.Popen(["node", "studio/server.mjs"], env=env, cwd=work)
        try:
            for _ in range(60):
                need(server.poll() is None, "studio stopped")
                try:
                    state = request("data")
                    break
                except OSError:
                    time.sleep(.1)
            else:
                raise RuntimeError("studio timeout")
            series = state["draft"]["series"]["test-aufnahme"]
            need(len(series) == 2, "unselected photo")
            asset = next(iter(series))
            payload = dict(revision=state["revision"], draft=state["draft"])
            if not restart:
                series[asset] = "Bearbeitete Bildunterschrift"
                saved = request("save", payload, state["token"])
            else:
                need(state["revision"] == saved["revision"] and
                     series[asset] == "Bearbeitete Bildunterschrift", "revision")
                preview = request("preview", payload, state["token"])
                need(preview["url"] == f"http://127.0.0.1:{port+1}/", "preview origin")
                with urlopen(preview["url"] + "test-aufnahme/", timeout=10) as response:
                    html = response.read().decode()
                need("Bearbeitete Bildunterschrift" in html and "Motiv 0" in html
                     and "Motiv 2" not in html, "preview")
        finally:
            server.terminate()
            server.wait(timeout=10)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=ROOT / ".local") as tmp:
        work = Path(tmp).resolve()
        exercise(work, prepare(work / ".local"))
    print("PASS selection, JSON download, Studio save, restart, revision, caption and alt in preview")
