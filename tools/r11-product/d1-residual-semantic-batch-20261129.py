"""Only residual all-seed non-SVG initial semantics and current exact route exclusion.
No new grading, no phase replay, no product mutations. Use original frozen RC73 recipes."""
import os,json,zipfile,csv,io,threading,functools,hashlib,sys,subprocess
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']); OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
BASE='332d77be9616b0905cc20d55faf38bd7cffecde2'; assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==BASE
sys.path.insert(0,str(ROOT/'tools'))
from g1_reading_packets import config,unpack
row=config((ROOT/'qa/index.html').read_text())['math']['scripts'][-1]
assert row['id']=='f12930312b8e007ab222216e6f478d87b24a0856ed7b0e191a98326ce32bec85'
qa=unpack(row,lambda n:(ROOT/n).read_bytes()).decode()
with zipfile.ZipFile(ROOT/'muse/rc73/rc73-muse-acceptance-kit.zip') as z:
 cases=[r for r in csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))) if r['environment']=='native_chrome' and r['expectedTrack']=='ANSWERABLE']
assert len(cases)==755
engine=os.environ['D_ENGINE']; shard=int(os.environ['D_SHARD']); lane=os.environ['D_LANE']
if lane=='visual': cases=[r for r in cases if int(r['seed'])!=1][shard::6]
else: cases=[r for r in cases if int(r['seed'])==1][shard::4]
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/index.html#math'
def load(p,r):
 req=dict(familyId=r['familyId'],configuration=r['configurationId'],seed=int(r['seed']),generatorRevision=int(r['generatorRevision']))
 x=p.evaluate('r=>AMC8_QA.loadCase(r,true)',req)
 assert all(x[k]==v for k,v in req.items()),x
 p.wait_for_function("progressStore.getStatus()==='ready'",timeout=10000)
 return x
def graphic(p):
 # Existing all-seed projection already has SVG geometry; collect other visible objects and accessible labels.
 return p.evaluate("""()=>{const root=document.querySelector('#app');const visible=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden';let q=[...root.querySelectorAll('figure,img,[role=img],[class*="diagram"],[class*="figure"],[class*="visual"],[class*="pictogram"],[class*="model"],[class*="sketch"],[class*="icon"]')].filter(visible).filter(e=>!e.closest('svg'));q=q.filter(e=>!q.some(o=>o!==e&&o.contains(e)));return {text:root.innerText,nonSvg:q.map(e=>({html:e.outerHTML,aria:e.getAttribute('aria-label'),text:e.innerText||e.textContent,rect:{width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height}})),svgLabels:[...root.querySelectorAll('svg')].filter(visible).map(e=>({label:e.getAttribute('aria-label'),texts:[...e.querySelectorAll('text')].map(t=>t.textContent)}))}}""")
def routes(p):
 return p.evaluate("""()=>{let t=playerTask(),settings=topicSessionSettings(),all=SourceCatalog.taskRoutes(t),allowed=SourceCatalog.taskAllowed(t,settings);let out=[];for(let r of allowed){const required=[...new Set(r.requiredSkills||[])];const allowedIds=x=>SourceCatalog.taskAllowed(t,x).map(z=>z.id);const a=allowedIds(settings);let exclusions=required.map(skill=>{const next={...settings,excludedSkillIds:[...new Set([...(settings.excludedSkillIds||[]),skill])]},ids=allowedIds(next);return {skill,ids,removed:!ids.includes(r.id),alternativeExactly:JSON.stringify(ids.slice().sort())===JSON.stringify(allowed.filter(z=>!(z.requiredSkills||[]).includes(skill)).map(z=>z.id).sort())}});out.push({id:r.id,required,unverified:r.unverifiedKnowledge||[],exclusions,nodes:(t.competition.routes.find(x=>x.id===r.id)?.nodes||[]).map(n=>({id:n.id,skillUses:n.skillUses||[],dependencies:n.dependsOn||n.dependencies||[],target:n.target||null}))})}let scope=SourceCatalog.teachingScope(t,settings);return {all:all.map(r=>({id:r.id,required:r.requiredSkills,gaps:r.unverifiedKnowledge})),allowed:out,methods:scope?.methods||[],variation:scope?.variation||null,blocked:!!competitionScopedContent(t)?.scopeBlocked}}""")
report={'formal':BASE,'lane':lane,'engine':engine,'shard':shard,'rows':[]}
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if engine=='chromium' else {}))
  c=b.new_context(viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(10000)
  p.goto(url,wait_until='domcontentloaded');p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000);p.add_script_tag(content=qa);p.wait_for_function('Boolean(window.AMC8_QA)')
  for r in cases:
   x={'id':r['caseId'],'status':'NOT_PROVEN'}
   try:
    x['identity']=load(p,r)
    x['observed']=graphic(p) if lane=='visual' else routes(p)
    if lane=='route':
     a=x['observed'];assert a['allowed'] and not a['blocked']
     assert all(q['required'] and all(e['removed'] and e['alternativeExactly'] for e in q['exclusions']) for q in a['allowed'])
    x['status']='OBSERVED'
   except Exception as e:x['error']=repr(e)
   report['rows'].append(x)
   print('D1_BATCH_ROW '+json.dumps({'id':x['id'],'status':x['status'],'error':x.get('error'),'routeCount':len(x.get('observed',{}).get('allowed',[]))},ensure_ascii=False),flush=True)
  c.close();b.close()
finally:
 (OUT/f'd1-residual-{lane}-{engine}-{shard}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 srv.shutdown()
print('D1_BATCH_SUMMARY '+json.dumps({'lane':lane,'engine':engine,'shard':shard,'expected':len(cases),'observed':sum(r['status']=='OBSERVED' for r in report['rows'])}),flush=True)
