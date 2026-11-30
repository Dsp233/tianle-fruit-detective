"""D1 remaining actual assertions only. Isolated synthetic browser data, no product changes."""
import os,json,zipfile,csv,io,threading,functools,hashlib,sys,subprocess,re
from datetime import datetime,timezone
from pathlib import Path
from fractions import Fraction
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']); D=Path(os.environ['D_EVIDENCE'])/'tools/r11-product';OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
BASE='167981868986a3ee8c63de294565c6055daa9b5e';assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==BASE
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

# Only missing targeted old-defect operations and feedback trigger behavior.
def set_course(p,code,i):
 p.evaluate("([c,i])=>{saved.courses[c]={...(saved.courses[c]||{}),cursor:i,frontier:i};open('course',c)}",[code,i]);ready(p)
def pick_text(p,action,label):
 q=loc(p,action).filter(has_text=label)
 assert q.count()>=1,(action,label,dom(p))
 q.first.click();ready(p)
def remaining_legacy(p):
 out=[]
 for code,i in [('A01',1),('A03',0),('G04',4),('G07',0),('G07',3)]:
  row={'code':code,'index':i,'status':'NOT_PROVEN'}
  try:
   set_course(p,code,i)
   row['initial']=dom(p)
   if code=='A01':
    pool=p.locator('.loose-dots [data-action=bundleDot]:visible')
    # Prior 10/11 capacity and bundle transition already observed; setup only to reach unbundle.
    for _ in range(10):pool.first.click();ready(p)
    p.get_by_role('button',name=re.compile('捆好这10个一')).click();ready(p)
    assert '2个十＋3个一' in dom(p)['text']
    click(p,'unbundle');row['unbundled']=dom(p)
    assert '13个' in row['unbundled']['text'] and '0/10' in row['unbundled']['text'],row['unbundled']
    for _ in range(10):pool.first.click();ready(p)
    p.get_by_role('button',name=re.compile('捆好这10个一')).click();ready(p)
    pick_text(p,'bundleMeaning','一样多');row['meaning']=dom(p)
    assert any(x['action']=='bundleMeaning' and '一样多' in x['text'] and x['pressed']=='true' for x in row['meaning']['controls'])
    click(p,'check')
   elif code=='A03':
    q=loc(p,'cutCell');assert q.count()==4
    for k in [0,1,3]:q.nth(k).click();ready(p)
    row['selected']=dom(p);assert '3 / 3' in row['selected']['text']
    q.nth(1).click();ready(p);row['released']=dom(p);assert '2 / 3' in row['released']['text']
    q.nth(2).click();ready(p);assert '3 / 3' in dom(p)['text'];click(p,'check')
   elif code=='G04':
    pick_text(p,'reason','6是直径');row['reason']=dom(p)
    assert any(x['action']=='reason' and x['pressed']=='true' and '6是直径' in x['text'] for x in row['reason']['controls'])
    # Record formula and physical labels; do not regrade unrelated course math.
    row['formula']=row['initial']['text'];assert '3.14' in row['formula'] and '直径6' in row['formula']
   elif i==0:
    pick_text(p,'netFoldFace','E 折起');row['blockedE']=dom(p)
    assert '0/5' in row['blockedE']['text']
    for f in ['D','E','A','B','F']:pick_text(p,'netFoldFace',f+' 折起')
    row['fiveFolded']=dom(p);assert '5/5' in row['fiveFolded']['text'];click(p,'check')
   else:
    q=loc(p,'netFace').filter(has_text='E');assert q.count()==1
    q.click();ready(p);row['selected']=dom(p);assert any(x['action']=='netFace' and x['text']=='E' and x['pressed']=='true' for x in row['selected']['controls']);click(p,'check')
   row['final']=dom(p);row['status']='OBSERVED'
  except Exception as e:row['error']=repr(e);row['last']=dom(p)
  row['shot']=shot(p,f'{code}-{i}-remaining');out.append(row)
 return out
def rdready(p):
 p.wait_for_function("window.__AMC8_ReadingRuntime&&window.__AMC8_ReadingRuntime.engine().status().status==='ready'",timeout=45000)
def clean(q):
 return q.evaluate("e=>{let c=e.cloneNode(true);c.querySelectorAll('.rd-pinyin,[hidden]').forEach(x=>x.remove());return c.textContent.trim()}")
def rd_wrong(p,day):
 data=json.loads(unpack(cfg['reading']['data'][0],lambda n:(ROOT/n).read_bytes()))
 mats={m['id']:m for m in data['materials']};lesson=next(x for x in data['lessons'] if x['day']==day);m=mats[lesson['coreIds'][0]];q=m['questions'][0]
 # Authored key used only to deliberately trigger incorrect feedback; no reading answer correctness credit.
 assert q['type']=='choice' and isinstance(q['answer'],int),q['id']
 p.goto(url.replace('#math','#reading'),wait_until='domcontentloaded')
 p.wait_for_function("Boolean(document.querySelector('[data-home-hub]')||window.__AMC8_ReadingRuntime)",timeout=45000)
 hub=p.locator('[data-home-hub] [data-action=reading]:visible')
 if hub.count():hub.first.click()
 rdready(p)
 loc(p,'rdPlan').first.click();rdready(p)
 p.locator(f'[data-action=rdStart][data-day="{day}"]:visible').first.click();rdready(p)
 allpan=loc(p,'rdPanelAll')
 if allpan.count():allpan.first.click();rdready(p)
 loc(p,'rdReadDone').first.click();rdready(p)
 actual=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current().question.id");assert actual==q['id'],(actual,q['id'])
 choices=loc(p,'rdPick');assert choices.count()==len(q['options'])
 correct=q['options'][q['answer']];wrong=next(x for x in q['options'] if x!=correct)
 hit=[x for x in choices.all() if clean(x)==wrong];assert len(hit)==1
 before=p.evaluate("()=>window.__AMC8_ReadingRuntime.snapshot().events")
 hit[0].click();loc(p,'rdSubmit').first.click();rdready(p)
 after=p.evaluate("()=>window.__AMC8_ReadingRuntime.snapshot().events")
 fresh=[e for e in after[len(before):] if e.get('type')=='attempt' and e.get('questionId')==actual]
 row={'day':day,'id':actual,'wrong':wrong,'correctLabel':correct,'feedbackDOM':clean(p.locator('#app')),'visibleFeedback':p.evaluate("""()=>[...document.querySelectorAll('#app [class*="feedback"],#app [role="alert"],#app [aria-live]')].filter(e=>e.getClientRects().length).map(e=>e.innerText)"""),'attempts':fresh,'priorExact':before==after[:len(before)],'shot':shot(p,f'reading-feedback-{day}')}
 assert fresh and row['priorExact'],row
 return row

# Only missing assertions; setup interactions not counted as new prior evidence.
def legacy_final(p,code,index):
 set_course(p,code,index)
 row={'code':code,'index':index,'initial':dom(p)}
 if code=='A01':
  pool=p.locator('.loose-dots [data-action=bundleDot]:visible')
  for _ in range(10):pool.first.click();ready(p)
  row['ten']=dom(p)
  assert re.search(r'捆扎框\s*·\s*10/10',row['ten']['text'])
  if pool.count():
   if pool.first.is_enabled():pool.first.click();ready(p)
   else:row['extraDisabled']=True
  row['eleventh']=dom(p)
  assert re.search(r'捆扎框\s*·\s*10/10',row['eleventh']['text']) and '散点盘 · 3个' in row['eleventh']['text']
  p.get_by_role('button',name=re.compile('捆好这10个一')).click();ready(p)
  row['bundled']=dom(p)
  click(p,'unbundle');row['unbundled']=dom(p)
  assert re.search(r'捆扎框\s*·\s*10/10',row['unbundled']['text']) and '10个已捆成' not in row['unbundled']['text']
  row['shot']=shot(p,'A01-capacity-unbundle')
  return row
 if code=='A03':
  row['initial']=dom(p)
  row['shot']=shot(p,'A03-whole')
  return row
 if code=='G04' and index==0:
  ans='6'
 elif code=='G04':
  pick_text(p,'reason','6是直径')
  ans='18.84'
 elif code=='G07':
  for f in ['D','E','A','B','F']:pick_text(p,'netFoldFace',f+' 折起')
  assert '5/5' in dom(p)['text']
  ans='6'
 else:
  raise AssertionError(code)
 inputs=p.locator('#app input:visible:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=hidden])')
 row['inputs']=inputs.evaluate_all("es=>es.map(e=>({type:e.type,id:e.id,outer:e.outerHTML}))")
 assert inputs.count()==1,row['inputs']
 inputs.first.fill(ans);row['input']=inputs.first.input_value()
 click(p,'check');row['final']=dom(p)
 row['correctFeedback']='答对了' in row['final']['text']
 row['shot']=shot(p,code+'-missing-final')
 return row
def reading_final(p,day):
 r=rd_wrong(p,day)
 before=p.evaluate("()=>window.__AMC8_ReadingRuntime.snapshot().events")
 buttons=p.locator('#app button:visible')
 choices=[b for b in buttons.all() if clean(b)=='看讲解']
 r['explainControls']=[{'action':b.get_attribute('data-action'),'text':clean(b)} for b in buttons.all()]
 if len(choices)!=1 or not choices[0].is_enabled():
  r['explainError']='exact visible explanation button unavailable'
  return r
 choices[0].click();rdready(p)
 after=p.evaluate("()=>window.__AMC8_ReadingRuntime.snapshot().events")
 r['explanationDOM']=clean(p.locator('#app'))
 r['explanationVisible']=p.evaluate("""()=>[...document.querySelectorAll('#app [class*="feedback"],#app [class*="explain"],#app [role="alert"]')].filter(e=>e.getClientRects().length).map(e=>e.innerText)""")
 r['afterEvents']=after[len(before):]
 r['afterPrefixExact']=before==after[:len(before)]
 r['explanationShot']=shot(p,'reading-explanation-'+str(day))
 return r
report={'formal':BASE,'engine':engine,'lane':lane,'rows':[]}
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if engine=='chromium' else {}))
  subjects=[('A01',1),('A03',1),('G04',0)] if lane=='legacy-boundaries' else [(day,) for day in (4,18,43,71)]
  for item in subjects:
   c=b.new_context(viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(15000)
   try:
    if lane=='legacy-boundaries':boot(p);actual=legacy_final(p,*item)
    else:actual=reading_final(p,*item)
    report['rows'].append({'subject':item,'status':'OBSERVED','actual':actual})
   except Exception as e:report['rows'].append({'subject':item,'status':'NOT_PROVEN','error':repr(e)})
   finally:c.close()
  b.close()
finally:
 (OUT/f'd1-final-{lane}-{engine}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));srv.shutdown()
print('D1_FINAL '+json.dumps({'lane':lane,'engine':engine,'rows':[{k:v for k,v in x.items() if k!='actual'} for x in report['rows']]},ensure_ascii=False),flush=True)
