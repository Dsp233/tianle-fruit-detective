"""Continue saved isolated profiles: parent read-only evidence, accessibility and cross-module restoration.
No replay of answered questions, no injected progress, no human/physical device claim."""
import time
from pathlib import Path
exec(Path('tools/r11-product/d-v3-public-natural-only-20261128.py').read_text().split('# Only uncovered public widths')[0].replace('fcef9785308363379b028129871c92700e1f93d4','332d77be9616b0905cc20d55faf38bd7cffecde2'))
CASE=os.environ['D_CASE'];KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
x={'formal':'332d77be9616b0905cc20d55faf38bd7cffecde2','case':CASE,'engine':ENGINE,'sections':{},'errors':[]}
def raw(k):
 v=p.evaluate('k=>localStorage.getItem(k)',k);return json.loads(v) if v else {}
def me():return raw(KEY).get('rtm1',{}).get('eventsById',{})
def revents():return {e['id']:e for e in raw(RKEY).get('events',[])}
def identity():
 req=p.request.get(PUB+'index.html?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});assert req.ok
 digest=hashlib.sha256(req.body()).hexdigest();assert digest==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest()
 return digest
def cap(n):
 return {'text':p.locator('#app').inner_text(),'controls':controls(p),'shot':snap(p,n)}
def section(n,f):
 try:x['sections'][n]=f()
 except Exception as e:
  x['errors'].append(n+': '+repr(e))
  try:x['sections'][n]={'status':'PARTIAL','error':repr(e),'last':cap(n+'-error')}
  except:pass
def reading_parent():
 reading_home(p);loc(p,'rdParent').last.click();rdready(p)
 z=cap('reading-parent');z['report']=rdstate(p)['report'];z['settings']=rdstate(p)['snapshot']['settings']
 z['locked']=p.locator('[data-action=rdSaveRange]').first.is_disabled()
 z['settingsConfirm']=p.locator('[data-action=rdSettingsUnlock]').first.inner_text()
 assert z['locked'];z['oldMathExact']=retained(m,me());z['oldReadingExact']=retained(rb,revents());assert z['oldMathExact'] and z['oldReadingExact']
 return z
def math_parent():
 math_home(p);z={'home':cap('math-home')}
 # Normal visible parent progress and record routes only; never call internal handle to award UI credit.
 for action in ('progress','rtmOpen','competitionRecords','topicRecords'):
  math_home(p);q=loc(p,action)
  if not q.count() or not q.first.is_enabled():continue
  q.first.click();ready(p);z[action]=cap('math-'+action)
  if action=='rtmOpen':
   for label in ('家长查看供应与记录','家长：旧练习与真题的对应'):
    s=p.locator('summary').filter(has_text=label)
    if s.count() and s.first.is_visible():s.first.click();ready(p);z[label]=cap('math-'+str(len(z)))
 z['oldMathExact']=retained(m,me());z['oldReadingExact']=retained(rb,revents());assert z['oldMathExact'] and z['oldReadingExact']
 return z
def access():
 reading_home(p);resume=loc(p,'rdResume')
 if resume.count() and resume.first.is_enabled():resume.first.click();rdready(p)
 z={'entry':cap('reading-resume'),'beforeSession':rdstate(p)['snapshot'].get('session'),'beforeReading':len(revents())}
 # Actual focus and touch affordances on the restored current task; no artificial submission.
 z['widths']=[]
 for w in (320,768,1024):
  p.set_viewport_size({'width':w,'height':768})
  obs=p.evaluate("""()=>{let a=document.querySelector('#app');let vis=e=>!!e.getClientRects().length;return {width:document.documentElement.clientWidth,scrollWidth:document.documentElement.scrollWidth,controls:[...a.querySelectorAll('button,input,select,[tabindex]')].filter(vis).map(e=>{let r=e.getBoundingClientRect();let c=getComputedStyle(e);return {action:e.dataset.action||'',label:e.getAttribute('aria-label')||e.innerText||'',width:r.width,height:r.height,disabled:e.disabled||false,tabIndex:e.tabIndex,font:c.fontSize,fg:c.color,bg:c.backgroundColor}}),ruby:[...a.querySelectorAll('ruby')].filter(vis).slice(0,30).map(e=>({text:e.innerText,base:e.querySelector('rt')?.innerText,html:e.outerHTML}))}}""")
  obs['focus']=[]
  for i in range(6):
   p.keyboard.press('Tab')
   obs['focus'].append(p.evaluate("()=>({tag:document.activeElement?.tagName,action:document.activeElement?.dataset?.action,text:document.activeElement?.innerText?.slice(0,160)})"))
  obs['shot']=snap(p,'reading-width-'+str(w));z['widths'].append(obs)
 p.set_viewport_size({'width':1024,'height':768})
 z['actualSpeechControls']=[c for c in controls(p) if any(k in c['text'] for k in ('朗读','听','停止','暂停'))]
 z['afterSession']=rdstate(p)['snapshot'].get('session')
 z['oldMathExact']=retained(m,me());z['oldReadingExact']=retained(rb,revents())
 assert z['oldMathExact'] and z['oldReadingExact'];return z
def cross():
 ready_profile(p);a=active(p);z={'mathBefore':a,'mathUI':cap('cross-math-before')}
 reading_home(p);q=loc(p,'rdResume')
 if q.count() and q.first.is_enabled():q.first.click();rdready(p)
 z['readingBefore']=rdstate(p)['snapshot'].get('session');z['readingUI']=cap('cross-reading-resume')
 # No re-answer; only the saved task identity, controls, and cross-module history are observed.
 p.reload(wait_until='domcontentloaded');rdready(p)
 z['readingAfterRefresh']=rdstate(p)['snapshot'].get('session');z['readingRefreshUI']=cap('cross-reading-refresh')
 ready_profile(p);z['mathAfter']=active(p);z['mathReturnUI']=cap('cross-math-return')
 z['sameMathAttempt']=z['mathBefore']==z['mathAfter'];z['oldMathExact']=retained(m,me());z['oldReadingExact']=retained(rb,revents());assert z['sameMathAttempt'] and z['oldMathExact'] and z['oldReadingExact']
 return z
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  f=list(Path('/tmp/d-latest').rglob('*-storage.json'));assert len(f)==1,f
  st=json.loads(f[0].read_text());ctx=b.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True)
  p=ctx.new_page();p.set_default_timeout(20000);p.on('pageerror',lambda e:x['errors'].append('pageerror:'+str(e)))
  x['identityBefore']=identity();ready_profile(p);m=me();rb=revents();x['beforeCounts']=[len(m),len(rb)]
  # Independent saved profile tests, with shared assertions in each actual journey.
  section('readingParent',reading_parent);section('mathParent',math_parent);section('readingAccess',access);section('crossModule',cross)
  x['identityAfter']=identity();x['afterCounts']=[len(me()),len(revents())]
  x['oldMathExact']=retained(m,me());x['oldReadingExact']=retained(rb,revents());assert x['oldMathExact'] and x['oldReadingExact']
  ctx.storage_state(path=str(OUT/'d2-parent-cross-storage.json'));ctx.close();b.close()
finally:
 srv.shutdown();(OUT/'d2-parent-cross.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_PARENT_CROSS '+json.dumps({'case':CASE,'sections':list(x['sections']),'errors':x['errors'],'oldMathExact':x.get('oldMathExact'),'oldReadingExact':x.get('oldReadingExact'),'identityBefore':x.get('identityBefore'),'identityAfter':x.get('identityAfter')},ensure_ascii=False),flush=True)
