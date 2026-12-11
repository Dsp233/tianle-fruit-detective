from pathlib import Path
from playwright.sync_api import sync_playwright
import datetime,hashlib,sys,json,urllib.parse,os,re
R=Path("/tmp/amc-c-n04-fb01-candidate-dec11")
from zipfile import ZipFile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import PurePosixPath
from threading import Thread
A=Path('/tmp/amc-c-integrated-rebase-03-07-08')
Z=ZipFile('/tmp/amc-c-ce0-exact-restore-dec11/candidate.zip')
P=Z.namelist()[0]
assert Z.comment.decode()=='ce0e8e97199912fd96d3d7d8823a21c0b9da962e'
pin=json.loads(Path('/tmp/amc-c-0054-public-dec11/verified-formal.json').read_text())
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

R=Path('/tmp/amc-c-integrated0007-restore-dec11')
E=json.loads((R/'frozen.json').read_text()); S=json.loads((R/'static.json').read_text()); QA=next(r for r in S['entries'] if r['entry']=='qa/index.html')
sha=lambda b:hashlib.sha256(b).hexdigest()
for f in E['blobs']:
 v=(R/'out'/f['path']).read_bytes()
 assert blob(v)==f['sha'] and sha(v)==f['fileSHA256']
ground=raw
def raw(k):
 f=R/'out'/k
 return f.read_bytes() if f.is_file() else ground(k)
engine=sys.argv[1]
case='COMP-I-integratedRatioPlan-perimeter-fence-1'
u=root+'qa/?'+urllib.parse.urlencode(dict(familyId='integratedRatioPlan',configuration='perimeter-fence',seed=1,generatorRevision=5))
d=dict(engine=engine,candidate=E['candidate'],base=E['base'],candidateTree=E['tree'],target='0007 wrong304 → actual browser reload; no-answer control separate',boundary='pinned candidate bytes local HTTP, no WAN or other misconception/variant tests',assets=[],errors=[])
def save():(R/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 f={'chromium':'v341-e2e/Editorial_Chromium_Runtime/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opts=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opts.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 b=getattr(w,engine).launch(timeout=45000,**opts);d['version']=b.version
 for mode in ('exactWrongReload','untouchedReloadControl','unsubmittedReloadControl'):
  q=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=q.new_page();g.set_default_timeout(17000)
  observed={}
  g.on('response',lambda x:observed.update({x.url:x}) if x.ok else d['errors'].append([x.status,x.url]))
  g.on('pageerror',lambda x:d['errors'].append(str(x)))
  d[mode]={}
  row=d[mode]
  try:
   def ready(phase,response):
    assert response.ok and sha(response.body())==QA['entrySHA256'];row[phase+'QASHA256']=sha(response.body())
    g.wait_for_function("id=>document.body.innerText.includes('已加载 integratedRatioPlan · perimeter-fence · seed 1 · 生成版本 5 · '+id)&&Boolean(document.querySelector('main input[data-competition-input=final]'))",arg=case,timeout=65000,polling=180)
    for file in (QA['newParts'][0],'assets/final-integration/2c7da8fc8c789af4b8dfeebe22726e9c4dbd592555be2631a7931fca223a02de.json'):
     a=next((x for x in observed.values() if file in x.url),None);assert a and sha(a.body())==Path(file).stem
     d['assets'].append({'mode':mode,'phase':phase,'hash':sha(a.body())})
    guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
    if guide.count() and guide.first.is_visible():guide.first.press('Enter')
   def current():
    return g.evaluate("""()=>{const t=playerTask(),ss=topicSession(), sig=t.competition.signature; const f=document.querySelector('form[data-competition-form=main] .feedback[data-answer-status]');const input=document.querySelector('main input[data-competition-input=final]');const a=saved.competition.attempts.filter(x=>x.signature===sig&&x.sessionId===ss.id).map(x=>({taskId:x.taskId,at:x.at,sessionId:x.sessionId,goalId:x.goalId,scopeId:x.scopeId,freeInput:x.freeInput,correct:x.correct,submissionKey:x.submissionKey,order:x.order}));return {taskId:t.id,signature:sig,recipe:t.competition.recipe,sessionId:ss.id,input:input?.value??null,visibleStatus:f?.getAttribute('data-answer-status')??null,feedback:f?.innerText??null,mainLastSubmissionKey:draft.work?.scopes?.main?.lastSubmissionKey??null,stem:document.querySelector('main article h2')?.innerText??null,attempts:a}}""")
   observed.clear();ready('before',g.goto(u,wait_until='domcontentloaded',timeout=65000))
   row['unanswered']=current()
   assert row['unanswered']['input']=='' and row['unanswered']['visibleStatus'] is None and row['unanswered']['attempts']==[]
   if mode=='exactWrongReload':
    g.locator('main input[data-competition-input=final]').fill('304')
    g.locator('form[data-competition-form=main] button[data-action=check]').press('Enter')
    g.wait_for_function("()=>document.querySelector('form[data-competition-form=main] .feedback[data-answer-status]')?.getAttribute('data-answer-status')==='needs_revision'",timeout=15000,polling=150)
   elif mode=='unsubmittedReloadControl':
    g.locator('main input[data-competition-input=final]').fill('304')
    g.locator('main input[data-competition-input=final]').press('Tab')
   row['before']=current(); save()
   x=row['before']
   assert x['taskId']==case and x['recipe']['seed']==1 and x['recipe']['generatorRevision']==5
   if mode=='unsubmittedReloadControl':
    assert x['input']=='304' and x['feedback'] is None and x['visibleStatus'] is None and x['attempts']==[]

   if mode=='exactWrongReload':
    assert x['input']=='304' and x['feedback']=='这次还没答对。'+S['knownFeedback'] and len(x['attempts'])==1 and x['attempts'][0]['correct'] is False
    assert x['attempts'][0]['submissionKey']==x['mainLastSubmissionKey'] and x['attempts'][0]['goalId']=='perimeter-fence-cost' and x['attempts'][0]['scopeId']=='main'
   observed.clear();ready('reload',g.reload(wait_until='domcontentloaded',timeout=65000))
   if mode=='exactWrongReload':
    g.wait_for_function("()=>document.querySelector('form[data-competition-form=main] .feedback[data-answer-status]')?.getAttribute('data-answer-status')==='needs_revision'",timeout=15000,polling=150)
   row['after']=current();save()
   if mode=='unsubmittedReloadControl':
    y=row['after']; assert y['taskId']==x['taskId'] and y['signature']==x['signature'] and y['sessionId']==x['sessionId']
    assert y['feedback'] is None and y['visibleStatus'] is None and y['attempts']==[] and y['mainLastSubmissionKey'] is None
   else:
    assert row['after']==x,(mode,x,row['after'])
   row['pass']=True
  except Exception as x:
   row['error']=repr(x)
   try:row['lastUI']=g.evaluate("()=>document.body.innerText.slice(-3600)")
   except Exception:pass
  finally:q.close();save()
 b.close()
d['verdict']='EXACT_WRONG_FEEDBACK_AND_ATTEMPT_PRESERVED_AND_NO_WRONG_CONTROL_UNTOUCHED' if all(d[k].get('pass') for k in ('exactWrongReload','untouchedReloadControl','unsubmittedReloadControl')) else 'NOT_COMPLETE'
d['finishedUTC']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
for mode in ('exactWrongReload','untouchedReloadControl','unsubmittedReloadControl'):
 x=d[mode]
 print(json.dumps({'mode':mode,'before':x.get('before'),'after':x.get('after'),'pass':x.get('pass'),'error':x.get('error'),'lastUI':x.get('lastUI')},ensure_ascii=False),flush=True)
assert d['verdict']!='NOT_COMPLETE'
