// Local private preview server for SHAYE dist/ (R06).
// Loopback-only, GET/HEAD, single byte-range 206/416, query-preserving 308 redirect, realpath bounds.
// Not a production web server.
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { pipeline } from "node:stream/promises";

const root = fs.realpathSync(process.env.SHAYE_PREVIEW_ROOT || "dist");
// Explicit local studies share only the original static dependencies.
const study = process.argv[2] === "--study";
const shared = study ? fs.realpathSync(process.env.SHAYE_STUDY_ASSETS || "dist") : null;
const port = Number(process.env.SHAYE_PREVIEW_PORT || 4327);
if (!Number.isInteger(port) || port < 1 || port > 65535) {
  throw new Error("Invalid preview port");
}
const host = `127.0.0.1:${port}`;

const types = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".webp": "image/webp",
  ".webm": "video/webm",
  ".woff2": "font/woff2",
  ".txt": "text/plain; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
};

const common = {
  "Cache-Control": "no-store",
  "X-Robots-Tag": "noindex, nofollow",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "no-referrer",
  "Content-Security-Policy":
    "default-src 'self'; img-src 'self' data:; media-src 'self'; font-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
};

function inside(file, rootPath = root) {
  return file === rootPath || file.startsWith(rootPath + path.sep);
}

function rangeOf(header, size) {
  const m = /^bytes=(\d*)-(\d*)$/.exec(header.trim());
  if (!m || (!m[1] && !m[2]) || size === 0) return null;
  let start;
  let end;
  if (!m[1]) {
    const suffix = Number(m[2]);
    if (!Number.isSafeInteger(suffix) || suffix <= 0) return null;
    start = Math.max(0, size - suffix);
    end = size - 1;
  } else {
    start = Number(m[1]);
    end = m[2] ? Number(m[2]) : size - 1;
    if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start >= size || start > end) {
      return null;
    }
    end = Math.min(end, size - 1);
  }
  return { start, end };
}

const server = http.createServer(async (req, res) => {
  const fail = (status, extra = {}) => res.writeHead(status, { ...common, ...extra }).end();
  try {
    if (req.headers.host !== host || !req.url?.startsWith("/") || req.url.startsWith("//")) {
      return fail(404);
    }
    if (!["GET", "HEAD"].includes(req.method)) {
      return fail(405, { Allow: "GET, HEAD" });
    }
    const url = new URL(req.url, `http://${host}`);
    const decoded = decodeURIComponent(url.pathname);
    if (decoded.includes("\\") || decoded.includes("\0")) {
      return fail(404);
    }
    const asset = study && [".css", ".js", ".webp", ".webm", ".woff2", ".xml", ".txt"].includes(path.extname(decoded));
    const base = asset ? shared : root;
    let file;
    try {
      file = fs.realpathSync(path.join(base, decoded));
    } catch (error) {
      if (!study || asset || error.code !== "ENOENT") throw error;
      file = fs.realpathSync(path.join(root, "404.html"));
      res.statusCode = 404;
    }
    if (!inside(file, base)) return fail(404);
    if (fs.statSync(file).isDirectory()) {
      if (asset) return fail(404);
      if (!url.pathname.endsWith("/")) {
        return fail(308, { Location: url.pathname + "/" + url.search });
      }
      file = fs.realpathSync(path.join(file, "index.html"));
    }
    if (!inside(file, base)) return fail(404);
    const st = fs.statSync(file);
    const mime = types[path.extname(file)];
    if (!st.isFile() || !mime) return fail(404);

    const headers = {
      ...common,
      "Content-Type": mime,
      "Content-Length": st.size,
      "Accept-Ranges": "bytes",
    };

    let range = null;
    if (res.statusCode === 200 && req.method === "GET" && req.headers.range) {
      range = rangeOf(req.headers.range, st.size);
      if (!range) {
        return fail(416, { "Content-Range": `bytes */${st.size}`, "Accept-Ranges": "bytes" });
      }
      headers["Content-Length"] = range.end - range.start + 1;
      headers["Content-Range"] = `bytes ${range.start}-${range.end}/${st.size}`;
    }

    res.writeHead(range ? 206 : res.statusCode, headers);
    if (req.method === "HEAD") return res.end();
    await pipeline(fs.createReadStream(file, range || {}), res);
  } catch {
    if (!res.headersSent) fail(404);
    else res.destroy();
  }
});

server.listen(port, "127.0.0.1", () => console.log(`http://${host}/`));
