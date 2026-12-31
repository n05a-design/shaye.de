/* Dev-only: derive receiver rules from the browser definitions, not a second hand-maintained schema. */
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=__dirname,src=n=>fs.readFileSync(path.join(root,'src',n),'utf8');
const allow=src('agent-delivery.js').match(/const agentAllowed=new Set\('([^']+)'\.split\(' '\)\);/);
const mins=src('render.js').match(/const typeMinimum=([^;]+);/);
const limits=src('model.js').match(/const limits=([^;]+);/);
if(!allow||!mins||!limits)throw Error('Contract source structure changed');
const rules=vm.runInNewContext(src('definitions.js')+`\nconst allowed=new Set(${JSON.stringify(allow[1].split(' '))});const minimum=${mins[1]};const limits=${limits[1]};\nconst definitions=[...base,...Object.values(fieldsByType).flat(),...design,...sequence].filter(d=>allowed.has(d.id));\nconst fields=Object.fromEntries(definitions.map(d=>[d.id,{type:d.type,max:d.type==='textarea'?40000:(limits[d.id]||4000),...(d.options?{values:d.options.map(o=>o[0])}:{})}]));\nconst keys=a=>[...new Set(a.filter(d=>allowed.has(d.id)).map(d=>d.id))];\nJSON.stringify({version:1,fields,common:keys([...base,...design,...sequence]),profiles:Object.fromEntries(types.filter(([k])=>k!=='download').map(([k])=>[k,keys(fieldsByType[k])])),minimum:Object.fromEntries(Object.entries(minimum).filter(([k])=>k!=='download').map(([k,groups])=>[k,groups.map(g=>g.filter(k=>allowed.has(k)))]))},null,2)+'\\n'`);
const dest=path.join(root,'intake_contract.json');if(process.argv.includes('--check')){if(fs.readFileSync(dest,'utf8')!==rules)throw Error('Generated contract is stale');}else fs.writeFileSync(dest,rules);
