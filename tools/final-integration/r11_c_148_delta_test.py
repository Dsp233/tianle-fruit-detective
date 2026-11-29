"""C #148 delta only: dashboard histories, static inventory, exact recovery, real empty."""
import argparse,json,re,threading,traceback
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for k in ('base','candidate','out','fixture'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--browser',required=True);a=p.parse_args()
KEY='tianle_amc8_question_design_v1';root=a.candidate
class H(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(root),**kw)
 def log_message(self,*args):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{srv.server_port}';url=origin+'/index.html'
profile=json.loads(next(a.fixture.rglob('d2-resume-storage.json')).read_text())
rows=[x for o in profile['origins'] for x in o['localStorage']]
original=next(x['value'] for x in rows if x['name']==KEY)
events=json.loads(original)['rtm1']['eventsById'];assert events
profile={'cookies':[],'origins':[{'origin':origin,'localStorage':rows}]}
report={'browser':a.browser,'status':'NOT_PROVEN','checks':{}}
def failure(p):
 p.add_init_script("""(k=>{if(!sessionStorage.getItem('__c148DeltaOnce')){sessionStorage.setItem('__c148DeltaOnce','1');const get=Storage.prototype.getItem;Storage.prototype.getItem=function(n){if(n===k){window.__c148ReadHits=(window.__c148ReadHits||0)+1;throw new DOMException('controlled read exception','SecurityError')}return get.call(this,n)}}})("""+json.dumps(KEY)+")")
def math(p):
 p.goto(url+'#math',wait_until='domcontentloaded')
 p.wait_for_function('Boolean(window.__AMC8_MATH_NAV)',timeout=60000)
def dash(p):
 p.evaluate("ExamMappingUI.handle('rtmOpen',{})")
 p.locator('h1').filter(has_text='家长：真题供应与记录复核').wait_for(timeout=20000)
 p.locator('summary').filter(has_text='家长查看供应与记录').click()
 p.locator('summary').filter(has_text='家长：旧练习与真题的对应').wait_for(timeout=60000)
 p.locator('summary').filter(has_text='家长：旧练习与真题的对应').click()
def shot(p,n):p.screenshot(path=str(a.out/f'{a.browser}-{n}.png'),full_page=True)
def body(p):return p.locator('#app').inner_text()
def raw(p):return p.evaluate('k=>localStorage.getItem(k)',KEY)
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=45000)
def parent(p):
 p.goto(url+'#reading-parent',wait_until='domcontentloaded')
 p.locator('.rd-parent').wait_for(timeout=60000)
 return p.locator('.rd-summary > div').filter(has_text='旧路线提交').locator('b').inner_text()
def unknown(p):
 for selector in ('[data-rtm-history-unavailable]','[data-rtm-legacy-unavailable]'):
  p.locator(selector).wait_for(timeout=20000)
 for selector in ('[data-rtm-history-count]','[data-rtm-holdout-count]','[data-rtm-legacy-count]'):
  assert p.locator(selector).count()==0
 assert not re.search(r'本入口展示\d+次|未见真题检验首次提交\d+次|当前历史中有 \d+ 条',body(p))
def static(p):
 t=body(p)
 return re.search(r'登记\d+题：已取得来源资料\d+题，映射已核验\d+题，待映射\d+题。完整训练链\d+题，数学与政策候选\d+题，知识限制\d+题。',t).group()
try:
 with sync_playwright() as pw:
  b=getattr(pw,a.browser).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if a.browser=='chromium' else {}))
  root=a.base;c=b.new_context(storage_state=profile);q=c.new_page();failure(q);math(q);dash(q)
  t=body(q);assert '本入口展示0次' in t and '未见真题检验首次提交0次' in t and '当前历史中有 0 条' in t,t[:3000]
  assert q.evaluate('window.__c148ReadHits||0')>0
  expected_static=static(q);shot(q,'delta-baseline');c.close();report['checks']['baselineBothFalseZeros']=True
  root=a.candidate;c=b.new_context(storage_state=profile);q=c.new_page();failure(q);math(q);dash(q);unknown(q)
  assert q.evaluate('window.__c148ReadHits||0')>0 and static(q)==expected_static
  shot(q,'delta-unavailable');report['checks']['bothUnknownStaticUnchanged']=True
  q.reload(wait_until='domcontentloaded');q.wait_for_function('Boolean(window.__AMC8_MATH_NAV)',timeout=60000);ready(q)
  q.evaluate('window.__AMC8_MATH_NAV.progress()')
  assert raw(q)==original and json.loads(raw(q))['rtm1']['eventsById']==events
  assert re.search(r'已提交 [1-9]\d* 次',body(q));shot(q,'delta-recovered')
  report['checks']['exactRecovery']={'events':len(events),'rawExact':True};c.close()
  c=b.new_context();q=c.new_page();math(q);ready(q);dash(q)
  assert '本入口展示0次' in body(q) and '未见真题检验首次提交0次' in body(q) and '当前历史中有 0 条' in body(q)
  assert static(q)==expected_static
  assert q.locator('[data-rtm-history-unavailable],[data-rtm-legacy-unavailable]').count()==0
  shot(q,'delta-real-empty');c.close();report['checks']['trueEmptyStillZero']=True
  # Cold summary: absent key is truly empty; empty/invalid stored text is not.
  for value,expected in [(None,'0'),('','暂不可用'),('null','暂不可用'),('[]','暂不可用')]:
   st={'cookies':[],'origins':[{'origin':origin,'localStorage':[] if value is None else [{'name':KEY,'value':value}]}]}
   c=b.new_context(storage_state=st);q=c.new_page();assert parent(q)==expected,(value,expected)
   assert raw(q)==value;c.close()
  report['checks']['coldAbsentVsInvalid']=True
  b.close();report['status']='PASS'
except Exception:
 report['error']=traceback.format_exc();raise
finally:
 (a.out/f'delta-{a.browser}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print('C148_DELTA '+json.dumps(report,ensure_ascii=False),flush=True);srv.shutdown()
