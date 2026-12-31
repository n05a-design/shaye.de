import fs from "node:fs";
import { spawn } from "node:child_process";
import { randomUUID } from "node:crypto";
import { checked, reject } from "./boundary.mjs";
import { files } from "./domain.mjs";

function child(script, env) {
  const proc = spawn(process.execPath, ["scripts/" + script + ".mjs"], {
    env,
    stdio: ["ignore", "pipe", "pipe"],
  });
  let collision = false;
  proc.stderr.on("data", (chunk) => {
    if (chunk.includes("EADDRINUSE")) collision = true;
  });
  const closed = new Promise((resolve) => {
    proc.once("error", () => resolve({ code: -1 }));
    proc.once("close", (code) => resolve({ code, collision }));
  });
  const ready = new Promise((resolve) =>
    proc.stdout.once("data", () => resolve({ ready: true })),
  );
  proc.stdout.resume();
  let stopping;
  function drain() {
    return (stopping ??= (async () => {
      if (proc.exitCode === null && !proc.signalCode) proc.kill("SIGTERM");
      const timer = setTimeout(() => proc.kill("SIGKILL"), 750);
      try {
        await closed;
      } finally {
        clearTimeout(timer);
      }
    })());
  }
  return { proc, closed, ready, drain };
}

export function preview(source, port, { timeout = 60000 } = {}) {
  let active,
    current,
    closed = false;
  const report = () => ({
    runner: active?.worker?.proc.pid,
    serving: current?.worker.proc.pid,
    job: active?.id,
  });
  function remove(job) {
    if (!job?.folder) return;
    const stat = fs.lstatSync(checked(job.folder, true));
    if (stat.ino !== job.ino || stat.dev !== job.dev)
      reject(500, "Vorschauordner ausgetauscht.", "IO_ERROR");
    fs.rmSync(job.folder, { recursive: true });
    job.folder = null;
  }
  async function dispose(job) {
    if (!job) return;
    await job.worker?.drain();
    remove(job);
  }
  async function stop() {
    closed = true;
    const job = active;
    if (job) {
      job.cancelled = true;
      await job.worker?.drain();
      await job.promise.catch(() => {});
    }
    await dispose(current);
    current = null;
  }
  function check(job) {
    if (closed || job.cancelled)
      reject(503, "Vorschau abgebrochen.", "PREVIEW_CANCELLED");
  }
  async function wait(job, serving) {
    const worker = job.worker;
    let timer;
    try {
      const options = [
        worker.closed,
        new Promise((resolve) => {
          timer = setTimeout(
            () => resolve({ expired: true }),
            serving ? 5000 : timeout,
          );
        }),
      ];
      if (serving) options.push(worker.ready);
      const result = await Promise.race(options);
      check(job);
      if (result.expired)
        reject(504, "Zeitlimit der Vorschau erreicht.", "PREVIEW_TIMEOUT");
      if (result.collision)
        reject(503, "Vorschauport ist belegt.", "PREVIEW_PORT");
      if (serving ? !result.ready : result.code !== 0)
        reject(500, "Vorschau fehlgeschlagen.", "PREVIEW_FAILED");
    } finally {
      clearTimeout(timer);
    }
  }
  async function run(job, { data, draft }) {
    try {
      checked(".local", true);
      job.folder = fs.mkdtempSync(".local/preview-");
      const { ino, dev } = fs.lstatSync(job.folder);
      Object.assign(job, { ino, dev });
      for (const key of files)
        fs.writeFileSync(
          job.folder + "/" + key + ".json",
          JSON.stringify(data[key]),
          { flag: "wx" },
        );
      const out = job.folder + "/view";
      const env = {
        ...process.env,
        SHAYE_CONTENT_DIR: job.folder,
        SHAYE_CATALOG_FILE: source.catalog,
        SHAYE_PUBLIC_DIR: source.publicDir,
        SHAYE_OUT_DIR: out,
      };
      job.worker = child("build", env);
      await wait(job, false);
      source.load?.(); // Reject intake drift during the asynchronous build before switching.
      check(job);
      await dispose(current);
      current = null;
      check(job);
      job.worker = child("serve", {
        ...env,
        SHAYE_PREVIEW_ROOT: out,
        SHAYE_PREVIEW_PORT: String(port),
      });
      await wait(job, true);
      check(job);
      current = job;
      return {
        job: job.id,
        url: "http://127.0.0.1:" + port + "/",
        study: draft.home.study,
      };
    } finally {
      if (current !== job) await dispose(job);
    }
  }
  function build(input) {
    if (closed) reject(503, "Studio beendet.", "PREVIEW_CANCELLED");
    if (active) reject(409, "Vorschau wird bereits erstellt.", "PREVIEW_BUSY");
    const job = (active = { id: randomUUID() });
    job.promise = run(job, input).finally(() => {
      active = null;
    });
    job.promise.catch(() => {});
    return job.promise;
  }
  return { build, stop, report };
}
