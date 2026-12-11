from pathlib import Path
from playwright.sync_api import sync_playwright
import datetime,hashlib,sys,json,urllib.parse,os,re
R=Path('/tmp/amc-c-0054-public-dec11')
from zipfile import ZipFile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import PurePosixPath
from threading import Thread
A=Path('/tmp/amc-c-integrated-rebase-03-07-08')
Z=ZipFile('/tmp/amc-c-ce0-exact-restore-dec11/candidate.zip')
P=Z.namelist()[0]
assert Z.comment.decode()=='ce0e8e97199912fd96d3d7d8823a21c0b9da962e'
pin=json.loads((R/'verified-formal.json').read_text())
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for k,h in pin['blobs'].items():assert blob((A/'output'/k).read_bytes())==h
def raw(k):
 for p in (A/'output'/k,A/'formal'/k):
  if p.is_file():return p.read_bytes()
 return Z.read(P+k)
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

expected='efc1a47bd5c0f91a04b776162b3ef10e954c5f2e'
qaHash='97e5b3ba44f4a6fe552afa76bab8d59e4ede2bb98da2abee8b338987605339cf'
module='b14bf35f14da71778999c665dec280dc87925a65de776ff0ed4098ede84510d4'
sha=lambda b:hashlib.sha256(b).hexdigest()
R=Path('/tmp/amc-c-n04-fb03-transfer0100-dec11')
engine=sys.argv[1]
query=root+'qa/?'+urllib.parse.urlencode(dict(familyId='shadowSimilarity',configuration='shadowSimilarity',seed=1,generatorRevision=3))
d=dict(engine=engine,formal=expected,formalTree=pin['tree'],case='RC72 N04 FB03 transfer-0100, historical issues-0012 / V3-P3-002 shadowSimilarity mislabelled height',
  sourceRow='transfer:0100:teaching_review',rowSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',
  boundary='actual native UI through exact formal #346 Git bytes via loopback, not public WAN, no submission, no cold-transfer or entire acceptance',
  started=datetime.datetime.now(datetime.timezone.utc).isoformat(),errors=[])
def save():(R/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def scene(panel):
  e=panel.locator('figure.competition-scene[data-scene-kind=scene-shadows]')
  e.wait_for(state='visible',timeout=12000)
  s=e.locator('svg')
  s.scroll_into_view_if_needed()
  art=s.evaluate("""svg=>({svg:svg.outerHTML,labels:[...svg.querySelectorAll('text')].map(t=>[t.textContent,t.getAttribute('x'),t.getAttribute('y')]),paths:[...svg.querySelectorAll('path')].map(t=>t.getAttribute('d')),desc:[...svg.querySelectorAll('title,desc')].map(t=>t.textContent),name:svg.getAttribute('aria-label')})""")
  art['caption']=e.locator('figcaption').inner_text() if e.locator('figcaption').count() else ''
  art['ax']=e.aria_snapshot()
  art['svgHash']=sha(art['svg'].encode())
  art['vectorLabelColours']=s.locator('text').evaluate_all("""ts=>ts.map(t=>getComputedStyle(t).fill)""")
  assert len(art['labels'])==4 and art['paths'] and ('img' in art['ax'] or '图' in art['caption']),art
  return art
with sync_playwright() as w:
 f={'chromium':'v341-e2e/Editorial_Chromium_Runtime/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opts=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opts.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 try:
  b=getattr(w,engine).launch(timeout=45000,**opts);d['version']=b.version
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=ctx.new_page();g.set_default_timeout(16500)
  obs={}
  g.on('response',lambda x:obs.update({x.url:x}) if x.ok else d['errors'].append([x.status,x.url]))
  g.on('pageerror',lambda e:d['errors'].append(str(e)))
  loaded=g.goto(query,wait_until='domcontentloaded',timeout=64000)
  assert loaded.ok and blob(loaded.body())==pin['blobs']['qa/index.html'] and sha(loaded.body())==qaHash
  d['QAEntrySHA256']=sha(loaded.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 shadowSimilarity · shadowSimilarity · seed 1 · 生成版本 3 · COMP-3A4A6738')&&Boolean(document.querySelector('main .competition-hints[data-scope-id=main] button[data-action=competitionHint]'))""",timeout=65000,polling=180)
  z=next((v for k,v in obs.items() if module in k),None);assert z and sha(z.body())==module
  d['actualModuleSHA256']=module
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['identity']=g.evaluate("""()=>{const t=playerTask();return {id:t.id,recipe:t.competition.recipe}}""")
  d['mainStem']=g.locator('main article h2').inner_text()
  m=re.search(r'小杆高\s*(\d+)，影长\s*(\d+)。.*大杆的影长\s*(\d+)，.*大杆高多少',d['mainStem'])
  assert m,d['mainStem'];a,s,bs=map(int,m.groups())
  assert s==2*a and bs%2==0 and len({a,s,bs,bs//2})==4
  d['figureOracleFromVisibleStems']={'main':{'smallHeight':a,'smallShadow':s,'bigHeight':'unknown','bigShadow':bs},'variation':{'smallHeight':a,'smallShadow':'unknown','bigHeight':'unchanged','bigShadow':bs//2},'why':'Height stays fixed; changing light halves both shadows. Existing long pole height is not initially printed; small shadow is the new target.'}
  assert d['identity']['id']=='COMP-3A4A6738'
  p=g.locator('main .competition-hints[data-scope-id=main]')
  p.locator('button[data-action=competitionHint]').press('Enter')
  d['defaultMainFigure']=scene(p)
  d['mainHint']=p.locator('[data-hint-id=main-h1] p').inner_text()
  L=lambda obj:[re.sub(r'\s+','',x[0]) for x in obj['labels']]
  d['mainLabels']=L(d['defaultMainFigure'])
  p.locator('button[data-action=competitionCloseHints]').press('Enter')
  assert p.locator('figure.competition-scene[data-scene-kind=scene-shadows]').count()==0
  g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
  v=g.locator('details.competition-extension');v.wait_for(state='visible')
  d['variationStem']=v.locator('[data-variation-prompt]').inner_text()
  assert '大杆高度不变' in d['variationStem'] and '影长变为刚才的一半' in d['variationStem'] and '小杆同一时刻的影长' in d['variationStem'],d['variationStem']
  q=v.locator('.competition-hints');d['variationScope']=q.get_attribute('data-scope-id')
  assert d['variationScope'].startswith('variation:')
  f=v.locator('input[data-competition-input=extension]');assert f.input_value()==''
  q.locator('button[data-action=competitionHint]').press('Enter')
  d['variationFigure']=scene(q);d['variationLabels']=L(d['variationFigure'])
  d['variationHint']=q.locator('[data-hint-id=variation-h1] p').inner_text()
  d['attemptAndScopeIsolation']=g.evaluate("""()=>{const t=playerTask(),w=competitionState(),id=CompetitionWork.variationId(t);return {mode:w.variationMode,mainScope:CompetitionContentContracts.resolve(t,'main').scopeId,mainGoal:CompetitionContentContracts.resolve(t,'main').goal.id,variationScope:id,variationGoal:CompetitionContentContracts.resolve(t,id).goal.id,mainAttempts:saved.competition.attempts.filter(a=>a.signature===t.competition.signature&&a.scopeId==='main').length,variationAttempts:saved.competition.extensions.filter(a=>a.signature===t.competition.signature&&a.scopeId===id).length}}""")
  assert d['attemptAndScopeIsolation']['mode']=='independent' and d['attemptAndScopeIsolation']['mainAttempts']==d['attemptAndScopeIsolation']['variationAttempts']==0 and f.input_value()==''
  assert d['attemptAndScopeIsolation']['mainGoal']!=d['attemptAndScopeIsolation']['variationGoal']
  d['knownTargetChecks']={
      'mainLabels':d['mainLabels']==[f'高{a}',f'影{s}','高?',f'影{bs}'],
      'variationLabels':d['variationLabels']==[f'高{a}','影?','高原高不变',f'影{bs//2}'],
      'noStaleMainFigure':p.locator('figure.competition-scene[data-scene-kind=scene-shadows]').count()==0 and d['defaultMainFigure']['svgHash']!=d['variationFigure']['svgHash'],
      'axMainKnownRelation':'同一时刻' in d['defaultMainFigure']['ax'] and '同一阳光方向' in d['defaultMainFigure']['ax'],
      'axVariationKnownRelation':'两杆高度均不变' in d['variationFigure']['ax'] and '影长变化' in d['variationFigure']['ax'],
  }
  d['verdict']='CURRENT_LOGICAL_HEIGHT_SHADOW_LABELS_SCOPE_AND_AX_MATCH' if all(d['knownTargetChecks'].values()) else 'CURRENT_UI_LABEL_OR_SCOPE_MISMATCH_OBSERVED'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-4200)")
  except Exception:pass
 finally:
  d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
  if 'ctx' in locals():ctx.close()
  if 'b' in locals():b.close()
print(json.dumps({k:d.get(k) for k in ['version','identity','mainStem','variationStem','mainLabels','variationLabels','knownTargetChecks','attemptAndScopeIsolation','verdict','error','lastVisible']},ensure_ascii=False),flush=True)
assert 'verdict' in d
