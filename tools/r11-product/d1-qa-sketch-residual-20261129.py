"""Only unresolved QA declaration and main/variant sketch assertions, not regrade."""
import os,json,functools,threading,subprocess,traceback,hashlib
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);ENGINE=os.environ['D_ENGINE'];FORMAL='332d77be9616b0905cc20d55faf38bd7cffecde2'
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
def snap(p):
 return p.evaluate("""()=>{const t=playerTask(), w=competitionState(),s=topicSession(),r=s?.items?.[s.cursor];return {taskId:t?.id,scopeBlocked:!!competitionScopedContent(t)?.scopeBlocked,eligibility:topicCurrentEligibility(),active:w?.activeScopeId,view:typeof view==='undefined'?null:view,cursor:s?.cursor,topics:saved.topicPractice.selectedTopicIds,scopes:Object.fromEntries(Object.entries(w?.scopes||{}).map(([k,v])=>[k,{input:v.input,help:v.help,answerState:v.answerState,key:v.lastSubmissionKey,feedback:v.feedback,sketch:v.sketch}])),attempts:saved.competition?.attempts||[],itemPassed:r?.passed,solutionOpen:w?.solutionOpen,text:document.querySelector('#app').innerText,controls:[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({a:e.dataset.action,scope:e.dataset.scope,code:e.dataset.code,label:e.innerText,disabled:e.disabled}))}}""")
def qa(p,persona):
 p.goto(URL+'qa/index.html',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 p.locator('#qa-family').select_option('outsideAngle');p.locator('#qa-persona').select_option(persona)
 p.locator('#qa-form button[type=submit]').click();ready(p)
 return snap(p)
def enter_main(p):
 t=p.evaluate('()=>({answer:playerTask().answer,value:playerTask().competition.answer})')
 q=a(p,'competitionPick')
 if q.count():p.locator('#app [data-action=competitionPick][data-index="'+str(t['answer'])+'"]:visible').click();ready(p)
 else:p.locator('#app [data-competition-input=main]:visible').fill(str(t['value']))
 return t
def boundary(p,x):
 x['blockedBefore']=qa(p,'P-A');before=x['blockedBefore']
 assert before['scopeBlocked'] and not before['eligibility']['eligible'],before
 for name in ('competitionHint','competitionShowSolution'):
  if a(p,name).count() and a(p,name).first.is_enabled():click(p,name)
  x[name]=snap(p)
 x['blockedAfterPick']=None
 try:enter_main(p);x['blockedAfterPick']=snap(p)
 except Exception as e:x['pickError']=repr(e)
 if a(p,'check').count() and a(p,'check').first.is_enabled():click(p,'check')
 x['blockedAfter']=snap(p);x['blockedShot']=shot(p,'scope-blocked-after')
 after=x['blockedAfter'];assert after['attempts']==before['attempts'] and after['scopes']['main']['help']==before['scopes']['main']['help'] and after['scopes']['main']['key']==before['scopes']['main']['key'] and not after['itemPassed'],after
 assert not after['solutionOpen'],after
 x['legalBefore']=qa(p,'');assert x['legalBefore']['taskId']==before['taskId'] and x['legalBefore']['eligibility']['eligible'] and not x['legalBefore']['scopeBlocked']
 click(p,'competitionHint');x['legalHint']=snap(p)
 assert x['legalHint']['scopes']['main']['help']['revealedHintIds'],x['legalHint']
 enter_main(p);click(p,'check');x['legalAfter']=snap(p);x['legalShot']=shot(p,'scope-legal-after')
 assert x['legalAfter']['scopes']['main']['answerState']=='correct' and x['legalAfter']['scopes']['main']['key'],x['legalAfter']
 x['pass']=True
def sketch(p,x):
 x['initial']=qa(p,'');assert x['initial']['eligibility']['eligible']
 def edit(scope,label,new):
  btn=p.locator('#app [data-action=learnerSketchOpen][data-scope="'+scope+'"]:visible')
  if scope=='main' and btn.count()==0:btn=p.locator('#app [data-action=learnerSketchOpen]:visible').first
  btn.click();ready(p)
  box=p.locator('#app [data-sketch-scope="'+scope+'"]:visible')
  box.locator('[data-learner-sketch-input=roleInput]').select_option('target');ready(p)
  box.locator('[data-learner-sketch-input=labelInput]').fill(label);box.locator('[data-learner-sketch-input=valueInput]').fill('')
  box.locator('[data-action=learnerSketchAdd]').click();ready(p)
  first=snap(p);x[scope+'Add']=first
  nodes=first['scopes'][scope]['sketch']['nodes'];n=next(n for n in nodes if n['label']==label)
  box.locator('button[data-action=learnerSketchSelect][data-code="'+n['id']+'"]').click();ready(p)
  box.locator('[data-learner-sketch-input=labelInput]').fill(new)
  box.locator('[data-learner-sketch-input=valueInput]').fill('')
  box.locator('[data-action=learnerSketchUpdate]').click();ready(p)
  edited=snap(p);x[scope+'Edit']=edited
  assert any(n['label']==new and not n.get('value') and n.get('role')=='target' for n in edited['scopes'][scope]['sketch']['nodes']),edited
  x[scope+'Shot']=shot(p,scope.replace(':','-')+'-edited')
  box.locator('[data-action=learnerSketchClose]').click();ready(p)
 edit('main','主未知','主未知修改')
 enter_main(p);click(p,'check');x['mainSubmitted']=snap(p);assert x['mainSubmitted']['scopes']['main']['answerState']=='correct'
 click(p,'competitionIndependentVariation');x['variantOpened']=snap(p);v=x['variantOpened']['active'];assert v.startswith('variation:')
 edit(v,'变未知','变未知修改')
 x['beforeVariantSubmit']=snap(p)
 ext=p.locator('details.competition-extension:visible').first
 answer=p.evaluate("()=>{const c=competitionScopedContent(playerTask());return {answer:c.extension?.answer,accepted:c.extension?.acceptedAnswers,raw:c.extension}}")
 x['variantAnswerStimulus']=answer
 value=answer.get('answer')
 if value is None:value=63
 ext.locator('[data-competition-input="extension"]:visible').fill(str(value))
 ext.locator('[data-action=competitionExtensionCheck]:visible').first.click();ready(p)
 x['variantSubmitted']=snap(p)
 assert x['variantSubmitted']['scopes'][v]['answerState']=='correct',x['variantSubmitted']
 def nodes(q,k):return q['scopes'][k]['sketch']['nodes']
 assert any(n['label']=='主未知修改' for n in nodes(x['variantSubmitted'],'main'))
 assert any(n['label']=='变未知修改' for n in nodes(x['variantSubmitted'],v))
 assert not any(n['label']=='主未知修改' for n in nodes(x['variantSubmitted'],v))
 assert not any(n['label']=='变未知修改' for n in nodes(x['variantSubmitted'],'main'))
 x['beforeReload']=snap(p)
 p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 x['afterReload']=snap(p)
 for k in ('main',v):assert nodes(x['beforeReload'],k)==nodes(x['afterReload'],k),(k,x['afterReload'])
 x['reloadShot']=shot(p,'sketch-reload');x['pass']=True
report={'formal':FORMAL,'engine':ENGINE,'scope':'Existing QA runtime, actual controls; no new math correctness credit','rows':[]}
with sync_playwright() as pw:
 b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
 for id,f in [('M73-R-C03',boundary),('M73-R-D08',sketch)]:
  c=b.new_context(viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(12000);x={'id':id,'pass':False}
  try:f(p,x)
  except Exception:x['error']=traceback.format_exc();x['lastText']=p.locator('#app').inner_text()[:3000];x['errorShot']=shot(p,id+'-error')
  report['rows'].append(x);print('D1_RESIDUAL '+json.dumps({'id':id,'pass':x['pass'],'error':x.get('error','')[:4000]},ensure_ascii=False),flush=True);c.close()
 b.close()
srv.shutdown()
(OUT/f'd1-qa-sketch-{ENGINE}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
