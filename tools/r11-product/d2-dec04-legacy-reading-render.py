"""C01 exact historical denominator: actual renderer, 252 materials/840 questions only.
Authored navigation stimuli in isolated browser contexts, never independent or grades evidence.
"""
import json,os,hashlib,time,traceback,re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc';PUB='https://dsp233.github.io/tianle-fruit-detective/'
ENGINE=os.environ['D_ENGINE'];SHARD=int(os.environ['D_SHARD'])
x={'formal':FORMAL,'engine':ENGINE,'shard':SHARD,'rows':[],'errors':[]}
def save(): (OUT/'d2-legacy-reading-render.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def ident(p):
 r={};receipt=p.request.get(PUB+'amc8-g1-release.json?d2='+str(time.time_ns()));assert receipt.ok and receipt.json()['sourceSha']==FORMAL
 for k in ['index.html','amc8/index.html','source/index.html','qa/index.html']:
  z=p.request.get(PUB+k+'?d2='+str(time.time_ns()));h=hashlib.sha256(z.body()).hexdigest();assert z.ok and h==hashlib.sha256((ROOT/k).read_bytes()).hexdigest();r[k]=h
 return {'sourceSha':FORMAL,**r}
def ready(p):p.wait_for_function("window.__AMC8_ReadingRuntime&&window.__AMC8_ReadingRuntime.engine().status().status==='ready'",timeout=60000)
def click(p,act,idx=None):
 q=p.locator('#app [data-action="'+act+'"]'+('[data-index="'+str(idx)+'"]' if idx is not None else '')+':visible')
 assert q.count()==1,(act,idx,q.count())
 q.first.click();ready(p)
def clean(q):
 return q.evaluate("e=>{let c=e.cloneNode(true);c.querySelectorAll('.rd-pinyin,[hidden]').forEach(x=>x.remove());return c.textContent.trim()}")
def norm(s):return re.sub(r'\s+','',s)
def current(p):return p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return c&&{material:c.material.id,question:c.question.id,session:c.session.id,course:c.material.courseId}}")
def rendered(p,m):
 r={'day':m['day'],'materialId':m['id'],'questions':[]};x['rows'].append(r);save()
 # Existing runtime's official material-render API: archived R1 not offered as new active study.
 p.evaluate("id=>window.__AMC8_ReadingRuntime.openMaterials([id],{purpose:'practice'})",m['id']);ready(p)
 assert current(p)['material']==m['id'];assert current(p)['course']=='R1-LEGACY'
 r['sessionId']=current(p)['session']
 if p.locator('#app [data-action=rdPanelAll]:visible').count():click(p,'rdPanelAll')
 # If the current all-panels control was already in all-view, collect individual rendered panels.
 panels=p.locator('#app .rd-comic-grid .rd-story-text:visible')
 if panels.count()==len(m['panels']):
  actual=[clean(v) for v in panels.all()]
 else:
  actual=[]
  for i in range(len(m['panels'])):
   assert panels.count()==1
   actual.append(clean(panels.first))
   if i<len(m['panels'])-1:click(p,'rdPanelNext')
 r['visiblePanels']=actual;r['panelCount']=len(actual);r['expectedPanels']=[q['text'] for q in m['panels']]
 assert list(map(norm,actual))==list(map(norm,r['expectedPanels'])),(m['id'],actual,r['expectedPanels'])
 r['materialRendered']=True
 if m['kind']=='story':p.screenshot(path=str(OUT/(m['id']+'-story.png')),full_page=True)
 click(p,'rdReadDone')
 for i,q in enumerate(m['questions']):
  cur=current(p);assert cur and cur['question']==q['id'] and cur['material']==m['id'],(cur,q['id'])
  z={'id':q['id'],'type':q['type'],'prompt':clean(p.locator('#app .rd-question h2:visible').first),'options':[]}
  opts=p.locator('#app .rd-question [data-action=rdPick]:visible')
  for a in opts.all():z['options'].append({'index':int(a.get_attribute('data-index')),'text':clean(a)})
  r['questions'].append(z);save()
  assert norm(z['prompt'])==norm(q['prompt']),(q['id'],z['prompt'],q['prompt'])
  assert [(v['index'],norm(v['text'])) for v in sorted(z['options'],key=lambda v:v['index'])]==[(j,norm(v)) for j,v in enumerate(q['options'])],(q['id'],z['options'],q['options'])
  z['renderExact']=True
  if m['kind']=='story' and i==0:p.screenshot(path=str(OUT/(m['id']+'-q1.png')),full_page=True)
  # Only transition to the next required rendered question, no math/reading grade claim.
  for j in q['answer'] if isinstance(q['answer'],list) else [q['answer']]:click(p,'rdPick',j)
  click(p,'rdSubmit')
  z['navigationOnly']=True
  if p.locator('#app [data-action=rdNext]:visible').count():click(p,'rdNext')
  elif i<len(m['questions'])-1:raise AssertionError('Missing native next control')
  save()
 r['complete']=True;save()
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  # Isolated synthetic context per shard. No actual learner archive modification.
  ctx=b.new_context(viewport={'width':1024,'height':768});p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append({'pageerror':str(e)}))
  x['identityBefore']=ident(p);p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');ready(p)
  bank=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().data.materials.filter(m=>m.courseId==='R1-LEGACY')");assert len(bank)==252 and sum(len(m['questions']) for m in bank)==840
  x['courseHash']=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().data.contentHash");x['originalDenominator']={'materials':len(bank),'questions':sum(len(m['questions']) for m in bank),'days':len(set(m['day'] for m in bank))}
  days=list(range(1,85))[SHARD::12];x['days']=days
  for m in [m for m in bank if m['day'] in days]:
   try:rendered(p,m)
   except Exception:
    x['errors'].append({'material':m['id'],'error':traceback.format_exc()})
    try:p.screenshot(path=str(OUT/(m['id']+'-error.png')),full_page=True)
    except:pass
    save()
  x['report']=p.evaluate("()=>{let r=window.__AMC8_ReadingRuntime.report();return {currentFirst:r.first,historical:r.historical}}")
  x['identityAfter']=ident(p);assert x['identityBefore']==x['identityAfter'];ctx.storage_state(path=str(OUT/'synthetic-render-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append({'fatal':traceback.format_exc()})
finally:save()
