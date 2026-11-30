"""D2 residuals: saved exact recipe eligibility, draft modeling/variation and reading access.
No regrade of completed learner items. No new independent math credit for QA navigation stimuli."""
import os,json,hashlib,time,traceback,re
from pathlib import Path
exec(Path('tools/r11-product/d-v3-public-natural-only-20261128.py').read_text().split('# Only uncovered public widths')[0].replace('fcef9785308363379b028129871c92700e1f93d4','167981868986a3ee8c63de294565c6055daa9b5e'))
CASE=os.environ['D_CASE'];KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
x={'formal':'167981868986a3ee8c63de294565c6055daa9b5e','case':CASE,'engine':ENGINE,'checks':{},'errors':[]}
def raw(k):
 s=p.evaluate('k=>localStorage.getItem(k)',k);return json.loads(s) if s else {}
def events(k):
 a=raw(k);return a.get('rtm1',{}).get('eventsById',{}) if k==KEY else {e['id']:e for e in a.get('events',[])}
def ident():
 r=p.request.get(PUB+'index.html?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});h=hashlib.sha256(r.body()).hexdigest()
 assert r.ok and h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest()
 rec=p.request.get(PUB+'amc8-g1-release.json?d2='+str(time.time_ns()));assert rec.ok and rec.json()['sourceSha']=='167981868986a3ee8c63de294565c6055daa9b5e'
 return h
def cap(n):
 return {'text':p.locator('#app').inner_text(),'controls':controls(p),'shot':snap(p,n)}
def section(n,f):
 try:x['checks'][n]=f()
 except Exception as e:
  x['errors'].append(n+': '+repr(e));x['checks'][n]={'status':'PARTIAL','error':traceback.format_exc()}
  try:x['checks'][n]['last']=cap(n+'-error')
  except:pass
 finally:(OUT/'d2-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def click(a):
 q=loc(p,a);assert q.count() and q.first.is_enabled(),a;q.first.click();ready(p)
def rdclick(a):
 q=loc(p,a);assert q.count() and q.first.is_enabled(),a;q.first.click();rdready(p)
def scope_audit():
 ready_profile(p)
 z=p.evaluate("""()=>{const s=saved.topicPractice.session;if(!s)return null;const profile=SourceCatalog.profile(s);return {sessionId:s.id,profile,passed:s.items.filter(i=>i.passed).length,items:s.items.map(i=>{let t=competitionCreate(i.recipe),c=t.competition,eligibility=SourceCatalog.taskEligibility(t,profile),routes=SourceCatalog.taskRoutes(t).map(r=>({id:r.id,requiredSkills:r.requiredSkills,directSkills:r.directSkills,unverifiedKnowledge:r.unverifiedKnowledge}));return {stored:i.taskId,actual:t.id,passed:i.passed,recipe:i.recipe,prompt:t.prompt,topics:c.topicIds,structure:c.structureKey,signature:c.signature,identity:CompetitionIdentity.key(t),eligibility,routes,methodHelp:i.draft?.work?.scopes?.main?.help,answerState:i.draft?.work?.scopes?.main?.answerState}})}}""")
 assert z and len(z['items'])==10 and z['passed']==10
 assert all(i['stored']==i['actual'] for i in z['items'])
 declared=set(z['profile']['declaredSkillIds'])
 for i in z['items']:
  legal=[r for r in i['routes'] if r['id'] in i['eligibility']['allowedRouteIds']]
  i['explicitLegalRoutes']=[r for r in legal if set(r['requiredSkills'])<=declared and not r.get('unverifiedKnowledge')]
  i['independentlyCheckedRoute']=bool(i['explicitLegalRoutes']) and i['eligibility']['eligible']
 z['allEligible']=all(i['independentlyCheckedRoute'] for i in z['items']);z['uniqueMathematicalIdentities']=len(set(i['identity'] for i in z['items']))
 z['oldMathExact']=retained(m,events(KEY));z['oldReadingExact']=retained(rb,events(RKEY))
 return z
def parent_queue():
 ready_profile(p);math_home(p);q=p.locator('#app summary').filter(has_text='家长查看').first
 if not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 click('progress');z={'progress':cap('parent-queue-progress')}
 # Actual source links and queue DOM. Do not assert absent item solely on count.
 z['links']=p.evaluate("""()=>[...document.querySelectorAll('#app button,#app a')].filter(e=>e.getClientRects().length).map(e=>({text:e.innerText,action:e.dataset.action,code:e.dataset.code,href:e.getAttribute('href'),disabled:e.disabled}))""")
 for a in ('rtmHistory','rtmReview','rtmReturn'):
  if loc(p,a).count() and loc(p,a).first.is_enabled():
   click(a);z[a]=cap('queue-'+a)
 z['record']=state_report(p);z['oldMathExact']=retained(m,events(KEY));z['oldReadingExact']=retained(rb,events(RKEY))
 assert z['oldMathExact'] and z['oldReadingExact'];return z
def access_new():
 reading_home(p);z={'home':cap('reading-entry')};b=events(RKEY)
 prior={e.get('day') for e in b.values() if e.get('type')=='attempt'}
 if not loc(p,'rdStart').count() and loc(p,'rdPlan').count():rdclick('rdPlan')
 # Start an unattempted visible day; do not replay any completed question.
 ds=loc(p,'rdStart').all();choices=[(int(v.get_attribute('data-day') or 0),v) for v in ds if v.is_enabled() and v.get_attribute('data-day')]
 hit=next(((day,q) for day,q in choices if day not in prior and day>0),None)
 assert hit is not None,('no unattempted visible day',[(d) for d,q in choices],prior)
 day,q=hit;q.click();rdready(p);z['day']=day;z['before']=cap('new-reading-day')
 assert loc(p,'rdChar').count()
 chars=[q for q in loc(p,'rdChar').all() if rdclean(q) in ('长','重','行','还','数','只')]
 if chars:
  v=chars[0];z['char']={'text':rdclean(v),'context':v.evaluate('e=>e.parentElement.textContent'),'html':v.evaluate('e=>e.outerHTML')};v.click();rdready(p);z['charClicked']=cap('polyphonic')
 z['speech']=[]
 if loc(p,'rdSpeakSentence').count():rdclick('rdSpeakSentence');z['speech'].append({'action':'rdSpeakSentence','ui':cap('sentence-request')})
 if loc(p,'rdSpeakAll').count():rdclick('rdSpeakAll');z['speech'].append({'action':'rdSpeakAll','ui':cap('full-request')})
 h=p.locator('#app details summary').filter(has_text='更多阅读帮助')
 if h.count() and not h.first.evaluate('e=>e.parentElement.open'):h.first.click();rdready(p)
 for action in ('rdVoicePause','rdVoiceResume','rdVoiceRepeat','rdVoiceStop'):
  q=loc(p,action)
  if q.count() and q.first.is_enabled():rdclick(action);z['speech'].append({'action':action,'ui':cap('speech-'+str(len(z['speech'])))})
 if loc(p,'rdPanelNext').count() and loc(p,'rdPanelNext').first.is_enabled():rdclick('rdPanelNext');z['nextPanel']=cap('next-panel')
 z['newReadingEvents']=[e for k,e in events(RKEY).items() if k not in b];z['oldReadingExact']=retained(rb,events(RKEY));z['oldMathExact']=retained(m,events(KEY));assert z['oldReadingExact'] and z['oldMathExact']
 assert not any(e.get('type')=='attempt' for e in z['newReadingEvents'])
 return z
def qa():
 p.goto(PUB+'qa/index.html',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 p.locator('#qa-family').select_option('outsideAngle');p.locator('#qa-persona').select_option('')
 p.locator('#qa-form button[type=submit]').click();ready(p)
 return p.evaluate('()=>AMC8_QA.current()')
def work():
 return p.evaluate("""()=>{let w=competitionState(),t=playerTask();return {id:t.id,active:w.activeScopeId,scopes:Object.fromEntries(Object.entries(w.scopes).map(([k,v])=>[k,{input:v.input,help:v.help,answerState:v.answerState,key:v.lastSubmissionKey,sketch:v.sketch}])),attempts:saved.competition?.attempts||[]}}""")
def model():
 z={'qa':qa(),'initial':work()};click('learnerSketchOpen')
 box=p.locator('[data-sketch-scope=main]:visible').first
 for label,val in [('已知甲','12'),('已知乙','8')]:
  box.locator('[data-learner-sketch-input=labelInput]').fill(label);box.locator('[data-learner-sketch-input=valueInput]').fill(val)
  box.locator('[data-action=learnerSketchAdd]').click();ready(p)
 s=work()['scopes']['main']['sketch'];assert len(s['nodes'])==2;z['twoNodes']=s
 ids=[n['id'] for n in s['nodes']]
 box.locator('button[data-action=learnerSketchSelect][data-code="'+ids[0]+'"]').click();ready(p)
 box.locator('[data-action=learnerSketchLink]').click();ready(p)
 box.locator('button[data-action=learnerSketchSelect][data-code="'+ids[1]+'"]').click();ready(p)
 z['linked']=work()['scopes']['main']['sketch'];assert len(z['linked']['edges'])>=1
 box.locator('[data-action=learnerSketchRemove]').click();ready(p)
 z['removed']=work()['scopes']['main']['sketch'];assert len(z['removed']['nodes'])==1
 box.locator('[data-action=learnerSketchUndo]').click();ready(p)
 z['undo']=work()['scopes']['main']['sketch'];assert len(z['undo']['nodes'])==2
 z['screens']=[]
 for w in (320,768,1024):
  p.set_viewport_size({'width':w,'height':768})
  z['screens'].append({'width':w,'scrollWidth':p.evaluate('document.documentElement.scrollWidth'),'shot':snap(p,'sketch-'+str(w))})
 p.set_viewport_size({'width':1024,'height':768})
 old=work();p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 new=work();assert new['id']==old['id'] and new['scopes']['main']['sketch']['nodes']==old['scopes']['main']['sketch']['nodes'] and new['scopes']['main']['sketch']['edges']==old['scopes']['main']['sketch']['edges'] and new['attempts']==old['attempts']
 z['afterReload']=new;z['oldAttemptsExact']=True;return z
def voice_gate():
 z={'qa':qa(),'before':work(),'initial':cap('voice-before')}
 # Capture visible/accessible content before opening hints, actual speech request and stop.
 z['preSpeechControls']=p.evaluate("""()=>[...document.querySelectorAll('#app button,#app [aria-label],#app svg title,#app svg desc,#app img')].filter(e=>e.getClientRects().length||e.tagName==='title'||e.tagName==='desc').map(e=>({tag:e.tagName,text:e.textContent,aria:e.getAttribute('aria-label'),alt:e.getAttribute('alt'),action:e.dataset.action}))""")
 q=loc(p,'competitionRead')
 if q.count():click('competitionRead');z['read']=cap('voice-question')
 for a in ('competitionStopSpeech','competitionSpeechStop','stopSpeech','stopSpeaking'):
  if loc(p,a).count() and loc(p,a).first.is_enabled():click(a);z['stop']=cap('voice-stop');break
 z['afterVoice']=work()
 assert z['afterVoice']['scopes']['main']['help']==z['before']['scopes']['main']['help'] and z['afterVoice']['attempts']==z['before']['attempts']
 click('competitionHint');z['hint']=cap('hint-open');z['hintState']=work()
 p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z['afterReload']=work();assert z['afterReload']['scopes']['main']['help']==z['hintState']['scopes']['main']['help'] and z['afterReload']['attempts']==z['before']['attempts']
 return z
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  kw={'viewport':{'width':1024,'height':768},'has_touch':True,'accept_downloads':True}
  if CASE not in ('model','voice'):
   q=list(Path('/tmp/d-latest').rglob('*-storage.json'));assert len(q)==1,q
   kw['storage_state']=json.loads(q[0].read_text())
  ctx=b.new_context(**kw);p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)));p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '草稿' in d.message or '家长' in d.message else d.dismiss())
  x['identityBefore']=ident()
  if CASE=='model':section('model',model)
  elif CASE=='voice':section('voiceGate',voice_gate)
  else:
   ready_profile(p);m=events(KEY);rb=events(RKEY)
   if CASE in ('pc','dual'):section('scopeAudit',scope_audit)
   else:section('access',access_new)
   ready_profile(p);x['oldMathExact']=retained(m,events(KEY));x['oldReadingExact']=retained(rb,events(RKEY))
  x['identityAfter']=ident();ctx.storage_state(path=str(OUT/'d2-residual-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:
 srv.shutdown();(OUT/'d2-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_RESIDUAL '+json.dumps({'case':CASE,'checks':{k:{a:v.get(a) for a in ['status','allEligible','passed','uniqueMathematicalIdentities','oldMathExact','oldReadingExact','oldAttemptsExact'] if a in v} for k,v in x['checks'].items()},'errors':x['errors']},ensure_ascii=False),flush=True)
