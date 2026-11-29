"""D2 exact outstanding facts in A/B and persistent single-packet recovery, no completed tasks replay."""
import time
from pathlib import Path
exec(Path("tools/r11-product/d-v3-public-natural-only-20261128.py").read_text().split("# Only uncovered public widths")[0].replace("fcef9785308363379b028129871c92700e1f93d4","4f963c0a68472a074b9d9df67fb168b1bcba48a4"))
KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1';CASE=os.environ['D_CASE']
x={'engine':ENGINE,'case':CASE,'formal':'4f963c0a68472a074b9d9df67fb168b1bcba48a4','checks':{},'errors':[]}
def ident(p):
 r=p.request.get(PUB+'index.html?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});assert r.ok
 h=hashlib.sha256(r.body()).hexdigest();assert h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest();return h
def raw_events(p,k):
 raw=p.evaluate("k=>localStorage.getItem(k)",k)
 if not raw:return {}
 d=json.loads(raw);return d['rtm1']['eventsById'] if k==KEY else {v['id']:v for v in d['events']}
def section(n,f):
 try:x['checks'][n]=f()
 except Exception as e:
  x['errors'].append(n+': '+repr(e));x['checks'][n]={'status':'PARTIAL','error':repr(e),'text':p.locator('body').inner_text()[:4000],'shot':snap(p,n+'-error')}
def one_packet():
 # Cold navigation from a fresh isolated context; no hash-only reload or already-loaded script.
 channel=os.environ['D_CHANNEL']
 # localStorage is not accessible before page origin; storage fixture is authoritative baseline.
 old=next(v['value'] for o in st['origins'] for v in o['localStorage'] if v['name']==KEY)
 oldr=next(v['value'] for o in st['origins'] for v in o['localStorage'] if v['name']==RKEY)
 base=json.loads(old)['rtm1']['eventsById'];rb={v['id']:v for v in json.loads(oldr)['events']}
 cfg=config((ROOT/'index.html').read_text());target=cfg[channel]['data'][0]['parts'][0]
 hits=[];req=[];fail=[];allow=[False]
 def block(route):
  if target in route.request.url and not allow[0]:
   hits.append(route.request.url);route.abort()
  else:route.continue_()
 p.on('request',lambda r:req.append(r.url));p.on('requestfailed',lambda r:fail.append({'url':r.url,'failure':r.failure}))
 ctx.route('**/'+target+'*',block)
 z={'channel':channel,'target':target,'requests':req,'hits':hits,'failures':fail};x['checks']['packetTrace']=z
 try:
  p.goto(PUB+'index.html?d2-packet='+str(time.time_ns())+('#math' if channel=='math' else '#reading-parent'),wait_until='domcontentloaded',timeout=60000)
  if channel=='reading':
   q=p.locator('[data-home-hub] [data-action=reading]:visible')
   if q.count():q.first.click()
  retry=p.get_by_role('button',name=re.compile('重试'))
  retry.first.wait_for(timeout=50000)
  z['failedText']=p.locator('body').inner_text();assert hits
  # Release the fault on the actual user's retry click, not during the screenshot.
  # The route remains installed, but the first request after the click can proceed.
  p.expose_binding('d2AllowRetry',lambda source: allow.__setitem__(0,True))
  p.evaluate("""()=>{document.addEventListener('click',e=>{if(e.target.closest('button')?.textContent.includes('重试'))window.d2AllowRetry()},true)}""")
  retry.first.click(timeout=20000);z['actualRetry']=True
  z['shot']=snap(p,channel+'-retry-clicked')
  if channel=='math':ready(p)
  else:rdready(p)
 finally:ctx.unroute('**/'+target+'*',block)
 if channel=='math':ready(p)
 else:rdready(p)
 z['recoveryShot']=snap(p,channel+'-recovery');z['ready']=True
 z['mathExact']=retained(base,raw_events(p,KEY));z['readingExact']=retained(rb,raw_events(p,RKEY))
 assert z['mathExact'] and z['readingExact']
 return {'actualRetry':True,'hits':len(hits),'mathExact':True,'readingExact':True}
def optional_finish():
 ready_profile(p);m=raw_events(p,KEY);r=raw_events(p,RKEY);a=active(p)
 reading_home(p)
 q=loc(p,'rdResume')
 if q.count():q.first.click();rdready(p)
 qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 if qid!='R2-S17-X':
  reading_home(p);loc(p,'rdPlan').first.click();p.locator('[data-action=rdDailyOptional][data-day="17"]:visible').click();rdready(p)
 qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id");assert qid=='R2-S17-X'
 before=rdstate(p)['report'];z={'before':before,'story':rdclean(p.locator('#app')),'shot':snap(p,'optional-resumed')};x['checks']['optionalTrace']=z
 if loc(p,'rdReadDone').count():loc(p,'rdReadDone').first.click();rdready(p)
 opts=loc(p,'rdPick');z['question']={'id':qid,'text':rdclean(p.locator('#app')),'choices':[rdclean(v) for v in opts.all()],'shot':snap(p,'optional-question')}
 # This answer is a functional stimulus for optional-report separation, not mathematical correctness evidence.
 assert opts.count()>0 and not any(v.get('questionId')==qid and v.get('type')=='attempt' for v in r.values())
 z['input']=rdclean(opts.first);opts.first.click();loc(p,'rdSubmit').first.click()
 p.wait_for_function("""id=>window.__AMC8_ReadingRuntime.snapshot().events.some(e=>e.type==='attempt'&&e.questionId===id)""",arg=qid,timeout=20000);rdready(p)
 r1=raw_events(p,RKEY);new=[v for k,v in r1.items() if k not in r and v.get('type')=='attempt'];assert len(new)==1
 z['attempt']=new[0];z['after']=rdstate(p)['report'];z['answerShot']=snap(p,'optional-submitted')
 assert new[0]['priorExposure'] and not new[0]['independent']
 if loc(p,'rdNext').count() and loc(p,'rdNext').first.is_enabled():loc(p,'rdNext').first.click();rdready(p)
 z['end']=rdstate(p)['report'];z['endShot']=snap(p,'optional-end')
 reading_home(p);loc(p,'rdParent').last.click();rdready(p);z['parent']=rdclean(p.locator('#app'));z['parentReport']=rdstate(p)['report'];z['parentShot']=snap(p,'optional-parent')
 r2=raw_events(p,RKEY);ready_profile(p)
 z['oldMathExact']=retained(m,raw_events(p,KEY));z['oldReadingExact']=retained(r,raw_events(p,RKEY));z['allReadingExact']=retained(r2,raw_events(p,RKEY));z['sameActive']=active(p)==a
 return {'oldMathExact':z['oldMathExact'],'oldReadingExact':z['oldReadingExact'],'allReadingExact':z['allReadingExact'],'completedDaysBefore':before['completedDays'],'completedDaysAfter':z['parentReport']['completedDays'],'firstBefore':before['first'],'firstAfter':z['parentReport']['first'],'attempt':new[0]}
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  files=list(Path('/tmp/d-latest').rglob('d2-shared-residual-storage.json' if CASE=='optional' else 'd2-day17-complete-storage.json'));assert len(files)==1
  st=json.loads(files[0].read_text());ctx=b.new_context(storage_state=st,viewport={'width':1024,'height':768},record_har_path=str(OUT/'network.har') if CASE=='network' else None)
  p=ctx.new_page();p.set_default_timeout(30000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident(p)
  if CASE=='optional':section('optional',optional_finish)
  else:section('packet',one_packet)
  x['identityAfter']=ident(p);ctx.storage_state(path=str(OUT/'d2-shared-final-storage.json'));ctx.close();b.close()
finally:
 srv.shutdown();(OUT/'d2-shared-final.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_SHARED_FINAL '+json.dumps({'engine':ENGINE,'case':CASE,'checks':list(x['checks']),'errors':x['errors']},ensure_ascii=False),flush=True)
