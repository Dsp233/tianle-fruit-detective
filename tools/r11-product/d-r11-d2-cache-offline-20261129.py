"""D2 outstanding cache-version, offline cold reload and legacy entry behavior only."""
import json,os,time,hashlib,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path('/tmp/d-product');OLD=Path('/tmp/d-old');OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
ENGINE=os.environ['D_ENGINE'];PUB='https://dsp233.github.io/tianle-fruit-detective/';KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
formal='332d77be9616b0905cc20d55faf38bd7cffecde2'
import re
def cfg(root):
 return json.loads(re.search(r'<script id="learning-delivery" type="application/json">(.*?)</script>',(root/'index.html').read_text(),re.S)[1])
new,old=cfg(ROOT),cfg(OLD)
oldread=next(v for v in old['reading']['scripts'] if v['id'] not in {q['id'] for q in new['reading']['scripts']})
newread=next(v for v in new['reading']['scripts'] if v['id'] not in {q['id'] for q in old['reading']['scripts']})
assert len(oldread['parts'])==len(newread['parts'])
partmap={n:(OLD/o).read_bytes() for n,o in zip(newread['parts'],oldread['parts'])}
st=json.loads(next(Path('/tmp/d-latest').rglob('d2-day17-complete-storage.json')).read_text())
x={'engine':ENGINE,'formal':formal,'checks':{},'errors':[]}
def sha(v):return hashlib.sha256(v).hexdigest()
def ids(p):
 rows=[]
 for name in ['index.html','amc8/index.html','source/index.html','academy/index.html',*newread['parts']]:
  r=p.request.get(PUB+name+'?d2='+str(time.time_ns()),timeout=40000);h=sha(r.body());exp=sha((ROOT/name).read_bytes());assert r.ok and h==exp,(name,r.status,h,exp)
  rows.append({'name':name,'sha':h,'http':r.status})
 return rows
def raw(p,k):return p.evaluate('k=>localStorage.getItem(k)',k)
def oe(k):return next(v['value'] for o in st['origins'] for v in o['localStorage'] if v['name']==k)
def ev(raw,k):
 d=json.loads(raw)
 return d['rtm1']['eventsById'] if k==KEY else {e['id']:e for e in d['events']}
def retained(p):
 out={}
 for k in (KEY,RKEY):
  a=ev(oe(k),k);b=ev(raw(p,k),k);out[k]={'old':len(a),'current':len(b),'same':all(b.get(i)==v for i,v in a.items())};assert out[k]['same']
 return out
def shot(p,n):
 f=OUT/(n+'.png');p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha':sha(f.read_bytes())}
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=90000)
def rdready(p):p.locator('.rd-parent').wait_for(timeout=90000);p.wait_for_function("window.__AMC8_ReadingRuntime.engine().status().status==='ready'",timeout=60000)
def check(n,f):
 try:x['checks'][n]=f()
 except Exception:x['errors'].append({'case':n,'trace':traceback.format_exc()})
def mixed(browser):
 c=browser.new_context(storage_state=st,record_har_path=str(OUT/'mixed-cache.har'),viewport={'width':1024,'height':768});p=c.new_page();hits=[];errors=[];allowed=[False];p.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None);p.on('pageerror',lambda e:errors.append(str(e)))
 def route(r):
  path=next((k for k in partmap if k in r.request.url),None)
  if path and not allowed[0]:
   hits.append({'url':r.request.url,'sha':sha(partmap[path]),'intendedSha':sha((ROOT/path).read_bytes())});r.fulfill(status=200,content_type='application/json',body=partmap[path])
  else:r.continue_()
 try:
  for k in partmap:c.route('**/'+k+'*',route)
  p.goto(PUB+'index.html#reading-parent',wait_until='domcontentloaded',timeout=60000)
  retry=p.locator('[data-load-retry]');retry.wait_for(timeout=90000)
  z={'oldPacketId':oldread['id'],'newPacketId':newread['id'],'injected':hits,'errors':errors[:],'failureText':p.locator('#learning-load-status').inner_text(),'failureShot':shot(p,'mixed-rejected'),'runtimeAbsent':p.evaluate("()=>!window.__AMC8_ReadingRuntime"),'retainedBeforeRetry':retained(p)};x['mixedTrace']=z
  assert hits and all(h['sha']!=h['intendedSha'] for h in hits) and z['runtimeAbsent']
  assert any('mismatch' in e.lower() for e in errors),errors
  allowed[0]=True;retry.click();rdready(p);z['actualRetry']=True;z['restored']=retained(p);z['recoveredShot']=shot(p,'mixed-recovered');assert not retry.is_visible()
  # Warm normal reload and a separate forced cache-busting navigation, same exact old events.
  p.reload(wait_until='domcontentloaded');rdready(p);z['warm']=retained(p)
  p.goto(PUB+'index.html?clean='+str(time.time_ns())+'#reading-parent',wait_until='domcontentloaded');rdready(p);z['cacheBusting']=retained(p)
  z['pass']=True;return z
 finally:c.close()
def offline(browser):
 c=browser.new_context(storage_state=st,viewport={'width':1024,'height':768},record_har_path=str(OUT/'offline.har'),record_video_dir=str(OUT/'offline-video'))
 p=c.new_page();p.set_default_timeout(20000);errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
 try:
  p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p);z={'before':retained(p),'beforeShot':shot(p,'offline-before')};x['offlineTrace']=z
  # Only force offline cold page reload; do not repeat completed math submissions.
  c.set_offline(True)
  z['navigatorOnlineBeforeReload']=p.evaluate('navigator.onLine')
  try:
   p.reload(wait_until='domcontentloaded',timeout=20000);z['offlineBody']=p.locator('body').inner_text()[:5000];z['offlineURL']=p.url
  except Exception as e:z['navigationError']=repr(e)
  # Failed main-document navigation may destroy the JS context (browser-level error).
  # Record it separately; never let this observation abort restoration.
  try:
   z['navigatorOnline']=p.evaluate('navigator.onLine')
   z['offlineShot']=shot(p,'offline-cold')
  except Exception as e:
   z['browserErrorContext']=repr(e)
   try:z['offlineShot']=shot(p,'offline-cold')
   except Exception as e:z['offlineScreenshotError']=repr(e)
  c.set_offline(False);p.goto(PUB+'index.html?online='+str(time.time_ns())+'#math',wait_until='domcontentloaded',timeout=60000);ready(p);z['mathRestored']=retained(p);z['onlineShot']=shot(p,'online-restored')
  p.goto(PUB+'index.html?online='+str(time.time_ns())+'#reading-parent',wait_until='domcontentloaded',timeout=60000);rdready(p);z['readingRestored']=retained(p);z['readingShot']=shot(p,'reading-restored')
  z['pageErrors']=errs;z['recoveryPass']=True;return z
 finally:
  c.set_offline(False);c.close()
def legacy(browser):
 c=browser.new_context(storage_state=st,viewport={'width':1024,'height':768});p=c.new_page()
 try:
  p.goto(PUB+'academy/index.html',wait_until='domcontentloaded',timeout=60000);p.wait_for_timeout(1000)
  z={'oldURL':p.url,'title':p.title(),'visible':p.locator('body').inner_text()[:12000],'oldKeys':p.evaluate('()=>Object.keys(localStorage)'), 'shot':shot(p,'academy-legacy')}
  try:z['legacyRetained']=retained(p)
  except Exception as e:z['legacyCheck']=repr(e)
  p.goto(PUB+'index.html#math',wait_until='domcontentloaded',timeout=60000);ready(p);z['currentRetained']=retained(p);z['currentShot']=shot(p,'current-after-legacy')
  return z
 finally:c.close()
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  c=b.new_context();p=c.new_page();x['identityBefore']=ids(p);c.close()
  check('offlineCold',lambda:offline(b))
  c=b.new_context();p=c.new_page();x['identityAfter']=ids(p);c.close();b.close()
finally:
 (OUT/'d2-cache-offline.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_CACHE '+json.dumps({'checks':list(x['checks']),'errors':x['errors']},ensure_ascii=False),flush=True)
