"""FIX2-P1-01: exact AFG/BFD graph/independent responses, integration required image guard.
Original PNG failure guard already inherited; do not rerun the original missing image branch."""
import json,os,time,hashlib,traceback,math
from pathlib import Path
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':'afg-bfd-residual','steps':[],'errors':[]}
digest='853bdf3d982ec71022334b4d8c44a729eebf009eb6916ea1b158ac07d43a1a55'
url='**/'+digest+'.png*'
def save(): (OUT/'d2-afg-bfd-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def figure(p):
 return p.locator('[data-rtm-given-diagram] svg:visible').evaluate_all("""xs=>xs.map(e=>({html:e.outerHTML,label:e.getAttribute('aria-label'),width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,labels:[...e.querySelectorAll('text')].map(t=>t.textContent)}))""")
def pics(p):
 ims=p.locator('[data-rtm-statement-image]:visible');ims.first.wait_for(state='visible',timeout=20000)
 return ims.evaluate_all("xs=>xs.map(e=>({src:e.src,width:e.naturalWidth,height:e.naturalHeight,complete:e.complete}))")
def decoded(p):
 ims=p.locator('[data-rtm-statement-image]:visible');ims.first.wait_for(state='visible',timeout=20000)
 for q in ims.all():
  q.scroll_into_view_if_needed();q.evaluate('async e=>{await e.decode();return e.naturalWidth}')
 ans=pics(p);assert all(i['width']>0 for i in ans)
 for i in ans:
  rr=p.request.get(i['src']);i['sha256']=hashlib.sha256(rr.body()).hexdigest();assert rr.ok and i['sha256']==digest
 return ans
def submit(p,value):
 a=active(p);old=events(KEY);assert a['submissionOrdinal']==0
 q=p.locator('[data-rtm-input]:visible')
 if q.count()==1:q.fill(str(value));ready(p)
 else:
  choices=loc(p,'rtmChoice').all()
  m=[q for q in choices if q.inner_text().strip()==str(value).strip()]
  assert len(m)==1,(value,[q.inner_text() for q in choices]);m[0].click();ready(p)
 click('rtmSubmit')
 p.wait_for_function("a=>{let b=ExamMappingUI.exportDraft().record?.sessions?.active;return b?.attemptId===a&&b.submissionOrdinal===1&&!!b.feedback}",arg=a['attemptId'],timeout=12000)
 v=active(p);assert v['feedback']['outcome']=='VERIFIED',v['feedback']
 delta=[e for k,e in events(KEY).items() if k not in old]
 assert retained(old,events(KEY))
 return {'beforeAttempt':a['attemptId'],'after':v,'newEvents':delta}
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);p=ctx.new_page()
  x['identityBefore']=ident2();save()
  math_home(p);select_scope(p,['A01','A02','R01','R02','N01','N02','G01','G02','G03','G04','D01','D02','S01','S02']);choose_group(p,'AMC8-2000-24')
  # Actual two inline training variants: independent geometric derivations from visible line relations, not grading keys.
  for target,value,why in [('RTM-2000-24-DECISION','110°','FA、FD反向且FG、FB同向，两个角互补；180−70=110°'),('RTM-2000-24-CONTRAST','不能，对顶须两组反向','共顶点不够；若仅一组射线反向、另一组同向，形成邻补角而非对顶角。')]:
   a=active(p);assert a['id']==target and a['submissionOrdinal']==0 and a['helpLevel']==0
   p.locator('[data-rtm-given-diagram] svg:visible').first.wait_for(state='visible',timeout=20000)
   f=figure(p);assert len(f)==1 and f[0]['width']>0 and set('AFDGB')<=set(f[0]['labels'])
   if target.endswith('DECISION'):assert '70°' in f[0]['labels'] and '110°' not in f[0]['labels']
   else:assert not any('°' in v for v in f[0]['labels'])
   r={'id':target,'derived':value,'derivation':why,'initial':cap(target+'-before'),'figure':f};x['steps'].append(r);save()
   r['submission']=submit(p,value);r['feedback']=cap(target+'-after');save()
   if target.endswith('CONTRAST'):
    hits=[]
    def reject(route):hits.append(route.request.url);route.abort('failed')
    p.route(url,reject)
   click('rtmNext');wait_task(p)
  # The actual A=40 integration variant uses required original star image. Exercise its real network failure and restore same attempt.
  a=active(p);assert a['id']=='RTM-2000-24-INTEGRATION' and a['submissionOrdinal']==0 and a['helpLevel']==0
  r={'id':a['id'],'attemptId':a['attemptId']};x['steps'].append(r);save()
  p.wait_for_function("()=>{let a=document.querySelector('[data-rtm-statement-image]');return a&&a.complete&&a.naturalWidth===0}",timeout=20000)
  r['missing']=pics(p);r['interceptHits']=hits;assert hits
  base=events(KEY);q=p.locator('[data-rtm-input]:visible');q.fill('70');ready(p)
  r['missingBefore']=cap('integration-missing-before')
  if loc(p,'rtmSubmit').first.is_enabled():click('rtmSubmit')
  r['missingAfter']=cap('integration-missing-after');r['missingNoGrade']=active(p)['submissionOrdinal']==0 and events(KEY)==base
  assert r['missingNoGrade'];save()
  p.unroute(url,reject);p.reload(wait_until='domcontentloaded');ready(p)
  if not p.locator('[data-rtm-task]:visible').count():click('rtmConnectedResume')
  wait_task(p);a2=active(p);assert a2['id']==a['id'] and a2['attemptId']==a['attemptId'] and a2['submissionOrdinal']==0
  r['recoveredImages']=decoded(p);r['recovered']=cap('integration-recovered')
  r['derived']='70';r['derivation']='∠A=40°，等底角F、G=(180−40)/2=70°。BFD与AFG邻补，110°；△BFD剩余两角和70°。原星形图仅表示共线顺序，不标出角度与答案。'
  r['submission']=submit(p,'70');r['feedback']=cap('integration-after');save()
  click('rtmNext');wait_task(p)
  a=active(p);assert a['id']=='AMC8-2000-24' and a['submissionOrdinal']==0 and a['helpLevel']==0
  r={'id':a['id'],'images':decoded(p),'initial':cap('exam-before'),'derived':'80','derivation':'∠A=20°，F、G相等，各80°；BFD与AFG邻补为100°，B+D=180−100=80°。'};x['steps'].append(r);save()
  r['submission']=submit(p,'80');r['feedback']=cap('exam-after')
  x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'d2-afg-bfd-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
