"""Resume actual A02 first-wrong threshold. Native skip irrelevant eligible families; no routine correct replay."""
from pathlib import Path
import json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d2-dec05-adaptive-threshold.py').read_text()
exec(s[:s.index('\ntry:\n with sync_playwright()')])
x={'formal':FORMAL,'engine':ENGINE,'contract':'FIX2-STATE-07','sourceRun':47487601244,'steps':[],'errors':[],'dialogs':[]}
def save(): (OUT/'d2-dec05-adaptive-threshold-resume.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def skip_actual(label):
 q=loc(p,'topicSkip');assert q.count() and q.first.is_enabled()
 old=current()['id'];m=len(raw(KEY)['competition']['attempts'])
 def handle(d):
  x['dialogs'].append({'type':d.type,'message':d.message})
  if d.type=='confirm' and ('跳过' in d.message or '草稿' in d.message):d.accept()
  else:d.dismiss()
 p.on('dialog',handle)
 try:q.first.click();ready(p)
 finally:p.remove_listener('dialog',handle)
 assert len(raw(KEY)['competition']['attempts'])==m
 if p.evaluate("()=>view==='topicSummary'"):
  x['summary']=p.locator('#app').inner_text();save();return False
 assert current()['id']!=old
 return True
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  a=next(Path('/tmp/d-latest').rglob('final-storage.json'));x['archiveSHA256']=hashlib.sha256(a.read_bytes()).hexdigest();assert x['archiveSHA256']=={'chromium':'417d8dcafdbc055f665fc0cf48e4f37dfbac2cb153a717897f35cf2f23b8b2cd','webkit':'96e1d16150dc6eb00144d4e4d464663ad34c48941d700aaf955021da0687f5b5'}[ENGINE]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(a.read_text()),record_video_dir=str(OUT/'video'));p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd=events(RKEY);n=len(base['competition']['attempts']);s0=base['topicPractice']['session']
  assert s0['cursor']==1 and s0['items'][0]['taskId']=='COMP-46E6A256' and s0['items'][0]['passed'] and s0['items'][1]['taskId']=='COMP-D7B949C1'
  prior=[v for v in base['competition']['attempts'] if v.get('taskId')=='COMP-46E6A256' and v.get('firstAttempt')];assert len(prior)==1 and not prior[0]['correct']
  x['priorWrong']=prior[0];x['originalSession']=s0['id'];x['declared']=s0['declaredSkillIds']
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p);assert current()['id']=='COMP-D7B949C1'
  x['decisionSource']=p.evaluate("()=>({profile:competitionAdaptiveProfile.toString(),target:competitionAdaptiveTarget.toString(),pick:topicPickNext.toString(),offer:topicChallengeOffer.toString()})")
  x['status']='NO_SECOND_DISTINCT_TARGET_WITHIN_REMAINING_GROUP';demoted=False
  for k in range(9):
   r=capture('native-frontier-'+str(k));a0=r['adaptive'];t=r['task'];info=a0['task']
   assert a0['session']==s0['id'] and a0['declared']==s0['declaredSkillIds']
   assert t['answerState']=='editing' and t['eligibility']['eligible'] and any(set(v['requiredSkills'])<=set(a0['declared']) and not v['unverifiedKnowledge'] and v['id'] in t['eligibility']['allowedRouteIds'] for v in t['routes'])
   if 'A02' not in info['topics'] or not set(info['topics'])<=set(a0['scope']):
    r['disposition']='NON_TARGET_NATIVE_SKIP_NO_ANSWER';save()
    if not skip_actual('skip-'+str(k)):break
    continue
   if demoted:
    x['postDemotionSupply']={'task':info,'legal':t['eligibility'],'before':x['demotion']['beforeTask'],'lowerFamilyLevel':info['level']<x['demotion']['beforeTask']['level'],'lowerTarget':info['target']['level']<x['demotion']['beforeTask']['target']['level'],'total':a0['total']};x['status']='ACTUAL_DEMOTION_AND_NEXT_TARGET_TOPIC_SUPPLY';save();break
   if any(info['exposure'].get(v) for v in ['attempted','hinted','solutionViewed','uncertain']):
    x['status']='TARGET_NOT_FRESH_STOP';save();break
   assert t['id']!='COMP-46E6A256' and a0['profile']['topics']['A02']['band']==3
   val,why=solve(t);val=str(val);opts=t['options'];wrong=next(o for o in opts if F(norm(o))!=F(val)) if opts else str(F(val)+1)
   if opts:assert any(F(norm(o))==F(val) for o in opts)
   r['derivedCorrect']=val;r['derivation']=why;r['wrongStimulus']=wrong;save()
   count=len(raw(KEY)['competition']['attempts']);fill_main(wrong);click('check');p.wait_for_timeout(350);after=capture('second-distinct-A02-wrong');attempts=raw(KEY)['competition']['attempts'];assert len(attempts)==count+1 and attempts[-1]['firstAttempt'] and not attempts[-1]['correct']
   before=a0['profile']['topics']['A02'];post=after['adaptive']['profile']['topics']['A02']
   x['demotion']={'beforeTask':info,'before':before,'after':post,'newWrong':attempts[-1],'priorWrong':prior[0]};save()
   demoted=post['band']<before['band'] and post['demotions']>before['demotions']
   if not demoted:x['status']='SECOND_DISTINCT_WRONG_NO_DEMOTION';save();break
   x['status']='ACTUAL_DEMOTION_OBSERVED_NEXT_TARGET_PENDING'
   fill_main(val);click('check');p.wait_for_timeout(350);r2=capture('repair-second-A02');assert len(raw(KEY)['competition']['attempts'])==count+2 and raw(KEY)['competition']['attempts'][-1]['correct']
   if not next_actual():break
   if p.evaluate("()=>view==='topicSummary'"):break
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  ctx.storage_state(path=str(OUT/'final-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'error-storage.json'));cap('error')
 except:pass
finally:save();srv.shutdown()
