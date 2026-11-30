"""Continue actual saved C profile through the normal original-only learner route.
No authored answer/solution fields used; unknown prompt stops with resumable evidence."""
from pathlib import Path
import math as M
from fractions import Fraction as F
exec(Path('tools/r11-product/d-v3-public-natural-only-20261128.py').read_text().split('# Only uncovered public widths')[0].replace('fcef9785308363379b028129871c92700e1f93d4','167981868986a3ee8c63de294565c6055daa9b5e'))
KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1';PUBFORMAL='167981868986a3ee8c63de294565c6055daa9b5e'
CASE=os.environ['D_CASE'];x={'formal':PUBFORMAL,'engine':ENGINE,'case':CASE,'rows':[],'errors':[]}
def idhash(p):
 r=p.request.get(PUB+'index.html?d2pc='+str(__import__('time').time_ns()),timeout=40000);h=hashlib.sha256(r.body()).hexdigest()
 assert r.ok and h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest();return h
def raw(k):
 s=p.evaluate('k=>localStorage.getItem(k)',k);return json.loads(s) if s else {}
def me():return raw(KEY)['rtm1']['eventsById']
def revents():return {e['id']:e for e in raw(RKEY).get('events',[])}
def cs():return raw(KEY).get('competition',{})
def record():
 return p.evaluate("""()=>{let t=playerTask(),s=topicSession(),w=s?.items?.[s.cursor]?.draft?.work?.scopes?.main,c=t?.competition;return {id:t?.id,prompt:t?.prompt,options:t?.options,signature:c?.signature,recipe:c?.recipe,family:c?.family,math:c?.math,topicIds:c?.topicIds,structure:c?.structureKey,sessionId:s?.id,cursor:s?.cursor,help:w?.help,answerState:w?.answerState,visible:document.querySelector('#app')?.innerText,control:[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled})),identity: t?CompetitionIdentity.key(t):null,exposure:t?CompetitionIdentity.exposure(saved.competition,t):null}}""")
def click(a):
 q=loc(p,a);assert q.count() and q.first.is_enabled(),a;q.first.click();ready(p)

# Independent solutions and relations from the four exact visible seed-one prompts.
cases={
 'mean-admission':('integratedWeightedPlan','红蓝两队共30人',324,['红队人数=2*总人数/5','蓝队人数=总人数-红队人数','原总分=蓝队人数*蓝队均分+红队人数*红队均分','新均分=(原总分+新增人数*新增均分)/(总人数+新增人数)','活动人数=总人数+新增人数','材料份数=4*活动人数','整包条件=包数*8>=材料份数','最少整包=(包数-1)*8<材料份数','总费用=18*包数'],'0:否;1:否;2:否;3:否;4:否;5:否;6:是',['R01.01','D02.02','A02.01','A02.04','N01.02','C02.03','A01.04'],'12*60+18*80=2160; 15k>=90 implies k>=6; 36*4=144; 18 packages cost 324; k=5 insufficient'),
 'score-training':('integratedWeightedPlan','只培训红队',52,['红队人数=总人数*2/5','蓝队人数=总人数-红队人数','红队原分=(总人数*全体均分-蓝队人数*蓝队均分)/红队人数','所需增分=总人数*目标均分-总人数*全体均分','个人增分=个人班目标分-红队原分','小组增分=3*(小组班目标分-红队原分)','总费用=个人数*12+小组数*16'],'0:60;1:52;2:56',['R01.01','D02.02','A02.01','A02.04','C02.03','A01.04','N01.02'],'red score 60, deficit90; group counts0,1,2 require personal5,3,2; cost60,52,56; lower personal violates deficit'),
 'length-border':('integratedRatioPlan','沿内部四边铺1米宽边框',375,['长宽和=周长/2','宽=长宽和*2/5','长=长宽和-宽','内长=长-2*边框宽','内宽=宽-2*边框宽','边框面积=长*宽-内长*内宽','砖块数=边框面积/0.25','整包条件=包数*10>=砖块数','最少整包=(包数-1)*10<砖块数','总费用=每包价格*包数'],None,['G01.02','R01.05','R01.01','G01.03','A03.04','N01.02','A02.04'],'L=12,W=8, inner10*6, area36, tiles144, 15 packs; 14 packs insufficient'),
 'perimeter-fence':('integratedRatioPlan','外围留3米门洞',294,['长=宽/2*3','周长=2*(长+宽)','围栏长度=周长-门洞宽','板材长度=板数*2','最少整板=(板数-1)*2<围栏长度','整板条件=板数*2>=围栏长度','板材费用=整包数*70+单块数*15','总费用=板材费用+4*6'],'0:285;1:280;2:275;3:270;4:280',['R01.05','G01.02','A02.01','A02.04','N01.02','C02.03','A01.04'],'L=12, perimeter40, fence37, panels19; costs with0..4 packs285,280,275,270,280; corner24; 18 panels36 insufficient')
}
def model():return p.evaluate("""()=>{let w=competitionState(),s=w.scopes.main;return {id:w.workId,model:s.model,help:s.help,answerState:s.answerState,feedback:s.feedback,attempts:saved.competition?.attempts||[]}}""")
def capture(n):
 return {'state':model(),'text':p.locator('#app').inner_text(),'shot':snap(p,n)}
def relation(t,n):
 q=p.locator('[data-competition-input=relation][data-scope=main]:visible');assert q.count()==1
 q.fill(t);p.locator('[data-action=competitionRelationCheck][data-scope=main]:visible').click();ready(p)
 return {'input':t,'state':model()['model'],'visibleFeedback':p.locator('[data-model-feedback]:visible').all_inner_texts()}
def table(t):
 q=p.locator('[data-competition-input=candidates][data-scope=main]:visible');assert q.count()==1;q.fill(t)
 p.locator('[data-action=competitionCandidatesCheck][data-scope=main]:visible').click();ready(p);return model()['model']
def save():
 (OUT/'d1-integrated-process.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  f,marker,answer,relations,candidates,skills,derive=cases[CASE]
  x['identityBefore']=idhash(p);p.goto(PUB+'qa/?familyId='+f+'&configuration='+CASE+'&seed=1&generatorRevision=5',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
  q=record();assert marker in q['prompt'];x['prompt']=q['prompt'];x['independentDerivation']=derive
  x['initial']=capture('initial');assert not x['initial']['state']['model']['selectedSkillIds']
  click('competitionModelToggle')
  # Test a dependency before its prerequisite, a numeric guess and an unknown symbol, not repeated old wrong-answer paths.
  # Negative assertions already verified in run 46349798539; restore only positive prerequisites for remaining checks.
  for i,t in enumerate(relations):
   x['rows'].append(relation(t,'relation-'+str(i)));save()
  selected=[]
  for code in skills:
   q=p.locator('[data-action=competitionTool][data-code="'+code+'"][data-scope=main]')
   if q.count()!=1:continue
   if not q.is_visible():q.locator('xpath=ancestor::details[1]/summary').click()
   if q.get_attribute('aria-pressed')!='true':q.click();ready(p)
   selected.append(code);x['selected']=selected;save()
  x['selected']=selected
  if candidates:
   x['invalidCandidate']=table('0:是');save()
   x['validCandidate']=table(candidates);save()
  x['proofBefore']=capture('proof-before')
  # One existing known numeric result used only to observe model/process assessment, not new maths correctness credit.
  inp=p.locator('[data-competition-input=final]:visible')
  if not inp.count():inp=p.locator('[data-competition-input=main]:visible')
  assert inp.count()==1;inp.fill(str(answer));click('check')
  x['submitted']=capture('process-result');x['actualAttempt']=model()['attempts'][-1];save()
  # Editing a verified table must invalidate stale process; no further answer submission.
  if candidates:
   x['invalidAfter']=table('0:是');save();x['reverifiedAfter']=table(candidates);save()
  x['preReload']=model();p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
  x['postReload']=capture('reload');x['identityAfter']=idhash(p);ctx.storage_state(path=str(OUT/'d1-integrated-process-storage.json'));ctx.close();b.close()
except Exception as e:
 import traceback
 x['errors'].append(traceback.format_exc())
finally:srv.shutdown();save();print('D1_PROCESS '+json.dumps({'case':CASE,'attempt':x.get('actualAttempt',{}).get('processVerification'),'errors':x['errors']},ensure_ascii=False),flush=True)
