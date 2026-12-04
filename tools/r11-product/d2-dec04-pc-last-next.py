"""Resume actual P-C main branch after signed double-cold assertion, observe only next unseen task and native decision.
No replay, prerequisite injection, forced generator, fabricated T3, or ordinary answer credit."""
from pathlib import Path
import os,json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'errors':[],'steps':[]}
def save(): (OUT/'d2-pc-last-next.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def inspect():
    t=current()
    t['selection']=p.evaluate("""()=>{let s=topicSession(),t=playerTask(),c=t?.competition,i=s?.items?.[s.cursor];return {selectionStatus:s?.selectionStatus,declaredSkillIds:s?.declaredSkillIds,topicIds:s?.topicIds,exhausted:s?.exhausted,total:s?.total,items:s?.items?.map(v=>({id:v.taskId,passed:v.passed,recipe:v.recipe,signature:v.signature,selection:v.selection,keys:Object.keys(v)})),itemKeys:Object.keys(i||{}),competitionKeys:Object.keys(c||{}),level:c?.level,difficulty:c?.difficulty,extensionKind:c?.extension?.kind,extensionKey:c?.extension?.key,exposure:t?CompetitionIdentity.exposure(saved.competition,t,'main'):null,variantExposure:t?CompetitionIdentity.exposure(saved.competition,t,'extension'):null}}""")
    return t
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('double-cold-storage.json'))
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();save()
  ready_profile(p);base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session']
  assert ss['id']=='1796101263393-h6vhcu' and ss['cursor']==8 and ss['items'][8]['taskId']=='COMP-8262DBA3' and ss['items'][8]['passed']
  x['beforeAttemptCount']=len(base['competition']['attempts']);x['beforeExtensionCount']=len(base['competition']['extensions'])
  x['existingTaskIds']=[v.get('taskId') for v in ss['items']]
  math_home(p);q=loc(p,'topicResume')
  if q.count() and q.first.is_enabled():
   q.first.click();ready(p)
  else:raise AssertionError(('normal resume unavailable',controls(p)))
  x['resumed']=inspect()
  # The existing normal resume action can automatically advance an already-passed slot.
  # In that case do not issue a second next action or resubmit any answer.
  if x['resumed']['id']=='COMP-8262DBA3':
   x['resumeBehavior']='same-passed-slot';q=loc(p,'next');x['nextControl']={'count':q.count(),'enabled':q.count()>0 and q.first.is_enabled()}
   assert x['nextControl']['enabled'];q.first.click();ready(p);p.wait_for_timeout(350)
  else:
   x['resumeBehavior']='auto-advance-passed-slot'
   assert x['resumed']['cursor']==9 and x['resumed']['id'] not in x['existingTaskIds'],x['resumed']
  x['after']=inspect();x['afterUI']=cap('pc-next-actual');x['afterAX']=p.locator('#app').aria_snapshot();save()
  assert x['after']['cursor']==9 and x['after']['answerState']=='editing'
  x['relatedPriorRecipes']=[v['recipe'] for v in ss['items'] if v.get('recipe',{}).get('familyId')==x['after']['recipe'].get('familyId')]
  x['sameFamilyEarlier']=bool(x['relatedPriorRecipes'])
  x['priorExactSignature']=any(v.get('signature')==x['after']['signature'] for v in ss['items'])
  x['scope']='Normal native resume and new task identity; no new submission, no T2/T3 classification based on seed change.'
  new=raw(KEY);x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  x['noSubmission']=new['competition']['attempts']==base['competition']['attempts'] and new['competition']['extensions']==base['competition']['extensions'];assert x['noSubmission']
  x['sameDeclaration']=new['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds'];assert x['sameDeclaration']
  x['freshID']=x['after']['id'] not in set(x['existingTaskIds']) if x['after']['id'] else False
  x['status']='NEW_EDITING_TASK_OBSERVED' if x['freshID'] and x['after']['answerState']=='editing' else 'NO_NEW_EDITING_TASK'
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];save()
  ctx.storage_state(path=str(OUT/'pc-last-next-storage.json'));ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error')
 except:pass
finally:save();srv.shutdown()
