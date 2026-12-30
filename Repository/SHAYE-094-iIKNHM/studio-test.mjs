import { model, sources } from "./studio/domain.mjs";
import {store} from "./studio/store.mjs";
import assert from "node:assert/strict";
import fs from "node:fs";
const source=sources(true);
const raw=source.load();
const candidate=structuredClone(raw);
for (const [from,id,slug] of [["oase","projekt-test","projekt-test"],["blog-farbenlehre","blog-test","blog/test"]]){
 const page=structuredClone(raw.catalog.pages.find(p=>p.id===from));
 Object.assign(page,{id,slug,title:"Fixture "+id,source:"fixture/"+id+".html"});
 candidate.catalog.pages.push(page);
 for(const key of ["editorial","layouts","plates","captions"]){
  if(raw[key][from])candidate[key][id]=structuredClone(raw[key][from]);
 }
 if(id==="blog-test") candidate.journal.test=raw.journal.farbenlehre;
}
const font=candidate.catalog.pages.find(p=>p.kind==="family");
font.summary="Schriftinformation Test";
const editor=model({...source,load:()=>candidate});
const db=store(editor,fs.mkdtempSync(".local/qa-studio-"));
const {revision,draft}=db.state();
assert.ok(draft.cases["projekt-test"]);
draft.cases["projekt-test"].sections.context="Projekttext Test";
draft.cases["projekt-test"].modules[0].asset=candidate.catalog.pages.find(p=>p.id==="oase").images[1];
const journal=editor.expand(draft);
assert.ok(journal.journal["blog-test"]);
journal.journal["blog-test"][Object.keys(journal.journal["blog-test"])[0]]="Journal Test";
const result=db.change("preview",{revision,draft:journal});
assert.equal(result.data.editorial["projekt-test"].sections.context,"Projekttext Test");
assert.equal(result.data.plates["blog-test"][0],"Journal Test");
assert.equal(result.data.layouts["projekt-test"].modules[0].asset,draft.cases["projekt-test"].modules[0].asset);
console.log("PASS model, project, journal, media and font metadata");
fs.writeFileSync(process.env.R+"/studio-model.json",JSON.stringify(result.data));
