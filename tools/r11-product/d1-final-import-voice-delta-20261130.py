"""Only previously unexecuted original assertions, on isolated archived browser state."""
import asyncio, traceback
from pathlib import Path
import os,json,hashlib,time,subprocess
from playwright.async_api import async_playwright
ROOT=Path(os.environ['D_PRODUCT']);OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
BASE='167981868986a3ee8c63de294565c6055daa9b5e'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==BASE
ENGINE=os.environ['D_ENGINE'];CASE=os.environ['D_CASE'];PUB='https://dsp233.github.io/tianle-fruit-detective/'
KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
report={'formal':BASE,'engine':ENGINE,'case':CASE,'checks':{},'errors':[]}
def archive(which):
 f=next(Path('/tmp/'+which).rglob('*-storage.json'))
 return json.loads(f.read_text())
def readstore(a,key):
 return next((json.loads(x['value']) for o in a['origins'] for x in o['localStorage'] if x['name']==key),{})
def eventmap(a):
 return {e['id']:e for e in a.get('events',[]) if 'id' in e}
async def raw(p,k):
 t=await p.evaluate('k=>localStorage.getItem(k)',k);return json.loads(t) if t else {}
async def shot(p,n):
 f=OUT/(n+'.png');await p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
async def cap(p,n):
 return {'text':await p.locator('#app').inner_text(),'controls':await p.evaluate("""()=>[...document.querySelectorAll('#app [data-action],#app input,#app textarea')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,text:e.innerText,disabled:!!e.disabled,html:e.outerHTML.slice(0,350)}))"""),'shot':await shot(p,n)}
async def ready(p):
 await p.wait_for_function("typeof progressStore!=='undefined'&&['ready','read_only','conflict'].includes(progressStore.getStatus())",timeout=60000)
async def rdready(p):
 await p.wait_for_function("Boolean(window.__AMC8_ReadingRuntime)&&['ready','read_only','conflict'].includes(window.__AMC8_ReadingRuntime.engine().status().status)",timeout=60000)
async def open_parent(p):
 await p.goto(PUB,wait_until='domcontentloaded');await p.wait_for_function("Boolean(document.querySelector('[data-home-hub]')||window.__AMC8_ReadingRuntime)",timeout=45000)
 q=p.locator('[data-home-hub] [data-action=reading]:visible,#app [data-action=reading]:visible')
 if await q.count():await q.first.click()
 await rdready(p)
 h=p.locator('#app [data-action=rdHome]:visible')
 if await h.count() and not await p.locator('#app [data-action=rdPlan]:visible').count():await h.first.click();await rdready(p)
 for a in ['rdParent','rdParentConfirm','rdParentGate','rdParentUnlock']:
  q=p.locator('#app [data-action='+a+']:visible')
  if await q.count() and not await p.locator('#app [data-action=rdImport]:visible').count() and await q.last.is_enabled():
   await q.last.click();await rdready(p)
async def identity(p):
 r=await p.request.get(PUB+'index.html?d1='+str(time.time_ns()),headers={'Cache-Control':'no-cache'})
 h=hashlib.sha256(await r.body()).hexdigest()
 assert r.ok and h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest()
 rec=await p.request.get(PUB+'amc8-g1-release.json?d1='+str(time.time_ns()));assert rec.ok and (await rec.json())['sourceSha']==BASE
 return h
def retain(old,new):
 return all(new.get(k)==v for k,v in old.items())
async def import_two(ctx,p):
 q=await ctx.new_page();q.set_default_timeout(15000);q.on('dialog',lambda d:asyncio.create_task(d.accept() if '家长' in d.message or d.type=='beforeunload' else d.dismiss()))
 await open_parent(p);await open_parent(q)
 z={'first':await cap(p,'first-parent'),'second':await cap(q,'second-parent')};report['checks']['import']=z
 base=await raw(p,RKEY);math=await raw(p,KEY)
 a=readstore(archive('sourceA'),RKEY);b=readstore(archive('sourceB'),RKEY)
 z['counts']={'before':len(eventmap(base)),'a':len(eventmap(a)),'b':len(eventmap(b)),'newA':len(set(eventmap(a))-set(eventmap(base))),'newB':len(set(eventmap(b))-set(eventmap(base)))}
 assert z['counts']['newA'] and z['counts']['newB']
 payload=lambda v:json.dumps({'schema':'amc8-reading-r1-backup','reading':v,'contentHash':v.get('contentHash')},ensure_ascii=False)
 for tab,v in [(p,a),(q,b)]:
  loc=tab.locator('#rd-import:visible,#app textarea[data-reading-field=import]:visible')
  assert await loc.count()==1, 'native import not available'
  await loc.fill(payload(v))
 # Native click actions in two tabs with separate distinct valid input snapshots.
 async def submit(tab):
  c=tab.locator('#app [data-action=rdImport]:visible')
  try:
   if await c.count() and await c.first.is_enabled():await c.first.click(timeout=10000);return 'clicked'
   return 'disabled'
  except Exception as e:return repr(e)
 z['clicks']=await asyncio.gather(submit(p),submit(q))
 await p.wait_for_timeout(750);z['postA']=await cap(p,'first-after-import');z['postB']=await cap(q,'second-after-import')
 inter=await raw(p,RKEY);z['intermediate']={'count':len(eventmap(inter)),'oldExact':retain(eventmap(base),eventmap(inter)),'mathExact':await raw(p,KEY)==math,'newA':len(set(eventmap(a))&set(eventmap(inter))),'newB':len(set(eventmap(b))&set(eventmap(inter)))}
 # Conflict recovery: sequentially retry the missing source from a fresh page using native import.
 await q.close()
 for label,source in [('a',a),('b',b)]:
  await open_parent(p)
  before=await raw(p,RKEY);missing=set(eventmap(source))-set(eventmap(before))
  if missing:
   loc=p.locator('#rd-import:visible,#app textarea[data-reading-field=import]:visible');assert await loc.count()==1
   await loc.fill(payload(source));z['retry'+label]=await submit(p)
   await p.wait_for_timeout(300);z['retryView'+label]=await cap(p,'retry-'+label)
 after=await raw(p,RKEY);z['final']={'count':len(eventmap(after)),'oldExact':retain(eventmap(base),eventmap(after)),'mathExact':await raw(p,KEY)==math,'allA':set(eventmap(a))<=set(eventmap(after)),'allB':set(eventmap(b))<=set(eventmap(after))}
 # Idempotent reimport through visible native controls.
 await open_parent(p);loc=p.locator('#rd-import:visible,#app textarea[data-reading-field=import]:visible');await loc.fill(payload(a));z['repeat']=await submit(p);await p.wait_for_timeout(250)
 rep=await raw(p,RKEY);z['idempotentEvents']=eventmap(rep)==eventmap(after)
 await open_parent(p);z['reload']={'oldExact':retain(eventmap(base),eventmap(await raw(p,RKEY))),'allRetained':retain(eventmap(rep),eventmap(await raw(p,RKEY))),'mathExact':await raw(p,KEY)==math}
 z['scope']='Reading backup concurrent native import. Does not assert math import if current product lacks an entry. Imported records may be labeled imported; original events must remain exact.'
async def voice_stop(ctx,p):
 await p.goto(PUB+'qa/?familyId=outsideAngle&configuration=outsideAngle&seed=1&generatorRevision=3',wait_until='domcontentloaded')
 await p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);await ready(p)
 z={'before':await cap(p,'voice-before')};report['checks']['voice']=z
 def work_expr():return """()=>{let w=competitionState();return {task:playerTask()?.id,help:w.scopes.main.help,attempts:saved.competition?.attempts||[]}}"""
 old=await p.evaluate(work_expr());z['beforeWork']=old
 q=p.locator('#app [data-action=competitionRead]:visible');assert await q.count()
 await q.first.click();z['question']=await cap(p,'voice-question')
 stop=p.locator('#app [data-action=speechStop]:visible')
 z['stopAvailable']=await stop.count()
 if await stop.count() and await stop.first.is_enabled():await stop.first.click();z['explicitStop']=await cap(p,'voice-stop')
 z['afterStop']=await p.evaluate(work_expr())
 z['voiceCalls']=await p.evaluate('()=>window.__voiceCalls')
 z['workUnchanged']=z['afterStop']==old
 # Actual module switch must cancel an old utterance; no need to answer or view hints.
 await q.first.click()
 home=p.locator('#app [data-action=home]:visible,#app [data-action=hubHome]:visible,#app [data-action=topicBack]:visible,#app [data-action=topicExit]:visible')
 z['switchControls']=await home.count()
 if await home.count():
  await home.first.click();z['switch']=await cap(p,'voice-switch')
 else:
  z['switchUnavailable']=True
 z['voiceCallsAfterSwitch']=await p.evaluate('()=>window.__voiceCalls');z['sameDocument']=await p.evaluate('()=>Boolean(window.__voiceCalls?.some(v=>v.action==="speak"))')
 z['scope']='Actual speech synthesis API requests/cancel and state, not real sound or iPad output.'
async def main():
 async with async_playwright() as pw:
  b=await getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  kw={'viewport':{'width':1024,'height':768},'has_touch':True,'accept_downloads':True}
  if CASE=='import':kw['storage_state']=archive('base')
  ctx=await b.new_context(**kw)
  if CASE=='voice':await ctx.add_init_script("""(()=>{window.__voiceCalls=[];let s=window.speechSynthesis;if(!s)return;for(let k of ['speak','cancel','pause','resume']){let f=s[k].bind(s);s[k]=function(...a){window.__voiceCalls.push({action:k,text:a[0]?.text||null});return f(...a)}}})()""")
  p=await ctx.new_page();p.set_default_timeout(15000)
  p.on('pageerror',lambda e:report['errors'].append(str(e)))
  p.on('dialog',lambda d:asyncio.create_task(d.accept() if '家长' in d.message or d.type=='beforeunload' else d.dismiss()))
  report['identityBefore']=await identity(p)
  try:await (import_two(ctx,p) if CASE=='import' else voice_stop(ctx,p))
  except Exception:report['errors'].append(traceback.format_exc())
  report['identityAfter']=await identity(p)
  await ctx.storage_state(path=str(OUT/'d1-contract-delta-storage.json'));await ctx.close();await b.close()
try:asyncio.run(main())
except Exception:report['errors'].append(traceback.format_exc())
finally:(OUT/'d1-contract-delta.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({'case':CASE,'errors':report['errors'],'checks':list(report['checks'])},ensure_ascii=False),flush=True)
