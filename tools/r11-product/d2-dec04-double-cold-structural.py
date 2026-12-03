"""V12-MATH-09 double cold and exact T2 boundary topology change from saved P-C archive.
The ordinary answer is only the original double-cold contract stimulus, not additional score credit."""
from pathlib import Path
import os,json,re,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[]}
def save(): (OUT/'d2-double-cold-structural.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def exposed(kind):
 return p.evaluate("kind=>{let t=playerTask();return CompetitionIdentity.exposure(saved.competition,t,kind)}",kind)
def restore():
 ready_profile(p);b0=raw(KEY);r0=events(RKEY);s=b0['topicPractice']['session'];assert s['id']=='1796101263393-h6vhcu' and s['cursor']==8
 math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 t=current();assert t['id']=='COMP-8262DBA3' and t['cursor']==8 and t['answerState']=='editing' and t['eligibility']['eligible']
 x['actual']=t;x['before']={'main':exposed('main'),'variant':exposed('extension')}
 for a in x['before'].values():
  assert not a['attempted'] and not a['hinted'] and not a['solutionViewed'] and not a['uncertain'] and not a.get('relatedMethod',{}).get('recent',False),a
 x['initial']=cap('cold-main');save();return b0,r0,t
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('method-cold-storage.json'));x['archiveSha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();x['identityBefore']=ident2();save()
  b0,r0,t=restore();n=len(b0['competition']['attempts']);e=len(b0['competition']['extensions'])
  w,h,a,d=map(int,re.findall(r'\d+',t['prompt']));assert (w,h,a,d)==(22,10,8,4)
  if CASE=='main':
   val=2*(w+h)+2*d;x['derivation']='原全周64；外边长8移除又由内凹底面8补入，互消；新深边4+4加8，得72。'
   fill_main(str(val));click('check');p.wait_for_function("()=>topicCurrent()?.passed===true",timeout=15000);p.wait_for_timeout(400)
   events_after=raw(KEY)['competition']['attempts'];assert len(events_after)==n+1
   x['submission']=events_after[-1];assert x['submission']['correct'] and x['submission']['firstAttempt'] and x['submission']['strategyIndependent'] and not x['submission']['hinted']
   x['noVariantSubmission']=len(raw(KEY)['competition']['extensions'])==e;assert x['noVariantSubmission']
   x['feedback']=cap('cold-main-verified')
  elif CASE=='variant':
   # No main grade, hint, or solution in this separate exact cold archive.
   click('competitionIndependentVariation');p.wait_for_function("()=>Boolean(document.querySelector('[data-competition-input=extension]'))",timeout=15000)
   x['variationScreen']=cap('cold-structural-variation');x['visibleVariantAX']=p.locator('#app').aria_snapshot()
   t2=p.evaluate("()=>{let t=playerTask(),e=t.competition.extension;return {prompt:e.prompt,kind:e.kind,key:e.key,math:e.math,signature:competitionVariationSignature(t),scope:CompetitionWork.variationId(t)}}")
   assert '完全挖在纸片内部' in t2['prompt'] and '外边界和洞口边界都计入' in t2['prompt'],t2
   a2,d2=map(int,re.findall(r'\d+',t2['prompt']));assert (a2,d2)==(a,d)
   x['variation']=t2;x['derived']=2*(w+h)+2*(a2+d2);x['derivation']='原外边完整保留64；新增洞口是独立闭合矩形边界8+4+8+4=24；64+24=88。与外凹口替换原外边机制不同。';save()
   q=p.locator('#app [data-competition-input=extension]:visible');assert q.count()==1;q.fill(str(x['derived']));click('competitionExtensionCheck');p.wait_for_timeout(400)
   a1=raw(KEY)['competition']['extensions'];assert len(a1)==e+1
   x['submission']=a1[-1];v=x['submission'];assert v['correct'] and v['firstAttempt'] and v['independent'] and not v['hinted'] and not v['priorSolutionViewed'] and not v['relatedMainSolutionViewed'] and not v['relatedMethodExposure']['recent']
   x['noMainSubmission']=len(raw(KEY)['competition']['attempts'])==n;assert x['noMainSubmission'];x['feedback']=cap('cold-variant-verified')
  else:raise ValueError(CASE)
  x['oldExact']=old_exact(b0,r0);assert all(x['oldExact'].values());x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  ctx.storage_state(path=str(OUT/'double-cold-storage.json'));ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');ctx.storage_state(path=str(OUT/'double-cold-error-storage.json'))
 except:pass
finally:save();srv.shutdown()
