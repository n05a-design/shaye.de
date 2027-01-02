"""Loopback HTTP regression with opaque binary data, independent of the portfolio."""
import http.client
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest

SERVER = Path(__file__).resolve().parents[1] / "scripts" / "serve_rc1.py"
DATA = bytes(range(256))


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        (cls.root / "film.webm").write_bytes(DATA)
        (cls.root / "empty").touch()
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            cls.port = sock.getsockname()[1]
        proc = subprocess.Popen([sys.executable, str(SERVER), str(cls.root), str(cls.port)],
                                stdout=subprocess.PIPE, text=True)
        cls.addClassCleanup(proc.stdout.close)
        cls.addClassCleanup(proc.wait, timeout=5)
        cls.addClassCleanup(proc.terminate)
        if not proc.stdout.readline():
            raise RuntimeError("Server startup failed")

    def request(self, spec, status, expected, content_range=None, method="GET", path="/film.webm"):
        client = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            client.request(method, path, headers={} if spec is None else {"Range": spec})
            r = client.getresponse()
            body = r.read()
            self.assertEqual((r.status, r.getheader("Content-Range")), (status, content_range))
            self.assertEqual(body, b"" if method == "HEAD" else expected)
            self.assertEqual(r.getheader("Content-Length"), str(len(expected)))
        finally:
            client.close()

    def test_partial(self):
        for spec, first, last in [("bytes=2-6", 2, 6), ("bytes=250-", 250, 255),
                                  ("bytes=-5", 251, 255), ("bytes=-500", 0, 255),
                                  ("bytes=253-999", 253, 255), ("Bytes=0-0", 0, 0)]:
            with self.subTest(spec=spec):
                self.request(spec, 206, DATA[first:last+1], f"bytes {first}-{last}/256")

    def test_rejected(self):
        for spec in ("", "bytes=-", "bytes=", "bytes=abc", "bytes=-0", "bytes=4-1",
                     "bytes=256-", "bytes=" + "9"*5000 + "-"):
            with self.subTest(spec=spec[:32]):
                self.request(spec, 416, b"", "bytes */256")
        self.request("bytes=-5", 416, b"", "bytes */0", path="/empty")

    def test_full_and_head(self):
        self.request("bytes=1-2", 200, DATA, method="HEAD")
        self.request("items=0-1", 200, DATA)
        self.request("bytes=0-1,4-5", 200, DATA)
        self.request(None, 200, DATA)
        self.assertEqual((self.root / "film.webm").read_bytes(), DATA)


if __name__ == "__main__":
    unittest.main()
