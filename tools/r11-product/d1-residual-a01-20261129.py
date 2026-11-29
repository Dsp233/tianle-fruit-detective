"""D1 remaining actual assertions only. Isolated synthetic browser data, no product changes."""
import os,json,zipfile,csv,io,threading,functools,hashlib,sys,subprocess,re
from datetime import datetime,timezone
from pathlib import Path
from fractions import Fraction
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']); D=Path(os.environ['D_EVIDENCE'])/'tools/r11-product';OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
BASE='332d77be9616b0905cc20d55faf38bd7cffecde2';assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==BASE
sys.path.insert(0,str(ROOT/'tools'))
from g1_reading_packets import config,unpack
cfg=config((ROOT/'index.html').read_text())
row=config((ROOT/'qa/index.html').read_text())['math']['scripts'][-1]
qa=unpack(row,lambda n:(ROOT/n).read_bytes()).decode()
engine=os.environ['D_ENGINE'];shard=int(os.environ['D_SHARD']);lane=os.environ['D_LANE']
kit=ROOT/'muse/rc73/rc73-muse-acceptance-kit.zip'
with zipfile.ZipFile(kit) as z:
 cases=[r for r in csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))) if r['environment']=='native_chrome' and r['expectedTrack']=='ANSWERABLE' and int(r['seed'])==1]
 kit_members=z.namelist()
assert len(cases)==151
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/index.html#math'
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=20000)
def boot(p,loadQA=False):
 p.goto(url,wait_until='domcontentloaded');p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
 if loadQA:p.add_script_tag(content=qa);p.wait_for_function('Boolean(window.AMC8_QA)')
def req(r):return dict(familyId=r['familyId'],configuration=r['configurationId'],seed=int(r['seed']),generatorRevision=int(r['generatorRevision']))
def load(p,r,extra=None):
 a=req(r);a.update(extra or {});x=p.evaluate('r=>AMC8_QA.loadCase(r,true)',a)
 assert all(x[k]==v for k,v in req(r).items()),x;ready(p);return x
def loc(p,a):return p.locator('#app [data-action="'+a+'"]:visible')
def click(p,a):
 q=loc(p,a);assert q.count() and q.first.is_enabled(),a
 q.first.click(timeout=7000);ready(p)
def dom(p):return p.evaluate("""()=>{let a=document.querySelector('#app');return {text:a.innerText,controls:[...a.querySelectorAll('[data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,code:e.dataset.code,scope:e.dataset.scope,text:e.innerText,disabled:!!e.disabled,pressed:e.getAttribute('aria-pressed')}))}}""")
def shot(p,n):
 f=OUT/(n+'.png');p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def state(p):
 return p.evaluate("""()=>{let t=playerTask(),w=topicSession()?.items?.[0]?.draft?.work,m=w?.scopes?.main;return {taskId:t?.id,scope:!!competitionScopedContent(t)?.scopeBlocked,settings:topicSessionSettings(),help:m?.help,answerState:m?.answerState,submissionKey:m?.lastSubmissionKey,feedback:m?.feedback,attempts:saved.competition?.attempts?.length||0,extensions:saved.competition?.extensions?.length||0}}""")
def read_json(n):return json.loads((D/n).read_text())
def frozen(prefix,nums):
 out={}
 for i in nums:
  for line in (D/f'{prefix}-{i:02}.txt').read_text().splitlines():
   if not line or line.startswith('#'):continue
   vals,why=line.split(';',1);start,*answers=vals.split()
   for k,v in enumerate(answers):
    if v!='-':out[int(start)+k]=v
 return out
main=frozen('d-rc73-main-freeze',[1,2])
main.update({int(k):v[0] for k,v in read_json('d-rc73-main-freeze-03.json').items()})
main.update({int(x['caseId'].split('I')[-1]):x['input'] for x in read_json('d-rc73-main-exact-join-receipt.json')['priorExact']})
def num(v):
 try:return Fraction(str(v).strip())
 except (ValueError,ZeroDivisionError):return None
def enter_wrong(p,correct):
 q=loc(p,'competitionPick')
 if q.count():
  wrong=[e for e in q.all() if num(e.inner_text())!=num(correct)]
  assert wrong,'no distinct wrong option'
  v=wrong[0].inner_text();wrong[0].click();ready(p);return v
 x=p.locator('#app [data-competition-input="main"]:visible')
 assert x.count()==1 and num(correct) is not None
 v=str(num(correct)+1);x.fill(v);return v
def route_ui(p,r):
 ident=load(p,r)
 # Retrieve original graph dependencies and individual method use, never compute a new grade.
 g=p.evaluate("""()=>{const t=playerTask(),settings=topicSessionSettings();return {settings,allowed:SourceCatalog.taskAllowed(t,settings).map(r=>({id:r.id,requiredSkills:r.requiredSkills})),graph:ReasoningGraph.create(t.competition),teaching:SourceCatalog.teachingScope(t,settings),prompt:document.querySelector('#app').innerText}}""")
 routes=g['allowed'];assert routes
 tests=[]
 chosen={}
 for route in routes:
  skills=route['requiredSkills']
  # Distinct leave-one-skill tests: favor a skill whose exclusion keeps another route.
  k=min(skills,key=lambda k:sum(k in v['requiredSkills'] for v in routes))
  chosen.setdefault(k,[]).append(route['id'])
 for skill,removed in chosen.items():
  q=load(p,r,{'topicIds':g['settings']['topicIds'],'excludedSkillIds':[skill]})
  assert q['taskId']==ident['taskId']
  after=p.evaluate("""()=>{let t=playerTask(),s=topicSessionSettings(),a=SourceCatalog.taskAllowed(t,s),c=competitionScopedContent(t);return {allowed:a.map(x=>x.id),blocked:!!c.scopeBlocked,methodCount:c.methods?.length,variationAllowed:SourceCatalog.teachingScope(t,s)?.variation?.allowed}}""")
  expected=sorted(x['id'] for x in routes if skill not in x['requiredSkills'])
  assert sorted(after['allowed'])==expected and after['blocked']==(not expected),(after,expected)
  before=state(p);x={'skill':skill,'routeIds':removed,'expected':expected,'actual':after,'initial':dom(p),'before':before}
  # Inspect actual filtered solution/guard through user control.
  if loc(p,'competitionShowSolution').count() and loc(p,'competitionShowSolution').first.is_enabled():
   click(p,'competitionShowSolution');x['afterSolution']=dom(p);x['afterState']=state(p)
   if not expected:
    assert x['afterState']['attempts']==before['attempts'] and not x['afterState']['submissionKey']
    assert x['afterState']['help']==before['help'],(before,x['afterState'])
  tests.append(x)
 return {'identity':ident,'graph':g['graph'],'teaching':g['teaching'],'allowed':routes,'tests':tests,'scope':'actual QA reentry with excluded skill; solution controls not independent learner reasoning'}
def feedback(p,r):
 ident=load(p,r,{'personaId':'P-A'})
 # Only exact reachable P-A cases; do not grade blocked configurations again.
 if p.evaluate('!!competitionScopedContent(playerTask())?.scopeBlocked'):return {'identity':ident,'status':'OUT_OF_DECLARED_SCOPE'}
 i=int(r['caseId'].split('I')[-1]);assert i in main
 before=state(p);x={'identity':ident,'before':before,'initial':dom(p),'wrongInput':enter_wrong(p,main[i])}
 click(p,'check');x['wrong']=state(p);x['wrongDOM']=dom(p)
 assert x['wrong']['answerState']!='correct'
 if loc(p,'competitionHint').count() and loc(p,'competitionHint').first.is_enabled():click(p,'competitionHint');x['H1']=dom(p)
 if loc(p,'competitionHintMore').count() and loc(p,'competitionHintMore').first.is_enabled():click(p,'competitionHintMore');x['H2']=dom(p)
 x['final']=state(p)
 return x
def legacy(p):
 # All prior verified C01 controls inherited; only the other four old defect topics.
 out=[]
 for code in ['A01','A03','G04','G07']:
  o={'code':code,'rows':[]}
  try:
   tasks=p.evaluate('c=>COURSES[c].steps.map((t,i)=>({i,id:t.id,mode:t.mode,prompt:t.prompt,scene:t.scene,initialTens:t.initialTens,initialOnes:t.initialOnes,tens:t.tens,ones:t.ones,hint:t.hint,explain:t.explain}))',code)
   o['tasks']=tasks
   indices=[t['i'] for t in tasks if t.get('mode')=='bundleTen' or re.search('整体|半径|直径|展开|折|捆|十个一',t['prompt'])]
   if not indices:indices=[0]
   for i in indices:
    p.evaluate("""([c,i])=>{saved.courses[c]={...(saved.courses[c]||{}),cursor:i,frontier:i};open('course',c)}""",[code,i]);ready(p)
    item={'i':i,'initial':dom(p),'image':shot(p,f'{code}-{i}')}
    if tasks[i].get('mode')=='bundleTen':
     pool=p.locator('.loose-dots [data-action=bundleDot]:visible')
     for _ in range(10):pool.first.click();ready(p)
     item['tenInFrame']=dom(p)
     # An 11th loose object cannot overfill the ten-frame.
     if pool.count() and pool.first.is_enabled():pool.first.click();ready(p)
     item['eleventh']=dom(p);item['frameSize']=p.locator('.bundle-zone .loose-dot.chosen').count()
     assert item['frameSize']==10
     # Move one dot out then return it; verify the actual capacity and one new ten-bar.
     p.locator('.bundle-zone [data-action=bundleDot]:visible').first.click();ready(p)
     assert p.locator('.bundle-zone .loose-dot.chosen').count()==9
     pool.first.click();ready(p);assert p.locator('.bundle-zone .loose-dot.chosen').count()==10
     btn=p.get_by_role('button',name=re.compile('捆成十棒'))
     assert btn.count()==1 and btn.is_enabled();btn.click();ready(p)
     item['bundled']=dom(p);item['newTen']=p.locator('.new-ten [role=img]').count();assert item['newTen']==1
     item['finalImage']=shot(p,f'{code}-{i}-bundled')
    if tasks[i].get('mode')=='netFold':
     q=loc(p,'netFoldFace')
     if q.count():
      q.first.click();ready(p);item['folded']=dom(p)
      q.first.click();ready(p);item['unfolded']=dom(p)
    o['rows'].append(item)
  except Exception as e:o['error']=repr(e);o['last']=dom(p)
  out.append(o)
 return {'legacy':out,'scope':'actual targeted legacy task rendering and ten-frame/fold controls; no repeat grading'}
def clock(p,browser):
 # One fixed date at a time, isolated current native UI. Existing historical new-only and monthly scenarios inherited.
 base=p.evaluate('()=>JSON.parse(JSON.stringify(saved))')
 anchor=datetime(2026,10,1,tzinfo=timezone.utc);a=int(anchor.timestamp()*1000);DAY=86400000
 items=[]
 for name,offset,last,unknown in [('before14',14*DAY-1,0,False),('at14',14*DAY,0,False),('after14',14*DAY+1,0,False),('before30',30*DAY-1,0,False),('at30',30*DAY,0,False),('rollback',13*DAY,14*DAY,False),('unknown',14*DAY,0,True)]:
  c=browser.new_context(timezone_id='UTC',viewport={'width':1024,'height':768});q=c.new_page();q.set_default_timeout(10000)
  x={'case':name,'offset':offset}
  try:
   seed=json.loads(json.dumps(base));seed['periodicPractice']={'schema':1,'startedAt':None if unknown else a,'lastObservedAt':a+last,'biweeklyCompletedAt':None,'monthlyCompletedAt':None,'probeResponses':[],'confirmations':[],'reviews':[],'probe':None}
   q.add_init_script("localStorage.setItem('tianle_amc8_question_design_v1',"+json.dumps(json.dumps(seed,ensure_ascii=False))+")")
   q.clock.set_fixed_time(datetime.fromtimestamp((a+offset)/1000,tz=timezone.utc))
   boot(q);q.evaluate("open('home')");ready(q)
   x['actual']=q.evaluate("""()=>({now:Date.now(),saved:saved.periodicPractice,biweekly:PeriodicPractice.due(saved.periodicPractice,'biweekly'),monthly:PeriodicPractice.due(saved.periodicPractice,'monthly')})""")
   x['DOM']=dom(q);x['image']=shot(q,'clock-'+name)
   expected14=not unknown and offset>=14*DAY and offset>=last
   expected30=not unknown and offset>=30*DAY and offset>=last
   assert x['actual']['biweekly']['due']==expected14 and x['actual']['monthly']['due']==expected30,x['actual']
   # Retain full actual date button text/disabled state for semantic review.
   x['periodicControls']=[a for a in x['DOM']['controls'] if 'periodic' in a['action'].lower()]
   x['pass']=True
  except Exception as e:x['pass']=False;x['error']=repr(e)
  finally:c.close()
  items.append(x)
 return {'cases':items,'scope':'native current local-clock UI, synthetic boundary fixture, no fabricated learning events'}
def plan(p):
 data=cfg['reading']['data'][0];raw=unpack(data,lambda n:(ROOT/n).read_bytes())
 j=json.loads(raw)
 # Preserve original daily structure and metadata rather than regrade reading questions.
 # Dynamic structure can be audited offline against frozen W1 evidence.
 (OUT/'reading-plan-data.json').write_bytes(raw)
 with zipfile.ZipFile(kit) as z:
  for n in z.namelist():
   if n.endswith(('.csv','.md','.json','.txt')) and (re.search('deep|coincid|audit|contract|ledgers|readme',n,re.I)):
    f=OUT/'kit-original'/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
 return {'readingHash':hashlib.sha256(raw).hexdigest(),'keys':list(j),'shape':{k:(len(v) if isinstance(v,(dict,list)) else type(v).__name__) for k,v in j.items()},'kitMembers':kit_members,'scope':'exact formal data packet and original RC73 documents; no new content audit or product mutation'}

def a01(p):
 p.evaluate("()=>{saved.courses.A01={cursor:1,frontier:1};open('course','A01')}");ready(p)
 pool=p.locator('.loose-dots [data-action=bundleDot]:visible')
 frame=p.locator('.bundle-zone [data-action=bundleDot]:visible')
 out={'initial':dom(p)}
 for _ in range(10):pool.first.click();ready(p)
 out['ten']=dom(p);assert '10/10' in out['ten']['text']
 if pool.count() and pool.first.is_enabled():pool.first.click();ready(p)
 out['eleventh']=dom(p);assert '10/10' in out['eleventh']['text']
 frame.first.click();ready(p);out['release']=dom(p);assert '9/10' in out['release']['text']
 pool.first.click();ready(p);out['retake']=dom(p);assert '10/10' in out['retake']['text']
 p.get_by_role('button',name=re.compile('捆好这10个一')).click();ready(p)
 out['bundle']=dom(p);out['shot']=shot(p,'a01-after-bundle')
 assert re.search(r'2根|新增的十棒|新捆的十棒|捆成了',out['bundle']['text']),out['bundle']['text']
 return out
def reading_wrong(p):
 # Use existing exact normal route on an isolated profile; no repeat grading of the 208.
 q=p.locator('[data-action="rdOpen"]:visible,[data-action="openReading"]:visible')
 p.evaluate("open('home')");ready(p)
 return {'home':dom(p),'scope':'current entry inventory only; no reading feedback pass claimed'}
report={'formal':BASE,'engine':engine,'lane':lane,'rows':[]}
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if engine=='chromium' else {}))
  c=b.new_context(viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(10000);boot(p)
  try:report['rows'].append({'id':'A01-2','status':'OBSERVED','actual':a01(p)})
  except Exception as e:report['rows'].append({'id':'A01-2','status':'NOT_PROVEN','error':repr(e),'last':dom(p),'shot':shot(p,'a01-last')})
  c.close();b.close()
finally:
 (OUT/f'd1-residual-a01-{engine}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 srv.shutdown()
print('D1_A01 '+json.dumps(report,ensure_ascii=False),flush=True)
