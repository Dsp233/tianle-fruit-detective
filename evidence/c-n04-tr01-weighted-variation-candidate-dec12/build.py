from pathlib import Path
from zipfile import ZipFile
from copy import deepcopy
import json,hashlib,sys,subprocess,gzip,base64
sys.path.insert(0,'amc8-c-repair/tools')
from g1_reading_packets import config,unpack,pack,replace_config
B=Path('/tmp/amc-c-n04-tr01-weighted-candidate-dec12'); O=B/'out'
R=Path('/tmp/amc-c-integrated-rebase-03-07-08')
Z=ZipFile('/tmp/amc-c-ce0-exact-restore-dec11/candidate.zip');P=Z.namelist()[0]
assert Z.comment==b'ce0e8e97199912fd96d3d7d8823a21c0b9da962e'
pin=json.loads((B/'pins.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for q,h in pin['blobs'].items():assert blob((R/'output'/q).read_bytes())==h,q
def read(k):
 for root in (R/'output',R/'formal'):
  q=root/k
  if q.is_file():return q.read_bytes()
 return Z.read(P+k)
def write(k,b):
 q=O/k;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(b)
A0=b" function presentation(task,variation){\n"
A1=b"  let promptText=variation?source.prompt:task.prompt,conditions=givenText(source,promptText);\n"
A2=b"scopeId,modelId:c.quality?.modelId||c.quality?.model||c.modelId||'structure-and-domain',goal"
A3=b"  const candidates=v?c.extension.misconceptions:c.misconceptions;\n  // In the pack model the same cost can represent incompatible quantities. A numeric response alone cannot pick a cause."
B0=""" function scopedWeightedRemovalCounts(task,variation){
  const c=task.competition,r=c?.recipe,e=c?.extension,p=e?.problemState?.math;
  return variation&&task.id==='COMP-30D489A8'&&r?.engine===3&&r.familyId==='natural-weighted'&&r.configurationId==null&&r.seed===1&&r.generatorRevision===5&&e?.key==='remove-high-to-target-v2'&&e.problemState?.goal?.id==='remove-high-to-target-v2'&&e.problemState?.normalizedModel==='population-removal'&&p?.red===1&&p.blue===3&&p.redScore===3&&p.blueScore===11&&p.target===7&&p.count===4&&p.total===36?p:null;
 }
""".encode()+A0
B1=A1+"""  const counts=scopedWeightedRemovalCounts(task,variation);
  if(counts)promptText=`变式开始前，红队有 ${counts.red} 人，蓝队有 ${counts.blue} 人。`+promptText;
""".encode()
B2=b"scopeId,modelId:scopedWeightedRemovalCounts(task,v)?'population-removal':(c.quality?.modelId||c.quality?.model||c.modelId||'structure-and-domain'),goal"
B3="""  if(v&&descriptor.modelId==='population-removal'&&descriptor.goal.id==='remove-high-to-target-v2')return {ok:false,status:'needs_revision',outcome:'needs_revision',text:'先核对离开的人会同时减少总分和总人数。用留下的人数作分母，再检查新的平均分是否超过题给上限。',scopeId,goalId:descriptor.goal.id,modelId:descriptor.modelId,diagnosticRuleId:'natural-weighted:variation:population-removal-condition-check',confidence:'suggested_check',recordAttempt:true};
""".encode()+A3
patch=list(zip([A0,A1,A2,A3],[B0,B1,B2,B3]))
entries=[k for k in pin['blobs'] if k.endswith('index.html')]; assert len(entries)==5
es=[]
for e in entries:
 html=read(e).decode(); root=config(html);cfg=deepcopy(root)
 hits=[];found=[0]*4
 for i,part in enumerate(root['math']['scripts']):
  buf=gzip.decompress(b''.join(base64.b64decode(json.loads(read(k))['gz']) for k in part['parts']))
  used=[j for j,(a,b) in enumerate(patch) if a in buf]
  if not used:continue
  assert sha(buf)==part['id'] and all(sha(read(k))==Path(k).stem for k in part['parts'])
  new=buf
  for j in used:
   a,b=patch[j];assert new.count(a)==1
   new=new.replace(a,b,1);found[j]+=1
  back=new
  for j in reversed(used):
   a,b=patch[j];assert back.count(b)==1
   back=back.replace(b,a,1)
  assert back==buf
  subprocess.run(['node','--check','-'],input=new,check=True)
  newrow=pack(new,'final-integration',write,kind='js')
  assert unpack(newrow,lambda k:(O/k).read_bytes())==new
  cfg['math']['scripts'][i].update(newrow)
  hits.append(dict(index=i,oldPayload=part['id'],newPayload=newrow['id'],oldParts=part['parts'],newParts=newrow['parts'],allowlistedAnchors=used,reverseExact=True))
 assert found==[1,1,1,1],(e,found)
 assert len(hits)==1
 h=replace_config(html,cfg);assert replace_config(h,root)==html
 write(e,h.encode()); es.append(dict(entry=e,entrySHA256=sha(h.encode()),originalEntry=sha(html.encode()),modules=hits,reversedEntry=True))
files=[dict(path=str(k.relative_to(O)),n=k.stat().st_size,sha=blob(k.read_bytes()),fileSHA256=sha(k.read_bytes())) for k in sorted(O.rglob('*')) if k.is_file()]
assert all(z['path'].endswith('index.html') or z['path'].startswith('assets/final-integration/') for z in files)
d=dict(base=pin['base'],baseTree=pin['tree'],source='475ab78c4c3f5328d456127c6a5b855fb41cccd5',
       scope='RC72 transfer-0034 natural-weighted COMP-30D489A8 rev5 seed1 independent remove-high-to-target-v2',
       immutable='Same generator, complete math, task and contentVersion, variation key, scope/goal, signature, native score2 and old score-validation. QA normalization, historic exact-instance separate, other seeds/recipes, main and hints preserved.',
       updated='Question presentation publishes only two existing counts in question text/narration. Model identity follows existing authored normalization only for this exact math/task/scope. Wrong answer gets suggested_check explicitly for the new denominator and total; no causation claim or answer leakage.',
       anchors=[[a.decode(),b.decode()] for a,b in patch],entries=es,files=files,wholeDelta=0)
(B/'static.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'files':files,'qa':next(z for z in es if z['entry']=='qa/index.html')},ensure_ascii=False))
