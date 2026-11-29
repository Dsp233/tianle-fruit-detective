"""Exact remaining parent history and access assertions, continuing original saved profiles."""
import time,re
from pathlib import Path
exec(Path('tools/r11-product/d-v3-public-natural-only-20261128.py').read_text().split('# Only uncovered public widths')[0].replace('fcef9785308363379b028129871c92700e1f93d4','332d77be9616b0905cc20d55faf38bd7cffecde2'))
CASE=os.environ['D_CASE'];KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
x={'formal':'332d77be9616b0905cc20d55faf38bd7cffecde2','case':CASE,'engine':ENGINE,'checks':{},'errors':[]}
def raw(k):
 s=p.evaluate('k=>localStorage.getItem(k)',k);return json.loads(s) if s else {}
def me():return raw(KEY).get('rtm1',{}).get('eventsById',{})
def revents():return {e['id']:e for e in raw(RKEY).get('events',[])}
def ident():
 q=p.request.get(PUB+'index.html?d2='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});h=hashlib.sha256(q.body()).hexdigest();assert q.ok and h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest();return h
def cap(n):
 return {'text':p.locator('#app').inner_text(),'controls':controls(p),'shot':snap(p,n)}
def section(n,f):
 try:x['checks'][n]=f()
 except Exception as e:
  x['errors'].append(n+': '+repr(e))
  try:x['checks'][n]={'status':'PARTIAL','error':repr(e),'last':cap(n+'-error')}
  except:pass
def open_parent():
 math_home(p)
 q=p.locator('#app summary').filter(has_text='家长查看')
 q.first.wait_for(timeout=20000)
 if not q.first.evaluate('e=>e.parentElement.open'):q.first.click();ready(p)
 return cap('parent-foldout')
def history():
 z={'foldout':open_parent()}
 for action in ('progress','competitionRecords','rtmOpen'):
  open_parent();q=loc(p,action);assert q.count() and q.first.is_visible(),action
  q.first.click();ready(p);z[action]=cap('history-'+action)
  if action=='rtmOpen':
   for label in ('家长查看供应与记录','家长：旧练习与真题的对应'):
    q=p.locator('summary').filter(has_text=label)
    if q.count() and q.first.is_visible() and not q.first.evaluate('e=>e.parentElement.open'):q.first.click();ready(p);z[label]=cap('history-'+str(len(z)))
 z['oldMathExact']=retained(m,me());z['oldReadingExact']=retained(rb,revents());assert z['oldMathExact'] and z['oldReadingExact']
 return z
def finish_reading():
 reading_home(p);q=loc(p,'rdResume')
 if q.count() and q.first.is_enabled():q.first.click();rdready(p)
 z={'rows':[]};old=revents();prior={e.get('questionId') for e in old.values() if e.get('type')=='attempt'}
 rules={'R2-S17-3':('长闪、长闪','暂缓=4，短闪1长闪2；两次只有2+2=4。','暂缓'),
        'R2-S64-2':('5 厘米','两条长3和4，重叠2，整体3+4−2=5厘米。','重叠'),
        'R2-S64-3':('相加时可能把接头处算了两遍。','两条纸条重叠处被各自长度计算一次，因此相加把接头算了两遍。','接头')}
 for i in range(2):
  qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
  if qid in prior and loc(p,'rdNext').count() and loc(p,'rdNext').first.is_enabled():loc(p,'rdNext').first.click();rdready(p);qid=p.evaluate("()=>window.__AMC8_ReadingRuntime.engine().current()?.question?.id")
  if qid in prior or qid not in rules:break
  if loc(p,'rdReadDone').count() and loc(p,'rdReadDone').first.is_enabled():loc(p,'rdReadDone').first.click();rdready(p)
  before=cap('remaining-reading-'+str(i));val,why,token=rules[qid]
  assert token in norm(before['text']),(qid,before['text'])
  options=loc(p,'rdPick');matches=[v for v in options.all() if norm(rdclean(v))==norm(val)]
  assert len(matches)==1,(qid,val,[rdclean(v) for v in options.all()])
  prev=revents();matches[0].click();loc(p,'rdSubmit').first.click();p.wait_for_function("id=>window.__AMC8_ReadingRuntime.snapshot().events.some(e=>e.type==='attempt'&&e.questionId===id)",arg=qid,timeout=20000);rdready(p)
  attempts=[e for k,e in revents().items() if k not in prev and e.get('type')=='attempt'];assert len(attempts)==1 and attempts[0]['questionId']==qid and attempts[0]['correct'],attempts
  row={'qid':qid,'before':before,'derivation':why,'event':attempts[0],'after':cap('remaining-reading-answered-'+str(i))};z['rows'].append(row);prior.add(qid)
  # Actual post-answer access; preserves the submitted first. No manufactured retry.
  for a in ('rdSpeakQuestion','rdStop'):
   q=loc(p,a)
   if q.count() and q.first.is_enabled():q.first.click();rdready(p);row[a]=cap(a+'-'+str(i))
  assert retained(prev,revents())
  if loc(p,'rdNext').count() and loc(p,'rdNext').first.is_enabled():loc(p,'rdNext').first.click();rdready(p);row['next']=cap('remaining-reading-next-'+str(i))
  else:break
 z['oldReadingExact']=retained(old,revents());z['oldMathExact']=retained(m,me());assert z['oldReadingExact'] and z['oldMathExact']
 return z
def voice():
 reading_home(p);q=loc(p,'rdResume')
 if q.count() and q.first.is_enabled():q.first.click();rdready(p)
 z={'before':cap('voice-before'),'beforeSession':rdstate(p)['snapshot'].get('session'),'actions':[]}
 b=revents()
 for action in ('rdSpeakAll','rdStop','rdSpeakQuestion','rdStop','rdSpeakOption','rdStop'):
  q=loc(p,action)
  if q.count() and q.first.is_enabled():
   q.first.click();rdready(p);z['actions'].append({'action':action,'ui':cap('voice-'+str(len(z['actions'])))})
 z['newEvents']=[e for i,e in revents().items() if i not in b]
 z['oldExact']=retained(b,revents());assert z['oldExact']
 # Real permission/voice capability status from the visible parent view.
 reading_home(p);loc(p,'rdParent').last.click();rdready(p);z['afterParent']=cap('voice-status-parent');z['report']=rdstate(p)['report']
 return z
def parent_exit():
 reading_home(p);loc(p,'rdParent').last.click();rdready(p)
 q=loc(p,'rdSettingsUnlock');assert q.count();q.first.click();rdready(p)
 z={'unlocked':not loc(p,'rdSaveRange').first.is_disabled(),'before':cap('parent-unlocked')}
 assert z['unlocked']
 loc(p,'rdHome').first.click();rdready(p)
 z['exit']=cap('parent-exit');loc(p,'rdParent').last.click();rdready(p)
 z['relocked']=loc(p,'rdSaveRange').first.is_disabled();z['after']=cap('parent-relocked');assert z['relocked']
 assert retained(m,me()) and retained(rb,revents());return z
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  f=list(Path('/tmp/d-latest').rglob('*-storage.json'));assert len(f)==1,f
  st=json.loads(f[0].read_text());ctx=b.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True,record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.set_default_timeout(20000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident();ready_profile(p);m=me();rb=revents()
  section('remainingReading',finish_reading);section('history',history);section('parentExitRelock',parent_exit)
  ready_profile(p);x['identityAfter']=ident();x['oldMathExact']=retained(m,me());x['oldReadingExact']=retained(rb,revents());assert x['oldMathExact'] and x['oldReadingExact']
  ctx.storage_state(path=str(OUT/'d2-parent-history-storage.json'));ctx.close();b.close()
finally:
 srv.shutdown();(OUT/'d2-parent-history.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_PARENT_HISTORY '+json.dumps({'case':CASE,'checks':list(x['checks']),'errors':x['errors'],'oldMathExact':x.get('oldMathExact'),'oldReadingExact':x.get('oldReadingExact')},ensure_ascii=False),flush=True)
