"""Exact residual V12-MATH-15: source-paper receipt and frozen asset join, not pedagogical review."""
import json,sys,hashlib,subprocess
from pathlib import Path
ROOT=Path(sys.argv[1]).resolve();OUT=Path(sys.argv[2])
sys.path.insert(0,str(ROOT/'tools'))
from g1_reading_packets import config,unpack
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==FORMAL
c=config((ROOT/'index.html').read_text())
def data(key):
 d=next(v for v in c['math']['data'] if v.get('key')==key)
 return json.loads(unpack(d,lambda n:(ROOT/n).read_bytes()))
a=data('__AMC8_CHILD_FORMS')['problems'];b=data('__AMC8_EXAM_MAPPING')['problems'];m=data('__AMC8_SOURCE_FIGURES')
rows=[]
def record(id,stage,kind,f,paperReceipt=None):
 h=f['sha256'];path=m.get(h);local=ROOT/path if path else None
 sha=hashlib.sha256(local.read_bytes()).hexdigest() if local and local.is_file() else None
 paper=f.get('paperSha256');canonical=(paperReceipt or {}).get('canonicalEvidence',[])
 rows.append(dict(examId=id,stage=stage,kind=kind,figure=f,assetPath=path,assetSha=sha,assetExact=sha==h,sourceReceipt=paperReceipt,paperJoin=paper in [e.get('paperSha256') for e in canonical] if paper else None))
for id,p in a.items():
 if id not in b:raise AssertionError(id)
 for stage,fs in [('original',p.get('givenFigures',[])), *((k,t.get('givenFigures',[])) for k,t in p.get('tasks',{}).items())]:
  for f in fs:record(id,stage,'child-form',f,p.get('sourceReceipt'))
for id,p in b.items():
 for f in p.get('presentation',{}).get('givenFigures',[]):record(id,'original','base-mapping',f,a[id].get('sourceReceipt'))
r={'formal':FORMAL,'rows':rows,'summary':{'childFormReferences':sum(x['kind']=='child-form' for x in rows),'baseReferences':sum(x['kind']=='base-mapping' for x in rows),'assetExact':sum(x['assetExact'] for x in rows),'uniqueAssets':len(set(x['assetSha'] for x in rows)),'paperJoinTrue':sum(x['paperJoin'] is True for x in rows),'paperJoinMissing':sum(x['paperJoin'] is None for x in rows),'paperJoinMismatch':sum(x['paperJoin'] is False for x in rows)},'scope':'Exact child form to frozen release packet file bytes and explicit canonical paper hash join (where given); not full visual semantic, source PDF reread, or actual ready UI evidence. Legacy imported images do not have crop metadata; no fabricated paper identities.'}
OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(r['summary'])
