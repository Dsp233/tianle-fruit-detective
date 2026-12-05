"""M10 only: preselected fresh cube graphic/constraint change, independent relationship rebuild.
Use two cold copies of one isolated QA archive, not ordinary supply or child mastery.
No guide, hint, solution, hidden math or answer keys used to derive the answers."""
from pathlib import Path
import json,hashlib,re,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'contract':'M10','fixture':{'familyId':'paintedCube','seed':934019,'generatorRevision':3},'rows':[],'errors':[]}
def save(): (OUT/'d2-m10-cube-rebuild.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def qstate():
 return p.evaluate("""()=>{let t=playerTask(),w=competitionState(),s=topicSession(),e=t.competition.extension;return {taskId:t.id,recipe:t.competition.recipe,signature:t.competition.signature,qa:AMC8_QA.current(),mainPrompt:t.prompt,variationPrompt:e?.prompt,variationSignature:e?competitionVariationSignature(t):null,scope:w.activeScopeId,variationScope:CompetitionWork.variationId(t),work:w,declared:s.declaredSkillIds,eligibility:SourceCatalog.taskEligibility(t,SourceCatalog.profile(s)),teaching:SourceCatalog.teachingScope(t,SourceCatalog.profile(s)),history:{attempts:saved.competition.attempts,extensions:saved.competition.extensions},exposure:{main:CompetitionIdentity.exposure(saved.competition,t,'main'),extension:CompetitionIdentity.exposure(saved.competition,t,'extension')}}}""")
def cold(e):
 return not any(e.get(k) for k in ('attempted','hinted','solutionViewed','uncertain')) and not e.get('relatedMethod',{}).get('recent')
def imgpack(scope):
 return p.evaluate("""scope=>{let root=document.querySelector('#app');return [...root.querySelectorAll('svg,figure,[role=img],img')].filter(e=>e.getClientRects().length&&!e.closest('[data-student-model],.learner-sketch,.model-workspace')).map(e=>({text:e.textContent,aria:e.getAttribute('aria-label'),html:e.outerHTML,rect:e.getBoundingClientRect().toJSON(),inExtension:!!e.closest('.competition-extension, [data-scope-id^="variation:"]')}))}""",scope)
def scope_state(scope):
 return p.evaluate("scope=>competitionState().scopes[scope]",scope)
def sketch_node(box,label,val,role,kind='quantity',unit='个'):
 for key,v in [('labelInput',label),('valueInput',str(val)),('unitInput',unit)]:
  box.locator('[data-learner-sketch-input='+key+']').fill(v)
 for key,v in [('roleInput',role),('kindInput',kind)]:
  box.locator('[data-learner-sketch-input='+key+']').select_option(v)
 box.locator('[data-action=learnerSketchAdd]').click();ready(p)
def edge(box,from_id,to_id,rel):
 box.locator('button[data-action=learnerSketchSelect][data-code="'+from_id+'"]').click();ready(p)
 box.locator('[data-learner-sketch-input=relationInput]').select_option(rel)
 box.locator('[data-action=learnerSketchLink]').click();ready(p)
 box.locator('button[data-action=learnerSketchSelect][data-code="'+to_id+'"]').click();ready(p)
def run_case(kind):
 row={'case':kind};x['rows'].append(row)
 a=qstate();assert a['qa']['familyId']=='paintedCube' and a['qa']['seed']==934019 and a['qa']['generatorRevision']==3
 assert a['eligibility']['eligible'] and not a['history']['attempts'] and not a['history']['extensions']
 assert cold(a['exposure']['main']) and cold(a['exposure']['extension'])
 row['before']=a;row['mainFigure']=imgpack('main');row['mainScreen']=cap(kind+'-main-cold')
 if kind=='variant':
  q=loc(p,'competitionIndependentVariation');assert q.count() and q.first.is_enabled(),controls(p)
  q.first.click();ready(p)
  a=qstate();assert cold(a['exposure']['main']) and cold(a['exposure']['extension'])
  scope=a['variationScope'];assert a['scope']==scope
  row['variantFigure']=imgpack(scope);row['variantScreen']=cap('variant-cold')
 else:scope='main'
 row['activeBefore']=a;prompt=a['mainPrompt'];visible=p.locator('#app').inner_text()
 # From visible problem statement, not competition.math or answer fields.
 assert '正方体' in prompt and '涂色' in prompt,prompt
 nums=[int(v) for v in re.findall(r'\d+',prompt)]
 m=re.search(r'(?:每条棱|每棱|每边|每条边|每个方向|每个面每边)[^\d]{0,16}(\d+)',prompt)
 if m:n=int(m.group(1))
 else:
  assert len(nums)==1 or (len(nums)==2 and nums[1]==2),prompt
  n=nums[0]
 assert n>=3
 if kind=='main':
  assert ('两个面涂色' in prompt or '两个面被涂色' in prompt or '2个面涂色' in prompt or '恰好两面' in prompt),prompt
  val=12*(n-2);nodes=[('棱上小块',n,'known','stack','个'),('每棱去掉两角',n-2,'derived','quantity','个'),('大立方体棱数',12,'derived','quantity','条'),('恰好两面涂色',val,'target','stack','个')]
  note=f'每棱有{n}块，去掉两个角，剩{n-2}个恰好两面涂色的小块。立方体有12条棱，棱中间互不重复，12×({n}-2)={val}。角块有3个面涂色，不计入。'
 else:
  assert '顶面和底面' in a['variationPrompt'] and '恰好一个面' in a['variationPrompt'] and a['variationPrompt'] in visible,a['variationPrompt']
  val=2*n*n;nodes=[('每层每行块数',n,'known','stack','个'),('每个完整表层',n*n,'derived','area','个'),('互不相邻表层数',2,'derived','quantity','层'),('恰好一面涂色',val,'target','stack','个')]
  note=f'只涂顶底两个互不相邻面；每一层有{n}×{n}={n*n}块，两层没有共同小块，所以恰好一面涂色为2×{n}×{n}={val}。不能沿用原来的12条棱去角计数。'
 row['frozenDerivation']={'prompt':prompt,'variantPrompt':a['variationPrompt'] if kind=='variant' else None,'value':val,'reason':note,'nodes':nodes,'scope':scope}
 # Store answer-free starting archive and derivation before any grade.
 ctx.storage_state(path=str(OUT/(kind+'-cold-storage.json')));save()
 assert not any(a['work']['scopes'][scope]['help'].get(k) for k in ['revealedHintIds','solutionSeen'])
 q=p.locator('[data-action=learnerSketchOpen][data-scope="'+scope+'"]:visible');assert q.count()==1,q.count()
 q.click();ready(p);box=p.locator('[data-student-model][data-sketch-scope="'+scope+'"]:visible');assert box.count()==1
 for label,v,role,typ,u in nodes:sketch_node(box,label,v,role,typ,u)
 sk=scope_state(scope)['sketch'];ids=[node['id'] for node in sk['nodes']];assert len(ids)==4
 for i,j,r in [(0,1,'关联'),(1,3,'×'),(2,3,'×')]:edge(box,ids[i],ids[j],r)
 sk=scope_state(scope)['sketch'];row['selfAuthoredSketch']=sk;assert len(sk['nodes'])==4 and len(sk['edges'])==3
 # Save the student's own calculation through the actual sketch calculation UI.
 q=box.locator('[data-learner-sketch-input=expressionInput]');assert q.count()==1
 q.fill(f'12*({n}-2)' if kind=='main' else f'2*{n}*{n}')
 box.locator('[data-action=learnerSketchCheck]').click();ready(p)
 row['sketchAfterCalculation']=scope_state(scope)['sketch'];row['beforeGradeScreen']=cap(kind+'-self-built-graph')
 a=qstate();assert not a['history']['attempts'] and not a['history']['extensions']
 assert cold(a['exposure']['main']) and cold(a['exposure']['extension'])
 assert not a['work']['scopes'][scope]['help'].get('revealedHintIds') and not a['work']['scopes'][scope]['help'].get('solutionSeen')
 ctx.storage_state(path=str(OUT/(kind+'-before-grade-storage.json')));save()
 if kind=='main':fill_main(str(val));click('check')
 else:
  q=p.locator('[data-competition-input=extension]:visible');assert q.count()==1;q.fill(str(val));click('competitionExtensionCheck')
 p.wait_for_timeout(350);after=qstate();row['after']=after
 if kind=='main':
  assert len(after['history']['attempts'])==1 and not after['history']['extensions']
  e=after['history']['attempts'][0];assert e['correct'] and e['firstAttempt'] and e['strategyIndependent'] and not e['hinted']
 else:
  assert len(after['history']['extensions'])==1 and not after['history']['attempts']
  e=after['history']['extensions'][0];assert e['correct'] and e['firstAttempt'] and e['independent'] and not e['hinted'] and not e['priorSolutionViewed'] and not e['relatedMainSolutionViewed'] and not e['relatedMethodExposure']['recent']
 row['event']=e;row['verifiedGradeScreen']=cap(kind+'-verified');row['sketchPersisted']=after['work']['scopes'][scope]['sketch']['nodes']==sk['nodes'] and after['work']['scopes'][scope]['sketch']['edges']==sk['edges'];assert row['sketchPersisted']
 ctx.storage_state(path=str(OUT/(kind+'-final-storage.json')));save()
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  for kind in ['main','variant']:
   ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,record_video_dir=str(OUT/'video'))
   p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
   if kind=='main':x['identityBefore']=ident2()
   p.goto(PUB+'qa/?familyId=paintedCube&seed=934019&generatorRevision=3',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)&&!!AMC8_QA.current()',timeout=60000);ready(p)
   try:run_case(kind)
   except Exception:
    x['errors'].append(traceback.format_exc());x['last']=cap(kind+'-error');ctx.storage_state(path=str(OUT/(kind+'-error-storage.json')));save()
   if kind=='variant':x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
   ctx.close()
  b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
