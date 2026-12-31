const allDefs=[...base,...Object.values(fieldsByType).flat(),...design,...sequence,...rights].filter(x=>x.id);
const allIds=[...new Set(allDefs.map(x=>x.id))];
const limits={title:300,id:100,target:500,filename:500};
const emptyState=()=>({format:FORMAT,version:DRAFT_VERSION,reference:REFERENCE,fields:{type:'case',operation:'new',language:'de',placement:'auto',home:'none',tone:'auto',header:'standard',mediaFit:'auto',gallery:'masonry',audience:'private',rights:'unknown',aiPermission:'unknown'},media:[],modules:[],nextMedia:1});
let state=emptyState(),previews=new Map(),dirty=false,lastAuto='',reportVisible=false;
const routes=['/','/about/','/alarmstufe-brot/','/architektur/','/blog/','/blog/balance/','/blog/branding/','/blog/design-thinking/','/blog/farbenlehre/','/blog/hierarchie/','/blog/marketing/','/blog/styleguide/','/digitale-skulptur/','/downloads/','/fotografie/','/frontend/','/frontend-magazin/','/jennifer-subke/','/kinderbuch/','/kontakt/','/landschaft/','/logos/','/oase/','/opaque/','/portrait/','/poster-und-prints/','/projects/','/projects/chess-and-chains/','/projects/glide-to-do/','/projects/keyless/','/projects/steps/','/recht/','/rift/','/shaye/','/shaye-design/','/state-of-the-x/','/streetart/','/suche/','/tierfotografie/','/tim/','/type/','/ulmer-fraktur/','/walk-on/','/work/'];
for(const r of routes){let o=document.createElement('option');o.value=r;$('routes').append(o)}
const E=(tag,cls,txt)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e};
const fallback=d=>d.type==='select'?(d.options[0]?.[0]??''):'';
