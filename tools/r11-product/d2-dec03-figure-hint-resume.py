"""Resume actual original exam cursor, only missing decode/hash, zoom and hint semantic assertions."""
from pathlib import Path
import os,json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
target=os.environ['D_EXAM'];z={};x['checks'][CASE]=z
def save(): (OUT/'d2-original-figure-hint-resume.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def figures():
 a=active(p);assert a['id']==target and a['submissionOrdinal']==0
 ims=p.locator('#app img:visible');ims.first.wait_for(state='visible',timeout=20000)
 for im in ims.all():
  im.scroll_into_view_if_needed();im.evaluate('async e=>{await e.decode();return e.naturalWidth}')
 rows=[]
 for f in ims.evaluate_all("es=>es.map(e=>({src:e.currentSrc,width:e.naturalWidth,height:e.naturalHeight,alt:e.alt,complete:e.complete}))"):
  assert f['src'] and f['width']>0
  rr=p.request.get(f['src']);f['status']=rr.status;f['sha256']=hashlib.sha256(rr.body()).hexdigest();rows.append(f)
 return rows
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob(os.environ['D_STORAGE_NAME']))
  ctx=b.new_context(viewport={'width':1024,'height':768},storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();x['identityBefore']=ident2();z['archiveSha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  math_home(p)
  if not p.locator('[data-rtm-task]:visible').count():click('rtmConnectedResume')
  wait_task(p);a=active(p);assert a['id']==target and a['submissionOrdinal']==0
  z['taskId']=target;z['beforeAttempt']=a['attemptId'];z['beforeEvents']=events(KEY)
  z['figures']=figures();z['sourceFigures']=a['definition']['givenFigures']
  assert set(v['sha256'] for v in z['sourceFigures'])<=set(v['sha256'] for v in z['figures'] if v['status']==200)
  z['initial']=cap('restored-original')
  # Native disclosure expansion, capture actual semantic figure before answer.
  q=p.locator('#app summary:visible').filter(has_text='放大查看图示')
  if q.count():
   q.first.click();ready(p);z['zoom']=cap('native-figure-expanded')
   q.first.click();ready(p)
  q=loc(p,'rtmHint');assert q.count()
  if active(p).get('helpLevel',0)==0:
   q.first.click();ready(p)
  else:
   q=q.filter(has_text='下一条提示');assert q.count()==1;q.click();ready(p)
  z['hint']=cap('actual-original-hint')
  for _ in range(6):
   if not loc(p,'rtmHint').filter(has_text='下一条提示').count():break
   q=loc(p,'rtmHint').filter(has_text='下一条提示');q.click();ready(p)
   z.setdefault('additionalHints',[]).append(cap('additional-hint-'+str(len(z.get('additionalHints',[])))))
  z['hintAX']=p.locator('#app').aria_snapshot();z['afterFigures']=figures()
  v=active(p);z['ordinalAfter']=v['submissionOrdinal'];z['sameAttempt']=v['id']==target and v['attemptId']==a['attemptId']
  z['oldEventsExact']=retained(z['beforeEvents'],events(KEY));z['beforeEventsCount']=len(z.pop('beforeEvents'));z['afterEventsCount']=len(events(KEY))
  assert z['ordinalAfter']==0 and z['sameAttempt'] and z['oldEventsExact']
  assert {f['sha256'] for f in z['figures']}=={f['sha256'] for f in z['afterFigures']}
  x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'d2-figure-hint-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
