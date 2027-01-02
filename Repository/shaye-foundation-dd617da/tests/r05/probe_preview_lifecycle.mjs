// Actual preview.mjs with stub build/serve children, no network/real content.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const src=path.resolve(process.argv[2]), cwd=process.cwd(), tmp=fs.mkdtempSync(path.join(os.tmpdir(),'studio-preview-probe-'));
let report=[]; let p;
try { fs.mkdirSync(path.join(tmp,'studio'));fs.mkdirSync(path.join(tmp,'scripts'));fs.mkdirSync(path.join(tmp,'.local'));for(const n of ['preview.mjs','boundary.mjs'])fs.copyFileSync(path.join(src,'studio',n),path.join(tmp,'studio',n));fs.writeFileSync(path.join(tmp,'studio/domain.mjs'),'export const files=["site"];');fs.writeFileSync(path.join(tmp,'scripts/build.mjs'),`import fs from 'node:fs';fs.writeFileSync('.local/started','1');setTimeout(()=>{fs.mkdirSync(process.env.SHAYE_OUT_DIR,{recursive:true});},300);`);fs.writeFileSync(path.join(tmp,'scripts/serve.mjs'),`console.log('ready');setInterval(()=>{},1000);`);
 process.chdir(tmp);const {preview}=await import(pathToFileURL(path.join(tmp,'studio/preview.mjs')));p=preview({catalog:'fixture/catalog.json',publicDir:'fixture/public'},4337);const job=p.build({data:{site:{}},draft:{home:{study:'a'}}});
 for(let i=0;i<100&&!fs.existsSync('.local/started');i++)await new Promise(r=>setTimeout(r,10));
 let busy=false;try{await p.build({data:{site:{}},draft:{home:{study:'b'}}})}catch(e){busy=e.status===409}report.push({test:'S13 parallel preview build rejected',expected_met:busy,detail:`409=${busy}`});
 await p.stop();let completed=false;try{await job;completed=true}catch{}const residual=fs.readdirSync('.local').filter(n=>n.startsWith('preview-'));report.push({test:'S14 stop during build cancels pending preview',expected_met:!completed&&residual.length===0,detail:`buildCompletedAfterStop=${completed}, previewFolders=${residual.length}`});await p.stop();
} finally {if(p)await p.stop();process.chdir(cwd);fs.rmSync(tmp,{recursive:true,force:true})}
console.log(JSON.stringify(report,null,2));
