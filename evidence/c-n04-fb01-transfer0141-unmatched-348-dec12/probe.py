from pathlib import Path
from playwright.sync_api import sync_playwright
import datetime,hashlib,sys,json,urllib.parse,os,re
R=Path('/tmp/amc-c-0054-public-dec11')
from zipfile import ZipFile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import PurePosixPath
from threading import Thread
A=Path('/tmp/amc-c-integrated-rebase-03-07-08')
pin=json.loads((R/'verified-formal.json').read_text())
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for k,h in pin['blobs'].items():assert blob((A/'output'/k).read_bytes())==h
D=Path('/tmp/amc-r11-efc-to-f055-official-anchors-dec12')
pins348=json.loads((D/'expected.json').read_text())
currentFiles={r['path']:r['sha'] for r in pins348}
assert all(blob((D/k).read_bytes())==h for k,h in currentFiles.items())
def raw(k):
 if k in currentFiles:return (D/k).read_bytes()

 for p in (A/'output'/k,A/'formal'/k,A/'minimal-static'/k):
  if p.is_file():
   b=p.read_bytes()
   if re.fullmatch(r'[a-f0-9]{64}',p.stem):assert hashlib.sha256(b).hexdigest()==p.stem
   return b
 raise KeyError(k)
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

expected='f055cf6b0389bdd1868bedb9d6650399d5035b24'
qaHash='ee77afd54313da9d74b879ebf174222386574602e111e011cb8e0c0a72e9c2c3'
module='d6eec8826b2a755ce96b646f268051c9a5dd2cca68b239d72bbc82dfb5057bc1'
sha=lambda b:hashlib.sha256(b).hexdigest()
R=Path('/tmp/amc-c-n04-fb01-transfer0141-unmatched-348-dec12')
engine=sys.argv[1]
qid='COMP-BEA96194'
qaRule=dict(familyId='rule-ratio-perimeter',configuration='ratio-perimeter:ratio-perimeter',seed=1,generatorRevision=3)
query=root+'qa/?'+urllib.parse.urlencode(qaRule)
d=dict(engine=engine,case='RC72 N04 FB01 original transfer-0141 unmatched structured perimeter response',rowSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',
 formal=expected,tree='cda6a27cb51f7a204840697829a09678645d9411',recipe=qaRule,scope='family-quantities/target main',retainedProtectedLinks={'actual32Main':'d3c6bdd63defafd5c5a98bebe5cdd1b746864ed9 row0055 historical Chromium 15339226258 / WebKit 15339575273','actual192Terminal':'2be8aa5b3d9575c5d60ff08d86b42eea3868fe3'},
 boundary='Native app with immutable formal #348 byte-pinned on local HTTP; current unmatched 31 only; original 32 main, 192 structured, and correct 64 not re-submitted.',
 started=datetime.datetime.now(datetime.timezone.utc).isoformat(),errors=[],prerequisitesViaUI=[])
neutral='这个数代表哪个量？把它代回当前使用的条件，再核对单位。'
basicH2='把涉及同一量的条件放在一起；先只核对当前目标。'
excluded=('如果用了长乘宽','平方米','长乘宽求','只算了一半','只算长宽和','64')
def save():(R/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 f={'chromium':'/tmp/amc8-r153-shared-runtime-53a15d6c-dec12/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opts=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opts.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 b=getattr(w,engine).launch(timeout=45000,**opts);d['version']=b.version
 ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=ctx.new_page();g.set_default_timeout(16500)
 try:
  obs={}
  g.on('response',lambda x:obs.update({x.url:x}) if x.ok else d['errors'].append([x.status,x.url]))
  g.on('pageerror',lambda e:d['errors'].append(str(e)))
  a=g.goto(query,wait_until='domcontentloaded',timeout=62000)
  assert a.ok and blob(a.body())==currentFiles['qa/index.html'] and sha(a.body())==qaHash
  d['actualEntrySHA256']=sha(a.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 rule-ratio-perimeter · ratio-perimeter:ratio-perimeter · seed 1 · 生成版本 3 · COMP-BEA96194')&&Boolean(document.querySelector('main button[data-action=reasoningOpen]'))""",timeout=65000,polling=200)
  z=next((r for k,r in obs.items() if module in k),None);assert z and sha(z.body())==module and blob(z.body())==currentFiles['assets/final-integration/'+module+'.json']
  d['actualAssetSHA256']=module
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['stem']=g.locator('main article h2').inner_text()

  assert all(x in d['stem'] for x in ('长方形围栏','宽是 8 米','围栏一周长多少米')),d['stem']
  d['mainOptions']=g.locator('main form[data-competition-form=main] button[data-action=competitionPick]').all_inner_texts()
  assert '31' not in d['mainOptions'] and '32' in d['mainOptions'] and '64' in d['mainOptions'] and '192' not in d['mainOptions']
  g.locator('button[data-action=reasoningOpen]').press('Enter')
  s=g.locator('.reasoning-panel');s.locator('[data-action=reasoningRoute][data-code=family-quantities]').press('Enter')
  field=s.locator('[data-competition-input=reasoning]');go=s.get_by_role('button',name='确认这一步',exact=True)
  for node,value,nextStage in [('one','8','length'),('length','24','target')]:
   assert s.get_attribute('data-reasoning-stage')==node,(node,s.inner_text())
   before=s.inner_text()
   if node in ('decision-1','decision-2'):
    s.locator('[data-action=reasoningChoice]').filter(has_text=value).press('Enter')
    if s.get_attribute('data-reasoning-stage')==node:go.press('Enter')
   else:field.fill(value);go.press('Enter')
   g.wait_for_function("""node=>{const p=document.querySelector('.reasoning-panel');return p?.dataset.reasoningStage===node&&p.innerText.includes('这一步与条件一致。')}""",arg=nextStage,timeout=15000,polling=120)
   d['prerequisitesViaUI'].append({'which':node,'input':value,'before':before,'after':s.inner_text()})
  d['targetBefore']=s.inner_text()
  assert s.get_attribute('data-reasoning-stage')=='target' and '按两长两宽合计一周，周长是多少？' in d['targetBefore'] and field.input_value()==''
  d['taskAnchor']=g.evaluate("""()=>{const t=playerTask(),c=t.competition;return {taskId:t.id,recipe:c.recipe,math:c.math,mainAttempts:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length}}""")
  assert d['taskAnchor']['taskId']==qid and d['taskAnchor']['mainAttempts']==0
  field.fill('31');assert field.input_value()=='31';go.press('Enter')
  d['wrongAfter']=s.inner_text();d['recordedInput']=field.input_value()
  p=s.get_by_role('status').filter(has_text=neutral)
  assert s.get_attribute('data-reasoning-stage')=='target' and p.count()==1 and all(x not in d['wrongAfter'] for x in excluded),d['wrongAfter']
  d['independentOracle']={'width':8,'length':24,'perimeter':2*(8+24),'unmatched':31,'notOriginal':32!=31 and 192!=31}
  d['actualNeutralFeedback']={'text':p.inner_text(),'ax':p.aria_snapshot()}
  for i in (1,2):
   s.get_by_role('button',name='给当前步骤一点提示').press('Enter')
   offer=s.locator('.reasoning-hint')
   q=offer.inner_text();d['H'+str(i)]=q
   assert s.get_attribute('data-reasoning-stage')=='target' and all(x not in q for x in excluded),q
  assert basicH2 in d['H2'] and basicH2 not in d['H1'],d['H2']
  assert all('64' not in q for q in [d['actualNeutralFeedback']['text'],d['H1'],d['H2']])
  d['mainAttemptCount']=g.evaluate("""()=>{const t=playerTask();return saved.competition.attempts.filter(a=>a.signature===t.competition.signature&&a.scopeId==='main').length}""")
  assert d['mainAttemptCount']==0
  d['verdict']='UNMATCHED_31_REJECTED_WITHOUT_FALSE_HALF_OR_AREA_CAUSE'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-3300)")
  except Exception:pass
 finally:d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();ctx.close();b.close()
print(json.dumps({k:d.get(k) for k in ['engine','verdict','stem','actualNeutralFeedback','H1','H2','error','lastVisible']},ensure_ascii=False),flush=True)
assert 'verdict' in d
