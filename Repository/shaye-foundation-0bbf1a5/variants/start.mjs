// Run from the Foundation root. Build dist first with the existing Astro asset guard.
import {spawn,spawnSync} from "node:child_process";
import path from "node:path";
const base = process.env.SHAYE_STUDIES;
const args = process.argv.slice(2);
if (!base || !path.isAbsolute(base) || (args.length && (args.length !== 1 || args[0] !== "--existing"))) {
  console.error("Set SHAYE_STUDIES to an absolute private generation path; use --existing only to restart a verified generation.");
  process.exit(2);
}
const build = spawnSync(process.execPath, ["scripts/python.mjs","variants/build.py", ...(args.length ? ["--verify"] : [])],{stdio:"inherit"});
if (build.status !== 0) process.exit(1);
const children = [["R",4328],["D",4329],["E",4330],["compare",4331]].map(([name,port]) =>
  spawn(process.execPath,["scripts/serve.mjs", ...(name==="compare"||name==="R"?[]:["--study"])],{
    stdio:"inherit",
    env:{...process.env,SHAYE_STUDY_ASSETS:path.join(base,"R"),SHAYE_PREVIEW_ROOT:path.join(base,name),SHAYE_PREVIEW_PORT:String(port)}
  }));
function stop(){ for(const c of children) if(c.exitCode===null && !c.killed)c.kill(); }
for (const child of children) child.once("exit",code=>{if(code)process.exitCode=code;stop()});
process.on("SIGTERM",stop);
process.on("SIGINT",stop);
