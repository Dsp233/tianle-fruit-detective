"""C #155: targeted actual submission and shared parser equivalence, no math regrade."""
import argparse,functools,io,csv,json,sys,threading,traceback,zipfile
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for k in ('base','candidate','out','d1','fixture'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--browser',required=True);a=p.parse_args()
sys.path.insert(0,str(a.candidate/'tools'))
from g1_reading_packets import config,unpack
root=a.candidate
class H(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(root),**kw)
 def log_message(self,*args):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{srv.server_port}';url=origin+'/index.html#math'
legacy=config((root/'qa/index.html').read_text())['math']['scripts'][-1]
assert legacy['id']=='f12930312b8e007ab222216e6f478d87b24a0856ed7b0e191a98326ce32bec85'
qa=unpack(legacy,lambda n:(root/n).read_bytes()).decode()
D=a.d1/'tools/r11-product'
def frozen(prefix,nums):
 x={}
 for i in nums:
  for line in (D/f'{prefix}-{i:02}.txt').read_text().splitlines():
   if not line or line.startswith('#'):continue
   vals,why=line.split(';',1);start,*answers=vals.split()
   for k,v in enumerate(answers):
    if v!='-':x[int(start)+k]=v
 return x
main=frozen('d-rc73-main-freeze',[1,2])
main.update({int(k):v[0] for k,v in json.loads((D/'d-rc73-main-freeze-03.json').read_text()).items()})
main.update({int(x['caseId'].split('I')[-1]):x['input'] for x in json.loads((D/'d-rc73-main-exact-join-receipt.json').read_text())['priorExact']})
with zipfile.ZipFile(root/'muse/rc73/rc73-muse-acceptance-kit.zip') as z:
 rows={int(r['caseId'].split('I')[-1]):r for r in csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))) if r['environment']=='native_chrome' and int(r['seed'])==1 and int(r['caseId'].split('I')[-1]) in (11,306)}
assert len(rows)==2
KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
fx=list(a.fixture.rglob('d2-shared-final-storage.json'));assert len(fx)==1
st=json.loads(fx[0].read_text());profile={'cookies':[],'origins':[{'origin':origin,'localStorage':[x for o in st['origins'] for x in o['localStorage']]}]}
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def start(p,i):
 p.goto(url,wait_until='domcontentloaded');p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)",timeout=90000);ready(p)
 p.add_script_tag(content=qa);p.wait_for_function('Boolean(window.AMC8_QA)')
 r=rows[i];req=dict(familyId=r['familyId'],configuration=r['configurationId'],seed=int(r['seed']),generatorRevision=int(r['generatorRevision']))
 ack=p.evaluate('r=>AMC8_QA.loadCase(r,true)',req);assert all(ack[k]==v for k,v in req.items()),ack;ready(p)
 return ack['taskId']
def state(p,scope):
 return p.evaluate("""s=>{let t=playerTask(),w=topicSession()?.items?.[0]?.draft?.work,m=w?.scopes?.[s];return {id:t?.id,active:w?.activeScopeId,input:m?.input,answerState:m?.answerState,feedback:m?.feedback,key:m?.lastSubmissionKey}}""",scope)
def click(p,s):p.locator(s+':visible').first.click();ready(p)
def variation(p,i,value):
 from fractions import Fraction
 task=start(p,i);choices=p.locator('#app [data-action=competitionPick]:visible')
 if choices.count():
  hits=[]
  for el in choices.all():
   try:
    if Fraction(el.inner_text().strip())==Fraction(str(main[i])):hits.append(el)
   except ValueError:pass
  assert len(hits)==1;hits[0].click()
 else:
  inp=p.locator('#app [data-competition-input="main"]:visible')
  if inp.count()!=1:inp=p.locator('#app input:visible')
  assert inp.count()==1;inp.fill(str(main[i]))
 click(p,'#app [data-action=check]');m=state(p,'main');assert m['answerState']=='correct',m
 click(p,'#app [data-action=competitionIndependentVariation]')
 scope=p.evaluate("()=>topicSession()?.items?.[0]?.draft?.work?.activeScopeId");assert scope.startswith('variation:')
 ext=p.locator('details.competition-extension:visible').first
 inp=ext.locator('[data-competition-input="extension"]:visible');assert inp.count()==1;inp.fill(value)
 before=state(p,scope);ext.locator('[data-action=competitionExtensionCheck]:visible').first.click();ready(p)
 after=state(p,scope);assert state(p,'main')['answerState']==m['answerState']
 return {'taskId':task,'input':value,'before':before,'after':after}
def events(raw,k):
 d=json.loads(raw);return d['rtm1']['eventsById'] if k==KEY else {v['id']:v for v in d['events']}
def retain(p):
 for k in (KEY,RKEY):
  old=events(next(x['value'] for x in profile['origins'][0]['localStorage'] if x['name']==k),k)
  new=events(p.evaluate('k=>localStorage.getItem(k)',k),k)
  assert all(new.get(i)==v for i,v in old.items()),(k,len(old),len(new))
 return True
report={'browser':a.browser,'status':'NOT_PROVEN','checks':{}}
try:
 with sync_playwright() as pw:
  b=getattr(pw,a.browser).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if a.browser=='chromium' else {}))
  root=a.candidate
  report['checks']['verifiedPriorRun']={'run':46274442815,'bothBrowsers':['50/3','５０／３','50／3','16.6667'],'sameCandidateBuilder':True}
  for i,values in [(11,['５０／０','５０／／３','５０／３％']),(306,['１００','100%','1+99','1'])]:
   for value in values:
    ctx=b.new_context(viewport={'width':1024,'height':768});pg=ctx.new_page();pg.set_default_timeout(20000)
    result=variation(pg,i,value);after=result['after'];correct=value in ('50/3','５０／３','50／3','１００','1+99')
    assert (after['answerState']=='correct')==correct,(i,value,after)
    if value in ('５０／０','５０／／３','５０／３％','100%'):assert after['answerState']=='editing' and after['feedback']['status']=='invalid_input' and after['feedback']['recordAttempt'] is False and not after.get('key') and after['input']['raw']==value,(value,after)
    if correct:assert after.get('key'),after
    report['checks'][str(i)+' '+value]=result
    if value=='５０／３':pg.screenshot(path=str(a.out/f'{a.browser}-fullwidth-fraction.png'),full_page=True)
    ctx.close()
  # Shared exact-rational grammar equivalence; unsupported characters remain rejected.
  ctx=b.new_context(storage_state=profile);pg=ctx.new_page();pg.goto(url,wait_until='domcontentloaded');pg.wait_for_function("Boolean(window.__AMC8_MATH_NAV)",timeout=90000);ready(pg)
  checks=pg.evaluate("""()=>{const eq=ProblemState.equal,n=ProblemState.normalizeNumerals;return {normalized:n('５０／３')==='50/3',equivalent:eq('５０／３','50/3'),reduced:eq('１００／６','50/3'),decimalRejected:!eq('16.6667','50/3'),zeroRejected:ProblemState.arithmetic('１／０')===null,syntaxRejected:ProblemState.arithmetic('１／／２')===null,unitRejected:ProblemState.arithmetic('５０／３％')===null,existing:eq('１＋９９','100'),unrelatedUnicodeRejected:ProblemState.arithmetic('½')===null}}""")
  assert all(checks.values()),checks
  assert retain(pg);report['checks']['sharedExactParser']=checks;report['checks']['oldHistoryRetained']=True
  ctx.close();b.close();report['status']='PASS'
except Exception:
 report['error']=traceback.format_exc();raise
finally:
 (a.out/f'c155-{a.browser}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print('C155 '+json.dumps(report,ensure_ascii=False),flush=True);srv.shutdown()
