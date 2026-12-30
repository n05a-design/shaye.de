import {writeFileSync} from 'node:fs';
export default {
  output:'static', publicDir:'./public', build:{inlineStylesheets:'never'},
  vite:{plugins:[{
    name:'shaye-output-contract',
    applyToEnvironment(env){return env.name==='client'},
    generateBundle(_,bundle){
      const graph=Object.values(bundle).filter(x=>x.type==='chunk').map(
        ({fileName,imports,dynamicImports,referencedFiles})=>({fileName,imports,dynamicImports,referencedFiles}));
      writeFileSync('chunks.json', JSON.stringify(graph));
    }
  }]}
};
