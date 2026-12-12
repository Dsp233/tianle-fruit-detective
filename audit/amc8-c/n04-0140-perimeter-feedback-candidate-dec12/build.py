from pathlib import Path
from copy import deepcopy
import json,hashlib,sys,subprocess
sys.path.insert(0,'amc8-c-repair/tools')
from g1_reading_packets import config,unpack,pack,replace_config
B=Path('/tmp/amc-c-n04-0140-feedback-candidate-dec12');O=B/'out'
pins={x['path']:x for x in json.loads((B/'pins.json').read_text())}
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for path,x in pins.items():
 b=(B/'base'/path).read_bytes();assert blob(b)==x['sha'] and len(b)==x['size']
def write(k,b):
 q=O/k;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(b)
OLD=b"||targeted[family]?.(c,v)||S.feedback(v?{...c,misconceptions:c.extension.misconceptions}:c,input,v);"
START=b"  const text=textOnlyScoreCheck||explicit?.feedback||wholePackCheck||complementCheck||mirrorCheck||addedMaterialsCheck||originalTeamTotalCheck||borderCornerCheck||duplicateUnionAreaCheck||paintedCubeCornerCheck"
GUARD="""  // This independent variant asks for a full perimeter, not one of its sides.
  const perimeterVariantCheck=v&&family==='rule-ratio-length'&&task.id==='COMP-C5D8ED6B'&&c.recipe.engine===3&&c.recipe.seed===1&&c.recipe.generatorRevision===3&&
    p.ruleVersion===1&&p.variant==='ratio-length'&&p.context==='enclosure'&&c.extension?.key==='rules-v1:ratio-perimeter:{"a":"1","b":"3","width":"16"}'&&
    scopeId==='variation:'+c.extension.key&&descriptor.goal.id==='rule-ratio-length:variation:perimeter'
    ? '条件已经改变。这里求的是围栏的完整一周，不是其中一条边。先根据宽对应的份数求长，再把两条长和两条宽合起来。' : '';
""".encode()
new_start=GUARD+START
new_fallback=OLD.replace(b'||S.feedback',b'||perimeterVariantCheck||S.feedback')
entries=[];newProgs=set()
for e in [x for x in pins if x.endswith('/index.html') or x=='index.html']:
 html=(B/'base'/e).read_text();cfg=config(html);root=deepcopy(cfg)
 hits=[]
 for i,part in enumerate(cfg['math']['scripts']):
  if not all(k in pins for k in part['parts']):continue
  buf=unpack(part,lambda k:(B/'base'/k).read_bytes())
  for k in part['parts']:assert sha((B/'base'/k).read_bytes())==Path(k).stem
  if START not in buf:continue
  assert buf.count(START)==1 and buf.count(OLD)==1
  new=buf.replace(START,new_start,1).replace(OLD,new_fallback,1)
  assert new.replace(new_fallback,OLD,1).replace(new_start,START,1)==buf
  subprocess.run(['node','--check','-'],input=new,check=True)
  newrow=pack(new,'final-integration',write,kind='js')
  assert unpack(newrow,lambda k:(O/k).read_bytes())==new
  root['math']['scripts'][i].update(newrow)
  hits.append({'index':i,'old':part,'new':newrow,'singleReversibleFallbackOnly':True})
  newProgs.add(newrow['id'])
 assert len(hits)==1,(e,hits)
 h=replace_config(html,root);assert replace_config(h,cfg)==html
 write(e,h.encode());entries.append({'entry':e,'originalSHA256':sha(html.encode()),'updatedSHA256':sha(h.encode()),'module':hits[0],'unchangedEverythingElse':True})
assert len(entries)==5 and len(newProgs)==3
files=[dict(path=str(k.relative_to(O)),size=k.stat().st_size,gitBlob=blob(k.read_bytes()),sha256=sha(k.read_bytes())) for k in sorted(O.rglob('*')) if k.is_file()]
assert len(files)==8
data=dict(base='f055cf6b0389bdd1868bedb9d6650399d5035b24',baseTree='cda6a27cb51f7a204840697829a09678645d9411',originalNegative='a3965a5085dc9ea7b0521c18a1b8684463b83c97',scope='RC72 transfer-0140 / COMP-C5D8ED6B / revision3 seed1 / independent native perimeter-from-width variation only; normal scoped fallback; author-specific diagnostics keep priority',preservation='Reversible exact source diff: evaluator/grading/answers/recipe/math/model IDs/goal IDs/scope IDs/record IDs/history/H1/H2/diagram/main unchanged, frozen variant fallback only. Does not set a cause from a numeric mistake; no disclosed answer.',entries=entries,files=files)
(B/'static.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');print(json.dumps(data,ensure_ascii=False))
