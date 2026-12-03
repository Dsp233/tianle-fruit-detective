"""HINT-10 actual outstanding per-route per-node hint/diagram capture.
Use exact original 208-row ledger; exclude four historically policy-blocked rows.
Use native scaffold examples for navigation only; never submit a final answer."""
import csv,io,zipfile,json,os,hashlib,time,traceback,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'
ROOT=Path(os.environ['D_PRODUCT']);OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
ENGINE=os.environ['D_ENGINE'];SHARD=int(os.environ['D_SHARD']);SHARDS=int(os.environ.get('D_SHARDS','12'))
PUB='https://dsp233.github.io/tianle-fruit-detective/'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==FORMAL
with zipfile.ZipFile(ROOT/'muse/rc73/rc73-muse-acceptance-kit.zip') as z:
 ledger=z.read('ledgers/routes-208.csv')
 assert hashlib.sha256(ledger).hexdigest()=='a9dc1bedd2c6c1a11f619d19ab0795d71bca18fac0c2c92ad498ecb92d7f0596'
 routes=list(csv.DictReader(io.StringIO(ledger.decode('utf-8-sig'))))
 instances=list(csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))))
rows=[r for r in routes if r['policyBlocked']=='False']
assert len(rows)==204 and len(routes)==208
cases={(r['familyId'],r['configurationId']):r for r in instances if r['environment']=='native_chrome' and r['seed']=='1'}
report={'formal':FORMAL,'engine':ENGINE,'shard':SHARD,'shards':SHARDS,'originalRouteLedgerSha256':hashlib.sha256(ledger).hexdigest(),'rows':[],'errors':[]}
def ready(p):
 p.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=45000)
def control(p,a,code=None):
 return p.locator('#app [data-action="'+a+'"]'+('[data-code="'+code+'"]' if code is not None else '')+':visible')
def click(p,a,code=None):
 q=control(p,a,code);assert q.count()==1 and q.is_enabled(),(a,code,q.count());q.click();ready(p)
def read(p):
 return p.evaluate("""()=>{let t=playerTask(),r=reasoningState(t),n=ReasoningSession.current(r.state,r.graph),panel=document.querySelector('.reasoning-panel');return {id:t.id,routeId:r.state.routeId,goal:r.state.goalChoice,activeNode:n?.id||null,completed:r.state.completed,levels:r.state.hintLevels,nodes:r.graph.routes.find(x=>x.id===r.state.routeId)?.nodes.map(x=>({id:x.id,prompt:x.prompt,hints:x.hints,prerequisiteIds:x.prerequisiteIds,unit:x.unit,scaffoldKind:x.scaffoldKind})),panelText:panel?.innerText,panelHTML:panel?.outerHTML,graphs:[...document.querySelectorAll('#app .reasoning-panel figure,#app .reasoning-panel svg,#app .competition-hint figure,#app .competition-hint svg')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,label:e.getAttribute('aria-label'),text:e.textContent})),attemptCount:saved.competition?.attempts?.length||0}}""")
def identity(p):
 result={}
 for path in ('index.html','amc8/index.html','source/index.html','qa/index.html'):
  q=p.request.get(PUB+path+'?d1route='+str(time.time_ns()),headers={'Cache-Control':'no-cache'})
  h=hashlib.sha256(q.body()).hexdigest()
  assert q.ok and h==hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),(path,q.status,h)
  result[path]=h
 q=p.request.get(PUB+'amc8-g1-release.json?d1route='+str(time.time_ns()))
 assert q.ok and q.json()['sourceSha']==FORMAL
 return result
def save(): (OUT/'d1-route-node-residual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
with sync_playwright() as pw:
 b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
 ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);p=ctx.new_page();p.set_default_timeout(10000)
 try:
  report['identityBefore']=identity(p)
  p.goto(PUB+'qa/index.html',wait_until='domcontentloaded');ready(p)
  for r in rows[SHARD::SHARDS]:
   x={'routeCaseId':r['caseId'],'familyId':r['familyId'],'configurationId':r['configurationId'],'routeId':r['routeId'],'nodeObservations':[]}
   report['rows'].append(x);save()
   try:
    case=cases[(r['familyId'],r['configurationId'])]
    req={'familyId':r['familyId'],'configuration':r['configurationId'],'seed':1,'generatorRevision':int(case['generatorRevision'])}
    x['recipe']=req;x['instanceCaseId']=case['caseId']
    ident=p.evaluate('q=>AMC8_QA.loadCase(q,true)',req);ready(p)
    assert all(ident[k]==v for k,v in req.items()),ident
    x['taskId']=ident['taskId'];x['prompt']=p.locator('.task-title').first.inner_text()
    x['graphRoutes']=p.evaluate("()=>reasoningState(playerTask()).graph.routes.map(r=>({id:r.id,name:r.name,nodes:r.nodes.map(n=>n.id)}))")
    x['allowed']=p.evaluate("()=>SourceCatalog.taskAllowed(playerTask(),topicSessionSettings()).map(r=>r.id)")
    before=read(p);initialAttempts=before['attemptCount']
    click(p,'reasoningOpen')
    if r['familyId']=='threeGroupBalance' and control(p,'reasoningGoal').count():
     click(p,'reasoningGoal','C' if r['routeId']=='direct-C' else 'B')
    click(p,'reasoningRoute',r['routeId'])
    a=read(p);assert a['routeId']==r['routeId'] and a['nodes']
    x['nodeDefinitions']=a['nodes']
    # Actual general H1/H2 for this selected route, if available.
    q=p.locator('#app [data-action=competitionHint][data-scope=main]:visible')
    if q.count()==1:
     q.click();ready(p);x['routeH1']=p.locator('.competition-hints[data-scope-id=main]').inner_text()
     q=p.locator('#app [data-action=competitionHintMore][data-scope=main]:visible')
     if q.count()==1:q.click();ready(p);x['routeH2']=p.locator('.competition-hints[data-scope-id=main]').inner_text()
     q=p.locator('#app [data-action=competitionCloseHints][data-scope=main]:visible')
     if q.count()==1:q.click();ready(p)
    seen=set()
    for _ in range(len(a['nodes'])+2):
     curr=read(p);n=curr['activeNode']
     if n is None:break
     assert n not in seen,(n,'node did not advance');seen.add(n)
     node=next(v for v in a['nodes'] if v['id']==n)
     v={'nodeId':n,'before':curr,'hintStages':[]};x['nodeObservations'].append(v);save()
     for h in node['hints']:
      click(p,'reasoningHint');stage=read(p)
      assert stage['activeNode']==n
      v['hintStages'].append({'expectedPrompt':h,'actual':stage})
     # Demonstration advances without granting independent response evidence.
     click(p,'reasoningExample');v['afterExample']=read(p)
     assert v['afterExample']['completed'][n]['providedBy']=='system'
     save()
    x['end']=read(p);x['allNodesObserved']=seen=={n['id'] for n in a['nodes']}
    x['noFinalSubmission']=x['end']['attemptCount']==initialAttempts
    assert x['allNodesObserved'] and x['noFinalSubmission']
    x['status']='OBSERVED_PENDING_SEMANTIC_ADJUDICATION'
   except Exception:
    x['status']='PARTIAL';x['error']=traceback.format_exc()
    try:
     f=OUT/(r['caseId']+'-partial.png');p.screenshot(path=str(f),full_page=True)
     x['last']={'screenshot':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'ui':p.locator('#app').inner_text()}
    except Exception:pass
   save()
  report['identityAfter']=identity(p)
 except Exception:report['errors'].append(traceback.format_exc())
 finally:save();ctx.close();b.close()
print('D1_ROUTE_NODE '+json.dumps({'rows':len(report['rows']),'completeObservation':sum(v.get('allNodesObserved',False) for v in report['rows']),'errors':report['errors']},ensure_ascii=False))
