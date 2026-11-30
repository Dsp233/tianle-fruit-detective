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

# Exact original designed wrong-input paths, not arbitrary distractors.
with zipfile.ZipFile(kit) as z:
 designs=list(csv.DictReader(io.StringIO(z.read('ledgers/misconceptions-64.csv').decode('utf-8-sig'))))
lookup={(r['familyId'],r['configurationId'],r['seed'],r['generatorRevision']):r for r in cases}
def norm(t):return re.sub(r'\s+','',str(t))
def observe(p,d):
 k=tuple(d[x] for x in ['familyId','configurationId','seed','generatorRevision'])
 r=lookup.get(k);o={'design':d}
 if not r:return {**o,'status':'NO_EXACT_RECIPE'}
 ident=load(p,r);o['identity']=ident;o['caseId']=r['caseId'];o['initial']=dom(p)
 actual=p.evaluate("()=>playerTask()?.prompt");o['actualPrompt']=actual
 # Do not substitute an unrelated wrong value if original prompt has changed.
 if norm(d['questionForDesign']) not in norm(o['initial']['text']) and not (norm(d['questionForDesign'])==norm(actual) and ((d['familyId']=='chartAverage' and '得 2 分的有 5 人' in o['initial']['text'] and '得 4 分的有 5 人' in o['initial']['text'] and '得 6 分的有 2 人' in o['initial']['text']) or (d['familyId']=='natural-coordinateDistance' and 'A=(3,3)，B=(6,7)' in o['initial']['text']))):
  return {**o,'status':'PROMPT_CHANGED_REVIEW'}
 i=int(r['caseId'].split('I')[-1]);correct=main.get(i);wrong=d['designedWrongAnswer'];o['frozenCorrect']=correct
 if num(correct) is None or num(wrong) is None or num(correct)==num(wrong):return {**o,'status':'WRONG_VALUE_NOT_PROVEN'}
 q=loc(p,'competitionPick');inp=p.locator('#app [data-competition-input="main"]:visible,#app [data-competition-input="final"]:visible')
 if q.count():
  matches=[e for e in q.all() if num(e.inner_text())==num(wrong)]
  if len(matches)!=1:return {**o,'status':'NOT_REPRESENTABLE','options':[e.inner_text() for e in q.all()]}
  matches[0].click();ready(p)
 elif inp.count()==1:inp.fill(wrong)
 else:return {**o,'status':'NO_NATIVE_INPUT'}
 o['before']=state(p);click(p,'check');o['wrong']=state(p);o['wrongDOM']=dom(p)
 if loc(p,'competitionHint').count() and loc(p,'competitionHint').first.is_enabled():click(p,'competitionHint');o['H1']=dom(p)
 if loc(p,'competitionHintMore').count() and loc(p,'competitionHintMore').first.is_enabled():click(p,'competitionHintMore');o['H2']=dom(p)
 o['final']=state(p);o['shot']=shot(p,r['caseId']+'-wrong-'+d['pathNumber'])
 o['status']='OBSERVED';return o
report={'formal':BASE,'engine':engine,'shard':shard,'rows':[]}
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if engine=='chromium' else {}))
  for d in [d for d in designs if d['familyId'] in ['threeGroupBalance','chartAverage','natural-coordinateDistance']][shard::4]:
   c=b.new_context(viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(10000)
   try:boot(p,True);report['rows'].append(observe(p,d))
   except Exception as e:report['rows'].append({'design':d,'status':'NOT_PROVEN','error':repr(e)})
   finally:c.close()
  b.close()
finally:
 (OUT/f'd1-designed-corrected-{engine}-{shard}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));srv.shutdown()
print(json.dumps([{'id':x['design']['familyId'],'path':x['design']['pathNumber'],'status':x['status']} for x in report['rows']],ensure_ascii=False),flush=True)
