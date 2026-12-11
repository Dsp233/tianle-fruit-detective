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
R=Path('/tmp/amc-c-n04-tr01-weighted-candidate-dec12')
E=json.loads((R/'frozen.json').read_text());S=json.loads((R/'static.json').read_text())
QA=next(k for k in S['entries'] if k['entry']=='qa/index.html')
pinned={v['path']:v['sha'] for v in E['blobs']}
for v in E['blobs']:
 b=(R/'out'/v['path']).read_bytes();assert (blob(b),sha(b),len(b))==(v['sha'],v['fileSHA256'],v['n'])
primary=True
originalBytes=raw
def raw(k):
 f=R/'out'/k
 return f.read_bytes() if primary and f.is_file() else originalBytes(k)
engine=sys.argv[1]
d=dict(engine=engine,candidate=E['candidate'],formal=E['base'],candidateTree=E['tree'],negative=S['source'],
      scope='Exact RC72 transfer-0034 variation, original actual correct 2. True old-candidate reload same origin preserving normal saved2. Actual RC70 fixed user-described 12/18 case is separate, not tested.',
      boundary='Baseline and candidate pinned Git blobs served locally via native browsers. Only old correct2 as necessary setup for genuine retained history; no main grades, no gate/release, no N04/N09 whole claim.',
      started=datetime.datetime.now(datetime.timezone.utc).isoformat(),errors=[],runs={})
query=root+'qa/?'+urllib.parse.urlencode(dict(familyId='natural-weighted',configuration='natural-weighted',seed=1,generatorRevision=5))
mark='已加载 natural-weighted · natural-weighted · seed 1 · 生成版本 5 · COMP-30D489A8'
def save():(R/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 f={'chromium':'v341-e2e/Editorial_Chromium_Runtime/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opt=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opt.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 b=getattr(w,engine).launch(timeout=45000,**opt); d['version']=b.version
 for mode in ('freshCandidate','existingRecordAcrossRealReload'):
  primary=mode=='freshCandidate'
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=ctx.new_page();g.set_default_timeout(17000)
  obs={};x={};d['runs'][mode]=x
  g.on('response',lambda a:obs.update({a.url:a}) if a.ok else d['errors'].append([a.status,a.url]))
  g.on('pageerror',lambda e:d['errors'].append(str(e)))
  def ready(stage, res):
   isnew=primary;assets=QA['modules'][0]['newParts'] if isnew else QA['modules'][0]['oldParts'];expectedHash=QA['entrySHA256'] if isnew else QA['originalEntry']
   assert res.ok and sha(res.body())==expectedHash
   if isnew:assert blob(res.body())==pinned['qa/index.html']
   else:assert blob(res.body())==pin['blobs']['qa/index.html']
   g.wait_for_function("""mark=>document.body.innerText.includes(mark)&&Boolean(document.querySelector('main button[data-action=competitionIndependentVariation]'))""",arg=mark,timeout=65000,polling=150)
   x[stage+'Assets']={}
   for path in assets:
    a=next((v for u,v in obs.items() if path in u),None);assert a and sha(a.body())==Path(path).stem,(stage,path,'not native loaded')
    x[stage+'Assets'][path]=sha(a.body())
   x[stage+'Entry']=expectedHash
   guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
   if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  def state():
   return g.evaluate("""()=>{const t=playerTask(),c=t.competition,w=competitionState(),sid=CompetitionWork.variationId(t),main=CompetitionContentContracts.resolve(t,'main'),v=CompetitionContentContracts.resolve(t,sid),sp=w.scopes[sid];return {identity:{taskId:t.id,version:t.contentVersion,recipe:c.recipe,signature:c.signature,variationSignature:competitionVariationSignature(t),variantKey:c.extension.key,scope:sid,goal:v.goal.id,answer:v.answerContract.value,sourceMath:c.extension.problemState.math},main:{prompt:main.promptText,model:main.modelId,answer:main.answerContract.value,goal:main.goal.id,opts:t.options,records:saved.competition.attempts.filter(a=>a.taskId===t.id&&a.signature===c.signature&&a.scopeId==='main')},descriptor:{model:v.modelId,visible:v.promptText,speech:v.narrationText,help:v.hints.map(h=>h.prompt)},variation:{mode:w.variationMode,value:w.extensionInput,answerState:sp.answerState,result:w.extensionResult,reveals:sp.help.revealedHintIds},records:saved.competition.extensions.filter(a=>a.signature===c.signature&&a.variationSignature===competitionVariationSignature(t)),views:saved.competition.extensionViews[competitionHash(competitionVariationSignature(t))]||null}}""")
  def open_normal():
   v=g.locator('details.competition-extension')
   if not v.is_visible():g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
   v.wait_for(state='visible')
   return v
  def present(v,new):
   e=v.locator('[data-variation-prompt]');p=e.inner_text(); ax=e.aria_snapshot(); snapshot=state()
   pattern=r'红队有\s*(\d+)\s*人，蓝队有\s*(\d+)\s*人。'
   matches=re.search(pattern,p)
   x['candidatePresentation' if new else 'oldPresentation']=dict(ui=p,ax=ax,descriptor=snapshot['descriptor'])
   if new:
    assert matches and tuple(map(int,matches.groups()))==(1,3) and re.search(pattern,ax) and re.search(pattern,snapshot['descriptor']['speech'])
    assert snapshot['descriptor']['model']=='population-removal' and not re.search(r'至少离开\s*2\s*人',p)
    m=re.search(r'红队每人得\s*(\d+)\s*分，蓝队每人得\s*(\d+)\s*分',snapshot['main']['prompt'])
    T=re.search(r'均分不超过\s*(\d+)',p);assert m and T
    lo,hi=map(int,m.groups());r,blue=map(int,matches.groups());total=lo*r+hi*blue;threshold=int(T.group(1))
    inferred=[k for k in range(blue+1) if total-hi*k <= threshold*(r+blue-k)]
    assert inferred and min(inferred)==2
    x['independentArithmeticFromVisibleNumbers']={'red':r,'blue':blue,'pointsTotal':total,'threshold':threshold,'least':min(inferred),'k1':'25/3 > 7','k2':'14/2 = 7'}
   else:assert not matches and snapshot['descriptor']['model']=='total-and-position'
   return snapshot
  def submit(v,value):
   f=v.locator('input[data-competition-input=extension]')
   f.fill(value)
   assert f.input_value()==value
   v.get_by_role('button',name='检查变式',exact=True).press('Enter')
   out=v.locator('.variation-feedback');out.wait_for(state='visible')
   a=state();assert a['variation']['result']['input']==value
   return dict(text=out.inner_text(),status=out.get_attribute('data-answer-status'),ax=out.aria_snapshot(),state=a)
  try:
   ready('initial',g.goto(query,wait_until='domcontentloaded',timeout=65000));v=open_normal()
   start=present(v,primary);assert start['identity']['answer']=='2' and start['main']['records']==[] and start['records']==[]
   assert start['identity']['taskId']=='COMP-30D489A8' and start['identity']['recipe']['seed']==1 and start['identity']['recipe']['generatorRevision']==5
   if mode=='freshCandidate':
    x['wrongOne']=bad=submit(v,'1');assert bad['status']=='needs_revision' and '总分和总人数' in bad['text'] and '人数作分母' in bad['text']
    assert '位置' not in bad['text'] and '2' not in bad['text']
    x['correctTwo']=ok=submit(v,'2');assert ok['status']=='correct' and ok['state']['identity']==start['identity'] and ok['state']['main']==start['main']
    assert [(a['input'],a['correct']) for a in ok['state']['records']]==[('1',False),('2',True)]
    assert len(ok['state']['descriptor']['help'])==2 and '剩余总分和人数' in ok['state']['descriptor']['help'][1]
   else:
    # Actual old-format correct record in this isolated browser and origin. Reload to the new bytes without storage injection.
    x['actualOldCorrectTwo']=old=submit(v,'2')
    assert old['status']=='correct' and len(old['state']['records'])==1 and old['state']['records'][0]['correct'] is True
    save()
    primary=True;obs.clear();ready('afterRealReload',g.reload(wait_until='domcontentloaded',timeout=65000))
    v=open_normal();new=present(v,True);x['actualCandidateAfterReload']=new
    assert new['identity']==old['state']['identity'] and new['main']==old['state']['main']
    assert new['records']==old['state']['records'] and new['views']==old['state']['views']
    assert len(new['records'])==1 and new['records'][0]['input']=='2' and new['records'][0]['correct'] is True
   x['pass']=True
  except Exception as err:
   x['error']=repr(err)
   try:x['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-4000)")
   except Exception:pass
  finally:
   save();ctx.close()
 b.close()
d['verdict']='EXACT_PRESENTATION_AND_FEEDBACK_AND_REAL_HISTORICAL_SCORE_PRESERVED' if all(x.get('pass') for x in d['runs'].values()) else 'NEEDS_MORE_EVIDENCE'
d['finishedUTC']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
print(json.dumps({'engine':engine,'version':d['version'],'verdict':d['verdict'],'runs':{m:{'passed':x.get('pass'),'error':x.get('error'),'lastVisible':x.get('lastVisible'),'inputs':[(j,x[j]['status']) for j in ('wrongOne','correctTwo','actualOldCorrectTwo') if j in x],'historyCount':len(x.get('actualCandidateAfterReload',{}).get('records',[]))} for m,x in d['runs'].items()}},ensure_ascii=False),flush=True)
assert d['verdict']=='EXACT_PRESENTATION_AND_FEEDBACK_AND_REAL_HISTORICAL_SCORE_PRESERVED'
