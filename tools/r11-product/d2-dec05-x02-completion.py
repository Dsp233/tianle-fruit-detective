"""Continuous A/B exact frontier: complete pending variations, continue remaining group slots and capture real adaptive decisions. No replay, no unsupported answer or fabricated process."""
from pathlib import Path
import json,re,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-x02-completion.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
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
 ctx.storage_state(path=str(OUT/'x02-completion-latest-storage.json'));save()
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
def readstate(label):
 q=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c?.question?.id||null,prompt:c?.question?.prompt||null,material:c?.material?.id||null,text:c?.material?.text||null}}")
 r={'label':label,'current':q,'session':raw(RKEY)['session'],'visible':p.locator('#app').inner_text(),'controls':controls_now(),'ui':cap(label),'oldExact':old_exact(base,rd)}
 x.setdefault('reading',[]).append(r);save();assert all(r['oldExact'].values());return r
def addnode(box,label,value):
 before=len(full()['work']['scopes']['main']['sketch']['nodes'])
 for field,val in [('labelInput',label),('valueInput',value)]:
  q=box.locator('[data-learner-sketch-input='+field+']')
  q.fill(val);q.press('Tab');p.wait_for_timeout(150)
  assert q.input_value()==val,(field,q.input_value(),val)
 q=box.locator('button[data-action=learnerSketchAdd]');q.click();p.wait_for_timeout(300)
 # WebKit may re-render on focus loss; retry the actual add control only if no new node was stored.
 if len(full()['work']['scopes']['main']['sketch']['nodes'])==before:
  x.setdefault('addControlRetries',[]).append({'label':label,'value':value,'visible':box.inner_text(),'labelInput':box.locator('[data-learner-sketch-input=labelInput]').input_value(),'valueInput':box.locator('[data-learner-sketch-input=valueInput]').input_value()});save()
  if box.locator('[data-learner-sketch-input=labelInput]').input_value()!=label:box.locator('[data-learner-sketch-input=labelInput]').fill(label)
  if box.locator('[data-learner-sketch-input=valueInput]').input_value()!=value:box.locator('[data-learner-sketch-input=valueInput]').fill(value)
  q.click();ready(p)
 a=full()['work']['scopes']['main']['sketch']['nodes'];assert len(a)==before+1 and a[-1]['label']==label and a[-1]['value']==value;return a[-1]['id']
def linkeq(box,a,b):
 sel=box.locator('[data-learner-sketch-input=relationInput]')
 assert sel.count()==1
 sel.select_option(label='=');ready(p)
 box.locator(f'button[data-action=learnerSketchSelect][data-code="{a}"]').click();ready(p)
 box.locator('[data-action=learnerSketchLink]').click();ready(p)
 box.locator(f'button[data-action=learnerSketchSelect][data-code="{b}"]').click();ready(p)
 sk=full()['work']['scopes']['main']['sketch'];return sk['edges'][-1]
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('x02-weighted-latest-storage.json'))
  hashes={'chromium':'648836f18d806f4824eb27ccfbb1c5b92fa9ab400dadd78b6cdb6519f7e2cc8c','webkit':'f68a19ff657c18acaf61b40503125e132662a648db107cd923b22f612ff7a4c1'}
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest();assert x['archiveSHA256']==hashes[ENGINE]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  assert ss['id']=='1796097631753-ysrtxr' and ss['cursor']==2 and ss['items'][2]['taskId']=='COMP-0BBB1F17' and len(ss['declaredSkillIds'])==54
  assert raw(RKEY)['session']['id']=='mx455d3b-ocryarg5-session-1'
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  if ENGINE=='chromium':
   assert ss['items'][2]['passed']
   if full()['id']!='COMP-0BBB1F17':
    v=full();assert v['cursor']==3 and v['work']['scopes']['main']['answerState']=='editing'
    m=v['work']['scopes']['main'];assert not m['attemptIds'] and not m['input'].get('raw') and not m['input'].get('selectedOptionId') and not m['help']['revealedHintIds']
    checkpoint('untouched-next');p.on('dialog',confirm_empty);q=loc(p,'topicPrevious');assert q.count() and q.first.is_enabled();q.first.click();ready(p);p.remove_listener('dialog',confirm_empty)
   assert full()['id']=='COMP-0BBB1F17' and current()['answerState']=='correct'
   if not p.locator('[data-sketch-scope=main]:visible').count():click('learnerSketchOpen')
   box=p.locator('[data-sketch-scope=main]:visible').first;g=full()['work']['scopes']['main']['sketch'];assert len(g['nodes'])==11 and not g['edges']
   nodes=[v['id'] for v in g['nodes']]
   x['edgeChecks']=[linkeq(box,nodes[5],nodes[7]),linkeq(box,nodes[6],nodes[8]),linkeq(box,nodes[9],nodes[10])];x['graphFinal']=full()['work']['scopes']['main']['sketch'];assert len(x['graphFinal']['edges'])==3;capture('post-repair-graph-links');checkpoint('post-repair-graph-links')
   assert len(raw(KEY)['competition']['attempts'])==n
   x['status']='POST_REPAIR_GRAPH_LINKS_ONLY'
  else:
   assert full()['id']=='COMP-0BBB1F17' and current()['answerState']=='editing' and not ss['items'][2]['passed']
   if not p.locator('[data-sketch-scope=main]:visible').count():click('learnerSketchOpen')
   box=p.locator('[data-sketch-scope=main]:visible').first;nodes=[]
   for label,value in [('甲队人数份数','1'),('乙队人数份数','2'),('乙队每人得分','9'),('所有人平均分','8'),('总人数份数','3'),('总分','3×8'),('乙队总分','2×9')]:
    nodes.append(addnode(box,label,value));checkpoint('node-'+str(len(nodes)))
   # Link only the exact independently computed 3 and 1+2 relation; no target result yet.
   nodes.append(addnode(box,'总人数份数核算','1+2'))
   x['preHintEdge']=linkeq(box,nodes[4],nodes[7]);capture('pre-hint-relationship');checkpoint('pre-hint-relationship')
   fill_main('7');click('check');p.wait_for_timeout(350);a=raw(KEY)['competition']['attempts'];assert len(a)==n+1 and not a[-1]['correct'];x['wrong']=a[-1];capture('wrong-equal-weight');checkpoint('wrong-equal-weight')
   click('competitionHint');capture('H1');checkpoint('H1');q=loc(p,'competitionHintMore')
   if q.count() and q.first.is_enabled():q.first.click();ready(p);capture('H2');checkpoint('H2')
   assert not full()['work']['scopes']['main']['help']['solutionSeen']
   if not p.locator('[data-sketch-scope=main]:visible').count():click('learnerSketchOpen')
   box=p.locator('[data-sketch-scope=main]:visible').first
   for label,value in [('总分核算','24'),('乙队总分核算','18'),('甲队总分','24−18'),('甲队每人得分','6')]:nodes.append(addnode(box,label,value));checkpoint('derived-'+str(len(nodes)))
   x['edgeChecks']=[linkeq(box,nodes[5],nodes[8]),linkeq(box,nodes[6],nodes[9]),linkeq(box,nodes[10],nodes[11])];x['graphFinal']=full()['work']['scopes']['main']['sketch'];assert len(x['graphFinal']['edges'])==4;capture('pre-repair-relationship');checkpoint('pre-repair-relationship')
   fill_main('6');click('check');p.wait_for_timeout(350);a=raw(KEY)['competition']['attempts'];assert len(a)==n+2 and a[-1]['correct'] and a[-1]['hinted'] and not a[-1]['firstAttempt'];x['repair']=a[-1];capture('repair');checkpoint('repair')
   x['status']='WEBKIT_X02_INTERVENTION_WITH_LINKS'
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values());assert len(raw(KEY)['competition']['extensions'])==e
  assert raw(KEY)['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds'];checkpoint('final');ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');checkpoint('error')
 except:pass
finally:save();srv.shutdown()
