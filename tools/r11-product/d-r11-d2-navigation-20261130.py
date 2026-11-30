"""D2 outstanding actual notes, option cancellation, previous and theme persistence only."""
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
def draftstate(p):
 return p.evaluate("()=>JSON.parse(JSON.stringify(draft))")
def section(n,f):
 try:x['checks'][n]=f()
 except Exception as e:x['checks'][n]={'status':'PARTIAL','error':traceback.format_exc()}
 (OUT/'d2-navigation.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  st=json.loads(next(Path('/tmp/d-latest').rglob('d2-160-storage.json')).read_text())
  c=b.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True);p=c.new_page();p.set_default_timeout(15000)
  dialogs=[];decision=['accept']
  def dialog(d):
   dialogs.append({'type':d.type,'message':d.message,'decision':decision[0]})
   (d.accept if decision[0]=='accept' else d.dismiss)()
  p.on('dialog',dialog);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  rec=p.request.get(PUB+'amc8-g1-release.json?d2='+str(time.time_ns()));assert rec.ok and rec.json()['sourceSha']==formal
  x['identityBefore']=identity(p)[:-1]
  p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p);home(p);old=state(p)
  click(p,'topicResume');initial=current(p);assert initial==original(old) and initial['cursor']==1
  def notes():
   q=p.locator('details.competition-notes summary:visible');assert q.count()
   if not q.first.evaluate('e=>e.parentElement.open'):q.first.click()
   n=p.locator('textarea[data-competition-input=notes]:visible');assert n.count();n.fill('D2独立草稿：先找总份数，不提交');ready(p)
   a=draftstate(p);assert 'D2独立草稿' in json.dumps(a,ensure_ascii=False)
   opts=loc(p,'competitionEliminate');assert opts.count()
   opt=opts.first;press=opt.get_attribute('aria-pressed');opt.click();ready(p);assert loc(p,'competitionEliminate').first.get_attribute('aria-pressed')!=press
   loc(p,'competitionEliminate').first.click();ready(p);assert loc(p,'competitionEliminate').first.get_attribute('aria-pressed')==press
   a=draftstate(p);decision[0]='dismiss';click(p,'topicExit');decision[0]='accept'
   assert current(p)==initial and draftstate(p)==a and dialogs and dialogs[-1]['decision']=='dismiss'
   snap1=shot(p,'cancel-exit')
   p.reload(wait_until='domcontentloaded');ready(p)
   if current(p)!=initial:home(p);click(p,'topicResume')
   assert current(p)==initial
   d=draftstate(p);assert 'D2独立草稿' in json.dumps(d,ensure_ascii=False)
   for k in ('input','eliminatedOptionIds','attemptIds','help','answerState'):assert a['work']['scopes']['main'][k]==d['work']['scopes']['main'][k],k
   return {'cancelExact':True,'noteReload':True,'eliminateReversible':True,'dialogs':dialogs,'shot':snap1,'reloadShot':shot(p,'notes-restored')}
  section('notesCancel',notes)
  def previous():
   if current(p)!=initial:home(p);click(p,'topicResume')
   click(p,'topicPrevious');a=current(p);assert a['id']==initial['id'] and a['cursor']==0
   click(p,'topicExit');home(p);q=state(p);exact(old,q,('original',))
   assert q['original']['id']==old['original']['id']
   return {'previous':a,'preserved':True,'shot':shot(p,'previous-home')}
  section('previous',previous)
  def theme():
   home(p);a=state(p);click(p,'topicParentUnlock')
   ts=a['declaration']['selectedTopicIds'];q=p.locator('[data-action=topicSelect][data-code="'+ts[-1]+'"]:visible')
   assert q.count() and q.first.is_enabled();q.first.click();ready(p)
   changed=state(p);assert set(changed['declaration']['selectedTopicIds'])==set(ts[:-1]);assert changed['original']['id']==a['original']['id']
   p.reload(wait_until='domcontentloaded');ready(p);home(p);assert state(p)['declaration']==changed['declaration']
   click(p,'topicParentUnlock');q=p.locator('[data-action=topicSelect][data-code="'+ts[-1]+'"]:visible');assert q.count();q.first.click();ready(p)
   restored=state(p);assert set(restored['declaration']['selectedTopicIds'])==set(ts);assert restored['original']['id']==a['original']['id']
   exact(old,restored,('original','declaration'))
   return {'changed':changed['declaration'],'restored':restored['declaration'],'oldHistoryExact':True,'shot':shot(p,'theme-restored')}
  section('theme',theme)
  x['identityAfter']=identity(p)[:-1];assert x['identityAfter']==x['identityBefore'];final=state(p);exact(old,final,('original','declaration'));x['oldEventsExact']=True
  c.storage_state(path=str(OUT/'d2-navigation-storage.json'));c.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:
 (OUT/'d2-navigation.json').write_text(json.dumps(x,ensure_ascii=False,indent=2));print('D2_NAVIGATION '+json.dumps({'checks':{k:v.get('status','OBSERVED') for k,v in x['checks'].items()},'errors':x['errors']},ensure_ascii=False),flush=True)
