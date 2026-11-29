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
def reading_fact():
 ready_profile(p);m=raw_events(p,KEY);rb=raw_events(p,RKEY);a=active(p);assert m and rb
 reading_home(p);loc(p,'rdParent').last.click();rdready(p)
 # Respect explicit aid settings; do not grant independence to previously assisted material.
 mode=p.locator('[data-action=rdSetMode][data-mode=none]:visible')
 if mode.get_attribute('aria-pressed')!='true':
  loc(p,'rdSettingsUnlock').first.click();rdready(p);mode.click();rdready(p)
 reading_home(p);loc(p,'rdPlan').first.click();p.locator('[data-action=rdStart][data-day="17"]:visible').click();rdready(p)
 z={'before':{'text':rdclean(p.locator('#app')),'shot':snap(p,'day17-story')}};x['checks']['factTrace']=z
 allp=loc(p,'rdPanelAll')
 if allp.count():allp.first.click();rdready(p)
 z['story']=[rdclean(v) for v in p.locator('.rd-story-text:visible').all()]
 loc(p,'rdReadDone').first.click();rdready(p)
 qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 assert qid=='R2-S17-1' and not any(v.get('type')=='attempt' and v.get('questionId')==qid for v in rb.values())
 z['question']={'id':qid,'text':rdclean(p.locator('#app')),'choices':[rdclean(v) for v in loc(p,'rdPick').all()],'shot':snap(p,'day17-fact')}
 hits=[v for v in loc(p,'rdPick').all() if norm(rdclean(v))=='西门'];assert len(hits)==1
 hits[0].click();loc(p,'rdSubmit').first.click()
 p.wait_for_function("""id=>window.__AMC8_ReadingRuntime.snapshot().events.some(e=>e.type==='attempt'&&e.questionId===id)""",arg=qid,timeout=20000)
 rdready(p);r=raw_events(p,RKEY);new=[v for k,v in r.items() if k not in rb and v.get('type')=='attempt']
 assert len(new)==1 and new[0]['correct'] and new[0]['first'] and new[0]['aidLevel']==0 and not new[0].get('priorExposure')
 z['attempt']=new[0];z['derivation']='短闪1、长闪2；两数合为3，原文明确3代表西门。';z['after']=snap(p,'day17-fact-correct')
 p.reload(wait_until='domcontentloaded');rdready(p);assert retained(r,raw_events(p,RKEY))
 ready_profile(p);return {'oldMathExact':retained(m,raw_events(p,KEY)),'oldReadingExact':retained(rb,raw_events(p,RKEY)),'newReadingExact':retained(r,raw_events(p,RKEY)),'sameActive':active(p)==a,'attempt':new[0]}
def network():
 ready_profile(p);base=raw_events(p,KEY);rb=raw_events(p,RKEY);a=active(p)
 cfg=config((ROOT/'index.html').read_text())
 z={};x['checks']['networkTrace']=z
 for channel in ['math','reading']:
  # Block one required script packet persistently, not just one transient fetch.
  target=cfg[channel]['scripts'][0]['parts'][0];hits=[];requests=[]
  def abort(route):
   if target in route.request.url:
    hits.append(route.request.url);route.abort()
   else:route.continue_()
  p.on('request',lambda r:requests.append(r.url));ctx.route('**/'+target+'*',abort)
  try:
   p.goto(PUB+('index.html#math' if channel=='math' else 'index.html#reading'),wait_until='domcontentloaded',timeout=60000)
   # The reading hash may be routed through home; use actual visible reading entry.
   if channel=='reading':
    g=p.locator('[data-home-hub] [data-action=reading]:visible')
    if g.count():g.first.click()
   retry=p.get_by_role('button',name=re.compile('重试'))
   try:retry.first.wait_for(timeout=30000)
   except:pass
   z[channel]={'packet':target,'hits':hits[:],'requests':requests[:],'failureText':p.locator('body').inner_text()[:10000],'failureShot':snap(p,channel+'-persistent-fail'),'retryVisible':bool(retry.count() and retry.first.is_visible())}
  finally:ctx.unroute('**/'+target+'*',abort)
  if retry.count() and retry.first.is_visible() and retry.first.is_enabled():retry.first.click();z[channel]['actualRetry']=True
  else:z[channel]['actualRetry']=False;p.reload(wait_until='domcontentloaded')
  if channel=='math':ready(p)
  else:rdready(p)
  z[channel]['ready']=True;z[channel]['recoveryShot']=snap(p,channel+'-recovered')
  ready_profile(p);z[channel]['mathExact']=retained(base,raw_events(p,KEY));z[channel]['readingExact']=retained(rb,raw_events(p,RKEY));z[channel]['sameActive']=active(p)==a
 return {'allOldExact':all(v.get('mathExact') and v.get('readingExact') for v in z.values()),'explicitRetryBoth':all(v.get('actualRetry') and v.get('hits') for v in z.values())}
def optional_projection():
 ready_profile(p);m=raw_events(p,KEY);r=raw_events(p,RKEY)
 reading_home(p);loc(p,'rdPlan').first.click();rdready(p)
 z={'map':{'controls':controls(p),'text':rdclean(p.locator('#app')),'shot':snap(p,'map-optional')}};x['checks']['optionalTrace']=z
 # Inspect actual map and visible challenge controls, no replay of Day17 core answers.
 candidates=[v for v in p.locator('#app button:visible').all() if '挑战' in rdclean(v) or '选做' in rdclean(v)]
 z['candidates']=[{'text':rdclean(v),'attributes':v.evaluate("e=>({...e.dataset})")} for v in candidates]
 match=[v for v in candidates if v.get_attribute('data-day')=='17']
 if len(match)==1 and match[0].is_enabled():
  match[0].click();rdready(p);z['challenge']={'text':rdclean(p.locator('#app')),'shot':snap(p,'optional-open'),'controls':controls(p),'id':p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")}
 else:z['status']='NO_VISIBLE_DAY17_OPTIONAL_ENTRY_WITHOUT_REPLAY'
 ready_profile(p);return {'oldMathExact':retained(m,raw_events(p,KEY)),'oldReadingExact':retained(r,raw_events(p,RKEY)),'optionalReached':bool(z.get('challenge'))}
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  files=list(Path('/tmp/d-latest').rglob('d2-profile-storage.json' if CASE in ['ra','rb'] else 'd2-day17-complete-storage.json'));assert len(files)==1
  st=json.loads(files[0].read_text());ctx=b.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True,record_har_path=str(OUT/'network.har') if CASE=='network' else None)
  p=ctx.new_page();p.set_default_timeout(30000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident(p)
  if CASE in ['ra','rb']:section('fact',reading_fact)
  elif CASE=='network':section('network',network)
  elif CASE=='optional':section('optional',optional_projection)
  x['identityAfter']=ident(p);ctx.storage_state(path=str(OUT/'d2-shared-residual-storage.json'));ctx.close();b.close()
finally:
 srv.shutdown();(OUT/'d2-shared-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_RESIDUAL '+json.dumps({'engine':ENGINE,'case':CASE,'checks':list(x['checks']),'errors':x['errors']},ensure_ascii=False),flush=True)
