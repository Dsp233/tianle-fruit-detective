"""V12-READ-09 real elapsed-time remainder, exact previously paused R-B reading archive.
No clock manipulation, no new answer, software long-session behavior only."""
import os,json,hashlib,traceback,time
from pathlib import Path
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'errors':[],'timeline':[]}
def save(): (OUT/'d2-real-read-duration.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def snapshot(n):
 z={'at':time.time(),'name':n,'visibility':p.evaluate('()=>document.visibilityState'),'state':rdstate(p),'visible':p.locator('#app').inner_text(),'controls':[q for q in controls(p) if (q.get('action') or '')!='rdChar']};x['timeline'].append(z);save();return z
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  a=next(Path('/tmp/d-latest').rglob('d2-dec01-storage.json'));x['archiveSHA256']=hashlib.sha256(a.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},storage_state=json.loads(a.read_text()))
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd0=events(RKEY)
  reading_home(p);rdclick('rdResume');z=snapshot('start');assert z['state']['snapshot']['session']['id']=='mx455d3b-ocryarg5-session-1'
  x['startScreenshot']=snap(p,'start');t0=time.monotonic()
  # Actual foreground duration. Scroll within same current reading task every minute, never submit or forge timing.
  for i in range(16):
   p.wait_for_timeout(60000)
   p.mouse.wheel(0,450 if i%2==0 else -450)
   z=snapshot('minute-'+str(i+1))
   x['elapsedMonotonicSeconds']=time.monotonic()-t0;save()
   # Stop at explicit native rest barrier if offered, rather than overriding it.
   if z['state']['snapshot']['session'].get('paused'):
    x['autoPausedAtMinute']=i+1;break
  x['lastScreenshot']=snap(p,'after-real-duration')
  z=x['timeline'][-1];active0=x['timeline'][0]['state']['snapshot']['session']['activeMs'];active1=z['state']['snapshot']['session']['activeMs']
  x['activeDeltaMs']=active1-active0;x['elapsedMonotonicSeconds']=time.monotonic()-t0;save()
  if not z['state']['snapshot']['session'].get('paused'):rdclick('rdPause')
  x['realRestBefore']=snapshot('actual-rest')
  p.wait_for_timeout(90000);x['realRestAfter']=snapshot('90-second-rest')
  q=loc(p,'rdResume')
  if not q.count():q=loc(p,'rdPause')
  assert q.count() and q.first.is_enabled();q.first.click();rdready(p)
  x['afterRestResume']=snapshot('resumed-same-task');x['returnScreenshot']=snap(p,'resume')
  x['oldExact']=old_exact(base,rd0);x['noNewAttempt']=not any(e.get('type')=='attempt' for k,e in events(RKEY).items() if k not in rd0)
  x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'real-duration-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
