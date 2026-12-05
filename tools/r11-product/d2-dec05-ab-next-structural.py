"""Continuous A/B native fresh family after assisted correction. Verify independent first answer and actual variation eligibility/structure without assuming T2/T3."""
from pathlib import Path
import json,re,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-ab-next-structural.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def exposure(kind):
 return p.evaluate("kind=>CompetitionIdentity.exposure(saved.competition,playerTask(),kind)",kind)
def mark(label):
 f=full()
 row={'label':label,'current':current(),'work':f['work'],'newAttempts':f['attempts'][n:],'newExtensions':f['extensions'][e:],'oldExact':old_exact(base,rd),'ui':cap(label)}
 x['steps'].append(row);save();assert all(row['oldExact'].values());return row
def derive(t):
 prompt=t['prompt'];nums=list(map(int,re.findall(r'\d+',prompt)))
 if CASE=='vara':
  assert '十位数字比个位数字大' in prompt and '交换' in prompt and '比原来小' in prompt and nums==[12,18]
  a=(nums[0]+nums[1]//9)//2;b=nums[0]-a;assert a+b==12 and 9*(a-b)==18
  return 10*a+b,'设十位a、个位b，a+b=12；交换差9(a-b)=18，a-b=2；a=7,b=5，原数75。'
 assert '只加入' in prompt and '两种球一样多' in prompt and nums==[1,3,6]
 a,b,delta=nums;u=delta//(b-a);assert (b-a)*u==delta
 return b*u,'红1份蓝3份，相差2份=6个，每份3个；原蓝3×3=9个。'
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('ab-next-storage.json'))
  cfg={'vara':('1796097632454-4b1cgb',4,'COMP-A09CC160','reverseDigits',49),'varb':('1796097631753-ysrtxr',7,'COMP-996B9B11','ratioEqualize',145)}
  hashes={('vara','chromium'):'e930014fbe1599cdd16669e79812f9bdd88406d8334394ab271e861ddd0419fe',('vara','webkit'):'96944563d3b67d2d9119a09324ccdeb605ddf4c86f5332a9ce32cb6f3ccae01b',('varb','chromium'):'7633e57f8ee67ee8c755190b02a6d836fc702be815c85a19fff8e21ee3ac3193',('varb','webkit'):'181cc70f00bd6f1bd3cc1bbcc38ebaddc98adb764d03148852b1c409e94f9b5d'}
  sid,cur,tid,family,seed=cfg[CASE]
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest();assert x['archiveSHA256']==hashes[(CASE,ENGINE)]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  assert ss['id']==sid and ss['cursor']==cur and ss['items'][cur]['taskId']==tid and not ss['items'][cur]['passed']
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  t=current();assert t['id']==tid and t['cursor']==cur and t['answerState']=='editing' and t['recipe']['familyId']==family and t['recipe']['seed']==seed
  assert t['eligibility']['eligible'] and not t['help']['revealedHintIds'] and not t['help']['solutionSeen']
  x['beforeExposure']=exposure('main');ex=x['beforeExposure'];assert not ex['attempted'] and not ex['hinted'] and not ex['solutionViewed'] and not ex['uncertain'] and not ex['relatedMethod']['everExposed']
  x['priorIntervention']=base['competition']['attempts'][-2:];x['priorVariant']=base['competition']['extensions'][-1];assert x['priorIntervention'][0]['correct']==False and x['priorIntervention'][1]['correct']==True and not x['priorVariant']['independent']
  x['declaredSkills']=ss['declaredSkillIds'];x['admittedRoutes']=t['routes'];assert any(not r['unverifiedKnowledge'] and set(r['requiredSkills'])<=set(x['declaredSkills']) for r in t['routes'])
  val,reason=derive(t);x['independentDerivation']=reason;x['answer']=val;mark('cold-next-before');save()
  fill_main(str(val));click('check');p.wait_for_function("()=>topicCurrent()?.passed===true",timeout=15000);mark('cold-next-after')
  a=raw(KEY)['competition']['attempts'];assert len(a)==n+1 and a[-1]['correct'] and a[-1]['firstAttempt'] and a[-1]['strategyIndependent'] and not a[-1]['hinted']
  x['event']=a[-1];assert len(raw(KEY)['competition']['extensions'])==e
  q=loc(p,'competitionIndependentVariation');x['variantControl']={'count':q.count(),'enabled':bool(q.count() and q.first.is_enabled())}
  x['variantEligibility']=p.evaluate("()=>{let t=playerTask();return {prompt:t.competition.extension?.prompt,kind:t.competition.extension?.kind,signature:competitionVariationSignature(t),eligibility:SourceCatalog.taskEligibility(t,SourceCatalog.profile(topicSession())),extensionExposure:CompetitionIdentity.exposure(saved.competition,t,'extension')}}")
  if x['variantControl']['enabled']:
   q.first.click();ready(p);mark('fresh-variant-open')
  else:mark('fresh-variant-guard')
  x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values());x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  x['declarationExact']=raw(KEY)['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds'];assert x['declarationExact']
  x['status']='FRESH_FAMILY_INDEPENDENT_MAIN_OBSERVED'
  ctx.storage_state(path=str(OUT/'ab-fresh-main-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');ctx.storage_state(path=str(OUT/'ab-fresh-main-error-storage.json'))
 except:pass
finally:save();srv.shutdown()
