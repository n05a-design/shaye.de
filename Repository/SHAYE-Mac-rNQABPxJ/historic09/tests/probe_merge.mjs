// Run: node probe_merge.mjs /path/to/shaye-foundation
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {isDeepStrictEqual as eq} from 'node:util';
const {compare}=await import(pathToFileURL(resolve(process.argv[2]||'.','studio/merge.mjs')));
const base=()=>({home:{study:'a',cases:['p']},cases:{p:{sections:{context:'old'},modules:[{key:'one',asset:'m1'},{key:'two',asset:'m2'}]}},series:{s:{m1:'old caption'}},journal:{j:{m1:'old heading'}}});
const rows=[];
function test(name,mutate,check){const old=base(),now=structuredClone(old),mine=structuredClone(old);try{const opt=mutate(now,mine)||{};const before=structuredClone([old,now,mine]);const r=compare(old,now,mine,opt);rows.push({name,pass:!!check(r)&&eq(before,[old,now,mine]),detail:{conflicts:r.conflicts,unmapped:r.unmapped}});}catch(e){rows.push({name,pass:name==='unknown choice rejected or reported' && [400,409,422].includes(e.status),error:e.message})}}
test('disjoint edits are preserved',(n,m)=>{n.home.study='b';m.journal.j.m1='new heading'},r=>r.merged.home.study==='b'&&r.merged.journal.j.m1==='new heading'&&!r.conflicts.length);
test('same field conflict remains unresolved',(n,m)=>{n.journal.j.m1='current';m.journal.j.m1='draft'},r=>eq(r.conflicts,['journal.j.m1']));
test('explicit draft resolution',(n,m)=>{n.journal.j.m1='current';m.journal.j.m1='draft';return {choices:{'journal.j.m1':'draft'}}},r=>r.merged.journal.j.m1==='draft'&&!r.conflicts.length);
test('new journal field survives',(n,m)=>{n.journal.j.m2='added';m.journal.j.m1='draft'},r=>r.merged.journal.j.m2==='added'&&r.merged.journal.j.m1==='draft');
test('removed edited journal field blocks',(n,m)=>{delete n.journal.j.m1;m.journal.j.m1='draft'},r=>r.unmapped.includes('journal.j.m1'));
test('new module survives unchanged draft order',(n,m)=>{n.cases.p.modules.push({key:'three',asset:'m3'})},r=>r.merged.cases.p.modules.length===3&&!r.conflicts.length&&!r.unmapped.length);
test('module key change needs explicit mapping',(n,m)=>{n.cases.p.modules[0].key='new-one';m.cases.p.modules[0].asset='m4'},r=>r.unmapped.length>0);
test('explicit mapping preserves edit',(n,m)=>{n.cases.p.modules[0].key='new-one';m.cases.p.modules[0].asset='m4';return {mapping:{one:'new-one'}}},r=>r.merged.cases.p.modules[0].asset==='m4'&&!r.unmapped.length);
test('unknown choice rejected or reported',(n,m)=>{m.home.study='c';return {choices:{'home.stduy':'draft'}}},r=>r.unmapped.some(x=>JSON.stringify(x).includes('home.stduy')));
test('removed module with unchanged draft is explicit review',(n,m)=>{n.cases.p.modules.pop()},r=>r.unmapped.length>0);
console.log(JSON.stringify(rows,null,2));
if(rows.some(r=>!r.pass)) process.exitCode=1;
