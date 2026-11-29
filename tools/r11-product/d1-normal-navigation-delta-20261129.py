"""RC73 independent remaining configuration behavior/layout delta, not a mathematical regrade."""
import csv,functools,hashlib,io,json,os,subprocess,sys,threading,time,zipfile,concurrent.futures
from fractions import Fraction
from collections import Counter
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']); D=Path(os.environ['D_EVIDENCE'])/'tools/r11-product';OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()=='4f963c0a68472a074b9d9df67fb168b1bcba48a4'
sys.path.insert(0,str(ROOT/'tools'))
from g1_reading_packets import config,unpack
legacy=config((ROOT/'qa/index.html').read_text())['math']['scripts'][-1];assert legacy['id']=='f12930312b8e007ab222216e6f478d87b24a0856ed7b0e191a98326ce32bec85'
qa=unpack(legacy,lambda n:(ROOT/n).read_bytes()).decode()
def read(n):return json.loads((D/n).read_text())
def frozen(prefix,nums):
 a={}
 for i in nums:
  for line in (D/f'{prefix}-{i:02}.txt').read_text().splitlines():
   if not line or line.startswith('#'):continue
   vals,why=line.split(';',1);start,*answers=vals.split()
   for k,v in enumerate(answers):
    if v!='-':a[int(start)+k]=v
 return a
main=frozen('d-rc73-main-freeze',[1,2])
main.update({int(k):v[0] for k,v in read('d-rc73-main-freeze-03.json').items()})
main.update({int(x['caseId'].split('I')[-1]):x['input'] for x in read('d-rc73-main-exact-join-receipt.json')['priorExact']})
var=frozen('d-rc73-variation-freeze',[1,2,3])
var.update({int(k):v for k,v in read('d-rc73-variation-reuse-01.json')['ids'].items()})
var.update({int(x['caseId'].split('I')[-1]):x['input'] for x in read('d-rc73-variation-reuse-02.json')['rows']})
# #132 independently retested in parallel; no repeated wrong input credit.

with zipfile.ZipFile(ROOT/'muse/rc73/rc73-muse-acceptance-kit.zip') as z:
 rs=list(csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))))
 rows=[r for r in rs if r['environment']=='native_chrome' and int(r['seed'])==1 and int(r['caseId'].split('I')[-1]) not in (316,321)]
assert len(rows)==151,len(rows)
ENGINE=os.environ['D_ENGINE'];SHARD=int(os.environ['D_SHARD']);rows=[r for r in rows if int(r['caseId'].split('I')[-1]) in (86,166,726)]
# Independent frozen #132 rev5 answer, exact COMP-30D489A8, 4/2 accepted.
var[166]='2'
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_port}/index.html#math'
def ready(p):p.wait_for_function("progressStore.getStatus()==='ready'",timeout=8000)
def request(r):return dict(familyId=r['familyId'],configuration=r['configurationId'],seed=int(r['seed']),generatorRevision=int(r['generatorRevision']))
def state(p,scope):
 return p.evaluate("""s=>{let t=playerTask(),w=topicSession()?.items?.[0]?.draft?.work,m=w?.scopes?.[s];return {id:t?.id,active:w?.activeScopeId,input:m?.input,answerState:m?.answerState,feedback:m?.feedback,key:m?.lastSubmissionKey,help:m?.help}}""",scope)
def layout(p,scope):
 result=[]
 for width in (320,768,1024):
  p.set_viewport_size({'width':width,'height':768})
  x=p.evaluate("""s=>{let root=document.querySelector('#app');let q=s==='main'?'[data-action=check]':'[data-action=competitionExtensionCheck]';let btn=[...root.querySelectorAll(q)].find(x=>x.getClientRects().length);let box=btn?.getBoundingClientRect();let vp=document.documentElement.clientWidth;return {width:vp,documentWidth:document.documentElement.scrollWidth,button:!!box,buttonLeft:box?.left,buttonRight:box?.right,buttonWidth:box?.width,visibleSVG:[...root.querySelectorAll('svg')].filter(x=>x.getClientRects().length).length}}""",scope)
  x['horizontalPass']=x['documentWidth']<=x['width']+1 and x['button'] and x['buttonWidth']>0 and x['buttonLeft']>=-1 and x['buttonRight']<=x['width']+1
  result.append(x)
 p.set_viewport_size({'width':1024,'height':768})
 return result
def check(p,scope,selector):
 btn=p.locator(selector+':visible').first
 before=state(p,scope); enabled=btn.is_enabled()
 if enabled:btn.click();ready(p)
 after=state(p,scope)
 return {'enabled':enabled,'before':before,'after':after}
def num(v):
 try:return Fraction(v.strip())
 except (ValueError,ZeroDivisionError):return None
def load(p,r):
 req=request(r);a=p.evaluate('r=>AMC8_QA.loadCase(r,true)',req);assert all(a[k]==v for k,v in req.items()),a;ready(p)
 assert not p.evaluate('!!competitionScopedContent(playerTask())?.scopeBlocked')
 return a




# Missing visual semantics, not a second grading/phase/layout matrix.
# Capture visible rendered HTML including non-SVG icons, accessible names, and route tabs.
def snap(p,scope):
 s=state(p,scope)
 s['dom']=p.evaluate("""s=>{const a=document.querySelector('#app');const root=s==='main'?a:document.querySelector('details.competition-extension');const visible=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden';const candidates=[...root.querySelectorAll('svg,figure,[role=img],img,[class*="diagram"],[class*="figure"],[class*="visual"],[class*="pictogram"],[class*="icon"],[class*="model"],[class*="sketch"]')].filter(visible);return {text:root.innerText,html:root.outerHTML,graphics:candidates.filter(e=>!candidates.some(o=>o!==e&&o.contains(e))).map(e=>({tag:e.tagName,cls:e.getAttribute('class'),label:e.getAttribute('aria-label'),html:e.outerHTML,text:e.innerText||e.textContent})),controls:[...root.querySelectorAll('button,[role=button],[data-action]')].filter(visible).map(e=>({action:e.dataset.action||'',label:(e.innerText||'').trim(),aria:e.getAttribute('aria-label'),disabled:!!e.disabled,html:e.outerHTML.slice(0,600)}))}}""",scope)
 return s
def submit_main(p,i):
 a=str(main[i]); choices=p.locator('#app [data-action=competitionPick]:visible')
 if choices.count():
  hits=[e for e in choices.all() if num(e.inner_text())==num(a)]
  assert len(hits)==1,(a,'choice mismatch');hits[0].click()
 else:
  inp=p.locator('#app [data-competition-input="main"]:visible')
  if inp.count()!=1:inp=p.locator('#app input:visible').filter()
  assert inp.count()==1,'main input not unique';inp.fill(a)
 p.locator('#app [data-action=check]:visible').first.click();ready(p)
 return state(p,'main')
def logphase(x,s):
 if not s:return None
 d=s['dom'];return {'text':d['text'][-4500:],'graphics':[{'tag':g['tag'],'cls':g['cls'],'label':g['label'],'html':g['html'][:6000]} for g in d['graphics']][:12],'state':s['answerState'],'help':s['help'],'routeControls':[c for c in d['controls'] if '路线' in c['label'] or 'route' in c['action'].lower()]}

def actual(p,scope='main'):
 s=state(p,scope)
 s['dom']=p.evaluate("""()=>{let a=document.querySelector('#app');return {text:a.innerText,controls:[...a.querySelectorAll('button,input,[data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,cls:e.className,html:e.outerHTML.slice(0,800),text:e.innerText,disabled:e.disabled}))}}""")
 return s
def click(p,sel):
 p.locator(sel+':visible').first.click();ready(p)
def enter(p,a):
 choices=p.locator('#app [data-action=competitionPick]:visible')
 if choices.count():
  hits=[e for e in choices.all() if num(e.inner_text())==num(str(a))]
  assert len(hits)==1,(a,'wrong value not an actual control');hits[0].click()
 else:
  inp=p.locator('#app [data-competition-input="main"]:visible')
  if inp.count()!=1:inp=p.locator('#app input:visible')
  assert inp.count()==1;inp.fill(str(a))
def submit(p,a):
 enter(p,a);click(p,'#app [data-action=check]');return actual(p)
def start(p,r):
 p.goto(URL,wait_until='domcontentloaded');p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000);p.add_script_tag(content=qa);p.wait_for_function('Boolean(window.AMC8_QA)');return load(p,r)


# Normal original-source group: previously missing navigation and cross-task hint boundaries.
# Use authored answer only as navigation stimulus; no mathematical/independent credit.
def loc(p,a):return p.locator('#app [data-action="'+a+'"]:visible')
def controls(p):
 return p.evaluate("""()=>[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,code:e.dataset.code,txt:(e.innerText||'').slice(0,150),pressed:e.getAttribute('aria-pressed'),disabled:e.disabled}))""")
def st(p):
 return p.evaluate("""()=>{let s=topicSession(),t=playerTask(),w=s?.items?.[s.cursor]?.draft?.work;return {view:typeof view==='undefined'?null:view,taskId:t?.id,cursor:s?.cursor,total:s?.total,sessionId:s?.id,ids:s?.items?.map(x=>({id:x.taskId,passed:x.passed,skipped:x.skipped,help:x.draft?.work?.scopes?.main?.help})),help:w?.scopes?.main?.help,answerState:w?.scopes?.main?.answerState,scope:w?.activeScopeId,attempts:JSON.parse(localStorage.getItem('tianle_amc8_question_design_v1')||'{}')?.competition?.attempts||[],text:document.querySelector('#app')?.innerText,controls:[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({a:e.dataset.action,t:e.innerText,disabled:e.disabled}))}}""")
def ck(p,a):
 q=loc(p,a).first;q.click(timeout=5000);ready(p)
def load_home(p,entry):
 p.goto(f'http://127.0.0.1:{srv.server_port}/'+entry+'#math',wait_until='domcontentloaded')
 p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
 if not loc(p,'topicStart').count():
  q=p.locator('[data-home-hub] [data-action=home]:visible')
  if q.count():q.first.click();ready(p)
 assert loc(p,'topicStart').count(),controls(p)
def set_scope(p,topics):
 q=loc(p,'topicParentUnlock').first
 if q.count() and '确认调整' in q.inner_text():q.click();ready(p)
 if loc(p,'topicClear').count():ck(p,'topicClear')
 for id in topics:p.locator('#app [data-action=topicSelect][data-code="'+id+'"]:visible').click();ready(p)
 for id,want in [('AMC8',False),('original',True)]:
  q=p.locator('#app [data-action=sourceToggle][data-code="'+id+'"]:visible')
  if not q.count():
   more=p.get_by_text('细化已掌握知识 / 指定真题',exact=True)
   if more.count():more.click();ready(p)
   q=p.locator('#app [data-action=sourceToggle][data-code="'+id+'"]:visible')
  assert q.count(),('source',id,controls(p))
  current=p.evaluate("id=>(saved.topicPractice.sourceIds||[]).includes(id)",id)
  if current!=want:q.first.click();ready(p)
def transit(p):
 t=p.evaluate("""()=>{let t=playerTask();return {id:t.id,answer:t.answer,value:t.competition?.answer,recipe:t.competition?.recipe}}""")
 q=loc(p,'competitionPick')
 if q.count():
  hit=p.locator('#app [data-action=competitionPick][data-index="'+str(t['answer'])+'"]:visible')
  assert hit.count()==1,(t,controls(p));hit.click()
 else:
  q=p.locator('#app [data-competition-input="main"]:visible')
  if q.count()!=1:q=p.locator('#app input:visible')
  assert q.count()==1 and t.get('value') is not None,t
  q.fill(str(t['value']))
 ck(p,'check');return st(p)
def normal(p,entry):
 load_home(p,entry);x={'entry':entry,'initial':st(p),'steps':[]}
 set_scope(p,[]);x['empty']={'startEnabled':loc(p,'topicStart').first.is_enabled(),'state':st(p)}
 set_scope(p,['A01','A02','N01','G02','C02','D02']);x['legal']=st(p);ck(p,'topicStart')
 a=st(p);x['first']=a
 if not a.get('taskId') or not loc(p,'competitionHint').count():raise RuntimeError('normal original competition not reached '+str(a.get('text',''))[:1500])
 ck(p,'competitionHint')
 if loc(p,'competitionHintMore').count() and loc(p,'competitionHintMore').first.is_enabled():ck(p,'competitionHintMore')
 x['firstHelp']=st(p)
 if loc(p,'competitionCloseHints').count():ck(p,'competitionCloseHints')
 x['closedHelp']=st(p)
 for i in range(3):
  before=st(p);after=transit(p);x['steps'].append({'before':before,'after':after,'credit':'NAVIGATION_STIMULUS_ONLY'})
  if i==0:
   # Rapid double next: pointer double click in real DOM, do not use dispatchEvent.
   q=loc(p,'next').first;q.dblclick(timeout=5000);ready(p);x['doubleNext']=st(p)
  elif i==1:ck(p,'next')
 x['third']=st(p);ck(p,'topicPrevious');x['backSecond']=st(p);ck(p,'next');x['forwardThird']=st(p)
 p.reload(wait_until='domcontentloaded');p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000);x['reload']=st(p)
 if loc(p,'topicResume').count():ck(p,'topicResume');x['resumed']=st(p)
 return x
out=[]
with sync_playwright() as pw:
 b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
 for entry in ['index.html','qa/normal/index.html']:
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);p=ctx.new_page();p.set_default_timeout(7000)
  try:x=normal(p,entry)
  except Exception as e:
   x={'entry':entry,'error':repr(e)}
   try:x['last']=st(p)
   except Exception:pass
  finally:ctx.close()
  out.append(x)
  print('D1_NORMAL_NAV '+json.dumps({'entry':entry,'error':x.get('error'),'cursor':{k:v.get('cursor') for k,v in x.items() if isinstance(v,dict)},'taskId':{k:v.get('taskId') for k,v in x.items() if isinstance(v,dict)},'firstHelp':x.get('firstHelp',{}).get('help'),'secondHelp':x.get('doubleNext',{}).get('help')},ensure_ascii=False),flush=True)
 b.close()
srv.shutdown()
(OUT/f'd1-normal-nav-{ENGINE}.json').write_text(json.dumps({'formal':'4f963c0a68472a074b9d9df67fb168b1bcba48a4','engine':ENGINE,'rows':out},ensure_ascii=False,indent=2))
