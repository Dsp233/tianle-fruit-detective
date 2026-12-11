from pathlib import Path
from playwright.sync_api import sync_playwright
import datetime,hashlib,sys,json,urllib.parse,os,re
R=Path('/tmp/amc-c-0054-public-dec11')
from zipfile import ZipFile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import PurePosixPath
from threading import Thread
A=Path('/tmp/amc-c-integrated-rebase-03-07-08')
Z=ZipFile('/tmp/amc-c-ce0-exact-restore-dec11/candidate.zip')
P=Z.namelist()[0]
assert Z.comment.decode()=='ce0e8e97199912fd96d3d7d8823a21c0b9da962e'
pin=json.loads((R/'verified-formal.json').read_text())
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for k,h in pin['blobs'].items():assert blob((A/'output'/k).read_bytes())==h
def raw(k):
 for p in (A/'output'/k,A/'formal'/k):
  if p.is_file():return p.read_bytes()
 return Z.read(P+k)
class Site(SimpleHTTPRequestHandler):
 def do_GET(self):
  k=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).lstrip('/')
  if not k or k.endswith('/'):k+='index.html'
  if '..' in PurePosixPath(k).parts:return self.send_error(404)
  try:b=raw(k)
  except KeyError:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type',self.guess_type(k));self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def log_message(self,*a):pass
web=ThreadingHTTPServer(('127.0.0.1',0),Site)
Thread(target=web.serve_forever,daemon=True).start()
root=f'http://127.0.0.1:{web.server_port}/'

expected='efc1a47bd5c0f91a04b776162b3ef10e954c5f2e'
qaHash='97e5b3ba44f4a6fe552afa76bab8d59e4ede2bb98da2abee8b338987605339cf'
module='b14bf35f14da71778999c665dec280dc87925a65de776ff0ed4098ede84510d4'
sha=lambda b:hashlib.sha256(b).hexdigest()
R=Path('/tmp/amc-c-n04-fb01-transfer0132-unmatched-dec11')
engine=sys.argv[1]
qid='COMP-251266BC'
qaRule=dict(familyId='stepwiseRoute',configuration='stepwiseRoute',seed=1,generatorRevision=3)
query=root+'qa/?'+urllib.parse.urlencode(qaRule)
d=dict(engine=engine,case='RC72 N04 FB01 original transfer-0132 unmatched structured route chance',rowSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',
 formal=expected,tree=pin['tree'],recipe=qaRule,scope='family-quantities/target main',priorExact='137b14272884050b2a8ebaeede3dfaca9c0d03bf',
 boundary='Native app with immutable formal #346 byte-pinned on local HTTP; current unmatched 1/3 only; original 2/3 main, 1/4 structured, and correct 1/2 not re-submitted.',
 started=datetime.datetime.now(datetime.timezone.utc).isoformat(),errors=[],prerequisitesViaUI=[])
neutral='这个数代表哪个量？把它代回当前使用的条件，再核对单位。'
basicH2='把涉及同一量的条件放在一起；先只核对当前目标。'
excluded=('如果只算了一种到达P的顺序','先向右再向上、先向上再向右','完整路线都等可能','如果把经过P的完整路线条数除以全部路线条数')
def save():(R/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 f={'chromium':'v341-e2e/Editorial_Chromium_Runtime/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opts=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opts.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 b=getattr(w,engine).launch(timeout=45000,**opts);d['version']=b.version
 ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=ctx.new_page();g.set_default_timeout(16500)
 try:
  obs={}
  g.on('response',lambda x:obs.update({x.url:x}) if x.ok else d['errors'].append([x.status,x.url]))
  g.on('pageerror',lambda e:d['errors'].append(str(e)))
  a=g.goto(query,wait_until='domcontentloaded',timeout=62000)
  assert a.ok and blob(a.body())==pin['blobs']['qa/index.html'] and sha(a.body())==qaHash
  d['actualEntrySHA256']=sha(a.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 stepwiseRoute · stepwiseRoute · seed 1 · 生成版本 3 · COMP-251266BC')&&Boolean(document.querySelector('main button[data-action=reasoningOpen]'))""",timeout=65000,polling=200)
  z=next((r for k,r in obs.items() if module in k),None);assert z and sha(z.body())==module
  d['actualAssetSHA256']=module
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['stem']=g.locator('main article h2').inner_text()

  assert all(x in d['stem'] for x in ('点A(0,0)','B(2,2)','各以1/2概率选择','P(1,1)')),d['stem']
  d['mainOptions']=g.locator('main form[data-competition-form=main] button[data-action=competitionPick]').all_inner_texts()
  assert '1/3' not in d['mainOptions'] and '2/3' in d['mainOptions'] and '1/2' in d['mainOptions']
  g.locator('button[data-action=reasoningOpen]').press('Enter')
  s=g.locator('.reasoning-panel');s.locator('[data-action=reasoningRoute][data-code=family-quantities]').press('Enter')
  field=s.locator('[data-competition-input=reasoning]');go=s.get_by_role('button',name='确认这一步',exact=True)
  for node,value,nextStage in [('decision-1','每个岔口的合法方向','route-count'),('route-count','4','decision-2'),('decision-2','沿唯一方向的概率为1','target')]:
   assert s.get_attribute('data-reasoning-stage')==node,(node,s.inner_text())
   before=s.inner_text()
   if node in ('decision-1','decision-2'):
    s.locator('[data-action=reasoningChoice]').filter(has_text=value).press('Enter')
    if s.get_attribute('data-reasoning-stage')==node:go.press('Enter')
   else:field.fill(value);go.press('Enter')
   g.wait_for_function("""node=>{const p=document.querySelector('.reasoning-panel');return p?.dataset.reasoningStage===node&&p.innerText.includes('这一步与条件一致。')}""",arg=nextStage,timeout=15000,polling=120)
   d['prerequisitesViaUI'].append({'which':node,'input':value,'before':before,'after':s.inner_text()})
  d['targetBefore']=s.inner_text()
  assert s.get_attribute('data-reasoning-stage')=='target' and '逐条相乘再合并经过指定点的事件，概率是多少？' in d['targetBefore'] and field.input_value()==''
  d['taskAnchor']=g.evaluate("""()=>{const t=playerTask(),c=t.competition;return {taskId:t.id,recipe:c.recipe,math:c.math,mainAttempts:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length}}""")
  assert d['taskAnchor']['taskId']==qid and d['taskAnchor']['mainAttempts']==0
  field.fill('1/3');assert field.input_value()=='1/3';go.press('Enter')
  d['wrongAfter']=s.inner_text();d['recordedInput']=field.input_value()
  p=s.get_by_role('status').filter(has_text=neutral)
  assert s.get_attribute('data-reasoning-stage')=='target' and p.count()==1 and all(x not in d['wrongAfter'] for x in excluded),d['wrongAfter']
  d['actualNeutralFeedback']={'text':p.inner_text(),'ax':p.aria_snapshot()}
  for i in (1,2):
   s.get_by_role('button',name='给当前步骤一点提示').press('Enter')
   offer=s.locator('.reasoning-hint')
   q=offer.inner_text();d['H'+str(i)]=q
   assert s.get_attribute('data-reasoning-stage')=='target' and all(x not in q for x in excluded),q
  assert basicH2 in d['H2'] and basicH2 not in d['H1'],d['H2']
  assert all('1/2' not in q for q in [d['actualNeutralFeedback']['text'],d['H1'],d['H2']])
  d['mainAttemptCount']=g.evaluate("""()=>{const t=playerTask();return saved.competition.attempts.filter(a=>a.signature===t.competition.signature&&a.scopeId==='main').length}""")
  assert d['mainAttemptCount']==0
  d['verdict']='UNMATCHED_1_OVER_3_REJECTED_WITHOUT_FALSE_ROUTE_CAUSE'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-3300)")
  except Exception:pass
 finally:d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();ctx.close();b.close()
print(json.dumps({k:d.get(k) for k in ['engine','verdict','stem','actualNeutralFeedback','H1','H2','error','lastVisible']},ensure_ascii=False),flush=True)
assert 'verdict' in d
