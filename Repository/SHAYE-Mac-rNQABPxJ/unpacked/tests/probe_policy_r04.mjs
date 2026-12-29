// Run against extracted 0.5.0 review or current local source: node probe_policy_r04.mjs /path/to/project
// Two GAPs are expected on 0.5.0. Exit 1 until both are fixed; no public export is executed.
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const {evaluatePublicRelease:ev}=await import(pathToFileURL(path.resolve(process.argv[2]||'.','scripts/public-policy.mjs')));
const sha='a'.repeat(64),id='m-'+sha.slice(0,20);
const base=()=>({policy:{approvedRoutes:['demo'],approvedAssets:[{id,sha256:sha,rights:'cleared',routes:['demo']}],approvedFiles:['demo/index.html']},catalog:{pages:[{id:'demo',slug:'demo',kind:'case',stage:'published',rights:'cleared',images:[id]}],media:{[id]:{id,sha256:sha,original:'demo/hero.webp',rights:'cleared',usages:[{use:'demo',rights:'cleared'}]}},variants:[],videos:[]},layouts:{},site:{},routeLinks:{demo:[]}});
const cases=[['positive control',x=>{},true],['empty graph object',x=>x.routeLinks={},false],['null route graph entry',x=>x.routeLinks.demo=null,false],['missing exact route entry',x=>delete x.routeLinks.demo,false],['empty string route graph entry',x=>x.routeLinks.demo='',false],['numeric route graph entry',x=>x.routeLinks.demo=123,false],['mismatched media registry ID',x=>x.catalog.media[id].id='m-'+'b'.repeat(20),false],['inconsistent usage digest',x=>x.catalog.media[id].usages[0].sha256='b'.repeat(64),false]];
const rows=cases.map(([name,mutate,expected])=>{let x=base();mutate(x);const r=ev(x);return {name,expected,actual:r.allowed,verdict:r.allowed===expected?'PASS':'GAP',blockers:r.blockers}});
console.log(JSON.stringify(rows,null,2));if(rows.some(r=>r.verdict==='GAP'))process.exitCode=1;
