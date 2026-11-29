"""Independent public #148 final delta only, exact saved D2 synthetic history."""
import json,hashlib,os,re,traceback,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
ENGINE=os.environ['D_ENGINE'];FORMAL='4f963c0a68472a074b9d9df67fb168b1bcba48a4'
PUB='https://dsp233.github.io/tianle-fruit-detective/';KEY='tianle_amc8_question_design_v1'
st=json.loads(next(Path('/tmp/d-latest').rglob('d2-day17-complete-storage.json')).read_text())
old=next(v['value'] for o in st['origins'] for v in o['localStorage'] if v['name']==KEY)
events=json.loads(old)['rtm1']['eventsById'];assert len(events)==78
report={'engine':ENGINE,'formal':FORMAL,'checks':{},'errors':[]}
def shot(p,n):
 f=OUT/(n+'.png');p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def identity(p):
 rows=[]
 for n in ['index.html','amc8/index.html','source/index.html','assets/final-integration/cdcb31b45555dea2aab1a03830ee87cf74a83168ed15c009ba7740b2acb12537.json','assets/g1-runtime/2626e65de92cb446e5e3feb09757861bd784711eda44fcd6b0d78ac88e89a326.js']:
  r=p.request.get(PUB+n+'?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'},timeout=40000)
  h=hashlib.sha256(r.body()).hexdigest();expected=hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
  rows.append({'path':n,'status':r.status,'sha256':h,'expected':expected});assert r.ok and h==expected
 return rows
def raw(p):return p.evaluate("k=>localStorage.getItem(k)",KEY)
def nav(p):
 p.goto(PUB+'index.html#math',wait_until='domcontentloaded',timeout=60000)
 p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)",timeout=60000)
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def dash(p):
 # The restored completed learning group can take rtmOpen back to its task.
 # Route explicitly through the parent progress view and existing application handler.
 p.evaluate("window.__AMC8_MATH_NAV.progress()")
 p.evaluate("ExamMappingUI.handle('rtmOpen',{})")
 h=p.locator('h1').filter(has_text='家长：真题供应与记录复核')
 if not h.count():
  p.evaluate("ExamMappingUI.handle('rtmBack',{})")
  p.evaluate("window.__AMC8_MATH_NAV.progress()")
  p.evaluate("ExamMappingUI.handle('rtmOpen',{})")
 h.wait_for(timeout=30000)
 p.locator('summary').filter(has_text='家长查看供应与记录').click()
 q=p.locator('summary').filter(has_text='家长：旧练习与真题的对应');q.wait_for(timeout=30000);q.click()
def snap(p,n):
 t=p.locator('#app').inner_text()
 sels=['[data-rtm-history-unavailable]','[data-rtm-legacy-unavailable]','[data-rtm-history-count]','[data-rtm-holdout-count]','[data-rtm-legacy-count]']
 return {'text':t,'markers':{k:[v.inner_text() for v in p.locator(k+':visible').all()] for k in sels},'static':re.search(r'登记\d+题：已取得来源资料\d+题，映射已核验\d+题，待映射\d+题。完整训练链\d+题，数学与政策候选\d+题，知识限制\d+题。',t).group(),'shot':shot(p,n)}
def fault(p):
 p.add_init_script("""(k=>{if(!sessionStorage.getItem('__d2Final148Once')){sessionStorage.setItem('__d2Final148Once','1');let g=Storage.prototype.getItem;Storage.prototype.getItem=function(n){if(n===k){window.__d2Hits=(window.__d2Hits||0)+1;throw new DOMException('isolated test read failure','SecurityError')}return g.call(this,n)}}})("""+json.dumps(KEY)+")")
def check(name,fn):
 try:report['checks'][name]=fn()
 except Exception:report['errors'].append({'case':name,'error':traceback.format_exc()})
def fresh(b,storage=None):
 c=b.new_context(storage_state=storage,viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(30000);return c,p
def restored(b):
 c,p=fresh(b,st)
 try:
  nav(p);ready(p);dash(p);normal=snap(p,'normal');assert raw(p)==old
  assert normal['markers']['[data-rtm-history-count]'] and normal['markers']['[data-rtm-legacy-count]']
  fault(p);p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.__AMC8_MATH_NAV)',timeout=60000);dash(p)
  failed=snap(p,'unknown');hits=p.evaluate('window.__d2Hits||0')
  report['faultObservation']={'hits':hits,'normal':normal,'failed':failed}
  assert hits>0 and failed['static']==normal['static']
  assert failed['markers']['[data-rtm-history-unavailable]'] and failed['markers']['[data-rtm-legacy-unavailable]']
  assert all(not failed['markers'][k] for k in ['[data-rtm-history-count]','[data-rtm-holdout-count]','[data-rtm-legacy-count]'])
  assert not re.search(r'本入口展示\d+次|未见真题检验首次提交\d+次|当前历史中有 \d+ 条',failed['text'])
  p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.__AMC8_MATH_NAV)',timeout=60000);ready(p);dash(p);back=snap(p,'recovered')
  assert raw(p)==old and json.loads(raw(p))['rtm1']['eventsById']==events
  assert back['markers']==normal['markers'] and back['static']==normal['static']
  return {'pass':True,'events':len(events),'rawExact':True,'staticExact':True,'recoveredCountsExact':True,'recovered':back}
 finally:c.close()
def empty(b):
 c,p=fresh(b)
 try:
  nav(p);ready(p);dash(p);z=snap(p,'actual-empty')
  assert '本入口展示0次' in z['text'] and '未见真题检验首次提交0次' in z['text'] and '当前历史中有 0 条' in z['text']
  assert not z['markers']['[data-rtm-history-unavailable]'] and not z['markers']['[data-rtm-legacy-unavailable]']
  return {'pass':True,'observation':z}
 finally:c.close()
def cold(b,value,expect,label,inject=False):
 storage=st if inject else {'cookies':[],'origins':[{'origin':'https://dsp233.github.io','localStorage':[] if value is None else [{'name':KEY,'value':value}]}]}
 c,p=fresh(b,storage)
 try:
  if inject:fault(p)
  p.goto(PUB+'index.html#reading-parent',wait_until='domcontentloaded',timeout=60000)
  p.locator('.rd-parent').wait_for(timeout=60000)
  v=p.locator('.rd-summary > div').filter(has_text='旧路线提交').locator('b').inner_text()
  z={'value':v,'expected':expect,'shot':shot(p,'cold-'+label)}
  assert v==expect
  if inject:
   z['hits']=p.evaluate('window.__d2Hits||0');assert z['hits']>0
   p.reload(wait_until='domcontentloaded');p.locator('.rd-parent').wait_for(timeout=60000)
   r=p.locator('.rd-summary > div').filter(has_text='旧路线提交').locator('b').inner_text()
   assert r==str(len(json.loads(old).get('attempts',[]))) and raw(p)==old
   z['recovered']=r;z['rawExact']=True
  else:assert raw(p)==value
  z['pass']=True;return z
 finally:c.close()
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  c,p=fresh(b);report['identityBefore']=identity(p);c.close()
  check('nonemptyFaultRecovery',lambda:restored(b))

  c,p=fresh(b);report['identityAfter']=identity(p);c.close();b.close()
finally:
 report['pass']=not report['errors'] and len(report['checks'])==1 and all(v.get('pass') for v in report['checks'].values()) and len(report.get('identityAfter',[]))==5
 (OUT/'d2-148-final.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print('D2_FINAL148 '+json.dumps({'engine':ENGINE,'pass':report['pass'],'checks':list(report['checks']),'errors':report['errors']},ensure_ascii=False),flush=True)
assert report['pass']
