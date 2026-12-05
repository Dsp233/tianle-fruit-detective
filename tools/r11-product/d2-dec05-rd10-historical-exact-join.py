"""RD10: exact source identity and historical evidence join. Never regrade learner data."""
import json,hashlib,gzip,base64,re,subprocess
from pathlib import Path
P=Path('tools/r11-product'); R=Path('/tmp/d-product'); O=Path('r11-probe-output');O.mkdir(exist_ok=True)
formal='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'
assert subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip()==formal
manifest=json.loads(re.search(r'<script id="learning-delivery" type="application/json">([\s\S]*?)</script>',(R/'index.html').read_text())[1])
p=manifest['reading']['data'][0]
raw=gzip.decompress(b''.join(base64.b64decode(json.loads((R/f).read_text())['gz']) for f in p['parts']))
assert len(raw)==p['bytes'] and hashlib.sha256(raw).hexdigest()==p['id']=='5b5b1a5865e6f344b0a41439c7d88b2fde457c09d9682d7fd3896630912e1077'
d=json.loads(raw)
idx={}
for m in d['materials']:
 for q in m.get('questions',[]):
  if re.fullmatch(r'R2-S\d{2}-(?:[123]|X)',q['id']):
   assert q['id'] not in idx
   idx[q['id']]=(m,q)
assert len(idx)==336
def load(f):return json.loads((P/f).read_text())
groups=[('w1','d2-dec05-rd10-w1-60-evidence-association.json'),('nov30','d2-dec05-rd10-nov30-60-evidence-association.json')]
priorW=load('d2-dec05-course-blind120-identity-join.json')
priorN=load('d2-reading-course-independent-delta-20261130.json')
prior={'w1':{v['id'] for v in priorW['rows']},'nov30':{v['id'] for v in priorN['rows']}}
allrows=[]
for group,f in groups:
 s=load(f); assert s['formal']==formal
 assert {v['id'] for v in s['rows']}==prior[group] and len(s['rows'])==60
 for v in s['rows']:
  m,q=idx[v['id']];a=v['answer'];key=q['answer']
  if q['type']=='route':
   answer=[q['options'].index(k) for k in a.split('-')]
   match=answer in q['route']['acceptedRoutes']
  elif q['type']=='sequence':match=a in key
  else:match=a==key
  offset=m['text'].find(v['anchor'])
  allrows.append({'group':group,'id':q['id'],'material':m['id'],'type':q['type'],'key':key,'reviewResponse':a,'answerMatch':match,'anchor':v['anchor'],'anchorOffset':offset,'anchorExact':offset>=0,'reasonPresent':bool(v.get('distractorReview')),'reviewFile':f,'questionSha256':hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()})
# Associate all prior review IDs without claiming identical quality.
names=['d2-dec05-course-blind60-frozen-review.json','d2-dec05-rd10-remaining20-freeze.json','d2-dec05-rd10-remaining20b-freeze.json','d2-dec05-rd10-remaining35c-freeze.json','d2-dec05-rd10-remaining40d-freeze.json','d2-dec05-rd10-remaining40e-freeze.json','d2-dec05-blind-replacement-freeze.json']
coverage={}
for group,f in groups+[(f,f) for f in names]:
 s=load(f);rs=s.get('rows') or [s['row']]
 for v in rs:
  assert v['id'] in idx and v['id'] not in coverage,(f,v['id'])
  coverage[v['id']]=f
assert set(coverage)==set(idx)
result={'formal':formal,'sourcePacketSHA256':p['id'],'rows':allrows,'historicalRows':len(allrows),'answerMatches':sum(v['answerMatch'] for v in allrows),'exactAnchors':sum(v['anchorExact'] for v in allrows),'distractorReasonPresent':sum(v['reasonPresent'] for v in allrows),'uniqueCoverage':len(coverage),'coverage':coverage,'knownIssues':['#185 R2-S46-X','R2-S68-1 prior exposure concern'],'limits':'Literal anchor presence, response-key agreement and traceable existing per-question distractor review; not proof every reason sufficient, not new isolated review or learner behavior. Existing blind requirements retained.'}
(O/'rd10-historical-exact-join.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print({k:v for k,v in result.items() if k not in ('rows','coverage')})
