"""Only still-missing D2 assertions, original saved profiles; no repeated accepted submissions."""
import os, json, hashlib, time, traceback, re, math
from pathlib import Path
from fractions import Fraction as F
P=Path('tools/r11-product')
FORMAL='2cd04c699904ed252a774f4f2cb2dc211f6da4c3'
# Reuse the established native UI harness, update only the actual frozen release identity.
s=(P/'d-r11-d2-final-internal-20261130.py').read_text().split('\ntry:\n with sync_playwright() as pw:')[0]
old=(P/'d-r11-d2-residual-20261130.py').read_text().split('\ntry:\n with sync_playwright() as pw:')[0].replace('167981868986a3ee8c63de294565c6055daa9b5e',FORMAL)
exec(old)
# Retain the existing case helpers without re-running their previous tests.
exec(s[s.index('\nimport collections'):])
from fractions import Fraction as F
# Import only the previously reviewed independent prompt-based solver, not its run loop.
oldpc=(P/'d-r11-d2-pc-original-20261129.py').read_text()
exec(oldpc[oldpc.index('def solve(q):'):oldpc.index('def save():')])
x={'formal':FORMAL,'case':CASE,'engine':ENGINE,'checks':{},'errors':[]}
def save():
 (OUT/'d2-dec01-continuation.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def ident2():
 paths=['index.html','amc8/index.html','source/index.html','qa/index.html']
 result={}
 for name in paths:
  q=p.request.get(PUB+name+'?d2dec='+str(time.time_ns()),headers={'Cache-Control':'no-cache'},timeout=30000)
  h=hashlib.sha256(q.body()).hexdigest(); assert q.ok and h==hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),(name,q.status,h)
  result[name]=h
 receipt=p.request.get(PUB+'amc8-g1-release.json?d2dec='+str(time.time_ns()),timeout=30000);assert receipt.ok and receipt.json()['sourceSha']==FORMAL
 result['sourceSha']=receipt.json()['sourceSha'];return result
def current():
 return p.evaluate("""()=>{let t=playerTask(),s=topicSession(),c=t?.competition,w=s?.items?.[s.cursor]?.draft?.work?.scopes?.main;return {id:t?.id,prompt:t?.prompt,options:[...document.querySelectorAll('#app [data-action=competitionPick]')].filter(e=>e.getClientRects().length).map(e=>e.innerText),visible:document.querySelector('#app').innerText,recipe:s?.items?.[s.cursor]?.recipe,signature:c?.signature,structure:c?.structureKey,topics:c?.topicIds,session:s?.id,cursor:s?.cursor,help:w?.help,answerState:w?.answerState,identity:t?CompetitionIdentity.key(t):null,eligibility:t?SourceCatalog.taskEligibility(t,SourceCatalog.profile(s)):null,routes:t?SourceCatalog.taskRoutes(t).map(r=>({id:r.id,requiredSkills:r.requiredSkills,directSkills:r.directSkills,unverifiedKnowledge:r.unverifiedKnowledge})):[]}}""")
def full():
 return p.evaluate("""()=>{let s=topicSession(),t=playerTask(),w=s?.items?.[s.cursor]?.draft?.work;return {id:t?.id,session:s?.id,cursor:s?.cursor,work:w,attempts:saved.competition?.attempts||[],extensions:saved.competition?.extensions||[]}}""")
def old_exact(base,rd):
 n=raw(KEY);return {'legacy':retained({str(i):v for i,v in enumerate(base.get('attempts',[]))},{str(i):v for i,v in enumerate(n.get('attempts',[]))}),'rtm':retained(base.get('rtm1',{}).get('eventsById',{}),events(KEY)),'reading':retained(rd,events(RKEY)),'competition':n.get('competition',{}).get('attempts',[])[:len(base.get('competition',{}).get('attempts',[]))]==base.get('competition',{}).get('attempts',[]),'extensions':n.get('competition',{}).get('extensions',[])[:len(base.get('competition',{}).get('extensions',[]))]==base.get('competition',{}).get('extensions',[])}
def graph():
 return p.evaluate("""()=>[...document.querySelectorAll('#app details.competition-extension svg,#app details.competition-extension figure,#app details.competition-extension [role=img],#app details.competition-extension img')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,text:e.textContent,rect:e.getBoundingClientRect().toJSON()}))""")
def pdchain2():
 ready_profile(p);base=raw(KEY);r0=events(RKEY);rstart=raw(RKEY)['session'];sid=base['topicPractice']['session']['id'];assert sid=='1796007506254-qo5vc3'
 z={'session':sid,'readingSession':rstart['id'],'steps':[]};x['checks'][CASE]=z;save()
 wanted='COMP-1B5050FB'
 def reach(label):
  math_home(p)
  q=loc(p,'topicResume');assert q.count() and q.first.is_enabled(),controls(p);q.first.click();ready(p)
  for _ in range(10):
   v=full();z['steps'].append({'label':label,'id':v['id'],'cursor':v['cursor'],'scope':v['work']['activeScopeId']});save()
   if v['id']==wanted:
    if not v['work']['activeScopeId'].startswith('variation:') and loc(p,'competitionIndependentVariation').count():click('competitionIndependentVariation');v=full()
    scope=v['work']['activeScopeId'];assert scope.startswith('variation:') and v['work']['scopes'][scope]['answerState']=='correct',v
    return v
   q=loc(p,'topicPrevious')
   if q.count() and q.first.is_enabled():q.first.click();ready(p)
   else:raise AssertionError(('target unavailable from native cursor',controls(p)))
  raise AssertionError('target not reached')
 z['before']=reach('initial');z['beforeFigure']=graph();z['beforeUI']=cap('pd-before');save()
 click('topicExit');z['exit']=cap('pd-exit')
 reading_home(p);q=loc(p,'rdResume')
 if q.count() and q.first.is_enabled():q.first.click();rdready(p)
 s=rdstate(p)['snapshot'].get('session');assert s and s['id']==rstart['id'],s
 z['readingResume']=cap('pd-reading-resume');z['readingRestored']=s
 # Actual separate tab, read-only reading entry then return to original tab.
 other=p.context.new_page()
 try:
  other.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(other);z['secondReading']=other.locator('#app').inner_text()[:4000]
 finally:other.close()
 q=loc(p,'home')
 if q.count() and q.first.is_enabled():q.first.click();ready(p)
 else:
  p.locator('header [data-action=home]:visible').first.click();ready(p)
 z['mathReturn']=cap('pd-math-return')
 z['after']=reach('return');z['afterFigure']=graph();z['afterUI']=cap('pd-after');save()
 p.reload(wait_until='domcontentloaded');ready(p);z['refresh']=reach('refresh');z['refreshFigure']=graph();z['refreshUI']=cap('pd-refresh')
 scope=z['before']['work']['activeScopeId'];a,b,c=[z[k]['work']['scopes'][scope] for k in ('before','after','refresh')]
 z['stableFields']={k:a.get(k)==b.get(k)==c.get(k) for k in ('input','help','answerState','lastSubmissionKey','attemptIds','sketch','feedback')}
 z['allRecordsExact']=old_exact(base,r0);z['sameAttempts']=z['before']['attempts']==z['after']['attempts']==z['refresh']['attempts'] and z['before']['extensions']==z['after']['extensions']==z['refresh']['extensions']
 z['sameGraph']=bool(z['beforeFigure']) and [a['html'] for a in z['beforeFigure']]==[a['html'] for a in z['afterFigure']]==[a['html'] for a in z['refreshFigure']]
 assert all(z['stableFields'].values()) and all(z['allRecordsExact'].values()) and z['sameAttempts'];return z
def actual_original_scope(targets):
 original_home();select_scope(p,targets)
 assert raw(KEY)['topicPractice']['sourceIds']==['original']
 # Existing completed session is not reset or replayed; begin a new visible group.
 q=loc(p,'topicStart');assert q.count() and q.first.is_enabled(),controls(p)
 q.first.click();ready(p)
def fill_main(v):
 enter(str(v))
def measure_supply():
 # Continue the original P-C archive, not an unrelated fresh profile.
 ready_profile(p);base=raw(KEY);rd=events(RKEY);old=base['topicPractice']['session'];assert old['id']=='1795965102848-qpc0u3'
 targets=['A02'] if CASE=='single' else old['topicIds']
 z={'oldSession':old['id'],'targets':targets,'rows':[]};x['checks'][CASE]=z;save()
 requests=[];inflight=set();max_concurrency=[0];responses=[]
 def req(q):
  inflight.add(q);max_concurrency[0]=max(max_concurrency[0],len(inflight));requests.append({'url':q.url,'type':q.resource_type})
 def done(q):inflight.discard(q)
 p.on('request',req);p.on('requestfinished',done);p.on('requestfailed',done)
 p.on('response',lambda q:responses.append({'url':q.url,'status':q.status,'contentLength':q.headers.get('content-length')}))
 start=time.monotonic();actual_original_scope(targets);z['initialSeconds']=time.monotonic()-start
 seen={v.get('taskId') for v in old['items']}
 for i in range(10):
  q=current();row={'index':i,'before':q};z['rows'].append(row);save()
  assert q['id'] and q['id'] not in seen,(q['id'],'already attempted in old group');seen.add(q['id'])
  assert q['answerState']=='editing' and q['eligibility']['eligible'],q
  val,why=solve(q);row['derived']=val;row['derivation']=why;save()
  n=len(raw(KEY).get('competition',{}).get('attempts',[]));start=time.monotonic()
  fill_main(val);click('check');row['responseSeconds']=time.monotonic()-start
  after=raw(KEY).get('competition',{}).get('attempts',[])
  assert len(after)==n+1 and after[-1].get('correct') and after[-1].get('firstAttempt'),after[-1:]
  row['event']=after[-1];row['after']=current();row['shot']=snap(p,CASE+'-'+str(i));row['oldExact']=old_exact(base,rd);assert all(row['oldExact'].values());save()
  if i<9:
   start=time.monotonic();click('next');row['nextSeconds']=time.monotonic()-start
 z['network']={'requests':requests,'responses':responses,'maxConcurrent':max_concurrency[0],'heap':p.evaluate("()=>performance.memory?{used:performance.memory.usedJSHeapSize,total:performance.memory.totalJSHeapSize}:null"),'navigation':p.evaluate("()=>performance.getEntriesByType('resource').map(e=>({name:e.name,transferSize:e.transferSize,encodedBodySize:e.encodedBodySize,duration:e.duration}))")}
 z['oldExact']=old_exact(base,rd);return z
def relation_values(q):
 # Derive from the actual visible quantities, not generator answer or hidden solution.
 t=q['prompt']+'\n'+q['visible']
 pairs=re.findall(r'得\s*(\d+)\s*分的有\s*(\d+)\s*人',t)
 if pairs:return [('得'+a+'分人数',b) for a,b in pairs[:3]]
 vals=re.findall(r'(\d+(?:/\d+|\.\d+)?)\s*(人|米|厘米|元|分|个|份|张|支|本)',q['prompt'])
 if len(vals)>=2:return [('已知'+str(i+1)+'（'+u+'）',v) for i,(v,u) in enumerate(vals[:3])]
 ns=re.findall(r'\d+',q['prompt']);return [('题干条件'+str(i+1),v) for i,v in enumerate(ns[:3])]
def sketch_actual(q):
 click('learnerSketchOpen');box=p.locator('[data-sketch-scope=main]:visible').first;vals=relation_values(q);assert len(vals)>=2,vals
 for label,val in vals[:2]:
  box.locator('[data-learner-sketch-input=labelInput]').fill(label);box.locator('[data-learner-sketch-input=valueInput]').fill(val);box.locator('[data-action=learnerSketchAdd]').click();ready(p)
 s=full()['work']['scopes']['main']['sketch'];ids=[v['id'] for v in s['nodes']];assert len(ids)>=2
 box.locator('button[data-action=learnerSketchSelect][data-code="'+ids[-2]+'"]').click();ready(p);box.locator('[data-action=learnerSketchLink]').click();ready(p);box.locator('button[data-action=learnerSketchSelect][data-code="'+ids[-1]+'"]').click();ready(p)
 s=full()['work']['scopes']['main']['sketch'];assert s['edges'];return {'values':vals,'sketch':s}
def cross_profile():
 ready_profile(p);base=raw(KEY);rd=events(RKEY);profile='B' if CASE=='crossb' else 'A';z={'profile':profile,'stages':[]};x['checks'][CASE]=z;save()
 reading_home(p);rdclick('rdPlan');prior={e.get('day') for e in rd.values() if e.get('type')=='attempt'}
 days=[(int(v.get_attribute('data-day') or 0),v) for v in loc(p,'rdStart').all() if v.is_enabled() and v.get_attribute('data-day')]
 hit=next(((d,v) for d,v in days if d>0 and d not in prior),None)
 assert hit is not None,('no unattempted eligible reading day',[d for d,v in days],list(prior))
 d,q=hit;q.click();rdready(p);z['readingDay']=d;z['reading']=cap('cross-reading-unattempted')
 if loc(p,'rdSpeakSentence').count():rdclick('rdSpeakSentence');z['sentence']=cap('cross-reading-sentence')
 # Actual story/question conditions, no repeat of previously answered reading task.
 if loc(p,'rdReadDone').count():rdclick('rdReadDone');z['readingQuestion']=cap('cross-reading-question')
 z['readSnapshot']=rdstate(p)['snapshot'];save()
 p.locator('header [data-action=home]:visible').first.click();ready(p)
 # Same restored profile; actual parent selects a known, narrower scope, no forced eligibility.
 actual_original_scope(['D02'] if CASE=='crossb' else ['A02'])
 q=current();z['math']=q;assert q['id'] and q['answerState']=='editing';val,why=solve(q);z['derivation']=why;z['answer']=val;save()
 if loc(p,'competitionRead').count():click('competitionRead');z['speechRequest']=cap('cross-math-read')
 z['graph']=sketch_actual(q);z['graphUI']=cap('cross-graph');save()
 n=len(raw(KEY).get('competition',{}).get('attempts',[]))
 if CASE=='crossb':
  choices=loc(p,'competitionPick')
  if choices.count():
   wrong=next(v for v in choices.all() if F(norm(v.inner_text()))!=F(val));wrong.click()
  else:fill_main(str(F(val)+1))
  click('check');z['wrong']=raw(KEY)['competition']['attempts'][n:];assert z['wrong'] and not z['wrong'][-1].get('correct')
  z['wrongFeedback']=cap('cross-wrong');click('competitionHint');z['H1']=cap('cross-h1')
  if loc(p,'competitionHintMore').count() and loc(p,'competitionHintMore').first.is_enabled():click('competitionHintMore');z['H2']=cap('cross-h2')
 fill_main(val);click('check');z['submissions']=raw(KEY)['competition']['attempts'][n:];z['final']=cap('cross-final')
 assert z['submissions'] and z['submissions'][-1].get('correct')
 z['oldExact']=old_exact(base,rd);assert all(z['oldExact'].values());z['readNew']=[e for k,e in events(RKEY).items() if k not in rd];z['speechEvents']=p.evaluate("()=>window.__d2Voice||[]");return z
def voice_access():
 # Additional family with a previously untested actual pre-hint speech + AX + hidden attributes conjunction.
 p.goto(PUB+'qa/?familyId=chartAverage&configuration=chartAverage&seed=2&generatorRevision=3',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z={'recipe':p.evaluate('()=>AMC8_QA.current()'),'before':full(),'pre':cap('pre'),'ax':p.locator('#app').aria_snapshot()};x['checks'][CASE]=z;save()
 z['attributes']=p.evaluate("""()=>[...document.querySelectorAll('#app [aria-label],#app [title],#app [alt],#app svg title,#app svg desc,#app [hidden],#app [aria-hidden=true],#app details:not([open])')].map(e=>({tag:e.tagName,visible:!!e.getClientRects().length,aria:e.getAttribute('aria-label'),title:e.getAttribute('title'),alt:e.getAttribute('alt'),text:e.textContent.slice(0,1000)}))""")
 q=loc(p,'competitionRead');assert q.count();q.first.click();ready(p)
 z['speechBefore']=p.evaluate("()=>window.__d2Voice")
 z['afterRead']=full();assert z['before']['work']['scopes']['main']['help']==z['afterRead']['work']['scopes']['main']['help'] and z['before']['attempts']==z['afterRead']['attempts']
 z['focus']=[]
 for i in range(40):
  p.keyboard.press('Tab');z['focus'].append(p.evaluate("""()=>{let e=document.activeElement,s=getComputedStyle(e);return {tag:e.tagName,action:e.dataset.action||null,name:e.getAttribute('aria-label')||e.innerText?.slice(0,100),color:s.color,background:s.backgroundColor,outline:s.outline,rect:e.getBoundingClientRect().toJSON()}}"""))
  if i>5 and z['focus'][-1]==z['focus'][0]:break
 z['hintAbsentBefore']=p.locator('#app [data-action=competitionReadHint]').count()==0
 click('competitionHint');z['H1']=cap('H1');z['axH1']=p.locator('#app').aria_snapshot()
 if loc(p,'competitionReadHint').count():click('competitionReadHint')
 z['speechAfter']=p.evaluate("()=>window.__d2Voice")
 if loc(p,'competitionCloseHints').count():click('competitionCloseHints')
 p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p);z['reload']=full();z['reloadAX']=p.locator('#app').aria_snapshot()
 z['attemptsExact']=z['before']['attempts']==z['reload']['attempts'];assert z['attemptsExact'];return z

def pd_hint_finish():
 ready_profile(p);base=raw(KEY);rd=events(RKEY);assert base['topicPractice']['session']['id']=='1796007506254-qo5vc3'
 wanted='COMP-BA684C3A';z={'task':wanted,'steps':[]};x['checks'][CASE]=z;save()
 def reach():
  if not p.evaluate("()=>typeof playerTask==='function'&&playerTask()?.id==='COMP-BA684C3A'"):
   math_home(p);click('topicResume')
  assert full()['id']==wanted,full()['id']
  return full()
 def mark(label):
  v=full();z['steps'].append({'label':label,'id':v['id'],'state':v['work']['scopes']['main'],'attemptCount':len(v['attempts']),'attemptsNew':v['attempts'][len(base.get('competition',{}).get('attempts',[])):],'ui':cap(label),'oldExact':old_exact(base,rd)});save()
  assert all(z['steps'][-1]['oldExact'].values())
  return v
 def refresh(label):
  before=full();p.reload(wait_until='domcontentloaded');ready(p);after=reach()
  z[label+'Exact']={k:before['work']['scopes']['main'].get(k)==after['work']['scopes']['main'].get(k) for k in ('input','answerState','lastSubmissionKey','attemptIds')}
  z[label+'HelpExact']=before['work']['scopes']['main']['help']['revealedHintIds']==after['work']['scopes']['main']['help']['revealedHintIds'] and before['work']['scopes']['main']['help']['solutionSeen']==after['work']['scopes']['main']['help']['solutionSeen']
  assert all(z[label+'Exact'].values()) and z[label+'HelpExact'] and before['attempts']==after['attempts']
  return mark(label)
 reach();q=current();assert q['answerState']=='editing' and not q['help']['solutionSeen'] and not q['help']['revealedHintIds'];assert '4/2' in q['prompt'] and '60' in q['prompt'] and '面积保持不变' in q['prompt']
 z['derivation']='面积不变，长变为4/2=2倍，宽60÷2=30；37为故意错答刺激。';z['before']=q
 n=len(full()['attempts']);mark('editing-before')
 refresh('editing-refresh');assert len(full()['attempts'])==n
 enter('37');click('check');v=mark('wrong-first');assert len(v['attempts'])==n+1 and not v['attempts'][-1]['correct'] and v['attempts'][-1]['firstAttempt']
 click('competitionHint');mark('H1');assert full()['work']['scopes']['main']['help']['revealedHintIds']
 if loc(p,'competitionHintMore').count() and loc(p,'competitionHintMore').first.is_enabled():click('competitionHintMore')
 mark('H2');assert len(full()['work']['scopes']['main']['help']['revealedHintIds'])>=2
 refresh('hints-refresh')
 click('competitionShowSolution');mark('solution');assert full()['work']['scopes']['main']['help']['solutionSeen']
 refresh('solution-refresh')
 enter('30');click('check');v=mark('correct-retry');assert len(v['attempts'])==n+2 and v['attempts'][-1]['correct'] and not v['attempts'][-1]['firstAttempt'] and not v['attempts'][n]['correct']
 q=loc(p,'check');z['duplicateControl']={'count':q.count(),'enabled':q.count()>0 and q.first.is_enabled()}
 if z['duplicateControl']['enabled']:q.first.click();ready(p)
 v=mark('duplicate-prevented');assert len(v['attempts'])==n+2
 refresh('answered-refresh');q=loc(p,'next');assert q.count() and q.first.is_enabled(),controls(p);q.first.click();ready(p);v=mark('new-task');assert v['id']!=wanted and v['work']['scopes']['main']['answerState']=='editing' and len(v['attempts'])==n+2
 z['oldExact']=old_exact(base,rd);assert all(z['oldExact'].values());z['status']='OBSERVED';return z

def main():
 global p,ctx,browser
 with sync_playwright() as pw:
  browser=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  kw={'viewport':{'width':1024,'height':768},'has_touch':True,'accept_downloads':True,'record_video_dir':str(OUT/'video'),'record_video_size':{'width':1024,'height':768}}
  q=list(Path('/tmp/d-latest').rglob('*-storage.json'))
  if q:assert len(q)==1,q;kw['storage_state']=json.loads(q[0].read_text())
  ctx=browser.new_context(**kw)
  if CASE in ('voiceax','crossa','crossb'):
   # Deterministic speech API trace only; never claim actual acoustic output.
   ctx.add_init_script("""(()=>{const calls=[];window.__d2Voice=calls;let pending=null;const v={name:'D2 test zh-CN',lang:'zh-CN',voiceURI:'d2-test',localService:true,default:true};const fake={getVoices:()=>[v],speak(u){pending=u;calls.push({action:'speak',text:u.text});},cancel(){calls.push({action:'cancel',pending:pending?.text||null});pending=null;},pause(){calls.push({action:'pause'})},resume(){calls.push({action:'resume'})},get speaking(){return !!pending},get pending(){return false},get paused(){return false},addEventListener(){},removeEventListener(){}};Object.defineProperty(window,'speechSynthesis',{value:fake,configurable:true});if(!window.SpeechSynthesisUtterance)window.SpeechSynthesisUtterance=class{constructor(text){this.text=text}};})()""")
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)));p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '草稿' in d.message or '家长' in d.message else d.dismiss())
  try:
   x['identityBefore']=ident2();save()
   f={'pdchain':pdchain2,'single':measure_supply,'multi':measure_supply,'crossa':cross_profile,'crossb':cross_profile,'voiceax':voice_access,'pdhint':pd_hint_finish}[CASE]
   x['checks'][CASE]=f()
  except Exception as e:
   x['errors'].append(traceback.format_exc());x['lastError']=repr(e)
   try:x['last']=cap('last-error')
   except:pass
  finally:
   try:x['identityAfter']=ident2()
   except Exception:x['errors'].append(traceback.format_exc())
   ctx.storage_state(path=str(OUT/'d2-dec01-storage.json'));ctx.close();browser.close();save()
try:main()
except Exception:x['errors'].append(traceback.format_exc());save()
finally:
 srv.shutdown();print('D2_DEC01 '+json.dumps({'case':CASE,'engine':ENGINE,'errors':x['errors'],'keys':list(x['checks'].get(CASE,{})),'rows':len(x['checks'].get(CASE,{}).get('rows',[]))},ensure_ascii=False),flush=True)
