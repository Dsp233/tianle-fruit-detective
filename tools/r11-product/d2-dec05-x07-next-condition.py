"""Original cross-profile isolated QA pairing. Copy ONLY exact frozen reading channel bytes into completed math archive; no merge of math histories, no skill changes. Native reading and new normal math supply, targeted wrong/repair, graph and independent condition tests. No routine score replay."""
from pathlib import Path
import json,hashlib,traceback,re
from fractions import Fraction as F
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'case':CASE,'engine':ENGINE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-x07-next-condition.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def checkpoint(label):
 ctx.storage_state(path=str(OUT/(label+'-storage.json')));ctx.storage_state(path=str(OUT/'x07-next-condition-latest-storage.json'));save()
def controls2():
 return p.locator('#app [data-action]:visible').evaluate_all("es=>es.map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled}))")
def reading_q():
 return p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c?.question?.id||null,material:c?.material?.id||null,text:c?.material?.text||null,prompt:c?.question?.prompt||null,options:c?.question?.options||[]}}")
def mark(label,**kw):
 z={'label':label,'visible':p.locator('#app').inner_text(),'ui':cap(label),'controls':controls2(),'oldExact':old_exact(base,rd),**kw};x['steps'].append(z);save();assert all(z['oldExact'].values());return z
def click_choice(v):
 q=[q for q in p.locator('#app [data-action]:visible').all() if norm(rdclean(q))==norm(v) and q.get_attribute('data-action')!='rdChar' and q.is_enabled()]
 assert len(q)==1,(v,len(q));q[0].click();rdready(p)

def fresh_math():
 math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 t=current();mark('math-resume',task=t)
 if t['id']=='COMP-D98A3F86':
  assert t['answerState']=='correct';q=loc(p,'next')
  if not(q.count() and q.first.is_enabled()):x['mathStop']='NO_NEXT';return
  q.first.click();ready(p);t=current()
 assert t['cursor']==9 and t['session']==ss['id'] and t['id']!='COMP-D98A3F86' and t['answerState']=='editing'
 assert t['eligibility']['eligible'] and t['eligibility']['profile']['declaredSkillIds']==ss['declaredSkillIds']
 ex=p.evaluate("()=>CompetitionIdentity.exposure(saved.competition,playerTask(),'main')")
 x['nextTask']=t;x['exposure']=ex;mark('next-cold',task=t,exposure=ex);checkpoint('next-cold')
 if ex['attempted'] or ex['hinted'] or ex['solutionViewed'] or ex['uncertain'] or ex['relatedMethod']['everExposed']:
  x['mathStop']='EXPOSURE_GUARD';return
 assert not t['help']['revealedHintIds'] and not t['help']['solutionSeen']
 try:
  if t['recipe']['familyId']=='oppositeScale':
   ns=re.findall(r'\d+',t['prompt']);assert len(ns)==3 and '面积保持不变' in t['prompt'];a,b,w=map(int,ns);val=str(F(w*b,a));why=f'长变为{a}/{b}，面积不变，新宽{w}×{b}/{a}={val}'
  else:val,why=solve(t)
  if t['options']:assert F(val) in [F(norm(z)) for z in t['options']]
 except (ValueError,AssertionError,IndexError,ZeroDivisionError) as exc:x['mathStop']='NEEDS_DERIVATION';x['solverError']=str(exc);return
 x['nextDerivation']=why;x['nextAnswer']=val;save()
 n=len(raw(KEY)['competition']['attempts']);fill_main(val);click('check');p.wait_for_timeout(350)
 ev=raw(KEY)['competition']['attempts'];assert len(ev)==n+1 and ev[-1]['correct'] and ev[-1]['firstAttempt'] and ev[-1]['strategyIndependent'] and not ev[-1]['hinted'];x['nextMathEvent']=ev[-1];mark('next-first-correct',event=ev[-1]);checkpoint('next-first-correct')
 x['mathStop']='NEW_CONDITION_FIRST_CORRECT'
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  a=next(Path('/tmp/d-latest').rglob('cross-exact-latest-storage.json'))
  hashes={'chromium':'10eb7e317871cd6f904fcab7ea3bd12f82ea729bb4ad5d80789ddca0c5657561','webkit':'792e8cb76a73bb22213b54d259adca8a34ceb2c85ea28348985ab995e0acda34'}
  x['sourceSHA256']=hashlib.sha256(a.read_bytes()).hexdigest();assert x['sourceSHA256']==hashes[ENGINE]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(a.read_text()),record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];rs=raw(RKEY)['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  assert ss['cursor']==8 and ss['items'][8]['taskId']=='COMP-D98A3F86' and ss['items'][8]['passed'] and len(ss['declaredSkillIds'])==54
  assert rs['day']==10 and rs['questionIndex']==1 and rs['panelIndex']==2 and rs['paused']
  assert not any(v.get('type')=='attempt' and v.get('questionId')=='R2-S10-3' for v in rd.values())
  reading_home(p);rdclick('rdResume');rdready(p);c=reading_q();mark('rd-restored',question=c);assert raw(RKEY)['session']['id']==rs['id']
  if c['id']=='R2-S10-2':
   q=loc(p,'rdNext');assert q.count() and q.first.is_enabled();rdclick('rdNext');c=reading_q()
  assert c['id']=='R2-S10-3' and c['material']=='R2-D010-CORE'
  assert c['prompt']=='记录本袋送到后，哪种处理符合工作人员的要求？'
  assert '装记录本的袋子，要等工作人员到了才能打开' in c['text']
  val='等工作人员到达后再打开。';assert val in c['options']
  x['newReadingDerivation']='原文第2格明确记录本袋要等工作人员到后才打开。运输重量条件与开袋授权条件不同，不因到达就取消后一条件。'
  mark('new-condition-cold',question=c,derivation=x['newReadingDerivation']);checkpoint('new-condition-cold')
  click_choice(val);rdclick('rdSubmit')
  rows=[v for k,v in events(RKEY).items() if k not in rd and v.get('type')=='attempt'];assert len(rows)==1 and rows[0]['questionId']==c['id'] and rows[0]['correct'] and rows[0]['independent'] and rows[0]['aidLevel']==0
  x['newReadingAttempt']=rows[0];mark('new-condition-first-correct',event=rows[0]);checkpoint('new-condition-first-correct')
  q=loc(p,'home');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  fresh_math()
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  x['newMathEvents']=raw(KEY)['competition']['attempts'][n:];assert raw(KEY)['competition']['extensions']==base['competition']['extensions']
  assert raw(KEY)['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds']
  x['status']='NEW_READING_CONDITION_OBSERVED';checkpoint('final');ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');checkpoint('error')
 except:pass
finally:save();srv.shutdown()
