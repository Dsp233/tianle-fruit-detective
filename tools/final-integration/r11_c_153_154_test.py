"""Reuse D2 isolated artifacts: persistent actual retry and exact optional report separation."""
import argparse,copy,json,re,threading,traceback
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for k in ('base','candidate','out','fixture','before'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--browser',required=True);a=p.parse_args()
KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1';root=a.candidate
class H(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(root),**kw)
 def log_message(self,*args):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{srv.server_port}';url=origin+'/index.html'
def profile(path,filename):
 f=list(path.rglob(filename));assert len(f)==1,f
 st=json.loads(f[0].read_text());rows=[x for o in st['origins'] for x in o['localStorage']]
 return {'cookies':[],'origins':[{'origin':origin,'localStorage':rows}]}
after=profile(a.fixture,'d2-shared-final-storage.json')
before=profile(a.before,'d2-shared-residual-storage.json')
def raw(st,k):return next(x['value'] for x in st['origins'][0]['localStorage'] if x['name']==k)
def saved(p,k):return p.evaluate('k=>localStorage.getItem(k)',k)
def events(s,k):
 d=json.loads(s);return d['rtm1']['eventsById'] if k==KEY else {v['id']:v for v in d['events']}
def retained(p,st):
 for k in (KEY,RKEY):
  old=events(raw(st,k),k);new=events(saved(p,k),k)
  assert all(new.get(i)==v for i,v in old.items()),(k,len(old),len(new))
 return True
def shot(p,n):p.screenshot(path=str(a.out/f'{a.browser}-{n}.png'),full_page=True)
def rd(p):
 p.goto(url+'#reading-parent',wait_until='domcontentloaded');p.locator('.rd-parent').wait_for(timeout=90000)
def report(p):return p.evaluate('()=>window.__AMC8_ReadingRuntime.report()')
def q(p,action):return p.locator('[data-action="'+action+'"]:visible')
def ready(p):
 p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)",timeout=90000)
 p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
res={'browser':a.browser,'status':'NOT_PROVEN','checks':{}}
try:
 with sync_playwright() as pw:
  b=getattr(pw,a.browser).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if a.browser=='chromium' else {}))
  # #154 original archived wrong optional first and same pre-optional archive.
  root=a.base;c=b.new_context(storage_state=after);page=c.new_page();rd(page);old=report(page)
  assert old['first']=={'correct':7,'total':8},old['first']
  assert retained(page,after);c.close()
  root=a.candidate;c=b.new_context(storage_state=after);page=c.new_page();rd(page);new=report(page)
  assert new['first']=={'correct':7,'total':7} and new['optionalFirst']=={'correct':0,'total':1} and new['allFirst']==old['first']
  assert new['weeks'][2]['first']=={'correct':7,'total':7} and new['weeks'][2]['optionalFirst']=={'correct':0,'total':1}
  assert new['levels'][2]['correct']==3 and new['levels'][2]['total']==3
  for k in ('completedDays','retries','conditions','matchedSets','diagnosticExcluded','supportEvidence','readiness','quarantinedAttempts','legacyCount','unverifiedImportedAttempts'):
   assert new[k]==old[k],(k,new[k],old[k])
  assert retained(page,after)
  for title in ('核心首答（不含自愿挑战）','自愿挑战首答','全部练习原始首答','核心首答辅助分层'):
   assert title in page.locator('#app').inner_text(),title
  shot(page,'archived-wrong-separated');c.close()
  res['checks']['archivedWrong']={'core':new['first'],'optional':new['optionalFirst'],'all':new['allFirst'],'level2':new['levels'][2],'oldEventsRetained':True}
  # Fresh correct optional first via the original D2 pre-optional archive; actual engine submit
  # with the existing question answer, not a modified or fabricated event.
  c=b.new_context(storage_state=before);page=c.new_page();rd(page);prev=report(page)
  page.evaluate("""()=>{const e=window.__AMC8_ReadingRuntime.engine();if(e.current()?.session?.purpose==='optional-challenge')e.resume();else e.start(['R2-D017-EXTRA'],{day:null,scopeDay:17,purpose:'optional-challenge'});e.openCurrent()}""")
  answer=page.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current().question.answer")
  result=page.evaluate("a=>window.__AMC8_ReadingRuntime.engine().submit(a)",answer)
  post=report(page)
  assert post['first']==prev['first'] and post['levels']==prev['levels'] and post['completedDays']==prev['completedDays']
  assert post['optionalFirst']['total']==prev['optionalFirst']['total']+1 and post['optionalFirst']['correct']==prev['optionalFirst']['correct']+1
  assert retained(page,before)
  # A repeat answer cannot rewrite the optional first or core counters.
  page.evaluate("a=>window.__AMC8_ReadingRuntime.engine().submit(a)",answer)
  again=report(page)
  assert again['first']==post['first'] and again['optionalFirst']==post['optionalFirst'] and again['retries']==post['retries']+1
  assert retained(page,before);c.close()
  res['checks']['correctAndRetry']={'core':post['first'],'optional':post['optionalFirst'],'retryDelta':1}
  # #153 target the same original required packet. Keep failure persistent while other workers run.
  target='assets/loading-r2/fd54eaeb1c24b78b73eeb2da9773e614e5d7b3940d3537d63f416132b9cc858d.json'
  c=b.new_context(storage_state=after);page=c.new_page();allow=[False];hits=[]
  def block(route):
   if not allow[0]:hits.append(route.request.url);route.abort()
   else:route.continue_()
  c.route('**/'+target+'*',block)
  page.goto(url+'#math',wait_until='domcontentloaded')
  retry=page.locator('[data-load-retry]')
  retry.wait_for(timeout=90000);assert len(hits)>=2
  for i in range(12):
   page.wait_for_timeout(250);assert retry.is_visible(),page.locator('#learning-load-status').inner_text()
  shot(page,'stable-retry')
  allow[0]=True;retry.click(timeout=10000);ready(page);assert retained(page,after)
  assert not retry.is_visible();shot(page,'recovered');c.close()
  res['checks']['persistentFailureActualClickRecovery']={'hits':len(hits),'stableSamples':12,'oldEventsRetained':True}
  b.close();res['status']='PASS'
except Exception:
 res['error']=traceback.format_exc();raise
finally:
 (a.out/f'c153154-{a.browser}.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
 print('C153154 '+json.dumps(res,ensure_ascii=False),flush=True);srv.shutdown()
