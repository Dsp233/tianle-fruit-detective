"""D1 original C34 R5 rollback / C23 concurrent native reading import delta.
Only isolated archived synthetic histories; no formal product writes or answer submissions.
"""
import os,json,hashlib,threading,functools,subprocess,traceback,asyncio,time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.async_api import async_playwright
ROOT=Path('/tmp/d-product'); OLD=Path('/tmp/d-r5'); OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
BASE='167981868986a3ee8c63de294565c6055daa9b5e';R5='18c6885b4a0d585d486c031b629d7a7129187939'
for root,sha in [(ROOT,BASE)]:
 assert subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()==sha
active_root=[ROOT]
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**k):super().__init__(*a,directory=str(active_root[0]),**k)
 def log_message(self,*a):pass
 def end_headers(self):
  self.send_header('Cache-Control','no-store');super().end_headers()
srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{srv.server_port}';url=origin+'/index.html'
engine=os.environ['D_ENGINE'];case=os.environ['D_CASE'];KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
x={'formal':BASE,'rollback':R5,'engine':engine,'case':case,'checks':{},'errors':[]}
def digest(s):return hashlib.sha256(s.encode()).hexdigest() if s is not None else None
def retained(a,b):return all(b.get(k)==v for k,v in a.items())
async def shot(p,n):
 f=OUT/(n+'.png');await p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
async def raw(p):
 return await p.evaluate("()=>Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)]))")
def events(r):
 o=json.loads(r.get(RKEY,'{}'));return {e['id']:e for e in o.get('events',[])}
async def status(p):
 return await p.evaluate("()=>({math:typeof progressStore==='undefined'?null:progressStore.getStatus(),reading:window.__AMC8_ReadingRuntime?.engine()?.status?.(),visible:document.querySelector('#app')?.innerText.slice(0,3000),controls:[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,text:e.innerText,disabled:e.disabled}))})")
async def boot(p,old=False):
 target=url+'?d1='+str(time.time_ns())
 resp=await p.request.get(target,timeout=90000);assert resp.ok
 h=hashlib.sha256(await resp.body()).hexdigest(); expected=hashlib.sha256(((OLD if old else ROOT)/'index.html').read_bytes()).hexdigest();assert h==expected,(h,expected)
 nav=await p.goto(target+'#math',wait_until='domcontentloaded',timeout=90000);assert nav and nav.ok
 await p.wait_for_function("typeof progressStore!=='undefined'&&['ready','read_only','conflict','unavailable','error','write_error'].includes(progressStore.getStatus())",timeout=60000)
 return h
async def rollback(ctx,p):
 x['checks']['current']={'identity':await boot(p),'view':await status(p),'shot':await shot(p,'current')}
 before=await raw(p); x['checks']['initialKeyHashes']={k:digest(v) for k,v in before.items()}
 assert KEY in before
 # The same origin and same archive are used; no storage injection between versions.
 active_root[0]=OLD
 x['checks']['oldIdentity']=await boot(p,True)
 x['checks']['oldView']=await status(p);x['checks']['oldShot']=await shot(p,'r5')
 old=await raw(p)
 x['checks']['r5Raw']={'mathExact':old.get(KEY)==before.get(KEY),'readingExact':old.get(RKEY)==before.get(RKEY),'hashes':{k:digest(v) for k,v in old.items()}}
 active_root[0]=ROOT
 x['checks']['returnIdentity']=await boot(p)
 after=await raw(p);x['checks']['return']={'mathExact':after.get(KEY)==before.get(KEY),'readingExact':after.get(RKEY)==before.get(RKEY),'oldReadingEventsRetained':retained(events(before),events(after)),'oldReadingCount':len(events(before)),'view':await status(p),'shot':await shot(p,'returned'),'hashes':{k:digest(v) for k,v in after.items()}}
 # Save isolated before/after records as evidence; do not replace current data.
 for n,r in [('before',before),('r5',old),('after',after)]: (OUT/(n+'-raw.json')).write_text(json.dumps(r,ensure_ascii=False))
async def reading_parent(p):
 await p.goto(url,wait_until='domcontentloaded',timeout=90000)
 await p.wait_for_function("Boolean(document.querySelector('[data-home-hub]')||window.__AMC8_ReadingRuntime)",timeout=60000)
 q=p.locator('[data-home-hub] [data-action=reading]:visible')
 if await q.count():await q.first.click()
 await p.wait_for_function("window.__AMC8_ReadingRuntime&&window.__AMC8_ReadingRuntime.engine().status()",timeout=60000)
 q=p.locator('#app [data-action=rdParent]:visible')
 if not await q.count():
  q=p.locator('#app [data-action=rdHome]:visible')
  if await q.count():await q.first.click()
  q=p.locator('#app [data-action=rdParent]:visible')
 await q.last.click()
 await p.locator('.rd-parent').wait_for(timeout=30000)

def loadarchive(name):
 f=next(Path('/tmp/'+name).rglob('*-storage.json'));s=json.loads(f.read_text())
 for o in s['origins']:o['origin']=origin
 return s
async def fresh(b,name):
 c=await b.new_context(storage_state=loadarchive(name),viewport={'width':1024,'height':768},accept_downloads=True)
 p=await c.new_page();p.set_default_timeout(18000)
 p.on('dialog',lambda d:asyncio.create_task(d.accept() if d.type=='beforeunload' or any(t in d.message for t in ('家长','合并','导入','确认')) else d.dismiss()))
 return c,p
async def export(b,source):
 c,p=await fresh(b,source);await reading_parent(p)
 q=p.locator('#app [data-action=rdExport]:visible')
 assert await q.count()
 async with p.expect_download() as dl:await q.first.click()
 f=OUT/(source+'-export.json');await (await dl.value).save_as(str(f))
 j=json.loads(f.read_text());assert j.get('schema')=='amc8-reading-r1-backup' and j.get('reading',{}).get('events')
 await c.close();return f
async def input_backup(tab,f):
 unlock=tab.locator('#app [data-action=rdSettingsUnlock]:visible')
 if await unlock.count() and await unlock.first.is_enabled():
  txt=(await unlock.first.inner_text()).replace('\n','')
  if '锁定设置' not in txt:await unlock.first.click()
 inp=tab.locator('#app input[type=file]')
 if await inp.count()==1:await inp.set_input_files(str(f))
 else:
  t=tab.locator('#app textarea:visible');assert await t.count()==1;await t.fill(f.read_text())
 btn=tab.locator('#app [data-action=rdImport]:visible').first
 assert await btn.count();return btn
async def attempt(tab,btn):
 try:
  if not await btn.is_enabled():return 'NATIVE_DISABLED'
  await btn.click(timeout=15000);return 'CLICKED'
 except Exception as e:return repr(e)
def eventfile(f):
 return {e['id']:e for e in json.loads(f.read_text())['reading']['events']}
def evidence(before,after,a,b):
 o=events(before);n=events(after)
 return {'count':len(n),'oldExact':retained(o,n),'mathExact':before.get(KEY)==after.get(KEY),'newA':len((set(a)-set(o))&set(n)),'newB':len((set(b)-set(o))&set(n)),'missingA':sorted(set(a)-set(n)),'missingB':sorted(set(b)-set(n)),'oldCount':len(o)}
async def run(b):
 fa,fb=await export(b,'sourceA'),await export(b,'sourceB')
 a,bb=eventfile(fa),eventfile(fb)
 c,p=await fresh(b,'base');await reading_parent(p)
 before=await raw(p);o=events(before);assert set(a)-set(o) and set(bb)-set(o)
 z={'sourceCounts':[len(a),len(bb)],'newUnique':[len(set(a)-set(o)),len(set(bb)-set(o))],'sourceDistinct':len(set(a)^set(bb)),'before':await status(p)};x['checks']['merge']=z
 (OUT/'before-raw.json').write_text(json.dumps(before,ensure_ascii=False))
 if case=='single':
  btn=await input_backup(p,fa);z['click']=await attempt(p,btn);await p.wait_for_timeout(300);z['postA']=await status(p)
  # Reopen with one tab, ensuring no conflict remains from another open writer.
  await reading_parent(p);mid=await raw(p);z['A']=evidence(before,mid,a,bb)
  btn=await input_backup(p,fb);z['clickB']=await attempt(p,btn);await p.wait_for_timeout(300);z['postB']=await status(p)
  await reading_parent(p);after=await raw(p);z['AB']=evidence(before,after,a,bb)
 else:
  q=await c.new_page();q.set_default_timeout(18000);q.on('dialog',lambda d:asyncio.create_task(d.accept()))
  await reading_parent(q);z['twoTabs']=[await status(p),await status(q)]
  bp,bq=await input_backup(p,fa),await input_backup(q,fb)
  z['clicks']=await asyncio.gather(attempt(p,bp),attempt(q,bq));await p.wait_for_timeout(400)
  z['post']=[await status(p),await status(q)];z['intermediate']=evidence(before,await raw(p),a,bb)
  await q.close();await reading_parent(p)
  for label,f,ev in [('A',fa,a),('B',fb,bb)]:
   if set(ev)-set(events(await raw(p))):
    btn=await input_backup(p,f);z['retry'+label]=await attempt(p,btn);await p.wait_for_timeout(300);z['retryView'+label]=await status(p);await reading_parent(p)
  after=await raw(p);z['AB']=evidence(before,after,a,bb)
 (OUT/'after-raw.json').write_text(json.dumps(after,ensure_ascii=False))
 btn=await input_backup(p,fa);z['repeatClick']=await attempt(p,btn);await p.wait_for_timeout(300);z['repeatView']=await status(p);await reading_parent(p)
 rep=await raw(p);z['repeatEventsExact']=events(rep)==events(after);z['repeatMathExact']=rep.get(KEY)==before.get(KEY);z['final']=evidence(before,rep,a,bb);z['shot']=await shot(p,'final')
 (OUT/'repeat-raw.json').write_text(json.dumps(rep,ensure_ascii=False));await c.close()
async def main():
 async with async_playwright() as pw:
  b=await getattr(pw,engine).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if engine=='chromium' else {}))
  try:await run(b);x['status']='OBSERVED'
  except Exception:x['status']='NOT_PROVEN';x['errors'].append(traceback.format_exc())
  finally:await b.close()
try:asyncio.run(main())
finally:srv.shutdown();(OUT/'d1-merge-delta.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
