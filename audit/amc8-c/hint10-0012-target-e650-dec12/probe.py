from pathlib import Path
from playwright.sync_api import sync_playwright
import datetime,hashlib,sys,json,urllib.parse,os,re
R=Path('/tmp/amc-c-0054-public-dec11')
from zipfile import ZipFile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import PurePosixPath
from threading import Thread
A=Path('/tmp/amc-c-integrated-rebase-03-07-08')
pin=json.loads((R/'verified-formal.json').read_text())
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for k,h in pin['blobs'].items():assert blob((A/'output'/k).read_bytes())==h
D=Path('/tmp/amc-r11-efc-to-f055-official-anchors-dec12')
pins348=json.loads((D/'expected.json').read_text())
currentFiles={r['path']:r['sha'] for r in pins348}
assert all(blob((D/k).read_bytes())==h for k,h in currentFiles.items())
def ground(k):
 if k in currentFiles:return (D/k).read_bytes()

 for p in (A/'output'/k,A/'formal'/k,A/'minimal-static'/k):
  if p.is_file():
   b=p.read_bytes()
   if re.fullmatch(r'[a-f0-9]{64}',p.stem):assert hashlib.sha256(b).hexdigest()==p.stem
   return b
 raise KeyError(k)
C=Path('/tmp/amc-c-hint10-0012-target-e650-dec12')
cv=json.loads((C/'static.json').read_text());paths={x['path']:x for x in cv['files']}
assert all(blob((C/'out'/k).read_bytes())==x['gitBlob'] for k,x in paths.items())
Q=next(x for x in cv['entries'] if x['entry']=='qa/index.html')
def raw(k):
 if k in paths:return (C/'out'/k).read_bytes()
 return ground(k)
class Site(SimpleHTTPRequestHandler):
 def do_GET(self):
  k=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).lstrip('/')
  if not k or k.endswith('/'):k+='index.html'
  if '..' in PurePosixPath(k).parts:return self.send_error(404)
  try:b=raw(k)
  except KeyError:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type',self.guess_type(k));self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def log_message(self,*a):pass
web=ThreadingHTTPServer(('127.0.0.1',0),Site)
Thread(target=web.serve_forever,daemon=True).start()
root=f'http://127.0.0.1:{web.server_port}/'
engine=sys.argv[1];qid='COMP-8EB0A25B';sha=lambda b:hashlib.sha256(b).hexdigest()
kind=dict(familyId='balanceCancel',configuration='balanceCancel',seed=1,generatorRevision=3)
url=root+'qa/?'+urllib.parse.urlencode(kind)
d=dict(test='HINT10 original routes-0012 target',engine=engine,base=cv['base'],baseTree=cv['baseTree'],originalNegative=cv['sourceNegative'],originalExtraBoxes=cv['retainedExtraBoxes'],scope='family-quantities/target only; real prerequisites, only two terminal hints, no lower node hints, serious historical or main writes, or answer submission',errors=[],prerequisites=[],started=datetime.datetime.now(datetime.timezone.utc).isoformat())
def save():(C/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 f={'chromium':'/tmp/amc8-r153-shared-runtime-53a15d6c-dec12/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opts=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opts.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 b=getattr(w,engine).launch(timeout=45000,**opts);d['version']=b.version
 ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=ctx.new_page();g.set_default_timeout(16500)
 try:
  obs={}
  g.on('response',lambda x:obs.update({x.url:x}) if x.ok else d['errors'].append([x.status,x.url]))
  g.on('pageerror',lambda e:d['errors'].append(str(e)))
  a=g.goto(url,wait_until='domcontentloaded',timeout=62000)
  assert a.ok and blob(a.body())==paths['qa/index.html']['gitBlob'] and sha(a.body())==Q['entrySHA256']
  d['actualQASha256']=sha(a.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 balanceCancel · balanceCancel · seed 1 · 生成版本 3 · COMP-8EB0A25B')&&Boolean(document.querySelector('main button[data-action=reasoningOpen]'))""",timeout=65000,polling=200)
  part=Q['module']['new']['parts'][0];z=next((r for k,r in obs.items() if k.endswith(part)),None)
  assert z and sha(z.body())==Path(part).stem and blob(z.body())==paths[part]['gitBlob']
  d['actualReasoningAssetSha256']=sha(z.body())
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['stem']=g.locator('main article h2').inner_text()
  assert all(s in d['stem'] for s in ('4 个相同盒子','2 克砝码','3 个同样的盒子','14 克砝码','每个盒子重多少克')),d['stem']
  g.locator('button[data-action=reasoningOpen]').press('Enter')
  s=g.locator('.reasoning-panel');s.locator('[data-action=reasoningRoute][data-code=family-quantities]').press('Enter')
  def state():
   return g.evaluate("""()=>{const t=playerTask(),p=document.querySelector('.reasoning-panel'),r=draft.work.reasoning;return {id:t.id,recipe:t.competition.recipe,math:t.competition.math,stage:p?.dataset.reasoningStage,route:r?.routeId??null,input:p?.querySelector('input[data-competition-input=reasoning]')?.value??null,completed:Object.fromEntries(Object.entries(r?.completed||{}).map(([k,v])=>[k,{input:v.input,providedBy:v.providedBy}])),finalAttempts:saved.competition.attempts.filter(a=>a.signature===t.competition.signature).length,text:p?.innerText}}""")
  g.wait_for_function("""()=>document.querySelector('.reasoning-panel')?.dataset.reasoningStage==='decision-1'""",timeout=16000)
  d['beforeDecision']=state()
  assert d['beforeDecision']['id']==qid and d['beforeDecision']['route']=='family-quantities' and d['beforeDecision']['finalAttempts']==0
  p=s.locator('[data-action=reasoningChoice]').filter(has_text='两边同时移去相同盒子')
  p.press('Enter')
  go=s.get_by_role('button',name='确认这一步',exact=True)
  if s.get_attribute('data-reasoning-stage')=='decision-1':go.press('Enter')
  g.wait_for_function("""()=>document.querySelector('.reasoning-panel')?.dataset.reasoningStage==='extra-boxes'""",timeout=16000)
  d['beforeExtraBoxes']=state();assert cv['expectedH2'] not in d['beforeExtraBoxes']['text']
  f=s.locator('[data-competition-input=reasoning]');assert f.input_value()==''
  f.fill('1');assert f.input_value()=='1';go.press('Enter')
  g.wait_for_function("""()=>document.querySelector('.reasoning-panel')?.dataset.reasoningStage==='target'""",timeout=16000)
  d['targetBefore']=state();save()
  assert d['targetBefore']['route']=='family-quantities' and d['targetBefore']['input']=='' and d['targetBefore']['finalAttempts']==0 and cv['expectedH2'] not in d['targetBefore']['text']
  assert set(d['targetBefore']['completed'])=={'decision-1','extra-boxes'} and d['targetBefore']['completed']['decision-1']=={'input':'两边同时移去相同盒子','providedBy':'student'} and d['targetBefore']['completed']['extra-boxes']=={'input':'1','providedBy':'student'},d['targetBefore']
  fpx=s.locator('figure')
  d['figureBefore']=[x.aria_snapshot() for x in fpx.all() if x.is_visible()]
  for i in (1,2):
   s.get_by_role('button',name='给当前步骤一点提示').press('Enter')
   x=d['H'+str(i)]=state()
   assert x['input']=='' and x['completed']==d['targetBefore']['completed'] and x['stage']=='target' and x['finalAttempts']==0
   d['actualH'+str(i)]=s.locator('.reasoning-hint').inner_text().strip()
   assert d['actualH'+str(i)]==cv['expectedH'+str(i)],x
  d['figureAfter']=[x.aria_snapshot() for x in fpx.all() if x.is_visible()]
  assert d['figureAfter']==d['figureBefore']
  assert not re.search(r'12|十二|较重.*14|14[-−－]2',d['actualH2'])
  assert cv['expectedH2'] not in d['H1']['text']
  d['verdict']='EXACT_TARGET_H2_ADDS_WEIGHT_SUBTRACTION_AND_UNIQUE_BOX_RELATION_WITHOUT_ANSWER_OR_SCORE_CHANGE'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-3700)")
  except Exception:pass
 finally:
  d['ended']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();ctx.close();b.close()
print(json.dumps({k:d[k] for k in ('engine','version','verdict','stem','actualH1','actualH2','error','lastVisible') if k in d},ensure_ascii=False),flush=True)
assert 'verdict' in d
