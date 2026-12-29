import { spawnSync } from "node:child_process";
const python =
  process.platform === "win32"
    ? ".local/venv/Scripts/python.exe"
    : ".local/venv/bin/python";
const run = spawnSync(python, process.argv.slice(2), { stdio: "inherit" });
if (run.error) throw run.error;
process.exitCode = run.status ?? 1;
