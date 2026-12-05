"""Only unexecuted mathematics entrance and return assertions. Inherit prior verified
hero bytes and dual viewport/reading entry raw evidence, no new grading."""
from pathlib import Path
s=Path('tools/r11-product/d2-dec05-prod07-visual.py').read_text()
exec(s[:s.index('\ntry:\n with sync_playwright()')])
x={'formal':FORMAL,'engine':ENGINE,'contract':'V12-PROD-07','sourceRun':47509408742,'rows':[],'errors':[]}
def save():(OUT/'v12-prod07-math-resume.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  c=b.new_context(viewport={'width':1024,'height':768},has_touch=True,record_video_dir=str(OUT/'video'));p=c.new_page();p.set_default_timeout(25000)
  p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=identity(p)
  p.goto(PUB+'index.html',wait_until='domcontentloaded');p.wait_for_selector('#app [data-home-hub]')
  p.locator('#app .dojo-path.math').click();p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'&&!document.querySelector('[data-home-hub]')",timeout=60000)
  r=capture(p,'math-entry');x['mathControls']=p.locator('#app [data-action]:visible').evaluate_all("es=>es.map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled}))")
  assert any(a['action']=='topicSelect' for a in x['mathControls']) and any(a['action']=='topicStart' for a in x['mathControls'])
  p.locator('header [data-action=hubHome]').click();p.wait_for_selector('#app [data-home-hub]',timeout=60000);r=capture(p,'home-after-math');assert len(r['data']['doors'])==2
  x['identityAfter']=identity(p);assert x['identityBefore']==x['identityAfter']
  x['noGrade']=p.evaluate("""()=>Object.entries(localStorage).filter(([k])=>k.startsWith('tianle_amc8_question_design_v1')).map(([k,v])=>{try{let d=JSON.parse(v);return {k,legacy:d.attempts?.length||0,competition:d.competition?.attempts?.length||0,rtm:Object.values(d.rtm1?.eventsById||{}).filter(e=>e.type==='attempt').length,reading:(d.events||[]).filter(e=>e.type==='attempt').length}}catch{return {k,notJSON:true}}})""")
  assert all(not any(v.get(k,0) for k in ('legacy','competition','rtm','reading')) for v in x['noGrade'])
  x['status']='ACTUAL_MATH_ENTRANCE_AND_RETURN';save();c.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc());save()
 try:capture(p,'error');c.close();b.close()
 except:pass
finally:save()
