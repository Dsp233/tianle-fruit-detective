"""R09/V12-MATH-10 target three source-backed semantic mismatches. No grading replay."""
import os,json,hashlib,traceback,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc';PUB='https://dsp233.github.io/tianle-fruit-detective/'
SID=os.environ['D_SKILL'];ENGINE=os.environ['D_ENGINE']
x={'formal':FORMAL,'engine':ENGINE,'skill':SID,'errors':[],'screens':[]}
def save(): (OUT/'d1-demo-semantic.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def ident(p):
 r={};receipt=p.request.get(PUB+'amc8-g1-release.json?d1='+str(time.time_ns()));assert receipt.ok and receipt.json()['sourceSha']==FORMAL
 for k in ['index.html','amc8/index.html','source/index.html','qa/index.html']:
  z=p.request.get(PUB+k+'?d1='+str(time.time_ns()));h=hashlib.sha256(z.body()).hexdigest();assert z.ok and h==hashlib.sha256((ROOT/k).read_bytes()).hexdigest();r[k]=h
 return {'sourceSha':FORMAL,**r}
def ready(p):p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def click(p,a,code=None,value=None):
 q=p.locator('#app [data-action="'+a+'"]'+('[data-code="'+code+'"]' if code else '')+('[data-value="'+value+'"]' if value else '')+':visible')
 assert q.count()==1,(a,code,value,q.count());q.first.click();ready(p)
def capture(p,name):
 z={'name':name,'text':p.locator('#app').inner_text(),'aria':p.locator('#app').aria_snapshot(),'controls':p.locator('#app [data-action]:visible').evaluate_all("es=>es.map(e=>({action:e.dataset.action,code:e.dataset.code,value:e.dataset.value,text:e.innerText,disabled:e.disabled}))")}
 p.screenshot(path=str(OUT/(name+'.png')),full_page=True);x['screens'].append(z);save()
def state(p):
 return p.evaluate("()=>({view,demoSkillId,demoCursor,task:DEMO_TASKS[demoSkillId],groups:demoGroups(DEMO_TASKS[demoSkillId]).length,fullDraft:draft})")
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  ctx=b.new_context(viewport={'width':1024,'height':768});p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident(p)
  p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p)
  q=p.locator('#app summary').filter(has_text='家长查看')
  if p.locator('#app [data-action=knowledge]:visible').count()==0 and q.count():q.first.click();ready(p)
  click(p,'knowledge');click(p,'network',SID.split('.')[0]);click(p,'networkSkill',SID);click(p,'learn',SID)
  capture(p,'concept-definition')
  click(p,'learnTab',value='why');capture(p,'concept-why')
  click(p,'learnTab',value='use');click(p,'learnCounter');capture(p,'concept-use-counterexample')
  click(p,'demo',SID);capture(p,'demo-initial');z=state(p);assert z['demoSkillId']==SID and z['task']['skillId']==SID
  x['sourceTask']=z['task'];x['groups']=z['groups'];save()
  # A few representative native replay steps, plus complete replay when short.
  # Long enumeration C03.02: initial demand and repeat policy plus first displayed example suffice.
  limit=z['groups'] if z['groups']<=30 else 5
  for i in range(limit):
   click(p,'demoNext');x.setdefault('stepStates',[]).append({'step':i+1,'cursor':state(p)['demoCursor'],'text':p.locator('#app').inner_text()});save()
  capture(p,'demo-last-observed');x['final']=state(p);x['identityAfter']=ident(p)
  assert x['identityBefore']==x['identityAfter'];ctx.storage_state(path=str(OUT/'demo-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save()
