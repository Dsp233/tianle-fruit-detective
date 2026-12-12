from pathlib import Path
from copy import deepcopy
import hashlib,json,sys,subprocess
sys.path.insert(0,'amc8-c-repair/tools')
from g1_reading_packets import config,unpack,pack,replace_config
D=Path('/tmp/amc-c-hint10-0012-target-e650-dec12');O=D/'out'
A=Path('/tmp/amc-r11-efc-to-f055-official-anchors-dec12')
B=Path('/tmp/amc-c-n04-0140-feedback-candidate-dec12/base')
pins={x['path']:x for x in json.loads((D/'pins.json').read_text())}
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def read(k):
 p=next(p for p in (A/k,B/k) if p.is_file());data=p.read_bytes()
 assert blob(data)==pins[k]['sha'] and len(data)==pins[k]['size'],k
 return data
def write(k,b):
 p=O/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
hint='移去同样多的盒子后，只多出一个盒子。比较两边留下的砝码：用较重的一边减去较轻的一边，这个重量差正好等于剩下一个盒子的重量。'
assert all(x not in hint for x in ('12','十二','14','十四','14-2','14−2'))
old='   "balanceCancel":{"family-quantities":{"extra-boxes":"从两边各移走与盒子较少的一边同样多的盒子。只看盒子较多的一边还留下几个；砝码的克数不是盒子个数。"}},'
add=',...(base.configurationId===\'default\'&&c.recipe?.familyId===id&&c.recipe.configurationId==null&&c.recipe.engine===3&&c.recipe.seed===1&&c.recipe.generatorRevision===3&&m.a===3&&m.b===2&&m.x===12?{target:'+json.dumps(hint,ensure_ascii=False)+'}:{})'
assert old.endswith('}},')
new=old[:-3]+add+old[-3:]
entries=[];newPrograms=set()
for e in [x for x in pins if x=='index.html' or x.endswith('/index.html')]:
 html=read(e).decode();orig=config(html);root=deepcopy(orig);hits=[]
 for i,part in enumerate(orig['math']['scripts']):
  if not all(k in pins for k in part['parts']):continue
  buf=unpack(part,read)
  assert all(sha(read(k))==Path(k).stem for k in part['parts'])
  if old.encode() not in buf:continue
  assert buf.count(old.encode())==1
  assert b"if(next&&n.hints[1]===" in buf and b'n.hints=[n.hints[0],next,...n.hints.slice(2)]' in buf
  updated=buf.replace(old.encode(),new.encode(),1)
  assert updated.replace(add.encode(),b'',1)==buf
  subprocess.run(['node','--check','-'],input=updated,check=True)
  g=pack(updated,'final-integration',write,kind='js')
  assert unpack(g,lambda k:(O/k).read_bytes())==updated
  root['math']['scripts'][i].update(g)
  hits.append({'index':i,'old':part,'new':g,'originalExtraBoxesExact':True,'reversibleOriginalJS':True})
  newPrograms.add(g['id'])
 assert len(hits)==1,(e,hits)
 h=replace_config(html,root);assert replace_config(h,orig)==html
 write(e,h.encode());entries.append({'entry':e,'gitBaseBlob':pins[e]['sha'],'entrySHA256':sha(h.encode()),'unchangedOuter':True,'module':hits[0]})
assert len(entries)==5 and len(newPrograms)==3
files=[dict(path=str(p.relative_to(O)),size=p.stat().st_size,gitBlob=blob(p.read_bytes()),sha256=sha(p.read_bytes())) for p in sorted(O.rglob('*')) if p.is_file()]
assert len(files)==8
doc=dict(base='e6509aa908950e0bed6c0a454b546d08f4551120',baseTree='be361b64ab7073f4406add0cce46462d179adb3d',sourceNegative='4e601aa89402ab62885c143aae9af1dcf61ea127',retainedExtraBoxes='f0f4b79d7fde5e91f5c9f8530e24d4282ae61cdb',case='HINT10 original routes-0012 COMP-8EB0A25B seed1/rev3 default family-quantities/target only',expectedH1='留下的重量差对应单盒重量，是多少？ 想想题干中哪条条件能帮助你。',expectedH2=hint,inserted=add,entries=entries,files=files,wholeDelta=0)
(D/'static.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
