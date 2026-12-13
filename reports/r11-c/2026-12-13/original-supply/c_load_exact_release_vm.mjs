import fs from 'node:fs';
import vm from 'node:vm';
import crypto from 'node:crypto';
import path from 'node:path';
const P=path.resolve('c-e2e-fix2-exact-4e36cfdc-source');
const seed=Date.parse('2026-12-13T07:34:00Z'); let now=seed;
class IsolatedDate extends Date { constructor(...args){super(...(args.length?args:[now]));}static now(){return now;} }
const data=JSON.parse(fs.readFileSync(path.join(P,'exact-wire-source.json'),'utf8'));
function exactFile(name){const b=fs.readFileSync(path.join(P,name)),r=data.roles[name];if(!r||r.bytes!==b.length||r.id!==crypto.createHash('sha256').update(b).digest('hex'))throw Error('exact source changed: '+name);return b.toString('utf8')}
const ctx=vm.createContext({console,Date:IsolatedDate,performance,setTimeout,clearTimeout,URL,URLSearchParams,TextEncoder,TextDecoder,structuredClone,Uint8Array,atob,btoa});
ctx.window=ctx;
for(const [p,v] of Object.entries(data.roles)){if(v.key)ctx[v.key]=JSON.parse(exactFile(p))}
ctx.__AMC8_RELEASE=data.declaredReleaseSettings;
ctx.domHandlers={};
ctx.document={querySelector(){return null},addEventListener(name,f){(ctx.domListenerNames??=[]).push(name);if(typeof f==='function')(ctx.domHandlers[name]??=[]).push(f)}};
ctx.addEventListener=ctx.document.addEventListener;
ctx.__AMC8_STORE_KEY='c-deterministic-production-proof-only';
ctx.location={href:'https://dsp233.github.io/tianle-fruit-detective/index.html#math',origin:'https://dsp233.github.io',hostname:'dsp233.github.io',search:'',hash:'#math'};
const run=(s,name='inspect')=>vm.runInContext(s,ctx,{filename:name,timeout:300000});
for(let i=0;i<=11;i++){const f='scripts-'+i+'.js';try{run(exactFile(f),f);}catch(e){console.error('EXACT SCRIPT INDEX',i,e.stack);throw e;}}
export {data,ctx,run,exactFile};
export const setTime=value=>{now=value};
if(process.argv[1].endsWith('c_load_exact_release_vm.mjs')){
 const a=run(`({families:COMPETITION_REVIEWED.length, units: window.__AMC8_SKILLS.units.length, modules:[typeof SourceCatalog,typeof ConnectedLearning,typeof TransferEvidenceStore,typeof ExamMappingUI,typeof SelectionDiagnostics],allowed:Object.keys(ConnectedLearning),store:Object.keys(TransferEvidenceStore)})`)
 console.log(JSON.stringify(a));
}
