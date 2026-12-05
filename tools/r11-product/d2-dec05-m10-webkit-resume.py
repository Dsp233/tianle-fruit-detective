"""M10 resume only missing WebKit graph nodes/edges and unsubmitted grades.
Restore both exact error archives and the already stored derived node; do not replay Chromium."""
from pathlib import Path
import json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d2-dec05-m10-cube-rebuild.py').read_text()
exec(s[:s.index('\ntry:\n with sync_playwright()')])
x={'formal':FORMAL,'engine':ENGINE,'contract':'M10','sourceRun':47491522130,'rows':[],'errors':[]}
def save(): (OUT/'d2-m10-cube-webkit-resume.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def node_add(scope,box,label,val,role,kind,unit,row):
 before=scope_state(scope)['sketch'];n=len(before['nodes'])
 for attempt in range(3):
  for key,v in [('labelInput',label),('valueInput',str(val)),('unitInput',unit)]:
   q=box.locator('[data-learner-sketch-input='+key+']');assert q.count()==1
   q.fill(v);q.press('Tab');p.wait_for_timeout(180)
   assert q.input_value()==v,(key,q.input_value(),v)
  for key,v in [('roleInput',role),('kindInput',kind)]:
   q=box.locator('[data-learner-sketch-input='+key+']');q.select_option(v);p.wait_for_timeout(180)
   assert q.input_value()==v
  expected={'labelInput':label,'valueInput':str(val),'unitInput':unit,'roleInput':role,'kindInput':kind}
  actual={k:box.locator('[data-learner-sketch-input='+k+']').input_value() for k in expected}
  state=scope_state(scope)['sketch'];row['inputTrace'].append({'label':label,'attempt':attempt,'ui':actual,'stored':{k:state.get(k) for k in expected}});save()
  assert actual==expected and all(state.get(k)==v for k,v in expected.items()),(actual,state)
  box.locator('button[data-action=learnerSketchAdd]').click();ready(p);p.wait_for_timeout(350)
  after=scope_state(scope)['sketch']
  if len(after['nodes'])==n+1:
   node=after['nodes'][-1];assert all(node[k]==v for k,v in [('label',label),('value',str(val)),('role',role),('kind',kind),('unit',unit)])
   assert after['nodes'][:n]==before['nodes'];return node['id']
  assert after['nodes']==before['nodes']
  row['emptyAddRetries']=row.get('emptyAddRetries',0)+1
 raise AssertionError(('add did not persist',label))
def add_edge(scope,box,a,b,op):
 before=scope_state(scope)['sketch'];n=len(before['edges'])
 box.locator('button[data-action=learnerSketchSelect][data-code="'+a+'"]').click();ready(p);p.wait_for_timeout(150)
 q=box.locator('[data-learner-sketch-input=relationInput]');q.select_option(label=op);p.wait_for_timeout(200)
 box.locator('button[data-action=learnerSketchLink]').click();ready(p);p.wait_for_timeout(150)
 box.locator('button[data-action=learnerSketchSelect][data-code="'+b+'"]').click();ready(p);p.wait_for_timeout(250)
 after=scope_state(scope)['sketch'];assert len(after['edges'])==n+1 and after['edges'][:n]==before['edges']
 assert any(e['from']==a and e['to']==b and e['label']==op for e in after['edges'])
def checkpoint(kind,label):
 ctx.storage_state(path=str(OUT/(kind+'-'+label+'-storage.json')));save()
try:
 with sync_playwright() as pw:
  b=pw.webkit.launch(headless=True)
  src=next(Path('/tmp/d-latest').rglob('d2-m10-cube-rebuild.json'))
  old=json.loads(src.read_text())
  expected={'main':'99b2662bf59d385a87f38bfe8bd2c30dd8b5e641c4d35b8216a6a390ed697a0d','variant':'ba77b9a52a7b6a0ee515f84a68106c29e1381504495d9919f99154b37eb4e77c'}
  for kind in ['main','variant']:
   archive=next(Path('/tmp/d-latest').rglob(kind+'-error-storage.json'))
   sha=hashlib.sha256(archive.read_bytes()).hexdigest();assert sha==expected[kind]
   row={'case':kind,'sourceStorageSHA256':sha,'inputTrace':[],'frozenDerivation':next(r['frozenDerivation'] for r in old['rows'] if r['case']==kind)}
   x['rows'].append(row);save();d=row['frozenDerivation'];scope=d['scope']
   ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'))
   p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
   if kind=='main':x['identityBefore']=ident2()
   p.goto(PUB+'qa/?familyId=paintedCube&seed=934019&generatorRevision=3',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)&&!!AMC8_QA.current()',timeout=60000);ready(p)
   try:
    a=qstate();assert a['taskId']=='COMP-B261E875' and a['mainPrompt']==d['prompt'] and a['eligibility']['eligible']
    assert not a['history']['attempts'] and not a['history']['extensions']
    assert cold(a['exposure']['main']) and cold(a['exposure']['extension'])
    if kind=='variant' and not p.locator('[data-competition-input=extension]:visible').count():click('competitionIndependentVariation')
    a=qstate();assert a['scope']==scope
    row['restored']=a;g=scope_state(scope)['sketch'];assert len(g['nodes'])==1 and not g['edges']
    oldNode=g['nodes'][0];assert oldNode['label']==d['nodes'][1][0] and oldNode['value']==str(d['nodes'][1][1])
    row['originalNode']=oldNode;row['restoredUI']=cap(kind+'-restored');checkpoint(kind,'restored')
    box=p.locator('[data-student-model][data-sketch-scope="'+scope+'"]:visible')
    if not box.count():p.locator('[data-action=learnerSketchOpen][data-scope="'+scope+'"]:visible').click();ready(p)
    assert box.count()==1
    ids={}
    for i,(label,val,role,typ,u) in enumerate(d['nodes']):
     if label==oldNode['label']:ids[i]=oldNode['id'];continue
     ids[i]=node_add(scope,box,label,val,role,typ,u,row);checkpoint(kind,'new-node-'+str(i))
    for i,j,r in [(0,1,'关联'),(1,3,'×'),(2,3,'×')]:
     add_edge(scope,box,ids[i],ids[j],r);checkpoint(kind,'edge-'+str(i)+'-'+str(j))
    g=scope_state(scope)['sketch'];assert len(g['nodes'])==4 and len(g['edges'])==3 and g['nodes'][0]==oldNode
    row['selfAuthoredSketch']=g
    q=box.locator('[data-learner-sketch-input=expressionInput]');q.fill('12*(15-2)' if kind=='main' else '2*15*15');q.press('Tab');p.wait_for_timeout(180)
    box.locator('button[data-action=learnerSketchCheck]').click();ready(p);p.wait_for_timeout(250)
    row['sketchAfterCalculation']=scope_state(scope)['sketch'];row['beforeGradeScreen']=cap(kind+'-self-built-graph')
    a=qstate();assert not a['history']['attempts'] and not a['history']['extensions'] and cold(a['exposure']['main']) and cold(a['exposure']['extension'])
    assert not a['work']['scopes'][scope]['help'].get('revealedHintIds') and not a['work']['scopes'][scope]['help'].get('solutionSeen')
    checkpoint(kind,'before-grade')
    if kind=='main':fill_main(str(d['value']));click('check')
    else:
     q=p.locator('[data-competition-input=extension]:visible');q.fill(str(d['value']));click('competitionExtensionCheck')
    p.wait_for_timeout(350);after=qstate();row['after']=after
    if kind=='main':
     assert len(after['history']['attempts'])==1 and not after['history']['extensions'];e=after['history']['attempts'][0];assert e['correct'] and e['firstAttempt'] and e['strategyIndependent'] and not e['hinted']
    else:
     assert len(after['history']['extensions'])==1 and not after['history']['attempts'];e=after['history']['extensions'][0];assert e['correct'] and e['firstAttempt'] and e['independent'] and not e['hinted'] and not e['priorSolutionViewed'] and not e['relatedMainSolutionViewed'] and not e['relatedMethodExposure']['recent']
    row['event']=e;row['verifiedGradeScreen']=cap(kind+'-verified');row['sketchPersisted']=after['work']['scopes'][scope]['sketch']['nodes']==g['nodes'] and after['work']['scopes'][scope]['sketch']['edges']==g['edges'];assert row['sketchPersisted']
    checkpoint(kind,'final')
   except Exception:
    x['errors'].append(traceback.format_exc());row['last']=cap(kind+'-error');checkpoint(kind,'error')
   if kind=='variant':x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
   ctx.close()
  b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
