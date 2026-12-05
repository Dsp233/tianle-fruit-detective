"""FIX2-STATE-06: cold isolated software QA, hint-only repair, preserve an unsubmitted structurally changed variant for real elapsed-time recheck.
Not a replay of M10 seed934019 or earlier topology variant; no clock mutation, no ordinary independent credit."""
from pathlib import Path
import json,hashlib,re,traceback,time
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
SEED=934027
x={'formal':FORMAL,'engine':ENGINE,'contract':'D1:FIX2-STATE-06','fixture':{'familyId':'paintedCube','seed':SEED,'generatorRevision':3},'steps':[],'errors':[],'status':'NOT_STARTED'}
def save(): (OUT/'d2-dec05-state06-delayed-preparation.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def inspect():
 return p.evaluate("""()=>{let t=playerTask(),w=competitionState(),s=topicSession(),e=t.competition.extension;return {taskId:t.id,recipe:t.competition.recipe,signature:t.competition.signature,qa:AMC8_QA.current(),mainPrompt:t.prompt,variantPrompt:e?.prompt,variantSignature:e?competitionVariationSignature(t):null,scope:w.activeScopeId,variantScope:CompetitionWork.variationId(t),work:w,declared:s.declaredSkillIds,eligibility:SourceCatalog.taskEligibility(t,SourceCatalog.profile(s)),history:{attempts:saved.competition.attempts,extensions:saved.competition.extensions},exposure:{main:CompetitionIdentity.exposure(saved.competition,t,'main'),extension:CompetitionIdentity.exposure(saved.competition,t,'extension')},now:Date.now()}}""")
def cold(e):
 return not any(e.get(k) for k in ('attempted','hinted','solutionViewed','uncertain')) and not e.get('relatedMethod',{}).get('everExposed')
def mark(label):
 a=inspect();row={'label':label,'state':a,'visible':p.locator('#app').inner_text(),'ax':p.locator('#app').aria_snapshot(),'screen':cap(label)};x['steps'].append(row)
 ctx.storage_state(path=str(OUT/(label+'-storage.json')));save();return a
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('cold-main-storage.json'))
  x['sourceRun']=47515006272;x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  assert x['archiveSHA256']=={'chromium':'3124cb632502add9bdbde8b7a6fbe194859925a202dfe873438e78ec50fba322','webkit':'ffd7940d081c339a1c670abe330d3f162d96a385eeae2ed983d8531e46cc9c2c'}[ENGINE]
  ctx=b.new_context(storage_state=json.loads(archive.read_text()),viewport={'width':1024,'height':768},has_touch=True,record_video_dir=str(OUT/'video'))
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2()
  p.goto(PUB+f'qa/?familyId=paintedCube&seed={SEED}&generatorRevision=3',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)&&!!AMC8_QA.current()',timeout=60000);ready(p)
  a=mark('cold-main');assert a['qa']['familyId']=='paintedCube' and a['qa']['seed']==SEED and a['qa']['generatorRevision']==3
  assert a['eligibility']['eligible'] and not a['history']['attempts'] and not a['history']['extensions'] and cold(a['exposure']['main']) and cold(a['exposure']['extension'])
  main=a['mainPrompt'];variant=a['variantPrompt']
  assert '正方体' in main and '涂色' in main and any(t in main for t in ('两个面涂色','两个面被涂色','2个面涂色','恰好两面')),main
  assert '顶面和底面' in variant and '恰好一个面' in variant,variant
  m=re.search(r'(?:每条棱|每棱|每边|每条边|每个方向|每个面每边)[^\d]{0,16}(\d+)',main)
  nums=list(map(int,re.findall(r'\d+',main)));assert m or len(nums)==1 or (len(nums)==2 and nums[1]==2),main
  n=int(m.group(1)) if m else nums[0];assert n>=3
  correct=12*(n-2);options=[v.strip() for v in current()['options']]
  x['frozenMainDerivation']={'n':n,'correct':correct,'reason':'12条棱，每棱去两角；角块三面涂色，不计入。','variantReasoningChange':'原棱中间去角计数，变式只涂互不相邻顶底两个完整面；不同空间计数关系。','variantSignature':a['variantSignature']}
  candidates=[(12*n,'未去掉每棱两角'),(correct+8,'把角块计入'),(6*(n-2)**2,'误用一面涂色的面内部计数'),(correct-1,'合法控制性少计1，不推断唯一误区'),(correct+1,'合法控制性多计1，不推断唯一误区')]
  wrong=next(((v,why) for v,why in candidates if str(v) in options and v!=correct),None)
  if wrong is None:
   wrong=next(((int(v),'合法控制性错误选项，非唯一误区推断') for v in options if v.isdigit() and int(v)!=correct),None)
  if wrong is None and not options:wrong=(correct+1,'合法自由输入控制性错误')
  assert wrong and (not options or str(correct) in options),options
  x['wrongStimulus']={'value':wrong[0],'reason':wrong[1]};save()
  fill_main(str(wrong[0]));click('check');p.wait_for_timeout(350);a=mark('wrong-first')
  assert len(a['history']['attempts'])==1 and a['history']['attempts'][0]['firstAttempt'] and not a['history']['attempts'][0]['correct'] and not a['history']['extensions']
  click('competitionHint');a=mark('hint-h1')
  q=loc(p,'competitionHintMore')
  if q.count() and q.first.is_enabled():
   q.first.click();ready(p);a=mark('hint-h2')
  assert a['work']['scopes']['main']['help']['revealedHintIds'] and not a['work']['scopes']['main']['help']['solutionSeen']
  fill_main(str(correct));click('check');p.wait_for_timeout(350);a=mark('repaired-main')
  assert len(a['history']['attempts'])==2 and a['history']['attempts'][-1]['correct'] and not a['history']['attempts'][-1]['firstAttempt'] and not a['history']['extensions']
  e=a['exposure']['extension'];assert e['relatedMethod']['recent'] and e['relatedMethod']['lastAt'] and not e['relatedMainSolutionViewed'] and not e['attempted'] and not e['hinted'] and not e['solutionViewed'] and not e['uncertain']
  q=loc(p,'competitionIndependentVariation');assert q.count() and q.first.is_enabled(),controls(p);q.first.click();ready(p)
  p.wait_for_function("()=>Boolean(document.querySelector('[data-competition-input=extension]'))",timeout=15000)
  a=mark('unsubmitted-variant');e=a['exposure']['extension'];w=a['work']['scopes'][a['variantScope']]
  assert a['scope']==a['variantScope'] and w['answerState']=='editing' and not w['attemptIds'] and not w['help']['revealedHintIds'] and not w['help']['solutionSeen']
  assert e['relatedMethod']['recent'] and not e['attempted'] and not e['hinted'] and not e['solutionViewed'] and not e['relatedMainSolutionViewed'] and not a['history']['extensions']
  x['checkpoint']={'taskId':a['taskId'],'recipe':a['recipe'],'variantSignature':a['variantSignature'],'variantScope':a['variantScope'],'lastExposureAt':e['relatedMethod']['lastAt'],'windowMs':e['relatedMethod']['windowMs'],'earliestRealUTCms':e['relatedMethod']['lastAt']+e['relatedMethod']['windowMs'],'observedBrowserUTCms':a['now'],'historyAttempts':2,'extensions':0,'noClockMutation':True,'member':'final-storage.json'}
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  ctx.storage_state(path=str(OUT/'final-storage.json'));x['status']='READY_REAL_24H_UNSUBMITTED_VARIANT';save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');ctx.storage_state(path=str(OUT/'error-storage.json'))
 except:pass
finally:save();srv.shutdown()
