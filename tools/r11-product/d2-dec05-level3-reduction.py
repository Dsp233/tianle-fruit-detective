"""FIX2-STATE-07: exact archived level-3 editing frontier, new controlled wrong actions only; preserve original group."""
from pathlib import Path
import json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'contract':'FIX2-STATE-07','sourceRun':47477823567,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-level3-reduction.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def observe(label):
 t=current()
 z=p.evaluate("""()=>{let s=topicSession(),t=playerTask();let level=r=>COMPETITION_REVIEWED.find(f=>f.id===r?.recipe?.familyId)?.level;return {session:s?.id,cursor:s?.cursor,total:s?.total,planned:s?.items?.map(r=>({taskId:r.taskId,recipe:r.recipe,level:level(r),passed:!!r.passed,skipped:!!r.skipped,autoExcluded:!!r.autoExcluded})),offer:topicChallengeOffer(),scope:t?CompetitionIdentity.exposure(saved.competition,t,'main'):null,controls:[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,text:e.innerText,disabled:e.disabled})),text:document.querySelector('#app')?.innerText}}""")
 row={'label':label,'current':t,'observed':z,'work':full()['work'],'newMain':raw(KEY)['competition']['attempts'][n:],'oldExact':old_exact(base,rd),'screenshot':cap(label)}
 assert all(row['oldExact'].values())
 x['steps'].append(row);ctx.storage_state(path=str(OUT/(label+'-storage.json')));save();return row
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('frontier-1-storage.json'))
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd=events(RKEY);n=len(base['competition']['attempts'])
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  initial=observe('cold-level3');t=initial['current'];z=initial['observed'];assert t['id']=='COMP-748EF452' and t['answerState']=='editing' and z['planned'][z['cursor']]['level']==3
  assert not any(z['scope'].get(k) for k in ['attempted','hinted','solutionViewed','uncertain'])
  val,why=solve(t);assert F(val)==6
  x['independentDerivation']=why
  opts=t['options'];wrong=[o for o in opts if F(norm(o))!=F(val)][:2] if opts else ['7','8']
  assert len(wrong)==2 and wrong[0]!=wrong[1]
  x['controlledWrongStimuli']=wrong
  for i,v in enumerate(wrong):
   fill_main(v);click('check');p.wait_for_timeout(350)
   r=observe('new-wrong-'+str(i+1));assert len(r['newMain'])==i+1 and not r['newMain'][-1]['correct']
  if loc(p,'competitionHint').count() and loc(p,'competitionHint').first.is_enabled():
   click('competitionHint');observe('H1')
   if loc(p,'competitionHintMore').count() and loc(p,'competitionHintMore').first.is_enabled():click('competitionHintMore');observe('H2')
  assert not full()['work']['scopes']['main']['help']['solutionSeen']
  fill_main(val);click('check');p.wait_for_timeout(350);r=observe('repair');assert len(r['newMain'])==3 and r['newMain'][-1]['correct']
  q=loc(p,'next')
  if q.count() and q.first.is_enabled():
   q.first.click();ready(p);r=observe('next-unsolved')
   before=initial['observed'];after=r['observed'];old=before['planned'][after['cursor']];new=after['planned'][after['cursor']]
   x['comparison']={'wrongLevel':3,'preplannedNext':old,'actualNext':new,'actualLowerLevel':new['level']<3,'changedFromPreplanned':old!=new,'beforeTotal':before['total'],'afterTotal':after['total'],'automaticReductionProven':new['level']<3 and old['level']>=3,'scope':'No answer submitted on next task; distinguish planned lower level from actual automatic change.'}
  else:x['comparison']={'status':'NO_NEXT_AFTER_REPAIR'}
  x['identityAfter']=ident2();assert x['identityAfter']==x['identityBefore'];x['status']='OBSERVED_NOT_CONTRACT_SIGNOFF';save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try: x['failure']=cap('failure');ctx.storage_state(path=str(OUT/'failure-storage.json'))
 except:pass
finally:save();srv.shutdown()
