"""Continue exact archived P-A and P-B unsubmitted numberAppend. Native preflight, meaningful legal wrong input only; no forced state."""
from pathlib import Path
import json,re,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-ab-intervention.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def exposure(kind):
 return p.evaluate("kind=>CompetitionIdentity.exposure(saved.competition,playerTask(),kind)",kind)
def mark(label):
 f=full();row={'label':label,'current':current(),'work':f['work'],'newAttempts':f['attempts'][n:],'newExtensions':f['extensions'][e:],'mainExposure':exposure('main'),'variantExposure':exposure('extension'),'oldExact':old_exact(base,rd),'ui':cap(label)}
 x['steps'].append(row);save();assert all(row['oldExact'].values());return row
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('residual44-storage.json'))
  cfg={'vara':('1796097632454-4b1cgb',2,'COMP-1DB721F0',51,3,'04a476dc2d6f58653baa9ef5b7ec87c395f559001f86cb3a5a178e9c00fe804c'),'varb':('1796097631753-ysrtxr',5,'COMP-4D67A2EE',31,7,'22aefd4534b35c4bc126fdd567313e6527fb3a296d4c1b9783aa4f36541502f0')}[CASE]
  sid,cur,tid,expected,digit,digest=cfg
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest();assert x['archiveSHA256']==digest
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  assert ss['id']==sid and ss['cursor']==cur and ss['items'][cur+1]['taskId']==tid and not ss['items'][cur+1]['passed']
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  t=current()
  if t['cursor']==cur:
   q=loc(p,'next');assert q.count() and q.first.is_enabled();q.first.click();ready(p);t=current()
  assert t['id']==tid and t['cursor']==cur+1 and t['answerState']=='editing' and t['eligibility']['eligible']
  assert not t['help']['revealedHintIds'] and not t['help']['solutionSeen']
  assert '末尾添上数字' in t['prompt'] and '比原数大' in t['prompt']
  d,g=map(int,re.findall(r'\d+',t['prompt'])[-2:]);assert d==digit and (g-d)==9*expected
  x['derivation']=f'新数10n+{d}，差9n+{d}={g}，原数{expected}。'
  x['actualOptions']=t['options'];mark('unsubmitted')
  options=set()
  for v in t['options']:
   try:options.add(F(norm(v)))
   except:pass
  # Exact mathematical wrong relations first; explicit rounding/arithmetical errors are weaker evidence.
  candidates=[(F(g,9),'omit appended digit in 9n+d=g'),(F(g-d,10),'confuse difference with appended total: 10n+d=g'),(F(g+d,9),'move added digit to wrong side: 9n-d=g'),(F(round(F(g,9))),'omit appended digit and round nonintegral result'),(F(round(F(g-d,10))),'use tenfold instead of ninefold and round'),(F(round(F(g+d,9))),'wrong sign for appended digit and round')]
  x['candidateRelations']=[{'value':str(v),'reason':why,'legal':not options or v in options,'wrong':v!=expected} for v,why in candidates]
  hit=next(((v,why) for v,why in candidates if v!=expected and v.denominator==1 and (not options or v in options)),None)
  # A separate ordinary arithmetic slip can still test response/retry, but never be counted as structural diagnosis.
  if hit is None:
   hit=next(((v,why) for v,why in [(F(expected+1),'quotient calculation off by one (arithmetic slip only)'),(F(expected-1),'quotient calculation off by one (arithmetic slip only)')] if not options or v in options),None)
  if hit is None:
   x['status']='NO_REPRESENTABLE_DESIGNED_ERROR'
  else:
   v,why=hit;x['stimulus']={'value':str(v),'reason':why,'structuralClaim':False};save()
   fill_main(str(v));click('check');mark('wrong-first')
   a=raw(KEY)['competition']['attempts'];assert len(a)==n+1 and not a[-1]['correct'] and a[-1]['firstAttempt']
   click('competitionHint');mark('H1')
   q=loc(p,'competitionHintMore')
   if q.count() and q.first.is_enabled():
    q.first.click();ready(p);mark('H2')
   else:x['H2Unavailable']=True
   assert not full()['work']['scopes']['main']['help']['solutionSeen']
   fill_main(str(expected));click('check');p.wait_for_function("()=>topicCurrent()?.passed===true",timeout=15000);mark('corrected')
   a=raw(KEY)['competition']['attempts'];assert len(a)==n+2 and a[-1]['correct'] and not a[-1]['firstAttempt']
   x['postRepairExposure']=exposure('extension')
   q=loc(p,'competitionIndependentVariation');x['variantControl']={'count':q.count(),'enabled':bool(q.count() and q.first.is_enabled())}
   if x['variantControl']['enabled']:
    q.first.click();ready(p);p.wait_for_function("()=>Boolean(document.querySelector('[data-competition-input=extension]'))",timeout=15000)
    x['variant']=p.evaluate("()=>{let t=playerTask(),v=t.competition.extension;return {prompt:v.prompt,kind:v.kind,key:v.key,signature:competitionVariationSignature(t)}}")
    mark('variant-visible')
    # Never infer independent or T2/T3 from changed numbers. Preserve untouched variant unless derivation explicitly recognized.
   x['status']='WRONG_HINT_REPAIR_OBSERVED'
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  x['declarationExact']=raw(KEY)['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds'];assert x['declarationExact']
  ctx.storage_state(path=str(OUT/'ab-intervention-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');ctx.storage_state(path=str(OUT/'ab-intervention-error-storage.json'))
 except:pass
finally:save();srv.shutdown()
