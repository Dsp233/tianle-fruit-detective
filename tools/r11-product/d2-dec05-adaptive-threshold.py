"""FIX2-STATE-07 exact distinct-problem adaptive threshold, no routine correctness replay.
Use isolated normal parent selection of a subset of already-declared topics. Stop once actual threshold and next supply observed."""
from pathlib import Path
import json,hashlib,traceback,re
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'contract':'FIX2-STATE-07','sourceRun':47477823567,'steps':[],'errors':[]}
def save(): (OUT/'d2-dec05-adaptive-threshold.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def state():
 return p.evaluate("""()=>{let s=topicSession(),t=playerTask(),f=COMPETITION_REVIEWED.find(f=>f.id===s?.items?.[s.cursor]?.recipe?.familyId);let profile=competitionAdaptiveProfile(saved.competition.attempts,saved.competition.extensions,s.topicIds,saved.competition.extensionViews,saved.competition.views);return {session:s.id,cursor:s.cursor,total:s.total,declared:s.declaredSkillIds,scope:s.topicIds,profile,task:{id:t.id,topics:f?.topicIds,level:f?.level,recipe:t.competition.recipe,identity:CompetitionIdentity.key(t),loads:CompetitionDesign.familyLoads(f),target:competitionAdaptiveTarget(profile,f),exposure:CompetitionIdentity.exposure(saved.competition,t)},offer:topicChallengeOffer()}}""")
def capture(label,extra=None):
 q=current();z=state();r={'label':label,'task':q,'adaptive':z,'newAttempts':raw(KEY)['competition']['attempts'][n:],'oldExact':old_exact(base,rd),'ui':cap(label)}
 if extra:r.update(extra)
 assert all(r['oldExact'].values())
 x['steps'].append(r);ctx.storage_state(path=str(OUT/(label+'-storage.json')));save();return r
def next_actual():
 q=loc(p,'next')
 if q.count() and q.first.is_enabled():q.first.click();ready(p);return True
 return False
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('final-storage.json'));x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'))
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd=events(RKEY);n=len(base['competition']['attempts']);s0=base['topicPractice']['session']
  assert len(s0['items'])==10 and all(i.get('passed') for i in s0['items'])
  x['originalSessionId']=s0['id'];x['originalDeclared']=s0['declaredSkillIds']
  x['decisionSource']=p.evaluate("()=>({profile:competitionAdaptiveProfile.toString(),target:competitionAdaptiveTarget.toString(),pick:topicPickNext.toString(),offer:topicChallengeOffer.toString()})")
  # Normal user-declared subset; no new knowledge, history or profile injection.
  original_home();select_scope(p,['A01','A02'])
  x['preflight']=p.evaluate("""()=>{let q=SourceCatalog.profile({...saved.topicPractice,topicIds:saved.topicPractice.selectedTopicIds});return {settings:q,families:SourceCatalog.eligible(COMPETITION_REVIEWED,q).map(f=>({id:f.id,topics:f.topicIds,level:f.level,loads:CompetitionDesign.familyLoads(f)}))}}""")
  assert set(x['preflight']['settings']['declaredSkillIds'])<=set(s0['declaredSkillIds'])
  assert any(set(f['topics'])<=set(['A01','A02']) for f in x['preflight']['families'])
  save()
  q=loc(p,'topicStart');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  seen=set();demoted=None;x['status']='BOUNDARY_NOT_YET_OBSERVED'
  for k in range(4):
   r=capture('cold-'+str(k));a=r['adaptive'];t=r['task'];info=a['task'];scope=set(a['scope'])
   assert a['session']!=s0['id'] and set(a['declared'])<=set(s0['declaredSkillIds'])
   assert t['answerState']=='editing' and t['eligibility']['eligible'] and any(set(v['requiredSkills'])<=set(a['declared']) and not v['unverifiedKnowledge'] and v['id'] in t['eligibility']['allowedRouteIds'] for v in t['routes'])
   assert info['identity'] not in seen;seen.add(info['identity'])
   if any(info['exposure'].get(v) for v in ['attempted','hinted','solutionViewed','uncertain']) or info['exposure'].get('relatedMethod',{}).get('recent'):
    x['status']='STOP_EXPOSED_NATIVE_TASK';break
   if not set(info['topics'])<=scope:
    x['status']='STOP_NATIVE_ALTERNATIVE_ROUTE_OUTSIDE_ADAPTIVE_TOPIC_SCOPE';break
   try:
    val,why=solve(t);val=str(val)
    opts=t['options'];wrong=next(o for o in opts if F(norm(o))!=F(val)) if opts else str(F(val)+1)
   except Exception as e:
    x['status']='STOP_NEEDS_EXACT_INDEPENDENT_DERIVATION';x['solverError']=str(e);break
   before=a['profile']['topics'];r['derivedCorrect']=val;r['derivation']=why;r['wrongStimulus']=wrong;save()
   count=len(raw(KEY)['competition']['attempts']);fill_main(wrong);click('check');p.wait_for_timeout(350)
   after=capture('distinct-first-wrong-'+str(k));attempts=raw(KEY)['competition']['attempts'];assert len(attempts)==count+1 and attempts[-1]['firstAttempt'] and not attempts[-1]['correct']
   post=after['adaptive']['profile']['topics']
   changed=[{'topic':j,'before':before[j],'after':post[j]} for j in before if post[j]['band']<before[j]['band'] and post[j]['demotions']>before[j]['demotions']]
   # Repair is only a navigation stimulus, never independent first-answer credit.
   fill_main(val);click('check');p.wait_for_timeout(350);r2=capture('repair-'+str(k));assert len(raw(KEY)['competition']['attempts'])==count+2 and raw(KEY)['competition']['attempts'][-1]['correct']
   if changed:demoted={'onTask':t['id'],'changes':changed,'firstWrong':attempts[-1],'beforeTarget':info['target'],'beforeLevel':info['level'],'beforeLoads':info['loads']};x['demotion']=demoted;save()
   if not next_actual():x['status']='STOP_NO_NATIVE_NEXT';break
   if demoted:
    r3=capture('after-demotion-next-unsolved');q3=r3['adaptive']['task'];x['nextSupply']={'task':q3,'legal':r3['task']['eligibility'],'changedTopicApplies':any(c['topic'] in q3['topics'] for c in changed),'lowerTarget':q3['target']['level']<info['target']['level'],'lowerFamilyLevel':q3['level']<info['level'],'loadBefore':info['loads'],'loadAfter':q3['loads'],'totalBefore':a['total'],'totalAfter':r3['adaptive']['total']}
    x['status']='ACTUAL_DISTINCT_FIRST_PROBLEM_DEMOTION_OBSERVED';break
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  ctx.storage_state(path=str(OUT/'final-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'error-storage.json'));cap('error')
 except:pass
finally:save();srv.shutdown()
