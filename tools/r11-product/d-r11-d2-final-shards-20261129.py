"""D2 remaining scopes only; use actual saved synthetic profiles and visible controls."""
import time,os,json,re,hashlib,traceback
from pathlib import Path
from fractions import Fraction
exec(Path('tools/r11-product/d-v3-public-natural-only-20261128.py').read_text().split('# Only uncovered public widths')[0].replace('fcef9785308363379b028129871c92700e1f93d4','332d77be9616b0905cc20d55faf38bd7cffecde2'))
CASE=os.environ['D_CASE'];KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1';FORMAL='332d77be9616b0905cc20d55faf38bd7cffecde2'
x={'formal':FORMAL,'case':CASE,'engine':ENGINE,'checks':{},'errors':[]}
def raw(k):
 s=p.evaluate('k=>localStorage.getItem(k)',k);return json.loads(s) if s else {}
def events(k):
 d=raw(k)
 return d.get('rtm1',{}).get('eventsById',{}) if k==KEY else {e['id']:e for e in d.get('events',[])}
def ident():
 r=p.request.get(PUB+'index.html?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});h=hashlib.sha256(r.body()).hexdigest()
 assert r.ok and h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest();return h
def capture(n):
 return {'text':p.locator('#app').inner_text(),'controls':controls(p),'shot':snap(p,n)}
def step(n,fn):
 try:x['checks'][n]=fn()
 except Exception as e:
  x['errors'].append(n+': '+repr(e))
  x['checks'][n]={'status':'PARTIAL','error':repr(e)}
  try:x['checks'][n]['last']=capture(n+'-error')
  except:pass
 finally:
  (OUT/'d2-final-shards.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def click(a):
 q=loc(p,a);assert q.count() and q.first.is_enabled(),(a,controls(p));q.first.click();ready(p)
def rdclick(a):
 q=loc(p,a);assert q.count() and q.first.is_enabled(),(a,controls(p));q.first.click();rdready(p)
def reading_capture(n):
 z=capture(n);z['report']=rdstate(p)['report'];z['session']=rdstate(p)['snapshot'].get('session');return z
def current_rd():
 return p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return c?{id:c.question.id,day:c.session.day,purpose:c.session.purpose,material:c.material.id}:null}")
def reading_cont():
 b=events(RKEY);m=events(KEY);reading_home(p);z={'entry':reading_capture('read-entry')}
 q=loc(p,'rdResume')
 if q.count() and q.first.is_enabled():rdclick('rdResume')
 else:
  z['stop']='NO_SAVED_VISIBLE_RESUME';return z
 z['initial']=current_rd();z['initialUI']=reading_capture('read-resumed')
 if z['initial'] is None:return z
 prior={e.get('questionId') for e in b.values() if e.get('type')=='attempt'}
 if z['initial']['id'] in prior and loc(p,'rdNext').count() and loc(p,'rdNext').first.is_enabled():rdclick('rdNext')
 q=current_rd();z['current']=q;z['before']=reading_capture('read-next')
 if q and q['id'] not in prior:
  if loc(p,'rdReadDone').count() and loc(p,'rdReadDone').first.is_enabled():rdclick('rdReadDone')
  q=current_rd();z['questionUI']=reading_capture('read-question')
  options=loc(p,'rdPick');z['options']=[rdclean(v) for v in options.all()]
  # Previously independently frozen D17 Q3. Do not guess a different task.
  if q and q['id']=='R2-S17-3' and ('长闪' in z['questionUI']['text'] and '短闪' in z['questionUI']['text']):
   hits=[v for v in options.all() if norm(rdclean(v))==norm('长闪、长闪')]
   assert len(hits)==1
   hits[0].click();rdclick('rdSubmit')
   p.wait_for_function("id=>window.__AMC8_ReadingRuntime.snapshot().events.some(e=>e.type==='attempt'&&e.questionId===id)",arg=q['id'],timeout=20000)
   z['derivation']='两次闪光总数4，短闪1、长闪2，只有2+2。';z['after']=reading_capture('read-new-answer')
   z['newAttempts']=[e for k,e in events(RKEY).items() if k not in b and e.get('type')=='attempt']
   assert len(z['newAttempts'])==1 and z['newAttempts'][0]['correct']
   if loc(p,'rdNext').count() and loc(p,'rdNext').first.is_enabled():rdclick('rdNext');z['nextAfter']=reading_capture('read-follow')
  else:z['stop']='NEW_PROMPT_FROZEN_FOR_INDEPENDENT_DERIVATION'
 else:z['stop']='NO_NEW_UNANSWERED_QUESTION'
 z['oldReadingExact']=retained(b,events(RKEY));z['oldMathExact']=retained(m,events(KEY))
 assert z['oldReadingExact'] and z['oldMathExact']
 return z
def access_layout():
 # Distinct saved actual reading page. No simulated audio counted as heard.
 if not p.evaluate("Boolean(window.__AMC8_ReadingRuntime)"):reading_home(p)
 z={'viewports':[]};b=events(RKEY)
 for w,h in [(1180,820),(820,1180)]:
  p.set_viewport_size({'width':w,'height':h})
  v=p.evaluate("""()=>{let root=document.querySelector('#app'),vis=e=>!!e.getClientRects().length;let buttons=[...root.querySelectorAll('button,input,[tabindex]')].filter(vis),ruby=[...root.querySelectorAll('ruby')].filter(vis);return {width:document.documentElement.clientWidth,scrollWidth:document.documentElement.scrollWidth,buttons:buttons.map(e=>{let r=e.getBoundingClientRect();return {action:e.dataset.action,label:e.getAttribute('aria-label')||e.innerText,rect:[r.x,r.y,r.width,r.height],disabled:e.disabled}}).slice(0,100),ruby:ruby.slice(0,120).map(e=>{let a=e.getBoundingClientRect(),rt=e.querySelector('rt'),b=rt?.getBoundingClientRect();return {text:e.innerText,rect:[a.x,a.y,a.width,a.height],rt:b?[b.x,b.y,b.width,b.height]:null,font:getComputedStyle(e).fontSize}}),bodyFont:getComputedStyle(root).fontSize}}""")
  v['viewport']=[w,h];v['shot']=snap(p,'reading-width-'+str(w));z['viewports'].append(v)
 p.set_viewport_size({'width':1024,'height':768})
 # Actual browser keyboard tab navigation, not simulated OS settings.
 focus=[]
 for _ in range(12):
  p.keyboard.press('Tab')
  focus.append(p.evaluate("""()=>{let e=document.activeElement;return {tag:e.tagName,action:e.dataset.action,label:e.getAttribute('aria-label')||e.innerText,visible:!!e.getClientRects().length,outline:getComputedStyle(e).outlineStyle}}"""))
 z['focus']=focus;z['oldEventsExact']=retained(b,events(RKEY))
 return z
def parent():
 ready_profile(p);m=events(KEY);r=events(RKEY);a=active(p);math_home(p)
 q=loc(p,'progress')
 if q.count() and q.first.is_enabled():click('progress')
 else:raise RuntimeError('no visible parent progress entry')
 z={'mathParent':capture('parent-math'),'mathRecord':state_report(p)}
 # Capture actual queue sources and links, not just counts. Use existing parent read-only route.
 h=loc(p,'rtmHistory')
 if h.count() and h.first.is_enabled():click('rtmHistory');z['history']=capture('parent-history')
 q=loc(p,'rtmReview')
 if q.count() and q.first.is_enabled():click('rtmReview');z['review']=capture('parent-review')
 q=loc(p,'rtmReturn')
 if q.count() and q.first.is_enabled():click('rtmReturn')
 z['oldExactAfterParent']=retained(m,events(KEY))
 reading_home(p);rdclick('rdParent');z['readingParent']=reading_capture('parent-reading')
 z['privacyText']=p.locator('#app').inner_text()
 if loc(p,'rdHome').count() and loc(p,'rdHome').first.is_enabled():rdclick('rdHome')
 ready_profile(p);z['sameMathAttempt']=active(p)==a;z['oldMathExact']=retained(m,events(KEY));z['oldReadingExact']=retained(r,events(RKEY))
 assert z['oldMathExact'] and z['oldReadingExact']
 return z
def math_new():
 ready_profile(p);m=events(KEY);r=events(RKEY);a=active(p);z={'before':a,'start':capture('math-start')}
 if not p.locator('[data-rtm-task]').is_visible():
  q=loc(p,'rtmConnectedResume')
  if q.count() and q.first.is_enabled():click('rtmConnectedResume')
 wait_task(p);a=active(p);z['restored']=a
 if a['submissionOrdinal']:
  if not next_task(p):
   z['stop']='NO_NEW_VISIBLE_NEXT';return z
  a=active(p)
 z['new']=a;z['newUI']=capture('math-new')
 assert a['submissionOrdinal']==0 and not any(e.get('attemptId')==a['attemptId'] and e.get('type')=='response_submitted' for e in m.values())
 f=expected.get(a['id'])
 if not f or not fingerprint(p,f):z['stop']='NO_EXACT_FROZEN_EXPECTATION';return z
 z['frozenDerivation']=f.get('derivation')
 # For R-A / P-A access only, then actual new answer. R-B/R-D targeted wrong/hint/retry.
 if CASE=='ra' and loc(p,'rtmRead').count():
  click('rtmRead');z['read']=capture('math-read')
  if loc(p,'rtmStop').count():click('rtmStop');z['stopSpeech']=capture('math-stop')
 if CASE in ('rb','rd'):
  opts=p.locator('[data-rtm-task] [data-action=rtmChoice]:visible')
  wrong=next((v.inner_text() for v in opts.all() if norm(v.inner_text())!=norm(f['answer'])),None)
  if wrong is not None:
   z['wrong']=submit_label(p,f,wrong);z['wrongUI']=capture('wrong')
   assert z['wrong']['feedback']['outcome']=='INCORRECT'
   q=loc(p,'rtmHint')
   if q.count() and q.first.is_enabled():click('rtmHint');z['hint']=capture('hint')
   p.reload(wait_until='domcontentloaded');ready(p);z['hintReload']=active(p)
   if loc(p,'rtmRetry').count():click('rtmRetry')
 z['answer']=submit_label(p,f,f['answer']);z['answerUI']=capture('math-answer')
 assert z['answer']['feedback']['outcome']=='VERIFIED'
 z['newEvents']=[e for k,e in events(KEY).items() if k not in m]
 p.reload(wait_until='domcontentloaded');ready(p);z['afterReload']=active(p)
 z['sameAttempt']=z['afterReload']==z['answer'];z['oldMathExact']=retained(m,events(KEY));z['oldReadingExact']=retained(r,events(RKEY))
 assert z['sameAttempt'] and z['oldMathExact'] and z['oldReadingExact']
 return z
def original_state():
 return p.evaluate("""()=>{let s=topicSession(),t=playerTask(),w=s?.items?.[s.cursor]?.draft?.work;return {id:t?.id,cursor:s?.cursor,total:s?.total,sessionId:s?.id,topicIds:t?.competition?.topicIds||t?.topicIds,recipe:t?.competition?.recipe,signature:t?.competition?.signature,structure:t?.competition?.structureKey,help:w?.scopes?.main?.help,input:w?.scopes?.main?.input,answerState:w?.scopes?.main?.answerState,active:w?.activeScopeId,items:s?.items?.map(v=>({id:v.taskId,passed:v.passed,skipped:v.skipped})),attempts:saved.competition?.attempts||[]}}""")
def only_original():
 for code,want in [('AMC8',False),('original',True)]:
  q=p.locator('[data-action=sourceToggle][data-code="'+code+'"]:visible')
  if not q.count():
   more=p.get_by_text('细化已掌握知识 / 指定真题',exact=True)
   if more.count():more.click();ready(p)
   q=p.locator('[data-action=sourceToggle][data-code="'+code+'"]:visible')
  assert q.count()
  if (q.first.get_attribute('aria-pressed')=='true')!=want:q.first.click();ready(p)
def transit():
 # Use authored values only to traverse the new normal supply/refresh behavior.
 # No independent mathematics or holdout credit from these actions.
 t=p.evaluate("()=>{let t=playerTask();return {id:t.id,index:t.answer,value:t.competition?.answer}}")
 q=loc(p,'competitionPick')
 if q.count():
  hit=p.locator('[data-action=competitionPick][data-index="'+str(t['index'])+'"]:visible');assert hit.count()==1;hit.click()
 else:
  q=p.locator('[data-competition-input="main"]:visible')
  if q.count()!=1:q=p.locator('#app input:visible')
  assert q.count()==1 and t['value'] is not None;q.fill(str(t['value']))
 click('check')
def restore_orig(old):
 p.reload(wait_until='domcontentloaded');ready(p)
 q=loc(p,'topicResume')
 if q.count() and q.first.is_enabled():click('topicResume')
 now=original_state();assert now['sessionId']==old['sessionId'] and now['id']==old['id'],(old,now)
 return now
def cold_supply():
 math_home(p);topics=['G02'] if CASE=='single' else ['A01','A02']
 select_scope(p,topics);only_original();z={'scope':selected(p),'sources':raw(KEY).get('topicPractice',{}).get('sourceIds'),'entry':capture('cold-entry'),'rows':[]}
 x['checks']['coldSupply']=z;click('topicStart');start=original_state();z['start']=start
 assert start['id'] and start['cursor']==0
 for i in range(10):
  before=original_state();row={'before':before,'ui':capture('cold-'+str(i)+'-before'),'credit':'NAVIGATION_STIMULUS_ONLY'};z['rows'].append(row)
  if i==0:
   q=loc(p,'competitionPick');inp=p.locator('[data-competition-input="main"]:visible')
   if q.count():q.first.click()
   elif inp.count()==1:inp.fill('１２／３')
   else:raise RuntimeError('no actual input')
   draft=original_state();row['draft']=draft;row['draftReload']=restore_orig(draft)
   assert row['draftReload']['input']==draft['input']
  if i==1 and loc(p,'competitionHint').count():
   click('competitionHint');h=original_state();row['hint']=h;row['hintReload']=restore_orig(h)
   assert row['hintReload']['help']==h['help']
  transit();after=original_state();row['after']=after;row['afterUI']=capture('cold-'+str(i)+'-after')
  if i==2:
   p.reload(wait_until='domcontentloaded');ready(p);q=loc(p,'topicResume')
   if q.count() and q.first.is_enabled():click('topicResume')
   now=original_state();row['correctReload']=now;assert now['sessionId']==after['sessionId'] and now['cursor'] in (i,i+1)
   if now['cursor']==i+1:continue
  if i<9:
   q=loc(p,'next')
   if not q.count() or not q.first.is_enabled():row['stop']='NO_NEXT';break
   click('next')
 z['end']=original_state();z['uniqueIds']=len(set(v['before']['id'] for v in z['rows']))
 return z
def cold_continue():
 ready_profile(p);q=loc(p,'topicResume')
 if q.count() and q.first.is_enabled():click('topicResume')
 first=original_state();assert first['sessionId']=='1795966459731-dm36fs' and first['cursor']==3 and first['id']=='COMP-1DB721F0',first
 z={'start':first,'rows':[],'oldAttemptsExact':True};x['checks']['coldSupplyContinuation']=z
 old={v['submissionKey']:v for v in first['attempts']};assert len(old)==3
 for i in range(3,10):
  before=original_state();row={'before':before,'ui':capture('cold-continued-'+str(i)),'credit':'NAVIGATION_STIMULUS_ONLY'};z['rows'].append(row)
  assert before['sessionId']==first['sessionId'] and before['cursor']==i and before['answerState']!='correct'
  if i==3:
   q=loc(p,'competitionPick')
   if q.count()>1:
    t=p.evaluate("()=>playerTask().answer");wrong=q.nth((int(t)+1)%q.count());wrong.click();click('check');row['wrong']=original_state()
    assert row['wrong']['answerState']!='correct'
    p.reload(wait_until='domcontentloaded');ready(p);q=loc(p,'topicResume')
    if q.count() and q.first.is_enabled():click('topicResume')
    row['wrongReload']=original_state();assert row['wrongReload']['id']==before['id'] and row['wrongReload']['input']==row['wrong']['input']
  transit();after=original_state();row['after']=after;assert after['answerState']=='correct'
  assert retained(old,{v['submissionKey']:v for v in after['attempts']})
  if i<9:
   q=loc(p,'next')
   if not q.count() or not q.first.is_enabled():row['stop']='NO_NEXT';break
   click('next')
 z['end']=original_state();z['uniqueIds']=len(set(v['id'] for v in z['end']['items']));z['oldAttemptsExact']=retained(old,{v['submissionKey']:v for v in z['end']['attempts']})
 return z
def identity_extra():
 # Prior exact 9 entries retained; only remaining five manifest entries + historical manifest/index.
 manifest=json.loads((ROOT/'muse/rc79/manifest.json').read_text())
 known={'index.html','source/index.html','amc8/index.html','academy/index.html','qa/index.html','qa/normal/index.html','qa/history/index.html','muse/rc79/maintenance.html'}
 names=[n for n in manifest['entryFiles'] if n not in known]+['muse/rc79/manifest.json','muse/rc68/acceptance-index.json']
 out=[]
 for n in names:
  rr=p.request.get(PUB+n+'?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'},timeout=30000)
  h=hashlib.sha256(rr.body()).hexdigest();want=hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
  v={'path':n,'url':rr.url,'status':rr.status,'sha256':h,'expected':want,'match':h==want,'headers':rr.headers,'time':time.time()}
  if n.endswith('.html'):
   p.goto(PUB+n,wait_until='domcontentloaded');v['text']=p.locator('body').inner_text()[:2000];v['shot']=snap(p,n.replace('/','-'))
  out.append(v)
 return out
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  kw={'viewport':{'width':1024,'height':768},'has_touch':True,'accept_downloads':True,'record_video_dir':str(OUT/'video')}
  if CASE not in ('single','dual','identity'):
   paths=list(Path('/tmp/d-latest').rglob('*-storage.json'));assert len(paths)==1,paths
   kw['storage_state']=json.loads(paths[0].read_text())
  ctx=b.new_context(**kw);p=ctx.new_page();p.set_default_timeout(15000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '家长' in d.message else d.dismiss())
  x['identityBefore']=ident()
  if CASE=='identity':step('missingPublicIdentity',identity_extra)
  elif CASE in ('single','dual'):step('coldSupply',cold_supply)
  elif CASE=='dual-saved':step('coldSupplyContinuation',cold_continue)
  else:
   ready_profile(p);bm=events(KEY);br=events(RKEY)
   step('readingContinuation',reading_cont);step('readingLayout',access_layout);step('mathNew',math_new);step('parentScope',parent)
   ready_profile(p);x['oldMathExact']=retained(bm,events(KEY));x['oldReadingExact']=retained(br,events(RKEY))
  x['identityAfter']=ident();ctx.storage_state(path=str(OUT/'d2-final-shards-storage.json'));ctx.close();b.close()
except Exception as e:x['errors'].append(repr(e))
finally:
 srv.shutdown();(OUT/'d2-final-shards.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_FINAL_SHARDS '+json.dumps({'case':CASE,'engine':ENGINE,'checks':{k:({kk:v[kk] for kk in ('status','stop','oldMathExact','oldReadingExact','sameAttempt','sameMathAttempt','uniqueIds') if kk in v} if isinstance(v,dict) else v) for k,v in x['checks'].items()},'errors':x['errors']},ensure_ascii=False),flush=True)
