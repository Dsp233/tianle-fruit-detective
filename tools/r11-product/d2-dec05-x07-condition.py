"""Original cross-profile isolated QA pairing. Copy ONLY exact frozen reading channel bytes into completed math archive; no merge of math histories, no skill changes. Native reading and new normal math supply, targeted wrong/repair, graph and independent condition tests. No routine score replay."""
from pathlib import Path
import json,hashlib,traceback,re
from fractions import Fraction as F
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'case':CASE,'engine':ENGINE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-x07-condition.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def checkpoint(label):
 ctx.storage_state(path=str(OUT/(label+'-storage.json')));ctx.storage_state(path=str(OUT/'x07-condition-latest-storage.json'));save()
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
def empty_confirm(d):
 x.setdefault('dialogs',[]).append(d.message)
 if d.type=='confirm' and '本题有未提交或尚未确认保存的内容' in d.message:d.accept()
 else:d.dismiss()
def reach_repair():
 math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 t=current();x.setdefault('mathResume',[]).append(t);checkpoint('native-resume')
 if t['id']!='COMP-D98A3F86':
  assert t['cursor']==9 and t['answerState']=='editing'
  w=full()['work']['scopes']['main'];assert not w['attemptIds'] and not w['input'].get('raw') and not w['input'].get('selectedOptionId') and not w['help']['revealedHintIds'] and not w['help']['solutionSeen']
  x['untouchedNext']=t;checkpoint('untouched-next')
  p.on('dialog',empty_confirm);q=loc(p,'topicPrevious');assert q.count() and q.first.is_enabled();q.first.click();ready(p);p.remove_listener('dialog',empty_confirm)
 assert current()['id']=='COMP-D98A3F86' and current()['answerState']=='correct'
 return full()
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('cross-exact-latest-storage.json'))
  hashes={'chromium':'10eb7e317871cd6f904fcab7ea3bd12f82ea729bb4ad5d80789ddca0c5657561','webkit':'792e8cb76a73bb22213b54d259adca8a34ceb2c85ea28348985ab995e0acda34'}
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest();assert x['archiveSHA256']==hashes[ENGINE]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];rs=raw(RKEY)['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  assert ss['cursor']==8 and ss['items'][8]['taskId']=='COMP-D98A3F86' and ss['items'][8]['passed'] and len(ss['declaredSkillIds'])==54
  assert rs['day']==10 and rs['questionIndex']==1 and rs['panelIndex']==2
  a=base['competition']['attempts'][-2:];assert a[0]['taskId']==a[1]['taskId']=='COMP-D98A3F86' and not a[0]['correct'] and a[1]['correct'] and not a[1]['firstAttempt']
  x['priorRepair']=a;x['oldMathSession']=ss['id'];x['oldReadingSession']=rs
  restored=reach_repair();main=restored['work']['scopes']['main'];x['repairScope']=main
  assert len(main['help']['revealedHintIds'])>=2 and not main['help']['solutionSeen']
  q=loc(p,'competitionHint')
  if q.count() and q.first.is_enabled() and not loc(p,'competitionCloseHints').count():q.first.click();ready(p)
  mark('restored-relation',task=current(),work=full()['work']);checkpoint('restored-relation')
  # Existing formula 10/2=5, 5*5=25, 2*(25+10)=70. Keep the original corrected problem read-only.
  x['relationProof']='宽2份=10米，每份5米，长5份=25米，一周2×(25+10)=70。已用提示为单位份和长，未给出70。'
  q=loc(p,'competitionIndependentVariation');x['variationGate']={'count':q.count(),'enabled':bool(q.count() and q.first.is_enabled()),'visible':p.locator('#app').inner_text()};assert not x['variationGate']['enabled']
  p.locator('header [data-action=home]:visible').first.click();ready(p);reading_home(p);rdclick('rdResume');rdready(p)
  assert raw(RKEY)['session']['id']==rs['id'] and raw(RKEY)['session']['questionIndex']==1
  mark('rd-same-condition-chain',question=reading_q(),session=raw(RKEY)['session']);checkpoint('rd-same-condition-chain')
  q=loc(p,'rdNext');assert q.count() and q.first.is_enabled();q.first.click();rdready(p)
  c=reading_q();assert c['id']=='R2-S10-3' and c['prompt']=='记录本袋送到后，哪种处理符合工作人员的要求？'
  assert '要等工作人员到了才能打开' in c['text'] and not any(v.get('type')=='attempt' and v.get('questionId')==c['id'] for v in rd.values())
  x['newReadingCondition']='之前两题约束运输重量、先后；新题考查送达与打开的时间条件，不是数值变化。原文：装记录本的袋子，要等工作人员到了才能打开。材料已读，不冒充全新文本。'
  mark('rd-new-time-condition',question=c,session=raw(RKEY)['session']);checkpoint('rd-new-time-condition')
  v='等工作人员到达后再打开。';assert v in c['options'];click_choice(v);rdclick('rdSubmit')
  eventsNew=[v for k,v in events(RKEY).items() if k not in rd and v.get('type')=='attempt'];assert len(eventsNew)==1 and eventsNew[0]['questionId']==c['id'] and eventsNew[0]['correct'] and eventsNew[0]['first'] and eventsNew[0]['aidLevel']==0 and not eventsNew[0]['feedbackHintEver'] and not eventsNew[0]['answerExposed']
  x['newReadingEvent']=eventsNew[0];mark('rd-new-condition-response',event=eventsNew[0]);checkpoint('rd-new-condition-response')
  # Native return; no repeated answer to repaired slot, no new hint for any new math question.
  p.locator('header [data-action=home]:visible').first.click();ready(p);math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  t=current();assert t['session']==ss['id'] and t['cursor']==9 and t['answerState']=='editing'
  ex=exposure();x['nextMath']={'task':t,'exposure':ex};assert t['eligibility']['eligible'] and t['eligibility']['profile']['declaredSkillIds']==ss['declaredSkillIds']
  assert any(not a['unverifiedKnowledge'] and set(a['requiredSkills'])<=set(ss['declaredSkillIds']) for a in t['routes'])
  mark('next-math-condition',task=t,exposure=ex);checkpoint('next-math-condition')
  rel=relation(t)
  if rel and t['structure']!='ratio-perimeter:ratio-perimeter' and not ex['attempted'] and not ex['hinted'] and not ex['solutionViewed'] and not ex['uncertain'] and not ex['relatedMethod']['everExposed']:
   known,derived,val,_,why=rel
   x['nextMath'].update({'derived':str(val),'derivation':why,'known':[(a,str(b)) for a,b in known]})
   if not t['options'] or F(val) in [F(norm(v)) for v in t['options']]:
    fill_main(str(val));click('check');p.wait_for_timeout(350);a=raw(KEY)['competition']['attempts'];assert len(a)==n+1 and a[-1]['correct'] and a[-1]['firstAttempt'] and not a[-1]['hinted'];x['newMathEvent']=a[-1];mark('new-math-condition-response',event=a[-1]);checkpoint('new-math-condition-response')
  if not x.get('newMathEvent'):x['mathStop']='UNTOUCHED_NEXT_CONDITION_RETAINED'
  assert len(raw(KEY)['competition']['extensions'])==e and len(raw(KEY)['competition']['attempts'])==n+int(bool(x.get('newMathEvent')))
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values());x['status']='X07_CONTINUITY_AND_NEW_READING_CONDITION';checkpoint('final');ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');checkpoint('error')
 except:pass
finally:save();srv.shutdown()
