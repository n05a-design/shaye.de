import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { evaluatePublicRelease } from "../scripts/public-policy.mjs";

const segments = JSON.parse(readFileSync("tests/expectations.json")).protectedPaths;
function sample(slug) {
  return {
    policy: { approvedFiles: [slug + "/index.html"], approvedRoutes: [slug], approvedAssets: [] },
    catalog: {pages: [{id:"case", slug, kind:"case", images:[], stage:"published", rights:"cleared"}],
              media:{}, variants:[], videos:[]},
    site:{}, layouts:{}, routeLinks:{[slug]:[]}
  };
}
assert.equal(evaluatePublicRelease(sample("art")).allowed,true);
for (const part of [...segments,"..","%2e%2e","a\\b","https:","", "A","a?b","a#b"]) {
  assert.equal(evaluatePublicRelease(sample("art/"+part+"/x")).code,2,part);
}
for (const key of ["header","footer","search","cards","pairedFamily","css","js","outputs"]) {
  const x = sample("art");
  x.site[key] = ["unknown"];
  assert.equal(evaluatePublicRelease(x).code,2,key);
}
console.log("PASS protected segments, noncanonical slugs and unmodelled dependencies");
