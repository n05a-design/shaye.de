import { randomBytes } from "node:crypto";
import { realpathSync, lstatSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

export function reject(status, message, studioCode) {
  throw Object.assign(new Error(message), { status, studioCode });
}

export function checked(path, directory = false) {
  const stat = lstatSync(path);
  if (
    realpathSync(path) !== resolve(path) ||
    stat.isSymbolicLink() ||
    (directory ? !stat.isDirectory() : !stat.isFile() || stat.nlink !== 1)
  )
    reject(403, "Unsicherer Dateipfad.");
  return path;
}

export function read(path) {
  return JSON.parse(readFileSync(checked(path), "utf8"));
}

export function gate(port) {
  const host = "127.0.0.1:" + port;
  const token = randomBytes(32).toString("hex");
  return {
    token,
    async handle(req) {
      const h = req.headers;
      if (
        h.host !== host ||
        (h.origin && h.origin !== "http://" + host) ||
        (h["sec-fetch-site"] &&
          !["none", "same-origin"].includes(h["sec-fetch-site"]))
      )
        reject(403, "Fremder Ursprung.");
      if (!/^\/[a-z0-9./-]{0,100}$/.test(req.url) || req.url.includes(".."))
        reject(400, "Pfad ungültig.");
      if (req.method === "GET") return;
      if (req.method !== "POST") reject(405, "Methode ungültig.");
      if (h.origin !== "http://" + host || h["x-studio"] !== token)
        reject(403, "Sitzung ungültig. Bitte neu laden.");
      if (h["content-type"] !== "application/json")
        reject(415, "JSON erwartet.");
      const chunks = [];
      let size = 0;
      for await (const buf of req) {
        size += buf.length;
        if (size > 262144) reject(413, "Entwurf ist zu groß.");
        chunks.push(buf);
      }
      try {
        return JSON.parse(Buffer.concat(chunks).toString());
      } catch {
        reject(400, "JSON ungültig.");
      }
    },
  };
}
