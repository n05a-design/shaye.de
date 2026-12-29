import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";

const python =
  process.platform === "win32"
    ? ".local/venv/Scripts/python.exe"
    : process.platform === "darwin" && existsSync(".local/mac-venv/bin/python")
      ? ".local/mac-venv/bin/python"
      : ".local/venv/bin/python";
const run = spawnSync(python, process.argv.slice(2), { stdio: "inherit" });
if (run.error) throw run.error;
process.exitCode = run.status ?? 1;
