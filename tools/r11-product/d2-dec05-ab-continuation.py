"""Continuous A/B exact frontier: complete pending variations, continue remaining group slots and capture real adaptive decisions. No replay, no unsupported answer or fabricated process."""
from pathlib import Path
import json,re,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-ab-continuation.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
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
 ctx.storage_state(path=str(OUT/'ab-continuation-latest-storage.json'));save()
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
  archive=next(Path('/tmp/d-latest').rglob('ab-batch-latest-storage.json'))
  cfg={'vara':('1796097632454-4b1cgb',5,'COMP-BA684C3A'),'varb':('1796097631753-ysrtxr',8,'COMP-6D643256')}
  hashes={('vara','chromium'):'0af45d1ca735f390858b5eb57b85f44f32f70822fb521983c541761a2f4c7160',('vara','webkit'):'f612464ddd598c044c4b3daf918c55c302a57383e15d2f7dfaa9a5f2e2b37e54',('varb','chromium'):'e04ec22480e41846efef9137991360988eff86d1c8935490ef89da786653612d',('varb','webkit'):'5eebba722d99942951409daf57def55b1463caa0fa79c24f7e8096312583a0aa'}
  sid,cur,tid=cfg[CASE];x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest();assert x['archiveSHA256']==hashes[(CASE,ENGINE)]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  assert ss['id']==sid and ss['cursor']==cur and ss['items'][cur]['taskId']==tid and not ss['items'][cur]['passed']
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  assert full()['id']==tid and full()['cursor']==cur and current()['answerState']=='editing'
  x['rows']=[];save()
  if True:
   # Continue native remaining positions; take a real higher-level offer when present rather than forcing it.
   for k in range(8):
    if p.evaluate("()=>view==='topicSummary'"):
     x['summary']=p.locator('#app').inner_text();x['summaryUI']=cap('group-summary');x['stop']='GROUP_COMPLETE';checkpoint('group-complete');break
    t=current();meta=metadata()
    if not t['id'] or t['answerState']!='editing':
     x['stop']='NO_UNTOUCHED_FRONTIER';break
    assert t['session']==sid and meta['profile']['declaredSkillIds']==ss['declaredSkillIds']
    assert t['eligibility']['eligible'] and any(not r['unverifiedKnowledge'] and set(r['requiredSkills'])<=set(ss['declaredSkillIds']) for r in t['routes'])
    ex=exposure('main');r={'task':t,'metadata':meta,'exposure':ex,'controls':controls_now(),'offerBefore':offer()};x['rows'].append(r);checkpoint('frontier-'+str(t['cursor']))
    if ex['attempted'] or ex['hinted'] or ex['solutionViewed'] or ex['uncertain']:
     r['status']='STOP_ALREADY_EXPOSED_TASK';x['stop']=r['status'];save();break
    try:val,why=solve(t)
    except (ValueError,AssertionError,IndexError,ZeroDivisionError) as exc:
     r['status']='NEEDS_INDEPENDENT_DERIVATION';r['solverError']=str(exc);x['stop']=r['status'];save();break
    # Keep a visible-input exact numeric check. Solver explanation may use generic examples, so do not claim text is a verified node proof.
    try:
     options=[F(norm(z)) for z in t['options']]
     if options and F(val) not in options:raise ValueError('derived option absent')
    except (ValueError,ZeroDivisionError) as exc:
     r['status']='NEEDS_VISIBLE_OPTION_REVIEW';r['solverError']=str(exc);x['stop']=r['status'];save();break
    r['computedValue']=val;r['solverExplanation']=why;r['guideObserved']=guided(t,r)
    start=len(raw(KEY)['competition']['attempts']);fill_main(val);click('check');p.wait_for_timeout(400)
    a=raw(KEY)['competition']['attempts'];assert len(a)==start+1;r['event']=a[-1];r['offerAfter']=offer();r['status']='ACTUAL_FIRST_CORRECT' if a[-1]['correct'] and a[-1]['firstAttempt'] else 'WRONG_OR_NOT_FIRST'
    capture('main-'+str(t['cursor']),{'event':a[-1],'offer':r['offerAfter']});checkpoint('submitted-'+str(t['cursor']))
    if r['status']!='ACTUAL_FIRST_CORRECT':x['stop']='STOP_WRONG_NEEDS_DIAGNOSIS';break
    if r['offerAfter']['visible'] and loc(p,'topicChallenge').count() and loc(p,'topicChallenge').first.is_enabled():
     click('topicChallenge');ready(p);higher=metadata();r['challengeChosen']=higher;r['actualHigherLevel']=bool(higher['level'] and meta['level'] and higher['level']>meta['level']);r['actualDifferentFamily']=higher['recipe']['familyId']!=meta['recipe']['familyId'];capture('higher-'+str(t['cursor']),{'metadata':higher});checkpoint('higher-frontier-'+str(t['cursor']));continue
    if not next_slot():x['stop']='NO_NEXT_CONTROL';break
   else:x['stop']='BATCH_BOUNDARY'
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  final=raw(KEY);x['newMainEvents']=final['competition']['attempts'][n:];x['newExtensions']=final['competition']['extensions'][e:];x['sessionFinal']=final['topicPractice']['session'];x['declaredExact']=x['sessionFinal']['declaredSkillIds']==ss['declaredSkillIds'];assert x['declaredExact']
  x['status']='BATCH_COMPLETED_OR_SAFE_STOP';checkpoint('final');ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');checkpoint('error')
 except:pass
finally:save();srv.shutdown()
