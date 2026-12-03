"""FIX2-P1-02: three additional original-paper figure cases, no original-answer replay.
Capture all actual preparatory stages and original item source bytes, no grade claim."""
from pathlib import Path
import os,json,hashlib,time,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
# Original reviewed normal-route harness; only update frozen product identity.
s=s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc')
exec(s)
target=os.environ['D_EXAM']
def save(): (OUT/'d2-original-figure-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def actual_figs():
 z={}
 z['target']=target;x['checks'][CASE]=z;save()
 math_home(p);unlock(p)
 # Declare a new isolated QA synthetic profile through the original native picker,
 # not a claim about real learner knowledge.
 ids=sorted(set(q.get_attribute('data-code') for q in loc(p,'topicSelect').all() if q.get_attribute('data-code')))
 assert ids
 select_scope(p,ids);choose_group(p,target)
 z['declaredTopics']=ids;z['rows']=[];save()
 for i in range(10):
  a=active(p)
  r={'id':a['id'],'kind':a.get('kind'),'ordinal':a['submissionOrdinal'],'ui':cap('stage-'+str(i)),
     'figures':p.evaluate("""()=>[...document.querySelectorAll('#app img,#app svg,#app figure,#app [role=img]')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,src:e.currentSrc||null,complete:e.complete||null,naturalWidth:e.naturalWidth||null}))"""),
     'ax':p.locator('#app').aria_snapshot()}
  z['rows'].append(r);save()
  if a['id']==target:
   z['originalDefinitionFigures']=a['definition'].get('givenFigures',[])
   z['sourceReceipt']=p.evaluate("id=>window.__AMC8_CHILD_FORMS.problems[id].sourceReceipt",target)
   z['childSourceFigures']=p.evaluate("id=>window.__AMC8_CHILD_FORMS.problems[id].givenFigures",target)
   assert a['submissionOrdinal']==0 and z['childSourceFigures']
   z['images']=[]
   for f in r['figures']:
    if f['src']:
     rr=p.request.get(f['src']);z['images'].append({'src':f['src'],'status':rr.status,'sha256':hashlib.sha256(rr.body()).hexdigest(),'naturalWidth':f['naturalWidth']})
   # Wait until original image(s) decode in actual page.
   for im in p.locator('#app img:visible').all():
    im.scroll_into_view_if_needed();im.evaluate('async e=>{await e.decode();return e.naturalWidth}')
   z['decoded']=p.locator('#app img:visible').evaluate_all("es=>es.map(e=>({src:e.currentSrc,width:e.naturalWidth,height:e.naturalHeight,alt:e.alt,complete:e.complete}))")
   assert all(f['width']>0 and f['height']>0 for f in z['decoded'])
   z['visibleShot']=snap(p,'original-decoded');z['originalUnsubmitted']=active(p)['submissionOrdinal']==0
   assert set(f['sha256'] for f in z['childSourceFigures'])<=set(f['sha256'] for f in z['images'] if f['status']==200)
   save();return z
  # Necessary native navigation only; no independent math credit.
  contract=a.get('definition',{}).get('answerContract',{});v=contract.get('expected')
  if contract.get('kind')=='choice' and v is not None:
   q=p.locator('[data-action=rtmChoice][data-value="'+str(v)+'"]:visible');assert q.count()==1
   q.click();ready(p);click('rtmSubmit')
  else:
   q=p.locator('[data-rtm-input]:visible');assert q.count()==1 and v is not None
   q.fill(str(v));ready(p);click('rtmSubmit')
  r['navigationFeedback']=active(p).get('feedback');save()
  q=loc(p,'rtmNext');assert q.count() and q.first.is_enabled()
  q.first.click();ready(p);wait_task(p)
 raise AssertionError('Original exam not reached')
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);p=ctx.new_page()
  x['identityBefore']=ident2();save()
  section(CASE,actual_figs)
  x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'d2-figure-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
