"""D2 shared continuation: actual saved original, normal supply, reading resume, parent export. Transit labels never count as independent answers."""
import time
from pathlib import Path
exec(Path("tools/r11-product/d-v3-public-natural-only-20261128.py").read_text().split("# Only uncovered public widths")[0].replace("fcef9785308363379b028129871c92700e1f93d4","db908d35e5dd4bf05f29676d23ba4343fd8be334"))
KEY='tianle_amc8_question_design_v1'; RKEY=KEY+'_reading_r1'
x={'engine':ENGINE,'formal':'db908d35e5dd4bf05f29676d23ba4343fd8be334','checks':{},'errors':[]}
original={'id':'AMC8-2013-04','prompt':'8人原约定均摊餐费，其中1人忘带钱，其余7人各比原计划多付2.50美元。餐费共多少美元？','givenText':'','options':[],'answer':'140','derivation':'7×2.50=17.50; 8×17.50=140; prepared application, not holdout.'}
expected[original['id']]=original
def ev():return state_report(p)['eventsById']
def rev():
 raw=p.evaluate("k=>localStorage.getItem(k)",RKEY)
 return {v['id']:v for v in json.loads(raw)['events']} if raw else {}
def view(name):
 return {'text':p.locator('#app').inner_text(),'controls':controls(p),'shot':snap(p,name),'reading':rdstate(p)}
def section(name,fn):
 try:x['checks'][name]=fn()
 except Exception as e:
  x['errors'].append(name+': '+repr(e))
  x['checks'][name]={'status':'PARTIAL','error':repr(e),'shot':snap(p,name+'-failure')}
def identity():
 r=p.request.get(PUB+'index.html?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});assert r.ok
 h=hashlib.sha256(r.body()).hexdigest();assert h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest();return h
def read_parent():
 reading_home(p);loc(p,'rdParent').last.click();rdready(p);p.locator('.rd-parent').wait_for()
def stat():
 rr=rdstate(p)['report'];return {k:rr.get(k) for k in ['completedDays','storyReadDays','first','levels','retries','historical','historicalDiagnostics','conditions','weeks','recommendation','due']}
def parent_import():
 ready_profile(p);m=ev();a=active(p);base=rev()
 read_parent();before=stat();z={'before':before,'beforeShot':snap(p,'reading-before-import')};x['checks']['importTrace']=z
 # Exercise actual reading backup merge idempotence with the same synthetic file only.
 with p.expect_download() as dl:loc(p,'rdExport').first.click()
 f=OUT/'reading-actual-export.json';dl.value.save_as(str(f));data=f.read_bytes()
 z['download']={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'keys':list(json.loads(data))}
 unlock=loc(p,'rdSettingsUnlock')
 if unlock.count() and unlock.first.is_enabled():unlock.first.click();rdready(p)
 upload=p.locator('#app input[type=file]')
 if upload.count()==1:upload.set_input_files(str(f))
 else:
  t=p.locator('#app textarea:visible');assert t.count()==1;t.fill(data.decode())
 loc(p,'rdImport').first.click();rdready(p)
 z['after']={'report':stat(),'eventsExact':retained(base,rev()),'eventIdsBefore':len(base),'eventIdsAfter':len(rev()),'text':p.locator('#app').inner_text(),'shot':snap(p,'after-import')}
 # Reopen and ensure no first-attempt duplicate, and math unaffected.
 read_parent();z['reopen']={'report':stat(),'eventsExact':retained(base,rev()),'shot':snap(p,'import-reopen')}
 ready_profile(p);z['math']={'exact':retained(m,ev()),'sameActive':a==active(p)}
 return z['math']
def gate():
 ready_profile(p);before=ev();read_parent();before_settings=rdstate(p)['snapshot']['settings'];g=loc(p,'rdSettingsUnlock')
 z={'locked':controls(p),'shot':snap(p,'gate-before')};x['checks']['gateTrace']=z
 q=loc(p,'rdSaveRange')
 z['lockedEffective']=q.first.is_disabled()
 if g.count():g.first.click();rdready(p)
 z['unlocked']={'controls':controls(p),'shot':snap(p,'gate-unlocked')}
 # Exit without adjusting settings, then reopen and check relock.
 reading_home(p);read_parent()
 z['return']={'lockedEffective':loc(p,'rdSaveRange').first.is_disabled(),'settingsExact':rdstate(p)['snapshot']['settings']==before_settings,'shot':snap(p,'gate-return')}
 ready_profile(p);z['mathExact']=retained(before,ev())
 return z['return']
def identity_all():
 # Exact eight original H1 files plus root and current entry aliases.
 names=['','index.html','source/index.html','amc8/index.html','academy/index.html','qa/index.html','qa/normal/index.html','qa/history/index.html','muse/rc79/maintenance.html']
 rows=[]
 for n in names:
  f=ROOT/(n or 'index.html')
  res=p.request.get(PUB+n,headers={'Cache-Control':'no-cache'},timeout=20000)
  raw=res.body();rows.append({'path':n,'status':res.status,'url':res.url,'sha256':hashlib.sha256(raw).hexdigest(),'expected':hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else None,'headers':res.headers})
 # Check explicit release packet config referenced by production files; no blanket resource pass.
 return rows
def reading_more():
 ready_profile(p);m=ev();a=active(p);base=rev()
 reading_home(p);loc(p,'rdResume').first.click();rdready(p)
 z={'resume':{'text':p.locator('#app').inner_text(),'shot':snap(p,'day17-resume'),'state':rdstate(p)['snapshot'].get('session')}};x['checks']['continuationTrace']=z
 qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 if qid=='R2-S17-1' and loc(p,'rdNext').count():loc(p,'rdNext').first.click();rdready(p)
 qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 z['next']={'id':qid,'text':rdclean(p.locator('#app')),'options':[rdclean(v) for v in loc(p,'rdPick').all()],'controls':controls(p),'shot':snap(p,'day17-next')}
 # Freeze new questions from visible text, do not read answer keys. 
 # Remaining Day17 questions are intentionally not guessed without their actual wording.
 r=rev();ready_profile(p);z['mathExact']=retained(m,ev());z['sameActive']=a==active(p)
 reading_home(p);z['readingExact']=retained(r,rev());z['oldExact']=retained(base,rev())
 return {k:z[k] for k in ('mathExact','sameActive','readingExact','oldExact')}
def continue_day():
 ready_profile(p);m=ev();a=active(p);base=rev();assert len(m)==78
 reading_home(p);loc(p,'rdResume').first.click();rdready(p)
 qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 if qid=='R2-S17-1' and loc(p,'rdNext').count():loc(p,'rdNext').first.click();rdready(p)
 qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 assert qid=='R2-S17-2'
 z={'before':view('day17-q2-before'),'id':qid};x['checks']['day17Trace']=z
 assert not any(v.get('type')=='attempt' and v.get('questionId')==qid for v in base.values())
 target='不能；短长与长短都能得到 3。'
 hits=[v for v in loc(p,'rdPick').all() if norm(rdclean(v))==norm(target)]
 assert len(hits)==1
 hits[0].click();loc(p,'rdSubmit').first.click()
 p.wait_for_function("""id=>window.__AMC8_ReadingRuntime.snapshot().events.some(e=>e.type==='attempt'&&e.questionId===id)""",arg=qid,timeout=20000)
 rdready(p);z['q2']={'newEvents':[v for k,v in rev().items() if k not in base],'derivation':'1+2=2+1=3；仅凭和不能确定顺序。','after':view('day17-q2-after')}
 # The next item's visible prompt is independently captured before reading any answer contract.
 q=loc(p,'rdNext')
 if q.count():q.first.click();rdready(p)
 qid3=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
 z['q3']={'id':qid3,'text':rdclean(p.locator('#app')),'options':[rdclean(v) for v in loc(p,'rdPick').all()],'shot':snap(p,'day17-q3')}
 r=rev();ready_profile(p);z['mathExact']=retained(m,ev());z['sameActive']=a==active(p)
 reading_home(p);z['oldReadingExact']=retained(base,rev());z['newReadingExact']=retained(r,rev())
 return {k:z[k] for k in ['mathExact','sameActive','oldReadingExact','newReadingExact']}
def history_failure(st):
 # Independent targeted read exception, no persistent alteration of the saved profile.
 c=b.new_context(storage_state=st,viewport={'width':1024,'height':768});q=c.new_page();q.set_default_timeout(25000)
 q.add_init_script("""(()=>{const orig=Storage.prototype.getItem;Storage.prototype.getItem=function(n){if(n==='tianle_amc8_question_design_v1'){window.__d2ReadHits=(window.__d2ReadHits||0)+1;throw new DOMException('controlled read exception','SecurityError')}return orig.call(this,n)}})()""")
 z={};x['checks']['148Trace']=z
 def cap(name):
  return {'hits':q.evaluate('window.__d2ReadHits||0'),'status':q.evaluate("typeof progressStore==='undefined'?'unavailable':progressStore.getStatus()"),'text':q.locator('#app').inner_text(),'controls':controls(q),'unavailable':q.locator('[data-math-history-unavailable]:visible').count(),'shot':snap(q,'148-'+name)}
 def try_route(name,actions):
  try:
   q.goto(URL,wait_until='domcontentloaded',timeout=45000)
   q.wait_for_function("typeof progressStore!=='undefined'&&Boolean(document.querySelector('#app'))",timeout=45000)
   q.wait_for_timeout(1200)
   for action in actions:
    a=loc(q,action)
    if a.count() and a.first.is_enabled():a.first.click();q.wait_for_timeout(400)
   z[name]=cap(name)
  except Exception as e:z[name]={'error':repr(e)}
 for name,actions in [('mathHome',[]),('progress',['progress']),('history',['progress','rtmHistory']),('competition',['progress','competitionRecords']),('supply',['rtmSupply']),('dashboard',['rtmDashboard'])]:
  try_route(name,actions)
 try:
  reading_home(q);loc(q,'rdParent').last.click();rdready(q);z['readingParent']=cap('reading-parent')
 except Exception as e:z['readingParent']={'error':repr(e)}
 c.close()
 # New clean context restored from exact same input, verify old data in healthy read.
 c=b.new_context(storage_state=st,viewport={'width':1024,'height':768});q=c.new_page();q.set_default_timeout(30000)
 ready_profile(q);after=state_report(q)['eventsById'];raw=q.evaluate("k=>localStorage.getItem(k)",KEY)
 oldraw=next(v['value'] for o in st['origins'] for v in o['localStorage'] if v['name']==KEY)
 old=json.loads(oldraw)['rtm1']['eventsById']
 z['recovery']={'oldEvents':len(old),'exactEvents':retained(old,after),'rawExact':raw==oldraw,'shot':snap(q,'148-recovered')}
 c.close();return z['recovery']
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  st=json.loads(next(Path('/tmp/d-latest').rglob('d2-read-import-storage.json')).read_text())
  ctx=b.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True,accept_downloads=True,record_har_path=str(OUT/'network.har'),record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.set_default_timeout(30000);p.on('pageerror',lambda e:x['errors'].append(str(e)));p.on('dialog',lambda d:d.accept() if '家长' in d.message or '合并' in d.message else d.dismiss())
  x['identityBefore']=identity()
  section('continueDay',continue_day)
  if ENGINE=='webkit':section('parentImport',parent_import)
  ctx.storage_state(path=str(OUT/'d2-nov29-storage.json'));ctx.close()
  try:x['checks']['148Recovery']=history_failure(st)
  except Exception as e:x['errors'].append('148: '+repr(e))
  ctx=b.new_context();p=ctx.new_page();x['identityAfter']=identity();ctx.close();b.close()
finally:
 srv.shutdown()
 (OUT/'d2-nov29-delta.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_NOV29 '+json.dumps({'engine':ENGINE,'checks':list(x['checks']),'errors':x['errors']},ensure_ascii=False),flush=True)
