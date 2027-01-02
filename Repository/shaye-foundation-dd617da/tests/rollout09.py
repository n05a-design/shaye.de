"""Two independent payloads in disposable slots, concurrent loopback reads only."""

from pathlib import Path
import tempfile, sys, json, shutil, os, threading, base64, http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from public08 import PIN, ROOT, JS, safe, digest, verify, need, ASSETS

# Small archived test payload. Literal contract, never inferred from live output.
OLD = {
    "index.html": b'<html lang="de"><title>A</title><img src="/previous-wide.webp" alt="A"><script type="module" src="/previous.js"></script></html>',
    "previous.js": b'import "./previous-chunk.js";',
    "previous-chunk.js": b'document.body.dataset.slot="A";',
}
A = {k: digest(v) for k, v in OLD.items()} | {"previous-wide.webp": ASSETS["blue.webp"]}
plans = {"A": A, "B": PIN}


def inspect(folder, slot):
    need(not folder.is_symlink() and folder.is_dir(), "slot")
    actual = {}
    for f in folder.rglob("*"):
        need(not f.is_symlink(), "link")
        key = f.relative_to(folder).as_posix()
        if f.is_dir():
            need(any(k.startswith(key + "/") for k in plans[slot]), "extra directory")
        else:
            actual[key] = digest(safe(f))
    need(actual == plans[slot], "slot bytes")
    if slot == "B":
        verify(folder)


def run(site):
    verify(site)
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        slots = root / "slots"
        slots.mkdir()
        pointer = root / "active"
        neighbor = root / "untouched"
        neighbor.write_bytes(b"protected")
        prev = root / "prior"
        prev.mkdir()
        for k, b in OLD.items():
            (prev / k).write_bytes(b)
        (prev / "previous-wide.webp").write_bytes(
            base64.b64decode(
                json.loads((ROOT / "tests/synthetic07.json").read_text())["assets"][
                    "/blue.webp"
                ]
            )
        )
        failed = []

        def install(src, dst, slot, fault=None):
            need(
                dst == slots / slot
                and not dst.is_symlink()
                and not dst.exists()
                and not slots.is_symlink(),
                "destination",
            )
            inspect(src, slot)
            stage = Path(tempfile.mkdtemp(dir=slots))
            for i, key in enumerate(sorted(plans[slot])):
                f = stage / key
                f.parent.mkdir(exist_ok=True)
                f.write_bytes(safe(src / key))
                if i == 1 and fault == "connection":
                    raise ConnectionError()
                if i == 2 and fault == "partial":
                    break
            if fault == "tamper":
                (stage / "index.html").write_bytes(b"bad")
            if fault in ["unknown", "protected"]:
                (
                    stage / ("extra" if fault == "unknown" else "private.json")
                ).write_text("denied")
            if fault == "symlink":
                (stage / "link").symlink_to(neighbor)
            if fault == "hardlink":
                os.link(neighbor, stage / "link")
            inspect(stage, slot)
            stage.rename(dst)

        pointer_lock = threading.Lock()  # Windows cannot replace a pointer open for reading.

        # Simulated monotonic clock. Old asset URLs must never change meaning.
        clock = 0
        expires = {}
        revoked = set()
        retention = 3600
        assets = {}
        for slot, manifest in plans.items():
            for key, value in manifest.items():
                if key.endswith((".js", ".css", ".woff2", ".webp", ".webm")):
                    need(key not in assets or plans[assets[key]][key] == value, "asset URL reused")
                    assets[key] = slot

        def switch(slot):
            if slot != "maintenance":
                inspect(slots / slot, slot)
            f = root / "pending"
            f.write_text(slot)
            with pointer_lock:
                need(slot not in revoked, "revoked rollback")
                if pointer.exists():
                    expires[pointer.read_text()] = clock + retention
                os.replace(f, pointer)

        install(prev, slots / "A", "A")
        switch("A")
        backup = root / "backup"
        shutil.copytree(slots / "A", backup)
        inspect(backup, "A")
        for fault in [
            "connection",
            "partial",
            "tamper",
            "unknown",
            "protected",
            "symlink",
            "hardlink",
            "wrong-root",
        ]:
            try:
                install(
                    site,
                    root / "B" if fault == "wrong-root" else slots / "B",
                    "B",
                    fault,
                )
            except (ValueError, ConnectionError):
                failed.append(fault)
            else:
                raise RuntimeError(fault)
            need(
                pointer.read_text() == "A" and not (slots / "B").exists(),
                "interruption",
            )
        install(site, slots / "B", "B")

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                key = self.path[1:] or "index.html"
                with pointer_lock:
                    active = pointer.read_text()
                    if active == "maintenance":
                        return self.send_error(503)
                    slot = active if key in plans[active] else assets.get(key)
                    if slot is None or slot in revoked or (
                        slot != active and clock >= expires.get(slot, 0)
                    ):
                        return self.send_error(404)
                    payload = safe(slots / slot / key)
                    if digest(payload) != plans[slot][key]:
                        return self.send_error(503)
                self.send_response(200)
                self.send_header("X-Slot", slot)
                self.send_header("Cache-Control", "no-cache, must-revalidate" if key in assets else "no-store")
                self.end_headers()
                self.wfile.write(payload)

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()

            def read(key, status=200, expected=None):
                conn = http.client.HTTPConnection(
                    "127.0.0.1", server.server_port, timeout=5
                )
                conn.request("GET", "/" + key)
                r = conn.getresponse()
                data = r.read()
                conn.close()
                need(r.status == status, "response")
                if status == 200:
                    slot = r.getheader("X-Slot")
                    need(r.getheader("Cache-Control") == (
                        "no-cache, must-revalidate" if key in assets else "no-store"
                    ), "cache policy")
                    need(
                        (expected is None or expected == slot)
                        and digest(data) == plans[slot][key],
                        "mixed version",
                    )
                    return slot

            read("previous-chunk.js", expected="A")
            with ThreadPoolExecutor(4) as pool:
                barrier = threading.Barrier(5, timeout=30)
                switched = threading.Event()

                def reader():
                    values = [read("index.html", expected="A")]
                    barrier.wait()
                    for i in range(24):
                        values.append(read("index.html"))
                    need(switched.wait(30), "switch timeout")
                    values.append(read("index.html", expected="B"))
                    return values

                tasks = [pool.submit(reader) for _ in range(4)]
                barrier.wait()
                switch("B")
                read("index.html", expected="B")
                for key in ("previous.js", "previous-chunk.js", "previous-wide.webp"):
                    read(key, expected="A")
                read("../untouched", 404)
                read("studio/", 404)
                read(JS, expected="B")
                for _ in range(4):
                    switch("A")
                    switch("B")
                switched.set()
                observed = [item for t in tasks for item in t.result()]
            need(set(observed) == {"A", "B"}, "parallel reads")
            switch("maintenance")
            read("index.html", 503)
            switch("A")
            read("previous-chunk.js", expected="A")
            for key, expected_val in assets.items():
                read(key, expected=expected_val)
            clock += retention - 1
            read(JS, expected="B")
            clock += 1
            read(JS, 404)
            switch("B")
            switch("A")
            revoked.add("B")
            read(JS, 404)
            try:
                switch("B")
            except ValueError as exc:
                need(str(exc) == "revoked rollback", "wrong refusal")
            else:
                raise RuntimeError("revoked slot restored")
            read("index.html", expected="A")
            server.shutdown()
        restore = root / "restore"
        shutil.copytree(backup, restore)
        inspect(restore, "A")
        need(neighbor.read_bytes() == b"protected", "neighbor")
        return dict(
            manifests=plans,
            changed=sorted(k for k in A.keys() & PIN.keys() if PIN[k] != A[k]),
            removed=sorted(A.keys() - PIN.keys()),
            added=sorted(PIN.keys() - A.keys()),
            denied=failed,
            maintenance=503, retentionSeconds=retention, revokedRollbackBlocked=True,
            restored="A",
            parallel={k: observed.count(k) for k in plans},
        )


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT / ".local"
    result = run(Path((out / "qualified08").read_text()))
    (out / "rollout09.json").write_text(json.dumps(result, indent=2))
    print("PASS slots", result["parallel"], result["changed"], result["removed"])
