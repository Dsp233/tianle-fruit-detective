"""V12-MATH-15 exact legacy-only figure remainder. No original answer submissions."""
import json,os,hashlib,traceback
from pathlib import Path
P=Path('tools/r11-product')
base=(P/'d2-dec03-original-figure-residual.py').read_text().split('\ntry:\n with sync_playwright()')[0]
# Fixed original helper sets target from environment once; shard loop replaces it.
os.environ['D_EXAM']=''
exec(base)
outroot=OUT
ledger=json.loads((P/'d2-dec03-source-figure-join.json').read_text())
rows=ledger['rows']
legacy=[r for r in rows if r['paperJoin'] is None and not any(s['examId']==r['examId'] and s['kind']=='child-form' and s['stage']=='original' and s['paperJoin'] for s in rows)]
ids=sorted(set(r['examId'] for r in legacy))
assert len(ids)==27
shard=int(os.environ['D_SHARD'])
cases=ids[shard::6]
x={'formal':FORMAL,'engine':ENGINE,'shard':shard,'cases':cases,'rows':[],'errors':[]}
def persist():
 (outroot/'d2-legacy-figure-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def native():
 math_home(p);unlock(p)
 record=p.evaluate("""id=>{let c=window.__AMC8_CHILD_FORMS.problems[id],m=window.__AMC8_EXAM_MAPPING.problems[id];return {status:c.status,review:((r)=>({eligible:r.eligible,status:r.status,reasonCodes:r.reasonCodes}))(ChildReviewStatus.review(m)),hasOverride:Object.hasOwn(c,'givenFigures'),expected:c.givenFigures??m.presentation.givenFigures??[],omission:c.figureOmissionReason??null,prompt:c.prompt??m.presentation.prompt,sourceReceipt:c.sourceReceipt}}""",target)
 # Keep source identity/conditions only, not duplicate complete review record.
 expected=record['expected'];record['review']={k:v for k,v in record['review'].items() if k!='record'}
 z['projection']=record;persist()
 if not record['review']['eligible']:
  z['disposition']='RESTRICTED_OR_NOT_ELIGIBLE_NO_FORCED_SUPPLY';return
 topics=sorted(set(q.get_attribute('data-code') for q in loc(p,'topicSelect').all() if q.get_attribute('data-code')))
 assert topics;select_scope(p,topics);choose_group(p,target)
 for i in range(10):
  a=active(p)
  if a['id']==target:
   assert a['submissionOrdinal']==0
   z['nativePrompt']=a['definition']['prompt'];z['nativeFigures']=a['definition'].get('givenFigures',[])
   assert [f['sha256'] for f in z['nativeFigures']]==[f['sha256'] for f in expected]
   # Wait for figures from actual page; an explicit omission must show no legacy image.
   ims=p.locator('#app img:visible')
   for im in ims.all():
    im.scroll_into_view_if_needed();im.evaluate('async e=>{await e.decode();return e.naturalWidth}')
   z['images']=[]
   for f in ims.evaluate_all("es=>es.map(e=>({url:e.currentSrc,width:e.naturalWidth,height:e.naturalHeight,alt:e.alt,complete:e.complete}))"):
    r=p.request.get(f['url']);f.update(status=r.status,sha256=hashlib.sha256(r.body()).hexdigest());z['images'].append(f)
   assert set(f['sha256'] for f in expected)==set(f['sha256'] for f in z['images'])
   assert all(f['status']==200 and f['width']>0 and f['height']>0 for f in z['images'])
   z['before']=cap('original');z['ax']=p.locator('#app').aria_snapshot();z['ordinal']=0
   if loc(p,'rtmHint').count():
    click('rtmHint');z['h1']=cap('original-h1')
    z['h1Images']=p.locator('#app img:visible').evaluate_all("es=>es.map(e=>e.currentSrc)")
    assert active(p)['submissionOrdinal']==0
   z['disposition']='NATIVE_ORIGINAL_FIGURE_OR_EXPLICIT_OMISSION_VERIFIED';return
  c=a.get('definition',{}).get('answerContract',{});v=c.get('expected')
  q=p.locator('[data-action=rtmChoice][data-value="'+str(v)+'"]:visible') if c.get('kind')=='choice' else p.locator('[data-rtm-input]:visible')
  assert q.count()==1 and v is not None,(a['id'],c)
  if c.get('kind')=='choice':q.click()
  else:q.fill(str(v))
  ready(p);click('rtmSubmit')
  z.setdefault('navigationOnly',[]).append({'id':a['id'],'feedback':active(p).get('feedback')})
  click('rtmNext');wait_task(p)
 raise AssertionError('Original cursor unavailable')
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  for target in cases:
   OUT=outroot/target;OUT.mkdir(exist_ok=True)
   ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);p=ctx.new_page()
   z={'id':target};x['rows'].append(z)
   try:
    z['identityBefore']=ident2();native();z['identityAfter']=ident2();assert z['identityBefore']==z['identityAfter']
   except Exception:
    z['error']=traceback.format_exc();x['errors'].append(target)
    try:z['last']=cap('error')
    except:pass
   finally:ctx.storage_state(path=str(OUT/'storage.json'));ctx.close();persist()
  b.close()
finally:persist();srv.shutdown()
