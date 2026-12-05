"""Continuous A/B exact frontier: complete pending variations, continue remaining group slots and capture real adaptive decisions. No replay, no unsupported answer or fabricated process."""
from pathlib import Path
import json,re,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-t3-native.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def exposure(kind):
 return p.evaluate("kind=>CompetitionIdentity.exposure(saved.competition,playerTask(),kind)",kind)
oldmethods=(P/'d2-dec03-equivalent-and-challenge.py').read_text()
exec(oldmethods[oldmethods.index('def derive(q):'):oldmethods.index('def candidate():')])
exec(oldmethods[oldmethods.index('def process():'):oldmethods.index('def method_trial(')])
def capture(label,extra=None):
 f=full();t=current();r={'label':label,'current':t,'work':f['work'],'attemptCount':len(f['attempts']),'extensionCount':len(f['extensions']),'oldExact':old_exact(base,rd),'ui':cap(label)}
 if extra:r.update(extra)
 x['steps'].append(r);save();assert all(r['oldExact'].values());return r
def checkpoint(label):
 ctx.storage_state(path=str(OUT/(label+'-storage.json')))
 ctx.storage_state(path=str(OUT/'t3-native-latest-storage.json'));save()
def controls_now():
 return p.evaluate("()=>[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled}))")
def metadata():
 return p.evaluate("()=>{let t=playerTask(),s=topicSession(),f=COMPETITION_REVIEWED.find(f=>f.id===s?.items?.[s.cursor]?.recipe?.familyId);return {id:t?.id,level:f?.level,structure:t?.competition?.structureKey,signature:t?.competition?.signature,recipe:s?.items?.[s.cursor]?.recipe,profile:SourceCatalog.profile(s),total:s?.total,items:s?.items?.map(r=>({taskId:r.taskId,recipe:r.recipe,passed:!!r.passed,skipped:!!r.skipped,autoExcluded:!!r.autoExcluded}))}}")
def offer():
 return p.evaluate("()=>({offer:topicChallengeOffer(),visible:[...document.querySelectorAll('[data-action=topicChallenge]:not([disabled])')].filter(e=>e.getClientRects().length).map(e=>e.innerText)})")
def confirm_empty(d):
 x.setdefault('navigationDialogs',[]).append({'type':d.type,'message':d.message})
 if d.type=='confirm' and '本题有未提交或尚未确认保存的内容' in d.message:d.accept()
 else:d.dismiss()
def pending_variant(tid,cur):
 if full()['id']!=tid:
  v0=full();assert v0['cursor']==cur+1 and v0['work']['scopes']['main']['answerState']=='editing'
  w0=v0['work']['scopes']['main'];assert not w0['attemptIds'] and not w0['input'].get('raw') and not w0['input'].get('selectedOptionId') and not w0['help']['revealedHintIds'] and not w0['help']['solutionSeen']
  checkpoint('untouched-auto-advance')
  p.on('dialog',confirm_empty);q=loc(p,'topicPrevious');assert q.count() and q.first.is_enabled();q.first.click();ready(p);p.remove_listener('dialog',confirm_empty)
 assert full()['id']==tid and full()['cursor']==cur
 if not p.locator('#app [data-competition-input=extension]:visible').count():
  q=loc(p,'competitionIndependentVariation');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 v=full()['work']['scopes']['variation:condition-transfer'];assert v['answerState']=='editing' and not v['attemptIds'] and not v['help']['revealedHintIds'] and not v['help']['solutionSeen']
 prompt=p.evaluate("()=>playerTask().competition.extension.prompt")
 if CASE=='vara':
  assert prompt=='现在改为两个数字相差 2，交换前后两个数的和仍与原题相同。满足条件的较小两位数是多少？'
  answer=57;why='主数75+57=132，两个数位和12，差2，小数57；目标从较大数改为较小数，约束可相互转换。'
 else:
  assert prompt=='改为只取走 6 个蓝球，不加红球。此时两种球合计多少个？'
  answer=6;why='原红3、蓝9，取走6蓝剩3红3蓝，总6；改变操作和目标，但原份数模型仍适用。'
 before=exposure('extension');capture('pending-variant-before',{'exposure':before,'prompt':prompt,'derivation':why})
 cnt=len(raw(KEY)['competition']['extensions']);q=p.locator('#app [data-competition-input=extension]:visible');assert q.count()==1;q.fill(str(answer));click('competitionExtensionCheck');p.wait_for_timeout(400)
 a=raw(KEY)['competition']['extensions'];assert len(a)==cnt+1 and a[-1]['correct'] and a[-1]['firstAttempt']
 assert not (before['relatedMethod']['recent'] and a[-1]['independent'])
 x['initialVariant']={'prompt':prompt,'derivation':why,'answer':answer,'beforeExposure':before,'event':a[-1]}
 capture('pending-variant-checked');checkpoint('pending-variant-complete')
old_solve=solve
def solve(q):
 t=q['prompt']
 m=re.fullmatch(r'一个长方形的长变成原来的\s*(\d+)/(\d+)，面积保持不变。原来的宽是\s*(\d+)，新的宽是多少？',t)
 if m:
  a,b,w=map(int,m.groups());v=F(w*b,a);return str(v),f'旧长取{b}份，新长{a}份，面积={b}×{w}={a}×新宽，新宽={w}×{b}/{a}={v}。'
 return old_solve(q)
def numeric_nodes(t):
 # Only explicit independent equations for known family; never use expected answer from runtime.
 try:vals,answer,why=derive(t);return vals,answer,why
 except ValueError:return None
def guided(t,row):
 info=numeric_nodes(t)
 if not loc(p,'reasoningOpen').count():return False
 if not info and t['recipe']['familyId']!='oppositeScale':return False
 vals,answer,why=info if info else ({},*solve(t))
 # Use a route selected from visible, admitted routes whose node IDs all have independent derivations.
 routes=p.evaluate("()=>{let {graph:g}=reasoningState(playerTask());return g.routes.map(r=>({id:r.id,nodes:r.nodes.map(n=>({id:n.id,prompt:n.prompt,choices:n.choices}))}))}")
 row['admittedNodePrompts']=[r for r in routes if r['id'] in t['eligibility']['allowedRouteIds']]
 if t['recipe']['familyId']=='oppositeScale':
  # Independently model a representative rectangle; use a node only when its wording specifies its quantity.
  a,b,w=map(int,re.findall(r'\d+',t['prompt']))
  for r in row['admittedNodePrompts']:
   if r['id']!='representative-area':continue
   for node in r['nodes']:
    ptext=node['prompt']
    if ('原来' in ptext or '原长' in ptext) and ('长' in ptext) and ('份' in ptext) and not ('新' in ptext):vals[node['id']]=b
    elif ('现在' in ptext or '新' in ptext) and '长' in ptext and '份' in ptext and not ('宽' in ptext):vals[node['id']]=a
    elif '面积' in ptext and not ('保持' in ptext or '不变' in ptext or '比' in ptext):vals[node['id']]=b*w
    elif ('新' in ptext or '现在' in ptext or '变化后' in ptext) and '宽' in ptext and not ('原来' in ptext and '份' in ptext):vals[node['id']]=F(b*w,a)
   # Explicit known node vocabulary only; unknown node prompts preserved for next precise batch.
   row['derivedNodeCandidates']={k:str(v) for k,v in vals.items()}
  save()
 valid=[r for r in routes if r['id'] in t['eligibility']['allowedRouteIds'] and r['nodes'] and all(n['id'] in vals for n in r['nodes'])]
 if not valid:return False
 r=valid[0];row['guided']={'route':r,'derivation':why,'nodes':[]};save()
 click('reasoningOpen');btn=p.locator(f'[data-action=reasoningRoute][data-code="{r["id"]}"]:visible');assert btn.count()==1;btn.click();ready(p)
 for _ in range(len(r['nodes'])+1):
  v=process();node=v['active']
  if node is None:break
  assert node in vals
  value=str(vals[node]);a={'nodeId':node,'prompt':v['prompt'],'input':value};row['guided']['nodes'].append(a);save()
  if v['choices']:
   z=p.locator(f'[data-action=reasoningChoice][data-code="{value}"]:visible');assert z.count()==1;z.click();ready(p)
  else:
   z=p.locator('[data-competition-input=reasoning]:visible');assert z.count()==1;z.fill(value);ready(p)
  click('reasoningCheck');after=process();a['after']=after;assert node in after['completed'] and after['completed'][node]['providedBy']!='system';save()
 row['guided']['final']=process();assert row['guided']['final']['processVerified'];checkpoint('guided-'+str(t['cursor']))
 return True
def next_slot():
 q=loc(p,'next')
 if not (q.count() and q.first.is_enabled()):return False
 q.first.click();ready(p);return True
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  names={'challenge-a':'challenge-storage.json','challenge-c':'pc-final-slot-storage.json'}
  hashes={('challenge-a','chromium'):'7e10cf5aac923633f76123e5dede8985b2fd3c1a205fb7a175cb6fb9af5d3626',('challenge-a','webkit'):'9f7cb4c1a347e361df8b9654a90c2a61d82dea5e36e8b255da98d481add99408',('challenge-c','chromium'):'71fd328a0546aeaf6d0cb71dd7540093752a7d87110cf8cb54c9195b636bddea',('challenge-c','webkit'):'f5e8cc6ea601115357b0164c0ccd974f871437b79e6cb33ed825115e38ecd205'}
  archive=next(Path('/tmp/d-latest').rglob(names[CASE]));x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest();assert x['archiveSHA256']==hashes[(CASE,ENGINE)]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  x['oldSession']=ss;x['readingSession']=raw(RKEY).get('session')
  math_home(p)
  if CASE=='challenge-a':
   assert ss['id']=='1796097632454-4b1cgb' and ss['cursor']==4 and ss['items'][4]['taskId']=='COMP-ADEDCD8F' and not ss['items'][4]['passed']
   q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
   assert full()['id']=='COMP-ADEDCD8F' and metadata()['level']==3
   x['forkNotice']='Earlier native higher-stage fork of P-A, not merged into the newly completed P-A group.'
  else:
   assert ss['id']=='1796101263393-h6vhcu' and ss['cursor']==9 and len(ss['declaredSkillIds'])==75
   assert all(v.get('passed') or v.get('skipped') for v in ss['items'])
   assert x['readingSession']['id']=='mx0gujw0-w2cgv0wm-session-6'
   q=loc(p,'topicStart')
   if not (q.count() and q.first.is_enabled()):
    q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p);q=loc(p,'topicStart')
   assert q.count() and q.first.is_enabled();q.first.click();ready(p)
   new=metadata();assert new['profile']['declaredSkillIds']==ss['declaredSkillIds'] and new['profile']['sourceIds']==ss['sourceIds']
   x['newSession']=full()['session'];assert x['newSession']!=ss['id']
   x['forkNotice']='Native new group from exact completed original P-C with unchanged knowledge, old R-C reading session preserved.'
  x['rows']=[];checkpoint('initial')
  higher_chosen=False
  for k in range(10):
   if p.evaluate("()=>view==='topicSummary'"):
    x['summary']=p.locator('#app').inner_text();x['stop']='GROUP_COMPLETE';checkpoint('complete');break
   t=current();m=metadata();ex=exposure('main');r={'task':t,'metadata':m,'exposure':ex,'offerBefore':offer(),'controls':controls_now()};x['rows'].append(r);checkpoint('frontier-'+str(k))
   assert t['id'] and t['answerState']=='editing' and t['eligibility']['eligible'] and m['profile']['declaredSkillIds']==ss['declaredSkillIds']
   assert any(not v['unverifiedKnowledge'] and set(v['requiredSkills'])<=set(ss['declaredSkillIds']) for v in t['routes'])
   if ex['attempted'] or ex['hinted'] or ex['solutionViewed'] or ex['uncertain'] or ex['relatedMethod']['recent']:
    r['status']='EXPOSURE_BLOCK';x['stop']=r['status'];break
   try:
    if t['recipe']['familyId']=='neighborProducts':
     assert '第一张的结果比第二张大多少' in t['prompt']
     val='1';why='对称乘积：(n−1)(n+1)=n²−1，故n²−(n−1)(n+1)=1。'
    else:val,why=solve(t)
    if t['options']:assert F(val) in [F(norm(v)) for v in t['options']]
   except (AssertionError,ValueError,IndexError,ZeroDivisionError) as exc:
    r['status']='NEEDS_DERIVATION';r['error']=str(exc);x['stop']=r['status'];break
   r['derivation']=why;r['value']=val;capture('before-'+str(k),{'level':m['level'],'exposure':ex,'derivation':why})
   count=len(raw(KEY)['competition']['attempts']);fill_main(val);click('check');p.wait_for_timeout(400)
   ev=raw(KEY)['competition']['attempts'];assert len(ev)==count+1 and ev[-1]['correct'] and ev[-1]['firstAttempt']
   r['event']=ev[-1];r['offerAfter']=offer();r['status']='FIRST_CORRECT';capture('after-'+str(k),{'event':ev[-1],'offer':r['offerAfter']});checkpoint('submitted-'+str(k))
   if m['level']==3 and ev[-1]['strategyIndependent'] and not ev[-1]['relatedMethodExposure']['everExposed']:
    x['t3Observed']={'task':t['id'],'metadata':m,'value':val,'derivation':why,'event':ev[-1],'triggeredThisRun':higher_chosen};x['stop']='ACTUAL_UNEXPOSED_T3_FIRST';checkpoint('t3-complete');break
   if r['offerAfter']['visible'] and loc(p,'topicChallenge').count() and loc(p,'topicChallenge').first.is_enabled():
    click('topicChallenge');ready(p);higher=metadata();r['higherChosen']=higher;higher_chosen=True;assert higher['level']>m['level'] and higher['recipe']['familyId']!=m['recipe']['familyId'];checkpoint('higher-'+str(k));continue
   if not next_slot():x['stop']='NO_NEXT';break
  else:x['stop']='BATCH_BOUNDARY'
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  f=raw(KEY);x['newMain']=f['competition']['attempts'][n:];x['newExtensions']=f['competition']['extensions'][e:];x['declarationExact']=f['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds'];assert x['declarationExact'];x['readingSessionAfter']=raw(RKEY).get('session')
  x['status']='T3_OR_SAFE_STOP';checkpoint('final');ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');checkpoint('error')
 except:pass
finally:save();srv.shutdown()
