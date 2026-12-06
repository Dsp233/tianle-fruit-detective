"""C corrective candidate: scoped hint after the exact observed full-package shortfall."""
import subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from g1_reading_packets import ENTRIES,config,pack,replace_config,unpack
SOURCE='28070a6676ae8afc7db154bcb12888851e3dbb9d'
MATCH="  const text=explicit?.feedback||targeted[family]?.(c,v)||S.feedback(v?{...c,misconceptions:c.extension.misconceptions}:c,input,v);"
NEW="""  // A numeric answer suggests a check; it does not establish the child's underlying misconception.
  const p=c.math, exactPackItem=!v&&task.id==='COMP-I-integratedRatioPlan-length-border-1'&&family==='integratedRatioPlan'&&
    c.recipe.configurationId==='length-border'&&c.recipe.generatorRevision===5&&c.recipe.seed===1;
  const wholePackCheck=exactPackItem&&p.tiles%10!==0&&P.equal(input,Math.floor(p.tiles/10)*p.price)
    ?'只买你算出的整包数，每包的砖合起来够铺完吗？如果还差几块，不能拆包时该怎样选最少的整包数？':'';
  const text=explicit?.feedback||wholePackCheck||targeted[family]?.(c,v)||S.feedback(v?{...c,misconceptions:c.extension.misconceptions}:c,input,v);"""
KEY="(explicit?'authored-misconception':'condition-check')"
KEY_NEW="(explicit?'authored-misconception':wholePackCheck?'whole-pack-shortfall-check':'condition-check')"
rd=lambda p:subprocess.check_output(['git','show',SOURCE+':'+str(p)],cwd=ROOT)
def replace_once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def patch(source):
 return replace_once(replace_once(source,MATCH,NEW),KEY,KEY_NEW)
def test(old,new):
 # Extract the unchanged real library boundary and exercise the exact live comparison logic.
 def js(s):
  start=s.index('const CompetitionFeedback=((');stop=s.index("\nif(typeof module!=='undefined')module.exports=CompetitionFeedback;",start)
  return s[start:stop]
 harness=r'''
const vm=require('vm'),a=require('node:assert/strict');
const P={equal:(i,o)=>Number(i)===Number(o)},S={feedback:(c,i,v)=>'unchanged '+i+' '+v};
const ctx={ProblemState:P,SubmissionContract:S,CompetitionContentContracts:{resolve:(t,s)=>({scopeId:s,goal:{id:'target'},modelId:'boundary-and-area'})}};
function load(src){return vm.runInNewContext(src+'\nCompetitionFeedback',{...ctx});}
const base=load(OLD_SOURCE),newer=load(NEW_SOURCE);
const id='COMP-I-integratedRatioPlan-length-border-1';
const t={id,competition:{math:{tiles:144,price:25},recipe:{familyId:'integratedRatioPlan',configurationId:'length-border',generatorRevision:5,seed:1},extension:{},misconceptions:[]}};
const apply=(lib,task,input,scopeId='main')=>JSON.parse(JSON.stringify(lib.diagnose({task,input,scopeId})));
const old=apply(base,t,'350'),changed=apply(newer,t,'350');
a.ok(changed.text.includes('每包')&&changed.text.includes('够铺完')&&changed.text.includes('不能拆包'));
a.ok(!/\d/.test(changed.text));a.ok(changed.diagnosticRuleId.endsWith('whole-pack-shortfall-check'));
a.deepEqual({...changed,text:old.text,diagnosticRuleId:old.diagnosticRuleId},old);
for(const [task,i,scope] of [[t,'400','main'],[t,'375','main'],[t,'350','variation:budget-to-width-v1'],[{...t,id:'other'},'350','main']])a.deepEqual(apply(base,task,i,scope),apply(newer,task,i,scope));
for(const recipe of [{seed:2},{generatorRevision:4},{configurationId:'perimeter-fence'},{familyId:'other'}]){
 const c={...t.competition,recipe:{...t.competition.recipe,...recipe}},task={...t,competition:c};
 a.deepEqual(apply(base,task,'350'),apply(newer,task,'350'));
}
const legacy={...t,competition:{...t.competition,misconceptions:[{value:350,feedback:'authored preserved'}]}};
a.deepEqual(apply(base,legacy,'350'),apply(newer,legacy,'350'));
'''
 import json
 for k,v in [('OLD_SOURCE',js(old)),('NEW_SOURCE',js(new))]:
  harness=harness.replace(k,json.dumps(v,ensure_ascii=False),1)
 subprocess.run(['node','-'],input=harness.encode(),check=True)
def build():
 out={};made={}
 def put(k,v):out[k]=v
 for entry in (*ENTRIES,'qa/index.html','qa/normal/index.html'):
  start=rd(entry).decode();cfg=config(start);touched=0
  for i,row in enumerate(cfg['math']['scripts']):
   old=unpack(row,rd)
   if b'const CompetitionFeedback=((' not in old:continue
   touched+=1
   if row['id'] not in made:
    s=old.decode();new=patch(s);test(s,new);body=new.encode()
    subprocess.run(['node','--check','-'],input=body,check=True)
    new_row=pack(body,'final-integration',put,kind=row['kind'],key=row.get('key'))
    assert unpack(new_row,out.__getitem__)==body
    made[row['id']]=new_row
   cfg['math']['scripts'][i]=made[row['id']]
  assert touched==1,(entry,touched)
  put(entry,replace_config(start,cfg).encode())
 return out
if __name__=='__main__':
 out=build()
 root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
 for path,buf in out.items():
  p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(buf)
 print('PREFLIGHT_PASS',len(out), 'packet / entry changes; candidate not written to main')
