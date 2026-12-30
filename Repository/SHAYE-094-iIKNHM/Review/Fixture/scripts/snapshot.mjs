/** Select from the validated model before Astro can access it. No disk fallback. */
import {readFileSync} from "node:fs";
import {validateCatalog, softwareReady} from "../src/lib/schema.ts";
import {SECTIONS,portfolioSections,link} from "../src/lib/routes.ts";
import {fontsForRoute} from "../src/lib/media.ts";
const {catalog,content,paths,privateStatic=false,publicRelease=false}=JSON.parse(readFileSync(0,"utf8"));
// The local copy may retain the private curation, but never the internal routes.
const sections=privateStatic ? SECTIONS : portfolioSections(content.profile.name);
const data=validateCatalog({...content,catalog,softwareFeatures:content.software,sections});
const {db,site}=data;
if(privateStatic){
  const portfolio=data.routes.filter(r=>!["lab","system"].includes(r.slug.split("/")[0]));
  if(portfolio.length!==paths.length || portfolio.some(r=>!paths.includes(link(r.slug))))
    throw Error("Incomplete private portfolio");
}
const selected=slug=>paths.includes(link(slug));
const pick=(map,ids)=>Object.fromEntries(Object.entries(map).filter(([id])=>ids.includes(id)));
data.routes=data.routes.filter(r=>selected(r.slug));
if(data.routes.length!==paths.length) throw Error("Unknown or duplicate route");
data.sections=data.sections.filter(r=>selected(r.slug));
db.pages=db.pages.filter(p=>selected(p.kind==="experiment"?"lab/"+p.id:p.slug));
const ids=db.pages.map(p=>p.id);
for(const page of db.pages){
  if(publicRelease && (page.stage !== "published" || page.rights !== "cleared"))
    throw Error("Page not published");
  if(publicRelease && page.kind === "case"){
    const edit = data.editorial[page.id];
    if(!edit || edit.originStatus !== "confirmed" ||
       ((edit.sections.role || edit.sections.responsibility) && !edit.roleConfirmed) ||
       (edit.sections.outcome && !edit.outcomeConfirmed)) throw Error("Editorial scope");
  }
  if(page.rights==="restricted")throw Error("Restricted page");
  const w=page.professional;
  if(w && (!w.confidentialityChecked || !w.employerEvidence || w.audience!=="portfolio" ||
           !["ready","approved","published"].includes(w.editorial)))throw Error("Employment scope");
  delete page.source;
  if(w)delete w.employerEvidence;
}
for(const key of ["editorial","layouts","plates","captions","studies"])data[key]=pick(data[key],ids);
data.topics=pick(data.topics,db.pages.filter(p=>p.kind==="post").map(p=>p.slug.slice(5)));
data.software=data.software.filter(p=>selected("projects/"+p.id));
for(const p of data.software){
  if(!privateStatic && (!softwareReady(p)||!p.screenshots.some(s=>s.commit===p.head && s.sha256===db.media[db.shots[p.id]]?.sha256)))
    throw Error("Software readiness");
  if(p.marketing)delete p.marketing.linkEvidence;
  delete p.screenshots;
}
const softwareIds=data.software.map(p=>p.id);
data.softwareFeatures=pick(data.softwareFeatures,softwareIds);
db.shots=pick(db.shots,softwareIds);
data.discover=selected("suche")?data.discover.filter(d=>selected(d.slug)&&
  (d.slug!=="lab"||!d.kind.includes("Lab"))):[];
for(const key of ["seriesPhotos","casePhotos","photos"])data[key]=data[key].filter(x=>ids.includes(x.series));
if(!selected("about"))data.profile={name:data.profile.name,...(selected("kontakt")?{contact:data.profile.contact}:{})};
else if(!selected("kontakt"))delete data.profile.contact;
site.curatedCases=site.curatedCases.filter(id=>ids.includes(id));
site.seriesCovers=pick(site.seriesCovers,ids);
site.postCovers=pick(site.postCovers,ids);
site.familyConfig=pick(site.familyConfig,ids);
data.heroSlides = selected("") ? data.heroSlides : [];
if(data.heroSlides.some(slide=>!selected(slide.slug))) throw Error("Missing slide destination");
site.heroSlides = [];
delete site.systemDemo;
if(selected("")&&(!site.curatedCases.length||!ids.includes(site.curatedFoundry)))
  throw Error("Home requires selected work and foundry highlight");
for(const cfg of Object.values(site.familyConfig))
  if(!ids.includes(cfg.pairedFamily))throw Error("Missing paired family");
db.downloads=[];
const refs=new Set();
function walk(value){
 if(typeof value==="string")refs.add(value);
 else if(value&&typeof value==="object")Object.values(value).forEach(walk);
}
walk([db.pages,db.shots,data.layouts,data.studies,site.seriesCovers,site.postCovers,data.heroSlides]);
db.videos=db.videos.filter(v=>refs.has(v.id));
for(const video of db.videos)refs.add(video.poster);
db.media=pick(db.media,[...refs]);
const fonts=new Set();
for(const {slug} of data.routes)for(const f of fontsForRoute({slug,item:db.pages.find(p=>p.slug===slug),
  variants:db.variants,defaultDisplayFontId:site.defaultDisplayFont.id,
  labMotionFontId:site.labMotionFont.id,familyConfig:site.familyConfig}))fonts.add(f.id);
db.variants=db.variants.filter(f=>fonts.has(f.id));
for(const m of [...Object.values(db.media),...db.videos,...db.variants]){
 if(publicRelease && (m.rights !== "cleared" || m.usages?.some(u=>u.rights !== "cleared")))
    throw Error("Uncleared asset");
 if(m.rights==="restricted" || m.usages?.some(u=>u.rights==="restricted"))throw Error("Restricted asset");
 for(const key of ["original","usages","aliases","uses"])delete m[key];
}
if(publicRelease && selected("about") &&
   ["career","education","skills","responsibilities"].some(k=>data.profile[k].some(f=>!f.approved)))
  throw Error("Profile facts");
process.stdout.write(JSON.stringify(data));
