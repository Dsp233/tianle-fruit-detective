"""D2 independent real public C delta only. Actual saved wrong challenge and pre-challenge archives."""
import json,hashlib,os,time,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path('/tmp/d-product');OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
ENGINE=os.environ['D_ENGINE'];FORMAL='220330d43d642361212d62585aa9781f790aa54b'
PUB='https://dsp233.github.io/tianle-fruit-detective/';KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
files=['index.html','amc8/index.html','source/index.html','assets/g1-runtime/5b371c34907cd5aa094300e866f9bde2221204ee68bafb25cf8794097ec1e6d0.js','assets/final-integration/8ff4aa7dcaf4057c013e22dd18587b26b247e6863f9ef794c20e9db24aa99556.json','assets/final-integration/0a2729a40f48820d0f915d0bdf858d2c1a2c0efb919e5ab78433617c5e061319.json']
a=json.loads(next(Path('/tmp/d-after').rglob('d2-shared-final-storage.json')).read_text());b0=json.loads(next(Path('/tmp/d-before').rglob('d2-shared-residual-storage.json')).read_text())
res={'engine':ENGINE,'formal':FORMAL,'checks':{},'errors':[]}
def sha(data):return hashlib.sha256(data).hexdigest()
def identity(p):
 rows=[]
 for n in files:
  q=p.request.get(PUB+n+'?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'},timeout=40000)
  h=sha(q.body());expected=sha((ROOT/n).read_bytes());assert q.ok and h==expected,(n,h,expected,q.status)
  rows.append({'path':n,'hash':h,'expected':expected,'status':q.status})
 return rows
def oldraw(st,k):return next(v['value'] for o in st['origins'] for v in o['localStorage'] if v['name']==k)
def raw(p,k):return p.evaluate('k=>localStorage.getItem(k)',k)
def events(s,k):
 d=json.loads(s);return d['rtm1']['eventsById'] if k==KEY else {e['id']:e for e in d['events']}
def exact(p,st):
 out={}
 for k in (KEY,RKEY):
  before=events(oldraw(st,k),k);after=events(raw(p,k),k);out[k]={'old':len(before),'current':len(after),'retained':all(after.get(i)==v for i,v in before.items())}
  assert out[k]['retained']
 return out
def shot(p,n):
 f=OUT/(n+'.png');p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':sha(f.read_bytes())}
def rd(p):p.goto(PUB+'index.html#reading-parent',wait_until='domcontentloaded',timeout=60000);p.locator('.rd-parent').wait_for(timeout=90000)
def ready(p):p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=90000)
def rdready(p):p.wait_for_function("window.__AMC8_ReadingRuntime&&window.__AMC8_ReadingRuntime.engine().status().status==='ready'",timeout=60000)
def q(p,n):return p.locator('[data-action="'+n+'"]:visible')
def report(p):return p.evaluate('()=>window.__AMC8_ReadingRuntime.report()')
def same_core(r,t):
 for k in ['first','levels','completedDays','historical','historicalDiagnostics','conditions','matchedSets','supportEvidence','diagnosticExcluded']:
  assert r[k]==t[k],k
 assert [{k:v for k,v in w.items() if k!='optionalFirst'} for w in r['weeks']]==[{k:v for k,v in w.items() if k!='optionalFirst'} for w in t['weeks']],'core weeks'
def check(n,fn):
 try:res['checks'][n]=fn()
 except Exception:res['errors'].append({'case':n,'trace':traceback.format_exc()})
def load(browser):
 c=browser.new_context(storage_state=a,viewport={'width':1024,'height':768},record_har_path=str(OUT/'math-network.har'))
 p=c.new_page();p.set_default_timeout(60000)
 try:
  target='assets/loading-r2/fd54eaeb1c24b78b73eeb2da9773e614e5d7b3940d3537d63f416132b9cc858d.json';slow='assets/loading-r2/a55fe0a98deea06f93d7bab7b8bf872f5fef1da9b4345b07f29fb3c6c0abe2d8.json';allow=[False];hits=[];held=[];samples=[]
  def fail(route):
   if not allow[0]:hits.append(route.request.url);route.abort()
   else:route.continue_()
  def delay(route):
   if not held and not allow[0]:held.append(route)
   else:route.continue_()
  c.route('**/'+target+'*',fail);c.route('**/'+slow+'*',delay)
  p.goto(PUB+'index.html#math',wait_until='domcontentloaded',timeout=60000)
  retry=p.locator('[data-load-retry]');retry.wait_for(timeout=90000)
  assert len(hits)>=2
  for _ in range(12):
   p.wait_for_timeout(250);s={'visible':retry.is_visible(),'text':p.locator('#learning-load-status').inner_text()};samples.append(s);assert s['visible'] and '没有加载完成' in s['text']
  z={'hits':hits,'samples':samples,'failureShot':shot(p,'153-stable'),'held':len(held)};res['faultTrace']=z
  assert len(held)==1
  allow[0]=True;retry.click(timeout=10000);z['actualClick']=True
  held[0].continue_();z['oldWorkerReleasedAfterClick']=True
  ready(p);assert not retry.is_visible()
  z['retained']=exact(p,a);z['recoveredShot']=shot(p,'153-recovered')
  z['pass']=True;return z
 finally:c.close()
def wrong_saved(browser):
 c=browser.new_context(storage_state=a,viewport={'width':1024,'height':768});p=c.new_page()
 try:
  rd(p);r=report(p);re=events(raw(p,RKEY),RKEY);old=events(oldraw(a,RKEY),RKEY)
  assert r['first']=={'correct':7,'total':7} and r['optionalFirst']=={'correct':0,'total':1}
  assert r['allFirst']=={'correct':7,'total':8} if 'allFirst' in r else True
  assert r['completedDays']==2 and next(w for w in r['weeks'] if w['week']==3)['first']=={'correct':7,'total':7}
  assert next(w for w in r['levels'] if w['level']==2)['total']==3
  assert len([e for e in re.values() if e.get('type')=='attempt' and e.get('purpose')=='optional-challenge' and e.get('first') and not e.get('correct')])==1
  assert exact(p,a)
  z={'report':r,'shot':shot(p,'154-archived-wrong'),'retained':exact(p,a)}
  p.reload(wait_until='domcontentloaded');p.locator('.rd-parent').wait_for(timeout=90000);same_core(r,report(p));assert report(p)['optionalFirst']==r['optionalFirst'];z['reloaded']=exact(p,a);z['pass']=True;return z
 finally:c.close()
def correct_new(browser):
 c=browser.new_context(storage_state=b0,viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(30000)
 try:
  rd(p);prev=report(p);assert prev['first']=={'correct':7,'total':7} and prev['optionalFirst']['total']==0
  q(p,'rdHome').first.click();rdready(p)
  if q(p,'rdResume').count():q(p,'rdResume').first.click();rdready(p)
  current=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
  if current!='R2-S17-X':
   if q(p,'rdHome').count():q(p,'rdHome').first.click();rdready(p)
   q(p,'rdPlan').first.click();rdready(p);p.locator('[data-action=rdDailyOptional][data-day="17"]:visible').click();rdready(p)
  if q(p,'rdReadDone').count():q(p,'rdReadDone').first.click();rdready(p)
  assert p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")=='R2-S17-X'
  z={'before':prev,'prompt':p.locator('#app').inner_text(),'derivation':'西门代表总数3；第一下长闪2，第二下=3−2=1，即短闪。','promptShot':shot(p,'154-correct-prompt')};res['correctTrace']=z
  choice=[v for v in q(p,'rdPick').all() if ''.join(v.evaluate("e=>{let c=e.cloneNode(true);c.querySelectorAll('.rd-pinyin,[hidden]').forEach(x=>x.remove());return c.textContent}").split())=='短闪'];assert len(choice)==1
  choice[0].click();q(p,'rdSubmit').first.click();rdready(p)
  p.wait_for_function("()=>window.__AMC8_ReadingRuntime.report().optionalFirst.correct===1",timeout=20000)
  post=report(p);z['correctReport']=post;z['correctShot']=shot(p,'154-correct');same_core(prev,post);assert post['optionalFirst']=={'correct':1,'total':1} and post['allFirst']=={'correct':8,'total':8};assert next(w for w in post['weeks'] if w['week']==3)['optionalFirst']=={'correct':1,'total':1}
  # Actual "再次提交" UI, preserving original first. No synthetic event or engine answer-field read.
  q(p,'rdSubmit').first.click();rdready(p)
  again=report(p);z['retryReport']=again;z['retryShot']=shot(p,'154-retry');same_core(post,again);assert again['optionalFirst']==post['optionalFirst'] and again['allFirst']==post['allFirst'] and again['retries']==post['retries']+1
  z['retryReport']=again;z['retryShot']=shot(p,'154-retry');z['retained']=exact(p,b0)
  now=events(raw(p,RKEY),RKEY);z['newAttempts']=[e for i,e in now.items() if i not in events(oldraw(b0,RKEY),RKEY) and e.get('type')=='attempt'];assert len(z['newAttempts'])==2 and z['newAttempts'][0]['first'] and not z['newAttempts'][1]['first']
  z['pass']=True;return z
 finally:c.close()
try:
 with sync_playwright() as pw:
  browser=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  c=browser.new_context();p=c.new_page();res['identityBefore']=identity(p);c.close()
  check('154_correct_retry',lambda:correct_new(browser))
  c=browser.new_context();p=c.new_page();res['identityAfter']=identity(p);c.close();browser.close()
finally:
 res['pass']=not res['errors'] and len(res['checks'])==1 and all(v.get('pass') for v in res['checks'].values()) and len(res.get('identityAfter',[]))==6
 (OUT/'d2-153-154-final.json').write_text(json.dumps(res,ensure_ascii=False,indent=2));print('D2_C_DELTA '+json.dumps({'engine':ENGINE,'pass':res['pass'],'checks':list(res['checks']),'errors':res['errors']},ensure_ascii=False),flush=True)
assert res['pass']
