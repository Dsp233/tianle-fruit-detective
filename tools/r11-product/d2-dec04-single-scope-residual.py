"""Exact P-C remaining single-theme availability (four already documented themes excluded).
No fabricated prerequisites or first answers; actual normal parent picker only."""
from pathlib import Path
import os,json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'rows':[],'errors':[]}
def save(): (OUT/'d2-single-scope-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  a=next(Path('/tmp/d-latest').rglob('method-cold-storage.json'));x['archiveSHA256']=hashlib.sha256(a.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},storage_state=json.loads(a.read_text()));p=ctx.new_page();x['identityBefore']=ident2()
  ready_profile(p);base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];assert ss['id']=='1796101263393-h6vhcu'
  topics=ss['topicIds'];todo=[v for v in topics if v not in ['A01','A02','D01','R01']];assert len(todo)==10
  x['priorFrozen']=['A01','A02','D01','R01'];x['originalTopics']=topics
  for t in todo:
   math_home(p);select_scope(p,[t]);z={'topic':t};x['rows'].append(z);save()
   z['settings']=p.evaluate("()=>SourceCatalog.profile({...saved.topicPractice,topicIds:saved.topicPractice.selectedTopicIds})")
   assert z['settings']['topicIds']==[t] and z['settings']['sourceIds']==['original']
   z['availability']=p.evaluate("()=>{let q=SourceCatalog.profile({...saved.topicPractice,topicIds:saved.topicPractice.selectedTopicIds});return {eligible:SourceCatalog.eligible(COMPETITION_REVIEWED,q).map(f=>({id:f.id,topicIds:f.topicIds,level:f.level})),explanation:SourceCatalog.explain(COMPETITION_REVIEWED,q)}}")
   q=loc(p,'topicStart');z['startControls']=[{'text':v.inner_text(),'disabled':v.is_disabled()} for v in q.all()]
   z['startDisabled']=not any(not v['disabled'] for v in z['startControls']);z['screen']=cap('single-'+t);
   z['nativeGuardEvidence']=z['startDisabled'] and z['availability']['explanation'].get('message','') in z['screen']['text'];z['oldExact']=old_exact(base,rd);assert all(z['oldExact'].values());save()
   # Any eligible theme is retained as exact next test input; do not risk consuming
   # first responses without the original ten-question trajectory.
   if not z['startDisabled']:z['nextNeeded']='Actual ten consecutive supplied problem identities and legal skill tags.'
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];ctx.storage_state(path=str(OUT/'single-scope-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
