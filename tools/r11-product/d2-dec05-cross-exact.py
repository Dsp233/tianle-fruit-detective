"""Original cross-profile isolated QA pairing. Copy ONLY exact frozen reading channel bytes into completed math archive; no merge of math histories, no skill changes. Native reading and new normal math supply, targeted wrong/repair, graph and independent condition tests. No routine score replay."""
from pathlib import Path
import json,hashlib,traceback,re
from fractions import Fraction as F
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'case':CASE,'engine':ENGINE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-cross-exact.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def checkpoint(label):
 ctx.storage_state(path=str(OUT/(label+'-storage.json')));ctx.storage_state(path=str(OUT/'cross-exact-latest-storage.json'));save()
def controls2():
 return p.locator('#app [data-action]:visible').evaluate_all("es=>es.map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled}))")
def reading_q():
 return p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c?.question?.id||null,material:c?.material?.id||null,text:c?.material?.text||null,prompt:c?.question?.prompt||null,options:c?.question?.options||[]}}")
def mark(label,**kw):
 z={'label':label,'visible':p.locator('#app').inner_text(),'ui':cap(label),'controls':controls2(),'oldExact':old_exact(base,rd),**kw};x['steps'].append(z);save();assert all(z['oldExact'].values());return z
def click_choice(v):
 q=[q for q in p.locator('#app [data-action]:visible').all() if norm(rdclean(q))==norm(v) and q.get_attribute('data-action')!='rdChar' and q.is_enabled()]
 assert len(q)==1,(v,len(q));q[0].click();rdready(p)
def record_read():
 reading_home(p);rdclick('rdPlan');day={'x02':6,'x05':9,'x07':10}[CASE]
 q=p.locator('[data-action=rdStart][data-day="'+str(day)+'"]:visible')
 x['plan']=mark('reading-plan',day=day)
 if q.count()!=1 or q.first.is_disabled():
  x['readingStop']='TARGET_DAY_NOT_AVAILABLE';save();return False
 q.first.click();rdready(p);checkpoint('reading-start')
 x['readingPanels']=[]
 for i in range(10):
  z=mark('reading-panel-'+str(i));x['readingPanels'].append(z['visible'])
  if not loc(p,'rdPanelNext').count() or loc(p,'rdPanelNext').first.is_disabled():break
  rdclick('rdPanelNext')
 if loc(p,'rdReadDone').count() and loc(p,'rdReadDone').first.is_enabled():rdclick('rdReadDone')
 known={
  'R2-S06-1':('A 袋和 B 袋','第一趟要观察簿B，A+B=2+3=5≤6；B+C=7超限，A+C缺观察簿。'),
  'R2-S06-2':('两袋总重 7 千克，超过 6 千克。','B3+C4=7>6。'),
  'R2-S09-1':('甲和乙','甲乙都观察20分钟，丙10分钟。'),
  'R2-S09-2':('甲比乙看到的多，但云量是不是原因还要继续观察。','两次时长相同但记录不足以证明因果。'),
  'R2-S10-1':('只运 B 袋','B4必须第一趟；A2或C3会使总重超过5。'),
  'R2-S10-2':('符合，总重正好 5 千克。','第二趟A2+C3=5，等于上限。')
 }
 x['newReadingAttempts']=[]
 for i in range(2):
  c=reading_q();mark('read-question-'+str(i),question=c)
  if c['id'] not in known or any(v.get('type')=='attempt' and v.get('questionId')==c['id'] for v in rd.values()):
   x['readingStop']='UNEXPECTED_OR_EXPOSED_QUESTION';return False
  val,why=known[c['id']];assert val in c['options']
  click_choice(val);rdclick('rdSubmit');a=[v for k,v in events(RKEY).items() if k not in rd and v.get('type')=='attempt' and v.get('questionId')==c['id']]
  assert len(a)==1 and a[0].get('correct');x['newReadingAttempts'].append({'event':a[0],'derivation':why});mark('reading-response-'+str(i),question=c,event=a[0],derivation=why);checkpoint('reading-response-'+str(i))
  if i==0:
   q=loc(p,'rdNext')
   if not(q.count() and q.first.is_enabled()):break
   rdclick('rdNext')
 return len(x['newReadingAttempts'])>0
def exposure():return p.evaluate("()=>CompetitionIdentity.exposure(saved.competition,playerTask(),'main')")
def relation(t):
 prompt=t['prompt'];ns=[F(v) for v in re.findall(r'\d+(?:\.\d+)?(?:/\d+)?',prompt)]
 if '长方形围栏的宽与长之比' in prompt:
  a,b,w=ns;return [('宽份数',a),('长份数',b),('宽（米）',w)], [('一份（米）',w/a),('长（米）',w*b/a)],2*(w+w*b/a),[('误把半周长当周长',w+w*b/a)],'宽÷宽份数=每份；长=每份×长份数；周长=2×(长+宽)'
 if '红积木与蓝积木之比' in prompt and '总共有' in prompt:
  a,b,total=ns;return [('红份数',a),('蓝份数',b),('总数',total)],[('总份数',a+b),('一份',total/(a+b))],total*a/(a+b),[('错把两组等量均分',total/2)],'总量÷总份数，再乘红份数'
 if '甲、乙两队人数之比' in prompt and '所有队员的平均分为' in prompt:
  a,b,y,mean=ns;return [('甲人数份数',a),('乙人数份数',b),('乙每人分',y),('总平均',mean)],[('总份数',a+b),('总分',mean*(a+b)),('乙分总量',b*y)],((a+b)*mean-b*y)/a,[('把人数不同的队当成等人数',2*mean-y)],'平均分×人数总份数，减乙总分，再除甲份数'
 if '人数比为' in prompt and '每人得' in prompt and '平均分' in prompt:
  a,b,c,d=ns;return [('甲份数',a),('乙份数',b),('甲每人分',c),('乙每人分',d)],[('总分',a*c+b*d),('总份数',a+b)],(a*c+b*d)/(a+b),[('误用两个分数的算术平均',(c+d)/2)],'按人数份数加权，不是两个组均分'
 if '人买票' in prompt and '成人票' in prompt and '儿童票' in prompt:
  a,b,c,d=ns;return [('总人数',a),('成人票价',b),('儿童票价',c),('总价',d)],[('全儿童总价',a*c),('成人每票差',b-c),('总差额',d-a*c)],(d-a*c)/(b-c),[('误按两类人数均分',a/2)],'全按儿童票，差额÷单票差=成人数'
 if '盒中红球与蓝球' in prompt and '只加入' in prompt:
  a,b,d=ns;return [('红份数',a),('蓝份数',b),('增加红球',d)],[('差份数',b-a),('一份',d/(b-a))],b*d/(b-a),[('误把增加量当蓝球总数',d)],'差份数对应增加量，一份×蓝份数'
 return None
def add_nodes(t,known,derived):
 click('learnerSketchOpen');box=p.locator('[data-sketch-scope=main]:visible').first
 for label,value in known:
  box.locator('[data-learner-sketch-input=labelInput]').fill(label);box.locator('[data-learner-sketch-input=valueInput]').fill(str(value));box.locator('[data-action=learnerSketchAdd]').click();ready(p)
 s=full()['work']['scopes']['main']['sketch'];ids=[v['id'] for v in s['nodes']];assert len(ids)==len(known)
 for first,second in zip(ids,ids[1:]):
  box.locator('button[data-action=learnerSketchSelect][data-code="'+first+'"]').click();ready(p)
  box.locator('[data-action=learnerSketchLink]').click();ready(p)
  box.locator('button[data-action=learnerSketchSelect][data-code="'+second+'"]').click();ready(p)
 s=full()['work']['scopes']['main']['sketch'];assert len(s['edges'])>=len(known)-1
 return s
def start_native():
 p.locator('header [data-action=home]:visible').first.click();ready(p);math_home(p)
 q=loc(p,'topicStart')
 if not(q.count() and q.first.is_enabled()):
  q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p);q=loc(p,'topicStart')
 assert q.count() and q.first.is_enabled();q.first.click();ready(p)
def navigate_skip():
 q=loc(p,'topicSkip')
 if not(q.count() and q.first.is_enabled()):return False
 def confirm(d):
  x.setdefault('dialogs',[]).append(d.message)
  if d.type=='confirm' and ('草稿' in d.message or '跳过' in d.message):d.accept()
  else:d.dismiss()
 p.on('dialog',confirm);before=full()['id'];q.first.click();ready(p);p.remove_listener('dialog',confirm);return full()['id']!=before
def math_test():
 start_native();ss=base['topicPractice']['session'];x['candidateSearch']=[]
 for i in range(10):
  if p.evaluate("()=>view==='topicSummary'"):break
  t=current();ex=exposure();rel=relation(t)
  r={'task':t,'exposure':ex,'legal':t['eligibility']};x['candidateSearch'].append(r);checkpoint('math-candidate-'+str(i))
  assert t['eligibility']['eligible'] and t['eligibility']['profile']['declaredSkillIds']==ss['declaredSkillIds']
  assert any(not a['unverifiedKnowledge'] and set(a['requiredSkills'])<=set(ss['declaredSkillIds']) for a in t['routes'])
  if rel and t['answerState']=='editing' and not ex['attempted'] and not ex['hinted'] and not ex['solutionViewed'] and not ex['uncertain']:
   known,derived,ans,wrongs,why=rel;opts=[F(norm(z)) for z in t['options']]
   wrong=next(((label,v) for label,v in wrongs if v!=ans and (not opts or v in opts) and (CASE!='x05' or '均分' in label or '等人数' in label or '算术平均' in label)),None)
   if wrong and (not opts or ans in opts):
    x['target']={'task':t,'known':[(a,str(b)) for a,b in known],'derived':[(a,str(b)) for a,b in derived],'answer':str(ans),'wrong':[wrong[0],str(wrong[1])],'derivation':why}
    mark('math-before',task=t,exposure=ex);checkpoint('math-before')
    if CASE=='x02':
     x['sketch']=add_nodes(t,known,derived);mark('math-preanswer-sketch',sketch=x['sketch']);checkpoint('math-preanswer-sketch')
    count=len(raw(KEY)['competition']['attempts']);fill_main(str(wrong[1]));click('check');p.wait_for_timeout(350)
    a=raw(KEY)['competition']['attempts'];assert len(a)==count+1 and not a[-1]['correct'];x['wrongEvent']=a[-1];mark('math-wrong',event=a[-1]);checkpoint('math-wrong')
    if CASE=='x05':
     x['mathStop']='EQUAL_SHARE_FEEDBACK_OBSERVED';return
    if loc(p,'competitionHint').count() and loc(p,'competitionHint').first.is_enabled():click('competitionHint');mark('math-H1');checkpoint('math-H1')
    if loc(p,'competitionHintMore').count() and loc(p,'competitionHintMore').first.is_enabled():click('competitionHintMore');mark('math-H2');checkpoint('math-H2')
    assert not full()['work']['scopes']['main']['help']['solutionSeen'];count=len(raw(KEY)['competition']['attempts']);fill_main(str(ans));click('check');p.wait_for_timeout(350);a=raw(KEY)['competition']['attempts'];assert len(a)==count+1 and a[-1]['correct'] and not a[-1]['firstAttempt'];x['repairEvent']=a[-1];mark('math-repair',event=a[-1]);checkpoint('math-repair')
    q=loc(p,'competitionIndependentVariation')
    if q.count() and q.first.is_enabled():
     q.first.click();ready(p);x['variationPrompt']=p.evaluate("()=>playerTask().competition.extension.prompt");mark('math-new-condition',prompt=x['variationPrompt']);checkpoint('math-new-condition')
    x['mathStop']='RELATION_REPAIR_OBSERVED';return
  # Do not submit filler tasks. Skip only if the native slot is completely untouched.
  w=full()['work']['scopes']['main'];assert not w['attemptIds'] and not w['input'].get('raw') and not w['input'].get('selectedOptionId') and not w['help']['revealedHintIds'] and not w['help']['solutionSeen']
  if not navigate_skip():break
 x['mathStop']='NO_ADMITTED_TARGET_WITH_AVAILABLE_WRONG_OPTION';save()
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  ma=next(Path('/tmp/d-math').rglob('ab-continuation-latest-storage.json'));ra=next(Path('/tmp/d-reading').rglob('*storage.json'))
  # X05 archives contain many checkpoints; pick only the final explicit latest filename.
  if CASE=='x05':ra=next(Path('/tmp/d-reading').rglob('pc-rc-t3-latest-storage.json'))
  hashes={('x02','chromium'):'d4fdbadb56240423eca93ba3f0d6d7052bc7cacef7421a568f5ab3160c92c5c7',('x02','webkit'):'b97b1a01913bf7d63f5d39fb65fef34b42fa49291f9a29207b261b78b877e239',('x05','chromium'):'1da91c6f83a7f66a83aaf0f21e6f9b7b6a278c31788047e7823d25dbd5fe0315',('x05','webkit'):'22f3c6bb324cb58d9b66837d964768e2e2acc5afd01fa6cc0a72c6cd63bcbbb9',('x07','chromium'):'d4fdbadb56240423eca93ba3f0d6d7052bc7cacef7421a568f5ab3160c92c5c7',('x07','webkit'):'b97b1a01913bf7d63f5d39fb65fef34b42fa49291f9a29207b261b78b877e239'}
  rh={'x02':'50bb588f35398d8272d9cd953b2e8f2be3fc161e73febafe27941d35342c64c0','x05':'bd05ce5eef756f9098c478b0c976db38ced70efe8796198478de440d7aa5cc37','x07':'eb194f0941665387e4981f7c11e5ec3391e95ab74f28028e8ae0c1d4cbacea88'}
  x['sources']={'mathSHA256':hashlib.sha256(ma.read_bytes()).hexdigest(),'readingSHA256':hashlib.sha256(ra.read_bytes()).hexdigest(),'fixture':'Exact original math and reading channel archives separately frozen; replace only RKEY in isolated QA storage, not a historical merge.'};assert x['sources']['mathSHA256']==hashes[(CASE,ENGINE)] and x['sources']['readingSHA256']==rh[CASE]
  st=json.loads(ma.read_text());rs=json.loads(ra.read_text());origin=next(v for v in st['origins'] if v['origin']=='https://dsp233.github.io');rv=next(v for o in rs['origins'] if o['origin']==origin['origin'] for v in o['localStorage'] if v['name']==RKEY);origin['localStorage']=[rv if v['name']==RKEY else v for v in origin['localStorage']];(OUT/'cross-frozen-input-storage.json').write_text(json.dumps(st,ensure_ascii=False))
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=st,record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd=events(RKEY);x['oldMathSession']=base['topicPractice']['session'];x['oldReadingSession']=raw(RKEY)['session'];assert len(x['oldMathSession']['declaredSkillIds'])==(42 if CASE=='x05' else 54)
  assert x['oldReadingSession']['id']=={'x02':'mx455d3b-ocryarg5-session-1','x05':'mx0gujw0-w2cgv0wm-session-6','x07':'mx0gv4se-e7g6vukw-session-6'}[CASE]
  if record_read():math_test()
  else:x['mathStop']='READING_GATE'
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values());x['newMathEvents']=raw(KEY)['competition']['attempts'][len(base['competition']['attempts']):];x['status']='OBSERVED_OR_SAFE_STOP';checkpoint('final');ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');checkpoint('error')
 except:pass
finally:save();srv.shutdown()
