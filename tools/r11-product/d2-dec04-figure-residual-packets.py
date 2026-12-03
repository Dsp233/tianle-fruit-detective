"""Collect only unreviewed original-paper child crop pixels and exact current effective statement.
No new source access or production changes, no grading."""
import json,sys,hashlib,subprocess,shutil
from pathlib import Path
ROOT=Path('/tmp/d-product');OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==FORMAL
sys.path.insert(0,str(ROOT/'tools'))
from g1_reading_packets import config,unpack
c=config((ROOT/'index.html').read_text())
def data(key):
 d=next(v for v in c['math']['data'] if v.get('key')==key);return json.loads(unpack(d,lambda n:(ROOT/n).read_bytes()))
a=data('__AMC8_CHILD_FORMS')['problems'];b=data('__AMC8_EXAM_MAPPING')['problems'];m=data('__AMC8_SOURCE_FIGURES')
todo=json.loads(Path('tools/r11-product/d2-dec04-figure-residual-input.json').read_text())
rows=[]
for r in todo:
 id=r['examId'];p=a[id];base=b[id].get('presentation',{});st=r['stage']
 if st=='original':
  t={**base,**p};fs=p.get('givenFigures',[])
 else:t=p['tasks'][st];fs=t.get('givenFigures',[])
 f=next(f for f in fs if f['sha256']==r['sha256'])
 src=ROOT/m[f['sha256']];assert m[f['sha256']]==r['assetPath'] and hashlib.sha256(src.read_bytes()).hexdigest()==r['sha256']
 name=r['sha256']+src.suffix
 if not (OUT/name).exists():shutil.copyfile(src,OUT/name)
 rows.append({**r,'file':name,'prompt':t.get('prompt') or base.get('prompt'),'givenText':t.get('givenText'),'givenTable':t.get('givenTable'),'options':t.get('options'),'paper':f.get('sourcePaper'),'paperSha256':f.get('paperSha256'),'page':f.get('page')})
(OUT/'d2-figure-residual-packets.json').write_text(json.dumps({'formal':FORMAL,'rows':rows,'uniqueImages':len(set(r['sha256'] for r in rows))},ensure_ascii=False,indent=2))
print(len(rows),len(set(r['sha256'] for r in rows)))
