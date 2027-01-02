// Run against an extracted V0.4.0 review package or source tree: node probe_public_policy.mjs /path/to/project
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.');
const {evaluatePublicRelease:ev}=await import(pathToFileURL(path.join(root,'scripts/public-policy.mjs')));
const sha='a'.repeat(64),id='m-'+sha.slice(0,20);
const base=()=>({policy:{approvedRoutes:['demo'],approvedAssets:[{id,sha256:sha,rights:'cleared',routes:['demo']}],approvedFiles:['demo/index.html']},catalog:{pages:[{id:'demo',slug:'demo',kind:'case',stage:'published',rights:'cleared',images:[id]}],media:{[id]:{id,sha256:sha,original:'demo/hero.webp',rights:'cleared',usages:[{use:'demo',rights:'cleared'}]}},variants:[],videos:[]},layouts:{},site:{},routeLinks:{demo:[]}});
const cases=[['positive control',x=>{},true],['unlisted arbitrary file',x=>x.policy.approvedFiles.push('unlisted/private.html'),false],['path traversal',x=>x.policy.approvedFiles.push('../private.html'),false],['actual protected listing-tool segment',x=>x.policy.approvedFiles.push('listing-tool/index.html'),false],['missing route graph',x=>delete x.routeLinks,false],['conflicting duplicate approval',x=>x.policy.approvedAssets.unshift({...x.policy.approvedAssets[0],sha256:'b'.repeat(64)}),false],['root link not approved',x=>x.routeLinks.demo.push('/'),false],['route dependency negative control',x=>x.routeLinks.demo.push('/unapproved/'),false],['hero slideshow dependency omitted',x=>{x.catalog.pages[0].slug='';x.policy.approvedRoutes=[''];x.policy.approvedAssets[0].routes=[''];x.site.heroSlides=[{asset:'m-'+'b'.repeat(20)}];x.routeLinks={'':[]};},false]];
for (const slug of ['lab','lab/variable-font','system','variants','studio']) {
  cases.push(['internal route '+slug, x=>{
    x.policy.approvedRoutes=[slug];
    x.policy.approvedFiles=[slug+'/index.html'];
    x.policy.approvedAssets[0].routes=[slug];
    x.catalog.pages[0].slug=slug;
    x.routeLinks={[slug]:[]};
  },false]);
}
const rows=cases.map(([name,mutate,expected])=>{let x=base();mutate(x);const r=ev(x);return {name,expected,actual:r.allowed,verdict:r.allowed===expected?'PASS':'GAP',blockers:r.blockers}});
console.log(JSON.stringify(rows,null,2));
if(rows.some(r=>r.verdict==='GAP'))process.exitCode=1;
