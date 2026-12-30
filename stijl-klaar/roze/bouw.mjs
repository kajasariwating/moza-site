// Maakt dist/roze/: de vaste css-bestanden in de rustige stijl en roze.js. Draait na bouw.py:  node stijl-klaar/roze/bouw.mjs
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url'; import {createRequire} from 'module'; import vm from 'vm';
const hier=path.dirname(fileURLToPath(import.meta.url)),R=path.join(hier,'../..'),lees=f=>fs.readFileSync(path.join(R,f),'utf8');
const bron=lees('stijl-klaar/roze/roze.bron.js'),c={};c.globalThis=c;vm.runInNewContext(bron,c);
fs.mkdirSync(path.join(R,'dist/roze'),{recursive:true});
const uit=(n,t)=>fs.writeFileSync(path.join(R,'dist/roze',n),t);
uit('custom-link.css',c.css(lees('stijl-klaar/custom-link.css')));
uit('header.css',c.css(lees('dist/header.css')));
uit('correcties.css',c.css(lees('stijl-klaar/correcties.css'))+'\n'+lees('stijl-klaar/roze/extra.css'));
let js=bron;try{js=createRequire(path.join(R,'tools/package.json'))('esbuild').transformSync(bron,{minify:true}).code}catch(e){console.log('zonder inkorten')}
uit('roze.js',js);console.log(fs.readdirSync(path.join(R,'dist/roze')).map(f=>f+' '+fs.statSync(path.join(R,'dist/roze',f)).size).join(', '));
