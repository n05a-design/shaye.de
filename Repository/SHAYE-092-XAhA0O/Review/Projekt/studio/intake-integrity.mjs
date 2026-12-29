// Hash exactly the JSON bytes consumed by the model. Stream media in bounded chunks.
// Matches scripts/intake.py identity() and projection09.py sha().
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { checked, reject } from './boundary.mjs';

const cmp = (a,b) => {
  const x = Array.from(a, c=>c.codePointAt(0)), y = Array.from(b,c=>c.codePointAt(0));
  for(let i=0;i<Math.min(x.length,y.length);i++) if(x[i]!==y[i]) return x[i]-y[i];
  return x.length-y.length;
};
function fileHash(file) {
  const fd=fs.openSync(checked(file),fs.constants.O_RDONLY | (fs.constants.O_NOFOLLOW || 0));
  const hash=createHash('sha256');
  try {
    const stat=fs.fstatSync(fd);
    if (!stat.isFile() || stat.nlink!==1) reject(403,'Unsichere Aufnahme.');
    const buffer=Buffer.allocUnsafe(1024*1024);
    for(let n;(n=fs.readSync(fd,buffer,0,buffer.length,null))>0;) hash.update(buffer.subarray(0,n));
    return hash.digest('hex');
  } finally { fs.closeSync(fd); }
}
export function intakeIdentity(root, snapshot = new Map()) {
  const files=[];
  function walk(dir, prefix='') {
    for(const entry of fs.readdirSync(checked(dir,true),{withFileTypes:true})) {
      const file=path.join(dir,entry.name), rel=prefix+entry.name;
      if(entry.isDirectory()) walk(file,rel+'/');
      else if (rel==='catalog.json' || (rel.startsWith('content/') && rel.endsWith('.json'))) {
        const bytes=fs.readFileSync(checked(file));
        snapshot.set(file.split(path.sep).join("/"),bytes);
        files.push([rel,createHash('sha256').update(bytes).digest('hex')]);
      } else files.push([rel,fileHash(file)]);
    }
  }
  walk(root);
  files.sort((a,b)=>cmp(a[0],b[0]));
  const canonical='{'+files.map(([name,sha])=>JSON.stringify(name)+':'+JSON.stringify(sha)).join(',')+'}';
  return createHash('sha256').update(canonical,'utf8').digest('hex');
}
export function verifyIntake(root,expected) {
  const snapshot=new Map();
  if(!/^[a-f0-9]{64}$/.test(expected)||intakeIdentity(root,snapshot)!==expected)
    reject(409,'Aufnahmebasis verändert. Neue Aufnahme erstellen.','REVISION_CONFLICT');
  return snapshot;
}
