"""Original 153 configuration full URL identity only, no grading."""
import os,json,csv,zipfile,io,hashlib,time,urllib.parse,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True);FORMAL='332d77be9616b0905cc20d55faf38bd7cffecde2';PUB='https://dsp233.github.io/tianle-fruit-detective/'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==FORMAL
with zipfile.ZipFile(ROOT/'muse/rc73/rc73-muse-acceptance-kit.zip') as z:
 allrows=[r for r in csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))) if r['environment']=='native_chrome']
assert len(allrows)==765
seen=set();cases=[]
for r in allrows:
 key=(r['familyId'],r['configurationId'])
 if key not in seen:cases.append(r);seen.add(key)
assert len(cases)==153,(len(cases),allrows[0].keys())
shard=int(os.environ['D_SHARD']);rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(viewport={'width':1024,'height':768});page=ctx.new_page();page.set_default_timeout(10000)
 id_before=hashlib.sha256(page.request.get(PUB+'qa/index.html?d2='+str(time.time_ns())).body()).hexdigest();assert id_before==hashlib.sha256((ROOT/'qa/index.html').read_bytes()).hexdigest()
 for i,r in enumerate(cases):
  if i%6!=shard:continue
  req=dict(familyId=r['familyId'],configuration=r['configurationId'],seed=int(r['seed']),generatorRevision=int(r['generatorRevision']))
  rec={'caseId':r['caseId'],'requested':req,'expectedTrack':r['expectedTrack'],'sourceQaUrl':r.get('qaUrl'),'status':'NOT_PROVEN'}
  try:
   raw=r['qaUrl'];url=urllib.parse.urljoin(PUB,raw)
   u=urllib.parse.urlsplit(url);assert u.netloc=='dsp233.github.io' and '/qa' in u.path,(raw,url)
   response=page.goto(url,wait_until='domcontentloaded',timeout=30000);assert response and response.status==200
   page.wait_for_function('Boolean(window.AMC8_QA)',timeout=20000)
   page.wait_for_function('()=>!!AMC8_QA.current()',timeout=8000)
   got=page.evaluate('()=>AMC8_QA.current()');rec['loaded']=got;rec['actualUrl']=page.url
   assert all(got.get(k)==v for k,v in req.items()),(req,got)
   rec['status']='IDENTITY_OBSERVED';rec['taskId']=got.get('taskId')
  except Exception as ex:rec['error']=repr(ex);rec['actualUrl']=page.url
  rows.append(rec)
  (OUT/'qa-full-url.json').write_text(json.dumps({'formal':FORMAL,'shard':shard,'identityBefore':id_before,'rows':rows},ensure_ascii=False,indent=2))
 id_after=hashlib.sha256(page.request.get(PUB+'qa/index.html?d2='+str(time.time_ns())).body()).hexdigest()
 (OUT/'qa-full-url.json').write_text(json.dumps({'formal':FORMAL,'shard':shard,'identityBefore':id_before,'identityAfter':id_after,'rows':rows},ensure_ascii=False,indent=2))
 ctx.close();b.close()
print('QA_URL',shard,len(rows),sum(r['status']=='IDENTITY_OBSERVED' for r in rows),flush=True)
