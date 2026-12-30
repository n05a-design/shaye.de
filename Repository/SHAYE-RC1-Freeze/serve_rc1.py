"""Local-only loopback HTTP server for SHAYE V1.0.0-RC1 private review (Range 206 + 404.html)."""
import mimetypes
import posixpath
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(sys.argv[1]).resolve()
PORT = int(sys.argv[2])
FALLBACK = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else None

MIME = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".webp": "image/webp",
    ".webm": "video/webm",
    ".woff2": "font/woff2",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".svg": "image/svg+xml",
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _serve(self, head_only=False):
        if self.headers.get("Host") != f"127.0.0.1:{PORT}":
            return self.send_error(403)
        raw_path = unquote(urlsplit(self.path).path)
        norm = posixpath.normpath(raw_path)
        if not norm.startswith("/"):
            norm = "/" + norm
        rel = norm.lstrip("/")
        candidate = (ROOT / rel).resolve()
        if not (candidate == ROOT or candidate.is_relative_to(ROOT)):
            return self._send_404(head_only)
        if FALLBACK and re.fullmatch(r"proof/(reference[.]json|[A-Za-z0-9_-]+[.]png)", rel):
            proof = ROOT.parent.parent / rel
            if proof.is_file() and not proof.is_symlink():
                candidate = proof
        if not candidate.exists() and FALLBACK is not None:
            fb = (FALLBACK / rel).resolve()
            if (fb == FALLBACK or fb.is_relative_to(FALLBACK)) and fb.is_file():
                candidate = fb
        if candidate.is_dir():
            if not raw_path.endswith("/"):
                self.send_response(301)
                self.send_header("Location", raw_path + "/")
                self.end_headers()
                return
            candidate = candidate / "index.html"
        if not candidate.is_file():
            return self._send_404(head_only)

        data = candidate.read_bytes()
        size = len(data)
        ctype = MIME.get(candidate.suffix.lower()) or mimetypes.guess_type(str(candidate))[0] or "application/octet-stream"
        rng = self.headers.get("Range")
        if rng:
            m = re.fullmatch(r"bytes=(\d*)-(\d*)", rng.strip())
            if not m:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            start = int(m.group(1)) if m.group(1) else 0
            end = int(m.group(2)) if m.group(2) else size - 1
            end = min(end, size - 1)
            if start > end or start >= size:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            chunk = data[start : end + 1]
            self.send_response(206)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(len(chunk)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.end_headers()
            if not head_only:
                self.wfile.write(chunk)
            return

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.end_headers()
        if not head_only:
            self.wfile.write(data)

    def _send_404(self, head_only=False):
        err_file = ROOT / "404.html"
        body = err_file.read_bytes() if err_file.is_file() else b"404 Not Found\n"
        ctype = "text/html; charset=utf-8" if err_file.is_file() else "text/plain; charset=utf-8"
        self.send_response(404)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def do_GET(self):
        self._serve(False)

    def do_HEAD(self):
        self._serve(True)


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Serving {ROOT} on http://127.0.0.1:{PORT}/", flush=True)
    srv.serve_forever()
