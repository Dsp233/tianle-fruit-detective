"""D1 original C34 R5 rollback / C23 concurrent native reading import delta.
Only isolated archived synthetic histories; no formal product writes or answer submissions.
"""
import os,json,hashlib,threading,functools,subprocess,traceback,asyncio,time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.async_api import async_playwright
ROOT=Path('/tmp/d-product'); OLD=Path('/tmp/d-r5'); OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
BASE='167981868986a3ee8c63de294565c6055daa9b5e';R5='18c6885b4a0d585d486c031b629d7a7129187939'
for root,sha in [(ROOT,BASE),(OLD,R5)]:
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
async def concurrent_import(ctx,p):
 await reading_parent(p);q=await ctx.new_page();await reading_parent(q)
 before=await raw(p);assert RKEY in before
 # Export the actual backup via the UI; two independent native tabs attempt the same real import concurrently.
 async with p.expect_download() as dl:await p.locator('#app [data-action=rdExport]:visible').first.click()
 f=OUT/'actual-reading-export.json';await (await dl.value).save_as(str(f))
 for tab in (p,q):
  unlock=tab.locator('#app [data-action=rdSettingsUnlock]:visible')
  if await unlock.count() and await unlock.first.is_enabled():await unlock.first.click()
  inp=tab.locator('#app input[type=file]')
  if await inp.count()==1:await inp.set_input_files(str(f))
  else:
   t=tab.locator('#app textarea:visible');assert await t.count()==1;await t.fill(f.read_text())
 bs=[tab.locator('#app [data-action=rdImport]:visible').first for tab in (p,q)]
 x['checks']['pre']=[{'enabled':await b.is_enabled(),'view':await status(t)} for b,t in zip(bs,(p,q))]
 async def attempt(b,t):
  if not await b.is_enabled():return 'NATIVE_DISABLED'
  try:await b.click(timeout=15000);return 'CLICKED'
  except Exception as e:return repr(e)
 x['checks']['attempts']=await asyncio.gather(*(attempt(b,t) for b,t in zip(bs,(p,q))))
 await p.wait_for_timeout(800)
 x['checks']['post']=[{'view':await status(t),'shot':await shot(t,'post-'+str(i))} for i,t in enumerate((p,q))]
 after=await raw(p);x['checks']['integrity']={'oldReadingEventsRetained':retained(events(before),events(after)),'beforeCount':len(events(before)),'afterCount':len(events(after)),'mathRawExact':before.get(KEY)==after.get(KEY)}
 (OUT/'before-raw.json').write_text(json.dumps(before,ensure_ascii=False));(OUT/'after-raw.json').write_text(json.dumps(after,ensure_ascii=False))
 # Actual protection notice requires export before leaving; capture the protected draft.
 protected=p.get_by_role('button',name='导出阅读草稿',exact=True)
 if await protected.count():
  async with p.expect_download() as dl2:await protected.first.click()
  f2=OUT/'protected-reading-draft.json';await (await dl2.value).save_as(str(f2));x['checks']['protectedDraftExport']=hashlib.sha256(f2.read_bytes()).hexdigest()
 await q.close();await p.reload(wait_until='domcontentloaded',timeout=90000);reopened=await raw(p)
 x['checks']['reopen']={'oldReadingEventsRetained':retained(events(after),events(reopened)),'count':len(events(reopened)),'mathRawExact':before.get(KEY)==reopened.get(KEY),'shot':await shot(p,'reopen')}
 for n,r in [('before',before),('after',after),('reopen',reopened)]: (OUT/(n+'-raw.json')).write_text(json.dumps(r,ensure_ascii=False))
async def main():
 async with async_playwright() as pw:
  b=await getattr(pw,engine).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if engine=='chromium' else {}))
  path=next(Path('/tmp/d-latest').rglob('d2-final-internal-storage.json'));s=json.loads(path.read_text())
  x['archiveSHA256']=hashlib.sha256(path.read_bytes()).hexdigest()
  for o in s['origins']:o['origin']=origin
  ctx=await b.new_context(storage_state=s,viewport={'width':1024,'height':768},accept_downloads=True);p=await ctx.new_page()
  p.on('pageerror',lambda e:x['errors'].append(str(e)))
  p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '合并' in d.message or '家长' in d.message else d.dismiss())
  try:
   if case!='rollback':await boot(p)
   await (rollback(ctx,p) if case=='rollback' else concurrent_import(ctx,p))
   x['status']='OBSERVED'
  except Exception as e:
   x['status']='NOT_PROVEN';x['errors'].append(traceback.format_exc())
   try:x['failure']=await shot(p,'failure')
   except:pass
  await ctx.close();await b.close()
try:asyncio.run(main())
finally:
 srv.shutdown();(OUT/'d1-storage-delta.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
print(json.dumps({'case':case,'engine':engine,'status':x.get('status'),'checks':list(x['checks']),'errors':x['errors']},ensure_ascii=False))
