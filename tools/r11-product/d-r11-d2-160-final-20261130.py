"""D2 independent #160 public UI acceptance. No grading or storage mutation except real UI draft."""
import os,json,hashlib,time,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
PUB='https://dsp233.github.io/tianle-fruit-detective/';KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
ENGINE=os.environ['D_ENGINE'];CASE=os.environ['D_CASE'];formal='167981868986a3ee8c63de294565c6055daa9b5e'
x={'formal':formal,'engine':ENGINE,'case':CASE,'checks':{},'errors':[]}
def sha(b):return hashlib.sha256(b).hexdigest()
def ready(p):p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=90000)
def loc(p,a):return p.locator('#app [data-action="'+a+'"]:visible')
def click(p,a):
 q=loc(p,a);assert q.count() and q.first.is_enabled(),a;q.first.click();ready(p)
def raw(p,k):return p.evaluate('k=>JSON.parse(localStorage.getItem(k)||"{}")',k)
def state(p):
 s=raw(p,KEY);t=s['topicPractice'];r=s['rtm1'];return {'original':t['session'],'connected':r['sessions']['connected'],'active':r['sessions']['active'],'declaration':{k:v for k,v in t.items() if k not in ('session','legacySession')},'events':r['eventsById'],'competitionAttempts':s['competition']['attempts'],'reading':raw(p,RKEY)['events']}
def exact(a,b,skip=()):
 for k in a:
  if k not in skip:assert a[k]==b[k],k
def original(s):
 t=s['original'];return {'id':t['id'],'cursor':t['cursor'],'task':t['items'][t['cursor']]['taskId']}
def current(p):return p.evaluate("()=>({id:topicSession()?.id,cursor:topicSession()?.cursor,task:playerTask()?.id})")
def home(p):
 if not loc(p,'topicParentUnlock').count():
  if loc(p,'rtmBack').count():click(p,'rtmBack')
  elif loc(p,'topicExit').count():click(p,'topicExit')
  if not loc(p,'topicParentUnlock').count():
   q=p.locator('[data-home-hub] [data-action=home]:visible')
   if not q.count() and loc(p,'hubHome').count():click(p,'hubHome')
   p.locator('[data-home-hub] [data-action=home]:visible').first.click();ready(p)
 assert loc(p,'topicParentUnlock').count()
def both(p):
 z={}
 for a,w in [('topicResume','原创'),('rtmConnectedResume','真题')]:
  q=loc(p,a);q.first.wait_for(timeout=15000);assert q.count()==1 and q.first.is_enabled() and w in q.first.inner_text()
  z[a]=q.first.inner_text()
 return z
def shot(p,n):
 f=OUT/(n+'.png');p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':sha(f.read_bytes())}
def identity(p):
 import re
 old=ROOT/'index.html';cfg=json.loads(re.search(r'<script id="learning-delivery" type="application/json">(.*?)</script>',old.read_text(),re.S)[1])
 # Bind public product to exact main entry and all math script packet bytes, including changed packet.
 names=['index.html','source/index.html','amc8/index.html']+[n for row in cfg['math']['scripts'] for n in row['parts']]
 z=[]
 for n in names:
  q=p.request.get(PUB+n+'?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'},timeout=40000)
  h=sha(q.body());assert q.ok and h==sha((ROOT/n).read_bytes()),(n,h)
  z.append({'path':n,'sha256':h,'http':q.status})
 q=p.request.get(PUB+'release-receipt.json?d2='+str(time.time_ns()))
 # Entry and packet exact identity is mandatory, receipt path if available is recorded independently.
 z.append({'receiptHttp':q.status,'body':q.text()[:300]})
 return z
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  st=json.loads(next(Path('/tmp/d-original').rglob('d2-pc-original-storage.json')).read_text())
  c=b.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True);p=c.new_page();p.set_default_timeout(20000)
  dialogs=[];p.on('dialog',lambda d:(dialogs.append({'type':d.type,'message':d.message}),d.accept() if d.type=='beforeunload' or (d.type=='confirm' and '草稿' in d.message) else d.dismiss()))
  p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=identity(p);p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p);home(p)
  old=state(p);x['checks']['initial']={'buttons':both(p),'original':original(old),'connected':old['connected']['groupId'],'attempt':old['active']['attemptId'],'declaration':old['declaration'],'shot':shot(p,'both-initial')}
  assert original(old)['id']=='1795965102848-qpc0u3' and old['connected']['groupId']=='connected-1795568434858-ryzcyqan'
  assert old['active']['attemptId']=='rtm-1795964168984-7jh4hi7m'
  click(p,'topicResume');assert current(p)==original(old)
  x['checks']['originalResume']={'current':current(p),'shot':shot(p,'original-resumed')}
  pick=loc(p,'competitionPick');field=p.locator('#app [data-competition-input="main"]:visible')
  if pick.count():pick.first.click()
  else:assert field.count()==1;field.fill('123')
  ready(p);draft=p.evaluate("()=>JSON.parse(JSON.stringify(draft.work.scopes.main.input))")
  x['checks']['draftInput']=draft
  click(p,'topicExit');home(p);both(p);saved=state(p);exact(old,saved,('original',));assert original(old)==original(saved)
  for k in ('topicIds','declaredSkillIds','excludedSkillIds','sourceIds','examIds','planSeed','total'):
   assert old['original'].get(k)==saved['original'].get(k),k
  assert saved['original']['items'][saved['original']['cursor']]['draft']['work']['scopes']['main']['input']==draft
  p.reload(wait_until='domcontentloaded');ready(p);home(p);both(p);click(p,'topicResume')
  assert current(p)==original(saved) and p.evaluate("()=>JSON.parse(JSON.stringify(draft.work.scopes.main.input))")==draft
  x['checks']['originalReload']={'current':current(p),'draft':draft,'shot':shot(p,'original-restored')}
  click(p,'topicExit');home(p);both(p);prior=state(p);exact(saved,prior)
  # Current original-only scope intentionally excludes connected source. Actual click must not bypass gate.
  click(p,'rtmConnectedResume');p.locator('[data-rtm-task], [data-action=rtmBack]:visible').first.wait_for()
  during=state(p);exact(prior,during,('active','connected'))
  assert during['connected']['groupId']==prior['connected']['groupId'] and during['active']['attemptId']==prior['active']['attemptId'] and during['active']['id']==prior['active']['id']
  x['checks']['connectedResume']={'id':during['active']['id'],'attempt':during['active']['attemptId'],'group':during['connected']['groupId'],'text':p.locator('#app').inner_text(),'shot':shot(p,'connected-resume')}
  click(p,'rtmBack');home(p);both(p);end=state(p);exact(prior,end)
  p.reload(wait_until='domcontentloaded');ready(p);home(p);both(p);click(p,'rtmConnectedResume');p.locator('[data-rtm-task], [data-action=rtmBack]:visible').first.wait_for()
  assert state(p)['active']['attemptId']==end['active']['attemptId']
  click(p,'rtmBack');home(p);both(p);final=state(p);exact(end,final)
  x['checks']['final']={'buttons':both(p),'original':original(final),'events':len(final['events']),'reading':len(final['reading']),'competitionAttempts':len(final['competitionAttempts']),'oldEventsExact':True,'draftExact':True,'declarationExact':True,'connectedExact':True,'dialogs':dialogs,'shot':shot(p,'final')}
  x['identityAfter']=identity(p);assert x['identityBefore'][:-1]==x['identityAfter'][:-1]
  assert not x['errors'];x['status']='PASS';c.storage_state(path=str(OUT/'d2-160-storage.json'));c.close();b.close()
except Exception:
 x['status']='FAIL';x['errors'].append(traceback.format_exc());raise
finally:
 (OUT/'d2-160.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_160 '+json.dumps({'case':CASE,'engine':ENGINE,'status':x.get('status'),'checks':list(x['checks']),'errors':x['errors']},ensure_ascii=False),flush=True)
