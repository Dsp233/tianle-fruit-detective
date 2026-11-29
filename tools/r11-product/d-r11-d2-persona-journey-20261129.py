"""Continue exact saved D2 profiles; do not replay completed questions or claim new math correctness."""
import time
from pathlib import Path
exec(Path('tools/r11-product/d-v3-public-natural-only-20261128.py').read_text().split('# Only uncovered public widths')[0].replace('fcef9785308363379b028129871c92700e1f93d4','332d77be9616b0905cc20d55faf38bd7cffecde2'))
KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1';CASE=os.environ['D_CASE'];formal='332d77be9616b0905cc20d55faf38bd7cffecde2'
x={'engine':ENGINE,'case':CASE,'formal':formal,'checks':{},'errors':[],'rows':[]}
def ident():
 r=p.request.get(PUB+'index.html?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});assert r.ok
 h=hashlib.sha256(r.body()).hexdigest();assert h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest();return h
def raw(k):
 t=p.evaluate('k=>localStorage.getItem(k)',k)
 return json.loads(t) if t else {}
def me():return raw(KEY)['rtm1']['eventsById']
def revents():return {e['id']:e for e in raw(RKEY).get('events',[])}
def cap(n):
 return {'text':p.locator('#app').inner_text(),'controls':controls(p),'shot':snap(p,n)}
def rcap(n):
 v=cap(n);v['report']=rdstate(p)['report'];v['session']=rdstate(p)['snapshot'].get('session');return v
def section(n,f):
 try:x['checks'][n]=f()
 except Exception as e:
  x['errors'].append(n+': '+repr(e))
  try:x['checks'][n]={'status':'PARTIAL','error':repr(e),'last':cap(n+'-error')}
  except:pass
def ensure_task():
 ready_profile(p)
 if not p.locator('[data-rtm-task]').is_visible():
  q=loc(p,'rtmConnectedResume')
  if q.count() and q.first.is_enabled():q.first.click();ready(p)
  else:
   q=loc(p,'rtmOpen')
   if q.count() and q.first.is_enabled():q.first.click();ready(p)
   else:p.evaluate("ExamMappingUI.handle('rtmOpen',{})")
 if not p.locator('[data-rtm-task]').is_visible():
  x['taskNavigation']=cap('math-route-not-active')
  q=loc(p,'rtmConnectedResume')
  if q.count() and q.first.is_enabled():q.first.click();ready(p)
 wait_task(p)
def restore_scope():
 ready_profile(p);a=active(p);m=me();r=revents();targets=a['profileSnapshot']['topicIds'];old=raw(KEY)['topicPractice']['selectedTopicIds']
 assert set(old)<set(targets) and len(set(targets)-set(old))==1,(old,targets)
 z={'activeBefore':a,'scopeBefore':old,'paused':cap('scope-paused')}
 math_home(p);select_scope(p,targets);z['scopeAfter']=selected(p);z['authorized']=cap('scope-restored')
 assert set(raw(KEY)['topicPractice']['selectedTopicIds'])==set(targets)
 ensure_task();z['activeAfter']=active(p);z['resumed']=cap('scope-resumed')
 assert z['activeAfter']['attemptId']==a['attemptId'] and retained(m,me()) and retained(r,revents())
 z['oldMathExact']=True;z['oldReadingExact']=True
 return z
def read_access():
 # Only new access actions; already answered Day17/64 prompts are never resubmitted.
 reading_home(p);b=revents();z={'start':cap('reading-entry')}
 resume=loc(p,'rdResume')
 if resume.count():resume.first.click();rdready(p)
 z['resume']=rcap('reading-resume')
 # Use actual returned text; prefer context 长 (cháng) in D17 or D64.
 char=[v for v in loc(p,'rdChar').all() if rdclean(v)=='长']
 if char:
  v=char[0];z['charBefore']={'text':rdclean(v),'html':v.evaluate('e=>e.outerHTML'),'context':v.evaluate('e=>e.closest(".rd-story-text")?.textContent||e.parentElement.textContent')};v.click();rdready(p);z['charClicked']=rcap('char-context')
 else:z['charMissing']=True
 # Capture actual visible read/stop/pause controls. Avoid answering known question again.
 for n in ['rdListenPanel','rdSpeakPanel','rdReadAll','rdSpeakAll','rdListenAll','rdSpeak','rdStop','rdPauseSpeech','rdPauseAudio']:
  q=loc(p,n)
  if q.count() and q.first.is_enabled():
   q.first.click();rdready(p);z[n]=rcap('reading-'+n)
 # Text fallback if action names differ: actual visible controls, exact Chinese labels.
 for i,t in enumerate(['听这一格','听全文','暂停朗读','停止朗读','再听一次','停止朗读']):
  q=[v for v in p.locator('#app button:visible').all() if norm(rdclean(v))==norm(t) and v.is_enabled()]
  if q:
   q[0].click();rdready(p);z['voice'+str(i)]=rcap('voice-'+str(i))
 z['newEvents']=[e for k,e in revents().items() if k not in b];z['oldExact']=retained(b,revents())
 return z
def reading_next():
 reading_home(p);q=loc(p,'rdResume')
 if q.count():q.first.click();rdready(p)
 b=revents();qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 prior={e.get('questionId') for e in b.values() if e.get('type')=='attempt'}
 if qid in prior and loc(p,'rdNext').count():loc(p,'rdNext').first.click();rdready(p);qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 z={'id':qid,'before':rcap('next-reading'),'prior':qid in prior}
 if qid in prior:return z
 # Only known frozen independent text reasoning, not authored answers.
 rules={'R2-S64-2':('5 厘米','3+4−2=5 厘米。'),'R2-S17-2':('不能；短长与长短都能得到 3。','1+2=2+1=3；仅凭总数无法确定顺序。'),'R2-S17-3':('长闪、长闪','总数4只有2+2，两次长闪。')}
 if qid in rules:
  val,why=rules[qid];q=[v for v in loc(p,'rdPick').all() if norm(rdclean(v))==norm(val)]
  if len(q)==1:
   q[0].click();loc(p,'rdSubmit').first.click();p.wait_for_function("id=>window.__AMC8_ReadingRuntime.snapshot().events.some(e=>e.type==='attempt'&&e.questionId===id)",arg=qid,timeout=20000);rdready(p)
   z['derivation']=why;z['after']=rcap('next-reading-answer');z['newEvents']=[e for k,e in revents().items() if k not in b];z['oldExact']=retained(b,revents())
 return z
def math_continue():
 ensure_task();m=me();r=revents();old=active(p);z={'start':old,'startUI':cap('math-start'),'steps':[]}
 x['checks']['mathTrace']=z
 # In R profiles, contrast has been answered; prefer actual related practice button when offered.
 for n in range(5 if CASE=='rc' else 2):
  a=active(p)
  if a.get('submissionOrdinal',0)==0:break
  v=loc(p,'rtmVariant');usevariant=(CASE in ['ra','rb','rd'] and n==0 and v.count() and v.first.is_enabled())
  if usevariant:v.first.click();ready(p)
  else:
   if not next_task(p):z['stop']='group completion or no next task';break
  a=active(p);wait_task(p);entry={'index':n,'before':a,'variantClicked':bool(usevariant),'ui':cap('math-new-'+str(n))}
  z['steps'].append(entry);assert a['submissionOrdinal']==0
  if any(e.get('attemptId')==a['attemptId'] and e.get('type')=='response_submitted' for e in m.values()):entry['status']='REPLAY_BLOCKED';break
  f=expected.get(a['id'])
  if not f or not fingerprint(p,f):entry['status']='NO_FROZEN_PROMPT_MATCH';break
  entry['frozenDerivation']=f.get('derivation');entry['frozenAnswer']=f['answer']
  # Actual required data table/diagram, before hint and before first submission.
  t=p.locator('[data-rtm-task]')
  entry['figures']=t.locator('figure,svg,img,table').evaluate_all("(es)=>es.map(e=>({tag:e.tagName,label:e.getAttribute('aria-label'),alt:e.getAttribute('alt'),text:e.textContent,src:e.getAttribute('src'),visible:!!e.getClientRects().length})).slice(0,30)")
  entry['preHelpFigureCount']=t.locator('[data-rtm-help-figure]:visible').count()
  # Speech is access only; never add method help for independent P-C.
  if CASE in ['ma','mb','ra'] and n==0:
   loc(p,'rtmRead').first.click();ready(p);entry['read']=cap('math-read-'+str(n));loc(p,'rtmStop').first.click();ready(p);entry['stop']=cap('math-stop-'+str(n))
  if CASE in ['rb','md','rd'] and n==0:
   # Wrong functional stimulus only when independent frozen correct label matched.
   opts=t.locator('[data-action=rtmChoice]:visible')
   wrong=next((q.inner_text() for q in opts.all() if norm(q.inner_text())!=norm(f['answer'])),None) if opts.count() else None
   if wrong is not None:
    entry['wrong']=submit_label(p,f,wrong);entry['wrongUI']=cap('math-wrong-'+str(n))
    if entry['wrong']['feedback']['outcome']=='INCORRECT':
     h=loc(p,'rtmHint');h.first.click();ready(p);entry['hint1']=cap('math-h1-'+str(n))
     h=loc(p,'rtmHint')
     if h.count()>1:h.last.click();ready(p);entry['hint2']=cap('math-h2-'+str(n))
     p.reload(wait_until='domcontentloaded');ready(p);entry['afterHintRefresh']=active(p);entry['hintRefreshUI']=cap('math-hint-reload-'+str(n))
  if loc(p,'rtmRetry').count() and entry.get('wrong'):
   loc(p,'rtmRetry').first.click();ready(p)
  entry['submitted']=submit_label(p,f,f['answer']);entry['afterUI']=cap('math-answered-'+str(n));entry['status']='OBSERVED'
  entry['newEvents']=[e for k,e in me().items() if k not in m]
  assert retained(m,me())
  if entry['submitted']['feedback']['outcome']!='VERIFIED':break
  p.reload(wait_until='domcontentloaded');ready(p);entry['reload']=active(p)
  assert entry['reload']==entry['submitted']
 # Roundtrip at same task through real user routes.
 now=active(p);m2=me();reading_home(p);r2=revents();z['readingReturn']=rcap('reading-return')
 # Parent view and exit, read-only resume. No new statistics assertion affected by R03.
 loc(p,'rdParent').last.click();rdready(p);z['parent']=rcap('parent')
 q=loc(p,'rdHome')
 if q.count():q.first.click();rdready(p);z['parentExit']=rcap('parent-exit')
 ready_profile(p);z['mathReturn']=cap('math-return');z['sameActive']=active(p)==now;z['oldMathExact']=retained(m,me());z['allMathExact']=retained(m2,me());z['oldReadingExact']=retained(r,revents());z['allReadingExact']=retained(r2,revents())
 return {'steps':len(z['steps']),'oldMathExact':z['oldMathExact'],'allMathExact':z['allMathExact'],'oldReadingExact':z['oldReadingExact'],'sameActive':z['sameActive']}
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  f=next(Path('/tmp/d-latest').rglob('*-storage.json'));st=json.loads(f.read_text())
  ctx=b.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True,record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.set_default_timeout(20000);p.on('pageerror',lambda e:x['errors'].append(str(e)));p.on('dialog',lambda d:d.accept() if '家长' in d.message else d.dismiss())
  x['identityBefore']=ident();ready_profile(p);base=me();rb=revents()
  if CASE=='rd':section('readingNext',reading_next)
  section('restoreScope',restore_scope)
  if x['checks'].get('restoreScope',{}).get('oldMathExact'):section('mathPath',math_continue)
  ready_profile(p);x['final']={'mathBefore':len(base),'mathAfter':len(me()),'oldMathExact':retained(base,me()),'oldReadingExact':retained(rb,revents()),'active':active(p),'newReading':[e for k,e in revents().items() if k not in rb]}
  x['identityAfter']=ident();ctx.storage_state(path=str(OUT/'d2-persona-journey-storage.json'));ctx.close();b.close()
finally:
 srv.shutdown();(OUT/'d2-persona-journey.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_PERSONA_JOURNEY '+json.dumps({'case':CASE,'checks':list(x['checks']),'errors':x['errors']},ensure_ascii=False),flush=True)
