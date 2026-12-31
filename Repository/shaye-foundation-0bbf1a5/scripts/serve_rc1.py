"""Local-only loopback HTTP server for SHAYE V1.0.0-RC1 private review (Range 206 + 404.html)."""
import mimetypes
import posixpath
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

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


def byte_range(value, size):
    """Inclusive bounds, or None for unsupported units and multipart requests."""
    if not value:
        raise ValueError("Empty Range")
    if not value.lower().startswith("bytes=") or "," in value:
        return None
    match = re.fullmatch(r"([0-9]*)-([0-9]*)", value[6:])
    if not match or not size:
        raise ValueError("Invalid byte range")
    first, last = match.groups()

    def bounded(digits):
        # A position above EOF only needs a sentinel, even for long numerals.
        digits = digits.lstrip("0") or "0"
        return size if len(digits) > len(str(size)) else min(int(digits), size)

    if not first:
        length = bounded(last)
        if not length:
            raise ValueError("Empty suffix")
        return size - length, size - 1
    start = bounded(first)
    end = min(bounded(last), size - 1) if last else size - 1
    if start > end:
        raise ValueError("Unsatisfiable byte range")
    return start, end


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _serve(self, head_only=False):
        root, fallback = self.server.root, self.server.fallback
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.send_error(403)
        raw_path = unquote(urlsplit(self.path).path)
        norm = posixpath.normpath(raw_path)
        if not norm.startswith("/"):
            norm = "/" + norm
        rel = norm.lstrip("/")
        candidate = (root / rel).resolve()
        if not (candidate == root or candidate.is_relative_to(root)):
            return self._send_404(head_only)
        if fallback and re.fullmatch(r"proof/(reference[.]json|[A-Za-z0-9_-]+[.]png)", rel):
            proof = root.parent.parent / rel
            if proof.is_file() and not proof.is_symlink():
                candidate = proof
        if not candidate.exists() and fallback is not None:
            fb = (fallback / rel).resolve()
            if (fb == fallback or fb.is_relative_to(fallback)) and fb.is_file():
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
        # RFC 9110 §14.2 defines Range only for GET.
        ranges = self.headers.get_all("Range", []) if not head_only else []
        try:
            bounds = byte_range(ranges[0].strip(), size) if len(ranges) == 1 else None
        except ValueError:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if bounds is not None:
            start, end = bounds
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
        err_file = self.server.root / "404.html"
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


def make_server(root, port, fallback=None):
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.root = Path(root).resolve()
    srv.fallback = Path(fallback).resolve() if fallback else None
    return srv


if __name__ == "__main__":
    with make_server(sys.argv[1], int(sys.argv[2]), *sys.argv[3:]) as srv:
        print(f"Serving {srv.root} on http://127.0.0.1:{srv.server_port}/", flush=True)
        srv.serve_forever()
