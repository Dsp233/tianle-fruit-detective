"""C corrective candidate for the two exact original, natively selectable wrong inputs."""
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from g1_reading_packets import ENTRIES,config,pack,replace_config,unpack
SOURCE='28070a6676ae8afc7db154bcb12888851e3dbb9d' # exact published product tree, excluding policy files
MATCH="  const text=explicit?.feedback||targeted[family]?.(c,v)||S.feedback(v?{...c,misconceptions:c.extension.misconceptions}:c,input,v);"
NEW="""  // These exact responses suggest a check; a selected number cannot establish the learner's reasoning.
  const frozenMain=!v&&c.recipe.seed===1&&c.recipe.generatorRevision===3;
  const p=c.math;
  const complementCheck=frozenMain&&family==='routeProbability'&&task.id==='COMP-7BA9FB3D'&&
    p.w===3&&p.h===3&&p.x===2&&p.y===2&&P.equal(input,'3/5')
    ?'题目问的是不经过 P。你刚才数的是经过 P，还是不经过 P 的路线？把所有路线分成这两类，再用题目所问的那一类来算。':'';
  const mirrorCheck=frozenMain&&family==='rotatingColors'&&task.id==='COMP-3C31976D'&&
    p.n===5&&p.red===3&&P.equal(input,'1')
    ?'把每种涂法和镜像放在一起，只转动、不翻面，看看能不能完全重合。只有能旋转重合的才算同一种，不要直接把种数减半。':'';
  const text=explicit?.feedback||complementCheck||mirrorCheck||targeted[family]?.(c,v)||S.feedback(v?{...c,misconceptions:c.extension.misconceptions}:c,input,v);"""
KEY="(explicit?'authored-misconception':'condition-check')"
KEY_NEW="(explicit?'authored-misconception':complementCheck?'complement-target-check':mirrorCheck?'mirror-rotation-equivalence-check':'condition-check')"
def replace_once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def patch(source):return replace_once(replace_once(source,MATCH,NEW),KEY,KEY_NEW)
def test(old,new):
 def js(s):
  start=s.index('const CompetitionFeedback=((');stop=s.index("\nif(typeof module!=='undefined')module.exports=CompetitionFeedback;",start)
  return s[start:stop]
 harness=r'''
const vm=require('vm'),a=require('node:assert/strict');
const P={equal:(i,o)=>String(i)===String(o)},S={feedback:(c,i,v)=>'unchanged '+i+' '+v};
const ctx={ProblemState:P,SubmissionContract:S,CompetitionContentContracts:{resolve:(t,s)=>({scopeId:s,goal:{id:'target'},modelId:'mock'})}};
function load(src){return vm.runInNewContext(src+'\nCompetitionFeedback',{...ctx});}
const base=load(OLD_SOURCE),newer=load(NEW_SOURCE);
const mk=(familyId,id,math)=>({id,competition:{math,recipe:{familyId,generatorRevision:3,seed:1},extension:{},misconceptions:[]}});
const route=mk('routeProbability','COMP-7BA9FB3D',{w:3,h:3,x:2,y:2});
const rotate=mk('rotatingColors','COMP-3C31976D',{n:5,red:3});
const apply=(lib,task,input,scopeId='main')=>JSON.parse(JSON.stringify(lib.diagnose({task,input,scopeId})));
for(const [task,value,phrase,rule] of [[route,'3/5','不经过 P','complement-target-check'],[rotate,'1','只转动、不翻面','mirror-rotation-equivalence-check']]){
 const orig=apply(base,task,value), changed=apply(newer,task,value);
 a.ok(changed.text.includes(phrase));a.ok(changed.diagnosticRuleId.endsWith(rule));a.ok(!/\d/.test(changed.text));
 a.deepEqual({...changed,text:orig.text,diagnosticRuleId:orig.diagnosticRuleId},orig);
 for(const [t,i,scope] of [[task,value,'variation:other'],[{...task,id:'another'},value,'main'],[task,'different','main']])a.deepEqual(apply(base,t,i,scope),apply(newer,t,i,scope));
 for(const rev of [{seed:2},{generatorRevision:4},{familyId:'other'}]){
 const t={...task,competition:{...task.competition,recipe:{...task.competition.recipe,...rev}}};a.deepEqual(apply(base,t,value),apply(newer,t,value));}
 const t={...task,competition:{...task.competition,misconceptions:[{value:value,feedback:'already authored'}]}};
 a.deepEqual(apply(base,t,value),apply(newer,t,value));
}
'''
 for k,v in [('OLD_SOURCE',js(old)),('NEW_SOURCE',js(new))]:harness=harness.replace(k,json.dumps(v,ensure_ascii=False),1)
 subprocess.run(['node','-'],input=harness.encode(),check=True)
def build():
 rd=lambda p:subprocess.check_output(['git','show',SOURCE+':'+str(p)],cwd=ROOT)
 out={};made={}
 for entry in (*ENTRIES,'qa/index.html','qa/normal/index.html'):
  start=rd(entry).decode();cfg=config(start);touched=0
  for i,row in enumerate(cfg['math']['scripts']):
   old=unpack(row,rd)
   if b'const CompetitionFeedback=((' not in old:continue
   touched+=1
   if row['id'] not in made:
    s=old.decode();new=patch(s);test(s,new);body=new.encode()
    subprocess.run(['node','--check','-'],input=body,check=True)
    new_row=pack(body,'final-integration',out.__setitem__,kind=row['kind'],key=row.get('key'))
    assert unpack(new_row,out.__getitem__)==body
    made[row['id']]=new_row
   cfg['math']['scripts'][i]=made[row['id']]
  assert touched==1,(entry,touched)
  out[entry]=replace_config(start,cfg).encode()
 return out
if __name__=='__main__':
 out=build()
 root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
 for path,buf in out.items():
  p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(buf)
 print('PREFLIGHT_PASS',len(out), 'packet / entry changes; candidate not written to main')
