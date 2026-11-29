"""Exact existing D2 source/identity contract association; no new grading, no global inventory scan."""
import csv,collections,hashlib,io,json,os,sys,zipfile
from pathlib import Path
ROOT=Path('/tmp/d-product');OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'))
from g1_reading_packets import config,unpack
cfg=config((ROOT/'index.html').read_text())
def get(key):
 row=next(r for r in cfg['math']['data']+cfg['math'].get('optionalData',[])+cfg['reading']['data'] if r.get('key')==key)
 return json.loads(unpack(row,lambda n:(ROOT/n).read_bytes())),row['id']
def short(x):
 return {k:len(v) if isinstance(v,(dict,list)) else v for k,v in x.items()} if isinstance(x,dict) else type(x).__name__
def keyed(x,k):
 return x if isinstance(x,dict) else {a[k]:a for a in x}
def exact(a,b):
 return hashlib.sha256(json.dumps(a,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()==hashlib.sha256(json.dumps(b,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
mapping,mid=get('__AMC8_EXAM_MAPPING');forms,fid=get('__AMC8_CHILD_FORMS');read,rid=get('__AMC8_READING_DATA');joint,jid=get('__AMC8_JOINT');fig,figid=get('__AMC8_SOURCE_FIGURES')
out={'formal':'4f963c0a68472a074b9d9df67fb168b1bcba48a4','packetHashes':{'mapping':mid,'forms':fid,'reading':rid,'joint':jid,'figures':figid},'shape':{'mapping':short(mapping),'forms':short(forms),'reading':short(read),'joint':short(joint)},'samples':{}}
for label,obj in [('mapping',mapping),('forms',forms),('reading',read),('joint',joint)]:
 if isinstance(obj,dict):
  out['samples'][label]={k:next(iter(v.values())) if isinstance(v,dict) and v and len(v)>10 else v[0] if isinstance(v,list) and v else v for k,v in obj.items() if isinstance(v,(dict,list))}
# Compare precisely the fixed original 650 source IDs and old task IDs, no re-solving.
outer=zipfile.ZipFile(next(Path('/tmp/d-source').rglob('RC79_A9_R12_NATIVE2_candidate.zip')))
def old(k,idfield):
 a={}
 for n in outer.namelist():
  if n.startswith('source/content/'+k+'/') and n.endswith('.json'):
   q=json.loads(outer.read(n));i=q.get(idfield)
   if i:a[i]=q
 return a
oldp=old('exam_problems','examId');oldt=old('training_tasks','taskId')
oldc=json.loads(outer.read('docs/rtm1/child_form_disposition_650.json'))
out['old']={'problems':len(oldp),'tasks':len(oldt),'forms':oldc['counts']}
p=keyed(mapping.get('problems',{}),'examId');t=keyed(mapping.get('tasks',{}),'taskId')
out['identity']={'problems':len(p),'tasks':len(t),'oldMissingProblems':sorted(set(oldp)-set(p)),'newProblems':sorted(set(p)-set(oldp)),'oldMissingTasks':sorted(set(oldt)-set(t)),'newTasks':sorted(set(t)-set(oldt)),'years':sorted({x.get('year') for x in p.values() if isinstance(x,dict) and x.get('year') is not None})}
# The projection may contain fewer fields than authored source. Record actual present fields and exact ID references.
out['mappingStatus']=dict(collections.Counter(str(v.get('status',{}).get('runtimeStatus')) for v in p.values()))
out['taskRoles']=dict(collections.Counter(str(v.get('role')) for v in t.values()))
out['changedTaskFields']={}
for k in ('prompt','mathFacts','role','originProblemGroupId','structureClusterId','requiredKnowledge','answerContract'):
 changed=[i for i in set(oldt)&set(t) if k in t[i] and not exact(oldt[i].get(k),t[i].get(k))]
 out['changedTaskFields'][k]={'compared':sum(k in t[i] for i in set(oldt)&set(t)),'changedCount':len(changed),'changedIds':sorted(changed)}
out['currentChildForms']=forms.get('counts',{}) if isinstance(forms,dict) else {}
out['restrictedRows']=[]
for k in ('rows','reviews','problems','forms'):
 if isinstance(forms,dict) and isinstance(forms.get(k),(dict,list)):
  rr=keyed(forms[k],'examId')
  out['formKeys']={'field':k,'count':len(rr),'example':next(iter(rr.values()),{})}
  out['restrictedRows']=[{'id':i,'status':v.get('status'),'reason':v.get('restrictionReason') or v.get('reason') or v.get('reasonCode')} for i,v in rr.items() if isinstance(v,dict) and ('RESTRICTED' in str(v.get('status','')) or 'RESTRICTED' in str(v.get('childFormStatus','')))]
  if out['restrictedRows']:break
# Exact packet hashes for three public entry files, bound to formal release; no extra browser replay.
out['entrySha256']={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ('index.html','amc8/index.html','source/index.html')}
(OUT/'d2-mapping-delta.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in out.items() if k not in ('samples','restrictedRows','changedTaskFields')},ensure_ascii=False))
