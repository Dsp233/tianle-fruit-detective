"""FIX2-LOAD-05 remaining deployed network and process-memory observation only.
No learner submissions. Host Linux browser RSS/PSS is not a physical iPad memory measurement."""
import os,json,hashlib,subprocess,threading,time,traceback,collections
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
ROOT=Path('/tmp/d-product');OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==FORMAL
PUB='https://dsp233.github.io/tianle-fruit-detective/';ENGINE=os.environ['D_ENGINE']
t0=time.monotonic();samples=[];stop=threading.Event();phase=['browser launch']
x={'formal':FORMAL,'engine':ENGINE,'status':'NOT_STARTED','routes':[],'requests':[],'errors':[],'scope':'Live deployed entry and three transitions in one uninterrupted browser/context/page. Measured descendant RSS sum (shared pages double counted), PSS when readable, request counts/size and concurrency; not hardware device memory or whole 20-answer uninterrupted run. No learner event credit.'}
def save():
 (OUT/'load-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def sample():
 while not stop.is_set():
  procs={}
  for p in Path('/proc').iterdir():
   if not p.name.isdigit():continue
   try:
    v=(p/'stat').read_text().rsplit(')',1)[1].split()
    procs[int(p.name)]=int(v[1])
   except (OSError,ValueError,IndexError):pass
  root=os.getpid();desc={root}
  while True:
   nex=desc|{pid for pid,parent in procs.items() if parent in desc}
   if nex==desc:break
   desc=nex
  rr=0;ps=0;pc=0;rssCount=0;names=collections.Counter()
  for pid in desc-{root}:
   try:
    q=Path('/proc')/str(pid);status=(q/'status').read_text()
    for line in status.splitlines():
     if line.startswith('VmRSS:'):rr+=int(line.split()[1]);rssCount+=1
     if line.startswith('Name:'):names[line.split(':',1)[1].strip()]+=1
    roll=(q/'smaps_rollup').read_text()
    for line in roll.splitlines():
     if line.startswith('Pss:'):ps+=int(line.split()[1]);pc+=1;break
   except (OSError,ValueError,IndexError):pass
  samples.append({'seconds':round(time.monotonic()-t0,3),'phase':phase[0],'descendantRSSKiB':rr,'descendantPSSKiB':ps if pc==rssCount and pc>0 else None,'rssProcessCount':rssCount,'pssProcessCount':pc,'names':dict(names)})
  stop.wait(.1)
thread=threading.Thread(target=sample,daemon=True);thread.start()
try:
 with sync_playwright() as pw:
  browser=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  ctx=browser.new_context(viewport={'width':1024,'height':768},record_har_path=str(OUT/'network.har'),record_har_content='omit')
  p=ctx.new_page();p.set_default_timeout(45000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  phase[0]='verify release'
  def ident():
   ans={}
   for n in ('index.html','amc8/index.html','source/index.html','qa/index.html'):
    r=ctx.request.get(PUB+n+'?load_check='+str(time.time_ns()),headers={'Cache-Control':'no-cache'})
    h=hashlib.sha256(r.body()).hexdigest();assert r.ok and h==hashlib.sha256((ROOT/n).read_bytes()).hexdigest(),(n,r.status,h)
    ans[n]=h
   rec=ctx.request.get(PUB+'amc8-g1-release.json?load_check='+str(time.time_ns()));assert rec.ok and rec.json()['sourceSha']==FORMAL
   return ans
  x['identityBefore']=ident()
  inflight={};maxc=[0];ids=[0]
  def req(q):
   ids[0]+=1;row={'id':ids[0],'phase':phase[0],'url':q.url,'type':q.resource_type,'method':q.method,'startSeconds':time.monotonic()-t0};x['requests'].append(row);inflight[q]=row;maxc[0]=max(maxc[0],len(inflight))
  def done(q,ok):
   row=inflight.pop(q,None)
   if row is None:return
   row.update({'finished':ok,'endSeconds':time.monotonic()-t0})
   if not ok:row['failure']=q.failure;return
   try:
    row['sizes']=q.sizes();resp=q.response()
    if resp:row.update({'status':resp.status,'headers':{k:v for k,v in resp.headers.items() if k.lower() in ('content-length','content-encoding','cache-control','etag','content-type')},'serviceWorker':resp.from_service_worker})
   except Exception as e:row['sizeError']=repr(e)
  p.on('request',req);p.on('requestfinished',lambda q:done(q,True));p.on('requestfailed',lambda q:done(q,False))
  def stable(label,url,expr,action=None):
   phase[0]=label;start=time.monotonic();first=len(x['requests'])
   if action:action()
   else:p.goto(url,wait_until='domcontentloaded')
   p.wait_for_function(expr,timeout=45000)
   ready=time.monotonic()-start
   # Bounded idle window: failures/long-poll not silently marked as completed.
   p.wait_for_timeout(2500)
   rec={'phase':label,'url':p.url,'readySeconds':ready,'newRequests':len(x['requests'])-first,'pendingAtCapture':len(inflight),'uiText':p.locator('#app').inner_text()[:1500],'resourceTiming':p.evaluate("()=>performance.getEntriesByType('resource').map(e=>({name:e.name,transferSize:e.transferSize,encodedBodySize:e.encodedBodySize,decodedBodySize:e.decodedBodySize,duration:e.duration}))"),'heap':p.evaluate("()=>performance.memory?{used:performance.memory.usedJSHeapSize,total:performance.memory.totalJSHeapSize}:null")}
   p.screenshot(path=str(OUT/(label+'.png')));x['routes'].append(rec);save()
  math="Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'"
  reading="window.__AMC8_ReadingRuntime&&window.__AMC8_ReadingRuntime.engine().status().status==='ready'"
  stable('cold-math',PUB+'index.html#math',math)
  # Hash transitions retain the original uninterrupted browser. No answering or storage mutation by test code.
  def enter_reading():
   q=p.get_by_text('进入中文阅读',exact=False)
   if q.count():q.first.click()
   else:
    q=p.locator('[data-home-hub] [data-action=reading]:visible,#app [data-action=reading]:visible');assert q.count();q.first.click()
  def enter_math():
   q=p.get_by_text('回到数学',exact=False).filter(visible=True)
   if q.count():q.first.click()
   else:
    q=p.locator('[data-action=home]:visible');assert q.count();q.first.click()
   q=p.locator('[data-home-hub] [data-action=home]:visible')
   if q.count():q.first.click()
  stable('reading',None,reading,enter_reading)
  stable('return-math',None,math,enter_math)
  stable('return-reading',None,reading,enter_reading)
  x['peakConcurrent']=maxc[0];x['pendingFinal']=[v['url'] for v in inflight.values()]
  x['identityAfter']=ident();assert x['identityAfter']==x['identityBefore']
  x['status']='OBSERVED_DEPLOYED_NETWORK_AND_PROCESS_MEMORY';save()
  ctx.close();browser.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:
  x['lastUI']=p.locator('#app').inner_text()[:4000];p.screenshot(path=str(OUT/'error.png'));ctx.close()
 except Exception:pass
finally:
 stop.set();thread.join(timeout=2)
 (OUT/'memory-samples.json').write_text(json.dumps(samples,ensure_ascii=False))
 x['sampleCount']=len(samples);x['peakDescendantRSSKiB']=max((v['descendantRSSKiB'] for v in samples),default=0)
 x['peakCompletePSSKiB']=max((v['descendantPSSKiB'] for v in samples if v['descendantPSSKiB'] is not None),default=None)
 save()
