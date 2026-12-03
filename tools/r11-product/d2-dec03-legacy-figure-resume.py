"""Only legacy figure paint misses at preserved original ordinal0. No replay of navigation or answers."""
from pathlib import Path
import os,json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
outroot=OUT
archive=Path('/tmp/d-latest')
prior=json.loads((archive/'d2-legacy-figure-residual.json').read_text())
assert prior['engine']==ENGINE and prior['errors']
x={'formal':FORMAL,'engine':ENGINE,'shard':prior['shard'],'errors':[],'rows':[]}
def save(): (outroot/'d2-legacy-figure-resume.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def images():
 ims=p.locator('#app [data-rtm-statement-image]')
 p.wait_for_function("n=>[...document.querySelectorAll('#app [data-rtm-statement-image]')].length===n",arg=len(expected),timeout=30000)
 for im in ims.all():
  im.scroll_into_view_if_needed();im.evaluate('async e=>{await e.decode();return e.naturalWidth}');assert im.is_visible()
 out=[]
 for f in ims.evaluate_all("es=>es.map(e=>({src:e.currentSrc,width:e.naturalWidth,height:e.naturalHeight,alt:e.alt,complete:e.complete}))"):
  rr=p.request.get(f['src']);f.update(status=rr.status,sha256=hashlib.sha256(rr.body()).hexdigest());out.append(f)
 assert set(v['sha256'] for v in expected)==set(v['sha256'] for v in out) and all(v['width']>0 and v['height']>0 and v['status']==200 for v in out),out
 return out
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  for orig in prior['rows']:
   if orig['id'] not in prior['errors']:continue
   target=orig['id'];expected=orig['projection']['expected'];assert expected
   OUT=outroot/target;OUT.mkdir(exist_ok=True)
   f=archive/target/'storage.json';z={'id':target,'archiveSha256':hashlib.sha256(f.read_bytes()).hexdigest()};x['rows'].append(z)
   ctx=b.new_context(viewport={'width':1024,'height':768},storage_state=json.loads(f.read_text()));p=ctx.new_page()
   try:
    z['identityBefore']=ident2();math_home(p)
    if not p.locator('[data-rtm-task]:visible').count():click('rtmConnectedResume')
    wait_task(p);a=active(p);assert a['id']==target and a['submissionOrdinal']==0
    b0=raw(KEY);r0=events(RKEY);z['attemptId']=a['attemptId']
    assert [v['sha256'] for v in a['definition']['givenFigures']]==[v['sha256'] for v in expected]
    z['images']=images();z['before']=cap('decoded');z['ax']=p.locator('#app').aria_snapshot();save()
    if loc(p,'rtmHint').count():click('rtmHint');z['hint']=cap('actual-h1');z['hintImages']=images()
    v=active(p);z['sameAttempt']=v['id']==target and v['attemptId']==a['attemptId'] and v['submissionOrdinal']==0
    z['oldExact']=old_exact(b0,r0);assert z['sameAttempt'] and all(z['oldExact'].values());z['identityAfter']=ident2();assert z['identityBefore']==z['identityAfter'];z['disposition']='RESUMED_ORIGINAL_UNSUBMITTED_AND_SOURCE_IMAGE_VERIFIED'
   except Exception:
    z['error']=traceback.format_exc();x['errors'].append(target)
    try:z['last']=cap('error');z['domImages']=p.locator('#app img').evaluate_all("es=>es.map(e=>({outer:e.outerHTML,rect:e.getBoundingClientRect().toJSON(),naturalWidth:e.naturalWidth,src:e.currentSrc,complete:e.complete}))")
    except:pass
   finally:
    ctx.storage_state(path=str(OUT/'storage.json'));ctx.close();save()
  b.close()
finally:save();srv.shutdown()
