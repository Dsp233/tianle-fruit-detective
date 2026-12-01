"""Continue only outstanding D2 assertions on the current published product.
No product changes, no clock edits, no replay of previous answers."""
import os,json,time,hashlib,traceback
from pathlib import Path
OLD='167981868986a3ee8c63de294565c6055daa9b5e'
FORMAL='2cd04c699904ed252a774f4f2cb2dc211f6da4c3'
D=Path('tools/r11-product')
res=(D/'d-r11-d2-residual-20261130.py').read_text().split('\ntry:\n with sync_playwright() as pw:')[0]
exec(res.replace(OLD,FORMAL))
src=(D/'d-r11-d2-final-internal-20261130.py').read_text().split('\ntry:\n with sync_playwright() as pw:')[0]
exec('\n'.join(src.splitlines()[3:]).replace(OLD,FORMAL))
x={'formal':FORMAL,'case':CASE,'engine':ENGINE,'checks':{},'errors':[]}
def identity_exact():
 z={}
 for path in ('index.html','amc8/index.html','source/index.html','qa/index.html'):
  q=p.request.get(PUB+path+'?d2delta='+str(time.time_ns()),headers={'Cache-Control':'no-cache'})
  assert q.ok,(path,q.status)
  h=hashlib.sha256(q.body()).hexdigest()
  assert h==hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),path
  z[path]=h
 q=p.request.get(PUB+'amc8-g1-release.json?d2delta='+str(time.time_ns()))
 assert q.ok and q.json()['sourceSha']==FORMAL
 return z
def remote_zoom():
 # Remote WebKit engine test, not Safari system settings or a real iPad.
 # A user-origin text-size proxy applied through browser automation; explicitly distinguish from native browser menu.
 rows=[];reading_home(p)
 rdclick('rdPlan')
 q=loc(p,'rdStart');assert q.count()
 q.first.click();rdready(p)
 def measure(label,which):
  v=p.evaluate("""()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,visualScale:visualViewport.scale,items:[...document.querySelectorAll('#app button,#app input,#app .rd-char,#app .task-title')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action||null,text:(e.innerText||e.getAttribute('aria-label')||'').slice(0,80),rect:e.getBoundingClientRect().toJSON(),font:getComputedStyle(e).fontSize,disabled:!!e.disabled}))})""")
  v.update(label=label,module=which,shot=snap(p,label))
  rows.append(v)
 def scaling(module):
  for pct in (100,150,200):
   p.evaluate("pct=>{document.documentElement.style.webkitTextSizeAdjust=pct+'%';document.documentElement.style.textSizeAdjust=pct+'%'}",pct)
   measure(module+'-text-adjust-'+str(pct),module)
  p.evaluate("()=>{document.documentElement.style.removeProperty('-webkit-text-size-adjust');document.documentElement.style.removeProperty('text-size-adjust')}")
 scaling('reading')
 p.goto(PUB+'qa/?familyId=outsideAngle&configuration=outsideAngle&seed=13&generatorRevision=3',wait_until='domcontentloaded');ready(p);p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000)
 old=work()
 scaling('math')
 assert work()['attempts']==old['attempts']
 return {'rows':rows,'limit':'WebKit automated CSS text-size-adjust proxy only; no desktop Safari preference or physical pinch claim','noMathSubmissions':True}
def perf_access():
 # New non-graded cold task: capture request timing, concurrent requests, bytes, keyboard and contrast.
 reqs=[];finished=[];pending=set();peak=0;heap=[];ops=[]
 def started(q):
  nonlocal peak
  pending.add(q);peak=max(peak,len(pending));reqs.append({'url':q.url,'type':q.resource_type,'at':time.monotonic()})
 def done(q):
  pending.discard(q)
  try:finished.append({'url':q.url,'sizes':q.sizes(),'timing':q.timing,'status':q.response().status if q.response() else None})
  except Exception as e:finished.append({'url':q.url,'error':repr(e)})
 p.on('request',started);p.on('requestfinished',done);p.on('requestfailed',lambda q:pending.discard(q))
 t=time.monotonic()
 p.goto(PUB+'qa/?familyId=chartAverage&configuration=chartAverage&seed=19&generatorRevision=3',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 cold=(time.monotonic()-t)*1000;before=work()
 def sample(label):
  h=p.evaluate("()=>performance.memory?{used:performance.memory.usedJSHeapSize,total:performance.memory.totalJSHeapSize}:null")
  if h:heap.append(h)
  return p.evaluate("""()=>{let e=document.activeElement,s=getComputedStyle(e);return {action:e.dataset.action||null,tag:e.tagName,accessibleName:e.getAttribute('aria-label')||e.innerText||'',outline:s.outline,rect:e.getBoundingClientRect().toJSON()}}""")
 for i in range(20):
  t=time.monotonic();p.keyboard.press('Tab');v=sample('Tab');ops.append({'index':i,'action':'Tab','ms':(time.monotonic()-t)*1000,'focus':v})
 # Read actual computed foreground and ancestor background; don't infer contrast from transparent colors.
 contrast=p.evaluate("""()=>{let a=[];for(let e of document.querySelectorAll('#app button,#app input,#app .task-title,#app p')){if(!e.getClientRects().length)continue;let s=getComputedStyle(e),n=e,bg=null;while(n){let c=getComputedStyle(n).backgroundColor;if(c!=='rgba(0, 0, 0, 0)'&&c!=='transparent'){bg=c;break}n=n.parentElement}a.push({tag:e.tagName,action:e.dataset.action||null,text:(e.innerText||e.getAttribute('aria-label')||'').slice(0,100),foreground:s.color,background:bg,font:s.fontSize,weight:s.fontWeight,disabled:!!e.disabled,rect:e.getBoundingClientRect().toJSON()})}return a}""")
 p.wait_for_timeout(300)
 assert work()['attempts']==before['attempts']
 return {'coldMs':cold,'recipe':p.evaluate('()=>AMC8_QA.current()'),'operations':ops,'peakConcurrent':peak,'requests':reqs,'finished':finished,'heapSamples':heap,'contrastInputs':contrast,'aria':p.locator('#app').aria_snapshot(),'shot':snap(p,'performance-focus'),'scope':'20 keyboard operations on one cold task, not 20 questions; no answer or real device memory credit'}
def review_gate():
 # Continue answered P-D archive; inspect existing answer review, not another submission.
 ready_profile(p);old=raw(KEY);r0=events(RKEY)
 math_home(p);click('topicResume')
 steps=[]
 for i in range(8):
  v=work();steps.append({'id':v['id'],'state':v['scopes']['main']['answerState']})
  if v['scopes']['main']['answerState']=='correct':break
  if loc(p,'topicPrevious').count() and loc(p,'topicPrevious').first.is_enabled():click('topicPrevious')
  else:break
 assert v['scopes']['main']['answerState']=='correct',steps
 a=work();z={'steps':steps,'before':a,'beforeUI':cap('answered-before')}
 if loc(p,'competitionShowSolution').count():click('competitionShowSolution');z['solution']=cap('answered-review')
 else:raise AssertionError('no review control')
 p.reload(wait_until='domcontentloaded');ready(p)
 if loc(p,'topicResume').count() and loc(p,'topicResume').first.is_enabled():click('topicResume')
 for i in range(8):
  v=work()
  if v['id']==a['id']:break
  if loc(p,'topicPrevious').count() and loc(p,'topicPrevious').first.is_enabled():click('topicPrevious')
  else:break
 z['after']=v;z['afterUI']=cap('answered-after-reload')
 z['identityExact']=v['id']==a['id'];z['answerExact']=v['scopes']['main']['answerState']==a['scopes']['main']['answerState'] and v['scopes']['main']['key']==a['scopes']['main']['key']
 now=raw(KEY);z['oldExact']=now['competition']['attempts']==old['competition']['attempts'] and now['competition']['extensions']==old['competition']['extensions'] and retained(old.get('rtm1',{}).get('eventsById',{}),events(KEY)) and retained(r0,events(RKEY))
 return z
def pd_continue():
 z=pd_final_chain()
 # Strictly do not accept empty visual or mismatched scope.
 z['figureExact']=bool(z.get('beforeFigure')) and z['beforeFigure']==z['afterFigure']==z['refreshFigure']
 return z
def parent_support():
 # Restore exact D1 C17 state, no resubmission and no synthetic record creation.
 report=json.loads(next(Path('/tmp/d-latest').rglob('d1-native-remediation.json')).read_text())
 assert report['formal']==FORMAL and not report['errors'] and report['disposition']=='OBSERVED'
 orig=report['steps'][-1]['record']; probe=next(s['active']['attemptId'] for s in report['steps'] if s['label']=='04-probe')
 parent=report['steps'][0]['active']['attemptId']; assert probe!=parent
 pe=[e for e in orig['eventsById'].values() if e.get('attemptId')==probe and e.get('type')=='response_submitted']
 assert len(pe)==2 and all(e.get('evidenceScope')=='remediation_support_only' for e in pe),pe
 ready_profile(p); before=raw(KEY); assert retained(orig['eventsById'],events(KEY))
 math_home(p); q=p.locator('#app summary').filter(has_text='家长查看').first
 if loc(p,'progress').count()==0 and q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 click('progress')
 def projection():
  return p.evaluate("""()=>[...document.querySelectorAll('[data-math-independent-errors],[data-math-support-queue]')].map(e=>({section:e.hasAttribute('data-math-independent-errors')?'independent':'support',html:e.outerHTML,text:e.innerText,links:[...e.querySelectorAll('[data-action],a')].map(q=>({action:q.dataset.action||null,id:q.dataset.id||null,code:q.dataset.code||null,href:q.getAttribute('href'),text:q.innerText,html:q.outerHTML}))}))""")
 z={'probe':probe,'parent':parent,'supportEvents':pe,'before':orig,'projection':projection(),'parentUI':cap('c17-parent-projection')}
 # Only click a native exact attempt link; a task-level link cannot prove probe identity.
 qs=p.locator('[data-math-support-queue] [data-action=rtmReview]:visible')
 z['supportReviewCandidates']=qs.evaluate_all("xs=>xs.map(e=>({html:e.outerHTML,text:e.innerText}))")
 for q in qs.all():
  if probe in q.evaluate('e=>e.outerHTML'):
   q.click();ready(p);z['review']=cap('c17-support-review');z['activeReview']=active(p);break
 z['after']=projection(); z['oldExact']=retained(orig['eventsById'],events(KEY)) and before.get('competition',{}).get('attempts')==raw(KEY).get('competition',{}).get('attempts')
 return z
def pd_figure():
 # Exact original P-D answered graphic variation; reveal only post-answer help.
 ready_profile(p); old=raw(KEY);r0=events(RKEY);s=old['topicPractice']['session'];assert s['id']=='1796007506254-qo5vc3'
 wanted='COMP-1B5050FB'
 def reach():
  if not p.evaluate("()=>typeof playerTask==='function'&&playerTask()?.id==='COMP-1B5050FB'"):
   math_home(p);click('topicResume')
   for i in range(8):
    if work()['id']==wanted:break
    click('topicPrevious')
  v=work();assert v['id']==wanted
  if not v['active'].startswith('variation:'):click('competitionIndependentVariation')
  v=work();assert v['scopes'][v['active']]['answerState']=='correct'
  return v
 def figures():
  return p.evaluate("""()=>[...document.querySelectorAll('#app svg,#app figure,#app .scene-strip-rows')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,text:e.textContent,rect:e.getBoundingClientRect().toJSON()}))""")
 z={'before':reach()}
 ext=p.locator('details.competition-extension:visible').first
 q=ext.locator('[data-action=competitionHint]:visible').first
 assert q.count() and q.is_enabled();q.click();ready(p)
 z['h1']=work();z['h1Figures']=figures();z['h1UI']=cap('pd-answered-h1')
 q=ext.locator('[data-action=competitionHintMore]:visible:enabled')
 if q.count():q.first.click();ready(p)
 z['h2']=work();z['h2Figures']=figures();z['h2UI']=cap('pd-answered-h2')
 z['preExit']=work()
 click('topicExit');z['exit']=cap('pd-figure-exit');z['return']=reach();z['returnFigures']=figures();z['returnUI']=cap('pd-figure-return')
 p.reload(wait_until='domcontentloaded');ready(p);z['reload']=reach();z['reloadFigures']=figures();z['reloadUI']=cap('pd-figure-reload')
 scope=z['preExit']['active']
 def stable(v):return {k:v['scopes'][scope][k] for k in ('input','answerState','key')}
 z['answerStable']=stable(z['preExit'])==stable(z['return'])==stable(z['reload'])
 z['helpStable']=z['preExit']['scopes'][scope]['help']==z['return']['scopes'][scope]['help']==z['reload']['scopes'][scope]['help']
 z['figureExact']=bool(z['h2Figures']) and z['h2Figures']==z['returnFigures']==z['reloadFigures']
 z['figureMarkupExact']=bool(z['h2Figures']) and [v['html'] for v in z['h2Figures']]==[v['html'] for v in z['returnFigures']]==[v['html'] for v in z['reloadFigures']]
 now=raw(KEY);z['attemptsExact']=old['competition']['attempts']==now['competition']['attempts'] and old['competition']['extensions']==now['competition']['extensions'];z['oldReadingExact']=retained(r0,events(RKEY));z['oldMathExact']=retained(old.get('rtm1',{}).get('eventsById',{}),events(KEY))
 return z
def ungraded_gate():
 # Actual ungraded original P-D current task, no new answer or hint.
 ready_profile(p);old=raw(KEY);r0=events(RKEY);math_home(p);click('topicResume')
 a=work();assert a['id']=='COMP-BA684C3A' and a['scopes']['main']['answerState']=='editing'
 def observed():
  v=work();return {'work':v,'controls':controls(p),'aria':p.locator('#app').aria_snapshot(),'visible':p.locator('#app').inner_text(),'solutionControls':p.locator('#app [data-action=competitionShowSolution]:visible').count(),'solutionText':p.locator('#app .competition-solutions:visible').count()}
 z={'before':observed(),'beforeShot':snap(p,'ungraded-before')}
 p.reload(wait_until='domcontentloaded');ready(p)
 if loc(p,'topicResume').count() and loc(p,'topicResume').first.is_enabled():click('topicResume')
 z['after']=observed();z['afterShot']=snap(p,'ungraded-after')
 z['stateExact']=z['before']['work']==z['after']['work']
 z['permissionUnchanged']=z['before']['solutionControls']==z['after']['solutionControls'] and z['before']['solutionText']==z['after']['solutionText']
 z['ungraded']=z['after']['work']['scopes']['main']['answerState']=='editing' and z['after']['solutionText']==0
 now=raw(KEY);z['oldExact']=old['competition']['attempts']==now['competition']['attempts'] and old['competition']['extensions']==now['competition']['extensions'] and retained(old.get('rtm1',{}).get('eventsById',{}),events(KEY)) and retained(r0,events(RKEY))
 return z

try:
 with sync_playwright() as pw:
  browser=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  kw={'viewport':{'width':1024,'height':768},'has_touch':True,'accept_downloads':True,'record_har_path':str(OUT/'actual.har'),'record_har_content':'omit'}
  q=list(Path('/tmp/d-latest').rglob('*-storage.json'))
  if q:
   assert len(q)==1,q;kw['storage_state']=json.loads(q[0].read_text())
  if CASE in ('pdchain','review','pdfigure','support','ungraded'):kw.update(record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  ctx=browser.new_context(**kw);p=ctx.new_page();p.set_default_timeout(18000)
  p.on('pageerror',lambda e:x['errors'].append(str(e)))
  p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '草稿' in d.message or '家长' in d.message else d.dismiss())
  x['identityBefore']=identity_exact()
  section(CASE,{'pdchain':pd_continue,'review':review_gate,'x02zoom':remote_zoom,'perf':perf_access,'support':parent_support,'pdfigure':pd_figure,'ungraded':ungraded_gate}[CASE])
  x['identityAfter']=identity_exact()
  ctx.storage_state(path=str(OUT/'d2-dec01-delta-storage.json'));ctx.close();browser.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:
 srv.shutdown();(OUT/'d2-dec01-delta.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_DEC01_DELTA '+json.dumps({'case':CASE,'errors':x['errors'],'checks':list(x['checks'])},ensure_ascii=False),flush=True)
