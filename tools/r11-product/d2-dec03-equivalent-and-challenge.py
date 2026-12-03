"""Target P-C native two-method contract and original P-A challenge offer.
Use exact inherited archives, no arbitrary scope modification, no ordinary first-answer replay."""
import json,os,re,hashlib,traceback
from pathlib import Path
from fractions import Fraction as F
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'case':CASE,'engine':ENGINE,'observations':[],'errors':[]}
def save(): (OUT/'d2-equivalent-challenge.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def controls_actual():return p.evaluate("()=>[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled}))")
def cur():
 return p.evaluate("""()=>{let t=playerTask(),s=topicSession(),r=t&&SourceCatalog.taskEligibility(t,SourceCatalog.profile(s));return {id:t?.id,prompt:t?.prompt,recipe:s?.items?.[s.cursor]?.recipe,signature:t?.competition?.signature,level:COMPETITION_REVIEWED.find(f=>f.id===s?.items?.[s.cursor]?.recipe?.familyId)?.level,structure:t?.competition?.structureKey,topics:t?.competition?.topicIds,session:s?.id,cursor:s?.cursor,total:s?.total,n:s?.items?.length,passed:s?.items?.[s.cursor]?.passed,allowed:r?.allowedRouteIds,profile:SourceCatalog.profile(s),history:t?CompetitionIdentity.exposure(saved.competition,t):null}}""")
def navigate_resume():
 math_home(p);q=loc(p,'topicResume')
 if q.count() and q.first.is_enabled():q.first.click();ready(p)
 assert cur()['id']
def exact_old(base):
 return old_exact(base,events(RKEY)) # math exact checks below also compare raw arrays
def preserve(base,read):
 return old_exact(base,read)
def derive(q):
 t=q['prompt'];nums=[int(v) for v in re.findall(r'\d+',t)];f=q['recipe']['familyId']
 if f=='missingAverage':
  n,a,k,b=nums;assert k==n-1;ans=n*a-k*b
  return {'whole-total':n*a,'remaining-total':k*b,'mean-gap':a-b,'remaining-deviation':k*(a-b),'target':ans},str(ans),'两个总和相减；或余下偏差总额补回原平均。'
 if f=='boundaryNotch':
  w,h,a,d=nums;ans=2*(w+h+d)
  return {'old-boundary':2*(w+h),'removed':a,'bottom':a,'extra':2*d,'horizontal':2*w,'vertical':2*(h+d),'target':ans},str(ans),'原周长加两条深度边；或沿完整轮廓分别数水平段、竖直段。'
 if f=='polygonTurn':
  n=nums[0];return {'turn-total':360,'triangles':n-2,'interior-total':180*(n-2),'one-interior':F(180*(n-2),n),'target':F(360,n),'decision-1':'绕一周的转角'},str(F(360,n)),'整圈转角360°均分；或先求内角再用平角减。'
 if f=='lShapeArea' and len(nums)==4:
  w,h,a,b=nums;ans=w*h-a*b
  return {'outer-area':w*h,'missing-area':a*b,'bottom-area':w*(h-b),'upper-left-area':(w-a)*b,'target':ans},str(ans),'整张减缺口；或两块互不重叠长方形面积相加。'
 raise ValueError(('uncovered visible prompt',f,t))
def candidate():
 base=raw(KEY);read=events(RKEY);s=base['topicPractice']['session'];assert s['id']=='1796101263393-h6vhcu'
 navigate_resume()
 wanted={'missingAverage','boundaryNotch','polygonTurn','lShapeArea'}
 for i in range(10):
  q=cur();r={'position':i,'current':q,'controls':controls_actual(),'nativeState':p.evaluate('()=>({view,topicActive,match:topicSessionMatches(),frontier:topicFrontier(),cursor:topicSession()?.cursor})')};x['observations'].append(r);save()
  assert q['profile']['declaredSkillIds']==s['declaredSkillIds'] and q['profile']['sourceIds']==s['sourceIds']
  if not q['passed'] and q['recipe']['familyId'] in wanted and len(q['allowed'])>=2 and not q['history']['attempted'] and not q['history']['hinted'] and not q['history']['solutionViewed']:
   try:derive(q)
   except ValueError:pass
   else:
    x['candidate']=q;x['initial']=cap('two-method-unexposed');x['oldExact']=preserve(base,read);save();return q
  # No additional routine correct answer. Navigate passed cursors or explicitly skip untouched task.
  if q['passed'] and loc(p,'next').count() and loc(p,'next').first.is_enabled():click('next')
  elif not q['passed'] and loc(p,'topicSkip').count():
   # Explicitly preserve exact archive before native navigation confirmation.
   ctx.storage_state(path=str(OUT/('pre-skip-'+str(q['cursor'])+'.json')))
   r['dialogs']=[]
   def dialog(d):
    r['dialogs'].append({'type':d.type,'message':d.message})
    if d.type=='confirm' and '离开可能丢失草稿' in d.message:d.accept()
    else:d.dismiss()
   p.once('dialog',dialog);click('topicSkip')
  else:break
  p.wait_for_timeout(700)
  r['afterNavigation']={'state':p.evaluate('()=>({view,topicActive,match:topicSessionMatches(),frontier:topicFrontier(),cursor:topicSession()?.cursor})'),'current':cur(),'controls':controls_actual()};save()
  if r['afterNavigation']['state']['view']!='competition':break
  if cur()['id']==q['id']:break
  continue
 x['oldExact']=preserve(base,read);x['disposition']='NO_NATIVE_UNEXPOSED_TWO_ROUTE_ITEM_AT_REMAINING_CURSOR';save();return None
def process():
 return p.evaluate("""()=>{let {state:s,graph:g}=reasoningState(playerTask()),n=ReasoningSession.current(s,g);return {routeId:s.routeId,active:n?.id||null,prompt:n?.prompt||null,choices:n?.choices||null,completed:s.completed,processVerified:s.processVerified,processEvidenceScope:s.processEvidenceScope,feedback:s.feedback,nodes:g.routes.find(r=>r.id===s.routeId)?.nodes.map(v=>({id:v.id,prompt:v.prompt}))}}""")
def method_trial(q,route):
 base=raw(KEY);read=events(RKEY);navigate_resume();assert cur()['id']==q['id'] and cur()['signature']==q['signature']
 vals,answer,why=derive(q);r={'routeId':route,'derivation':why,'initial':cap(route+'-before'),'nodes':[]}
 x.setdefault('methods',[]).append(r);save()
 click('reasoningOpen')
 btn=p.locator(f'[data-action=reasoningRoute][data-code="{route}"]:visible');assert btn.count()==1
 btn.click();ready(p)
 for i in range(15):
  v=process();node=v['active']
  if node is None:break
  assert node in vals,(node,v['prompt'],q['prompt'])
  value=str(vals[node]);a={'nodeId':node,'prompt':v['prompt'],'input':value};r['nodes'].append(a);save()
  if v['choices']:
   z=p.locator(f'[data-action=reasoningChoice][data-code="{value}"]:visible')
   assert z.count()==1,(v['choices'],value);z.click();ready(p)
  else:
   z=p.locator('[data-competition-input=reasoning]:visible');assert z.count()==1;z.fill(value);ready(p)
  click('reasoningCheck');after=process();a['after']=after
  assert node in after['completed'] and after['completed'][node]['providedBy']!='system',after
  save()
 r['finalProcess']=process();assert r['finalProcess']['processVerified'],r['finalProcess']
 r['verifiedScreen']=cap(route+'-verified');r['oldExact']=preserve(base,read);assert all(r['oldExact'].values())
 # This is guided-scaffold acceptance, not new unassisted first-answer credit.
 # Preserve each fork before final answer rather than duplicating existing math grading.
 r['noFinalSubmission']=raw(KEY)['competition']['attempts']==base['competition']['attempts']
 assert r['noFinalSubmission'];save()
 return r
def challenge():
 base=raw(KEY);read=events(RKEY);s=base['topicPractice']['session'];assert s['id']=='1796097632454-4b1cgb'
 navigate_resume();q=cur()
 x['before']=q;x['beforeScreen']=cap('challenge-archive-restored');x['beforeOffer']=p.evaluate("()=>topicChallengeOffer()");save()
 # Resume advances past the prior three passed rows. One NEW unexposed answer is needed to
 # recreate the real challenge offer; this is not accumulation of routine score credit.
 if not q['passed']:
  assert q['session']==s['id'] and q['history']['attempted']==False and not q['history']['hinted'] and not q['history']['solutionViewed'],q
  qq=current();val,why=solve(qq);x['trigger']={'id':q['id'],'value':val,'derivation':why};save()
  n=len(raw(KEY)['competition']['attempts']);fill_main(val);click('check')
  p.wait_for_function("()=>topicCurrent()?.passed===true",timeout=15000)
  p.wait_for_timeout(700)
  events_after=raw(KEY)['competition']['attempts'];assert len(events_after)==n+1
  x['trigger']['event']=events_after[-1];assert events_after[-1]['firstAttempt'] and events_after[-1]['firstCorrect'] and events_after[-1]['strategyIndependent']
  x['trigger']['after']=cur();x['trigger']['offer']=p.evaluate("()=>topicChallengeOffer()");save()
 c=loc(p,'topicChallenge')
 if c.count() and c.first.is_enabled():
  old=cur();click('topicChallenge');new=cur();x['afterChallenge']=new;x['newScreen']=cap('native-higher-stage')
  x['structuralChange']=old['recipe']['familyId']!=new['recipe']['familyId'] and old['signature']!=new['signature'];x['strategySource']=new.get('topics')
  x['higherLevel']=new['level']>old['level'];x['nativeChallenge']=old['id']!=new['id'] and x['higherLevel'] and x['structuralChange']
  x['decision']='Native challenge supply observed, separate from independent T2/T3 proof; no new first submission.'
 else:x['decision']='No native challenge control at exact restored cursor; no forced eligibility or replay.'
 x['oldExact']=preserve(base,read);save()
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob(os.environ['D_STORAGE_NAME']));x['archiveSha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();x['identityBefore']=ident2();ready_profile(p);save()
  if CASE=='challenge':
   challenge();ctx.storage_state(path=str(OUT/'challenge-storage.json'))
  else:
   q=candidate()
   if q:
    # Exact single cold task baseline, two isolated copies; not a fabricated switch in one persisted history.
    frozen=ctx.storage_state();(OUT/'method-cold-storage.json').write_text(json.dumps(frozen))
    ctx.close()
    for route in q['allowed'][:2]:
     trial=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=frozen);p=trial.new_page();ready_profile(p)
     method_trial(q,route);trial.storage_state(path=str(OUT/(route+'-storage.json')));trial.close()
    x['twoAcceptedMethods']=len(x['methods'])==2 and all(m['finalProcess']['processVerified'] for m in x['methods'])
    ctx=b.new_context();p=ctx.new_page()
   else:ctx.storage_state(path=str(OUT/'method-search-storage.json'))
  x['identityAfter']=ident2();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('remaining-cursor-error');ctx.storage_state(path=str(OUT/'residual-error-storage.json'))
 except:pass
finally:save();srv.shutdown()
