"""D1 residual: exact QA scope, C01 fixed people, main/variant sketch isolation; no math regrade."""
import os, json, functools, threading, subprocess, traceback, hashlib
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT'])
ENGINE=os.environ['D_ENGINE']
FORMAL='220330d43d642361212d62585aa9781f790aa54b'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==FORMAL
OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_port}/'
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def a(p,x):return p.locator('#app [data-action="'+x+'"]:visible')
def click(p,x):
 a(p,x).first.click(timeout=8000);ready(p)
def shot(p,name):
 f=OUT/(name+'.png');p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def text(p):return p.locator('#app').inner_text()
def qa(p,fam,persona):
 p.goto(URL+'qa/index.html',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 p.locator('#qa-family').select_option(fam);p.locator('#qa-persona').select_option(persona)
 p.locator('#qa-form button[type=submit]').click();ready(p)
 return {'text':text(p),'qa':p.evaluate('AMC8_QA.current()'),'scope':p.evaluate("()=>({topics:saved.topicPractice.selectedTopicIds,blocked:!!competitionScopedContent(playerTask())?.scopeBlocked,taskId:playerTask()?.id})"),'checkEnabled':a(p,'check').count()>0 and a(p,'check').first.is_enabled()}
def boundary(p):
 # G02 is absent from P-A; P-C contains G02? P-C contains G01 but not G02, so use declared full automatic scope for positive.
 no=qa(p,'outsideAngle','P-A');no['shot']=shot(p,'qa-insufficient')
 yes=qa(p,'outsideAngle','');yes['shot']=shot(p,'qa-legal')
 assert no['scope']['blocked'] and not no['checkEnabled'],no
 assert not yes['scope']['blocked'] and yes['checkEnabled'],yes
 assert no['qa']['taskId']==yes['qa']['taskId']
 return {'insufficient':no,'legal':yes}
def fruit(p):
 p.goto(URL+'index.html#math',wait_until='domcontentloaded');ready(p)
 # Open exact existing legacy route only; no new learning/effect credit.
 p.evaluate("open('fruit')");p.locator('#app .people').wait_for(timeout=15000)
 groups=p.evaluate("""()=>[...document.querySelectorAll('#app .people .person')].map(e=>({name:e.querySelector('strong').textContent,group:['r','o','y'].find(x=>e.classList.contains(x)),fruit:e.querySelector('.fruit').textContent}))""")
 assert len(groups)==7 and len(set(x['name'] for x in groups))==7
 assert [sum(x['group']==g for x in groups) for g in ['r','o','y']]==[2,3,2]
 assert sum('🍎' in x['fruit'] for x in groups)==sum('🍌' in x['fruit'] for x in groups)==5
 assert all(x['fruit']=={'r':'🍎','o':'🍎🍌','y':'🍌'}[x['group']] for x in groups)
 images=[shot(p,'fruit-fixed')]
 # Exercise exact first five pre-existing person-set selections, not independent grading credit.
 for i,ids in enumerate([[0,1],[0,1,2,3,4],[2,3,4,5,6],[5,6],[2,3,4]]):
  for k in ids:p.locator('#app [data-action=person][data-index="'+str(k)+'"]:visible').click();ready(p)
  click(p,'check');assert a(p,'next').count(),text(p);images.append(shot(p,'fruit-'+str(i+1)));click(p,'next')
 assert '2、3、2' in text(p) or '不同' in text(p)
 p.locator('#app [data-input=number]:visible').fill('7');click(p,'check');assert a(p,'next').count(),text(p)
 return {'groups':groups,'union':7,'apple':5,'banana':5,'selections':5,'images':images+[shot(p,'fruit-union')]}
def sketch(p):
 yes=qa(p,'outsideAngle','');assert not yes['scope']['blocked']
 def scopeinfo():return p.evaluate("""()=>{let t=playerTask(),w=competitionState();return {active:w.activeScopeId,variant:CompetitionWork.variationId(t),scopes:Object.fromEntries(Object.entries(w.scopes).map(([k,v])=>[k,{sketch:v.sketch,answerState:v.answerState}]))}}""")
 def edit(scope,label,new):
  p.locator('#app [data-action=learnerSketchOpen][data-scope="'+scope+'"]:visible').click();ready(p)
  box=p.locator('#app [data-sketch-scope="'+scope+'"]:visible')
  box.locator('[data-learner-sketch-input=labelInput]').fill(label)
  box.locator('[data-learner-sketch-input=valueInput]').fill('')
  box.locator('[data-learner-sketch-input=roleInput]').select_option('target')
  box.locator('[data-action=learnerSketchAdd]').click();ready(p)
  box.locator('[data-learner-sketch-input=labelInput]').fill(new)
  box.locator('[data-action=learnerSketchUpdate]').click();ready(p)
  assert any(n['label']==new and not n.get('value') for n in scopeinfo()['scopes'][scope]['sketch']['nodes'])
  box.locator('[data-action=learnerSketchClose]').click();ready(p)
 edit('main','主未知','主未知修改')
 # Existing authored answer used solely to reach actual variation.
 t=p.evaluate('()=>({answer:playerTask().answer,value:playerTask().competition.answer})')
 q=a(p,'competitionPick')
 if q.count():p.locator('#app [data-action=competitionPick][data-index="'+str(t['answer'])+'"]:visible').click()
 else:p.locator('#app [data-competition-input=main]:visible').fill(str(t['value']))
 click(p,'check')
 v=scopeinfo()['variant']
 # Open existing real variant disclosure without calling product mutators.
 ext=p.locator('details.competition-extension')
 if ext.count() and ext.locator('summary').count() and not ext.get_attribute('open'):ext.locator('summary').click()
 edit(v,'变未知','变未知修改')
 before=scopeinfo()
 assert any(n['label']=='主未知修改' for n in before['scopes']['main']['sketch']['nodes'])
 assert not any(n['label']=='主未知修改' for n in before['scopes'][v]['sketch']['nodes'])
 s=shot(p,'sketch-isolation')
 p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 after=scopeinfo()
 assert before['scopes']['main']['sketch']==after['scopes']['main']['sketch'] and before['scopes'][v]['sketch']==after['scopes'][v]['sketch']
 return {'before':before,'after':after,'shot':s,'reload':shot(p,'sketch-reload'),'limit':'main actual submission only; variant submission not claimed'}
report={'formal':FORMAL,'engine':ENGINE,'rows':[]}
with sync_playwright() as pw:
 b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
 for id,f in [('M73-R-C03',boundary),('MT-17',fruit),('M73-R-D08',sketch)]:
  c=b.new_context(viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(10000)
  try:row={'id':id,'status':'OBSERVED','actual':f(p)}
  except Exception:row={'id':id,'status':'PARTIAL_OR_TEST_ERROR','error':traceback.format_exc(),'text':text(p)[:5000],'shot':shot(p,id+'-error')}
  report['rows'].append(row);print('D1_RESIDUAL '+json.dumps({'id':id,'status':row['status'],'error':row.get('error')},ensure_ascii=False),flush=True);c.close()
 b.close()
srv.shutdown()
(OUT/f'd1-residual-{ENGINE}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
