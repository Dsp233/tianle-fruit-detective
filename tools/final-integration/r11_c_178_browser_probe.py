import csv,hashlib,io,json,os,zipfile
from playwright.sync_api import sync_playwright

TARGET={"routes-0002":("COMP-E3BFBF87",{"candidate-count":"十位从小到大"}),
        "routes-0069":("COMP-AA342666",{"one-edge":"两端各是一块","all-edges":"连接上下的竖棱"}),
        "routes-0198":("COMP-03222016",{"unit-B":"平均分到刚才数出的相同份数"})}
with zipfile.ZipFile('muse/rc73/rc73-muse-acceptance-kit.zip') as z:
    raw=z.read('ledgers/routes-208.csv')
    assert hashlib.sha256(raw).hexdigest()=="a9dc1bedd2c6c1a11f619d19ab0795d71bca18fac0c2c92ad498ecb92d7f0596"
    rows=[r for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))) if r['caseId'] in TARGET]
    assert len(rows)==3
    cases={(r['familyId'],r['configurationId']):r for r in csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))) if r['environment']=='native_chrome' and r['seed']=='1'}

def ready(p):
    p.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=45000)

def click(p,action,code=None):
    q=p.locator(f'#app [data-action="{action}"]'+(f'[data-code="{code}"]' if code else '')+':visible')
    assert q.count()==1 and q.is_enabled(),(action,code)
    q.click();ready(p)

def state(p):
    return p.evaluate("""()=>{const t=playerTask(),o=reasoningState(t),s=o.state,n=ReasoningSession.current(s,o.graph);
      return {id:t.id,node:n?.id,level:s.hintLevels[n?.id],done:s.completed,hints:n?.hints,answer:n?.answer,
              graphValid:ReasoningGraph.validate(o.graph).length===0,attemptCount:saved.competition?.attempts?.length||0};}""")

report={}
with sync_playwright() as pw:
 for engine in ('chromium','webkit'):
  opts={'executable_path':os.environ['AMC_CHROMIUM'],'args':['--no-sandbox']} if engine=='chromium' else {}
  b=getattr(pw,engine).launch(**opts);p=b.new_page(viewport={'width':1024,'height':768},has_touch=True)
  p.goto('http://127.0.0.1:4189/qa/index.html');ready(p)
  report[engine]={}
  for r in rows:
   cid,markers=TARGET[r['caseId']]
   k=r['familyId'],r['configurationId']
   req={'familyId':k[0],'configuration':k[1],'seed':1,'generatorRevision':int(cases[k]['generatorRevision'])}
   assert p.evaluate('q=>AMC8_QA.loadCase(q,true)',req)['taskId']==cid;ready(p)
   attempts=state(p)['attemptCount']
   click(p,'reasoningOpen')
   if k[0]=='threeGroupBalance' and p.locator('#app [data-action=reasoningGoal]:visible').count():
    click(p,'reasoningGoal','B')
   click(p,'reasoningRoute',r['routeId'])
   evidence={}
   while state(p)['node'] and len(evidence)<len(markers):
    s=state(p);n=s['node'];assert s['graphValid']
    if n in markers:
     click(p,'reasoningHint')
     assert state(p)['level']==1
     click(p,'reasoningHint')
     z=state(p);shown=p.locator('.reasoning-panel').inner_text()
     assert z['level']==2 and markers[n] in z['hints'][1] and z['hints'][1] in shown,z
     assert str(z['answer']) not in z['hints'][1] and n not in z['done'] and z['attemptCount']==attempts
     evidence[n]=z['hints'][1]
    if len(evidence)<len(markers):
     for _ in range((len(s['hints'])-(state(p)['level'] or 0))): click(p,'reasoningHint')
     click(p,'reasoningExample')
     assert state(p)['done'][n]['providedBy']=='system'
   assert set(evidence)==set(markers) and state(p)['attemptCount']==attempts
   report[engine][r['caseId']]={'taskId':cid,'H2':evidence,'finalSubmitted':False}
  b.close()
print(json.dumps(report,ensure_ascii=False,indent=2))
