"""New error intervention on a separate exact archived P-C fork; no replay of signed cold answers, no overwrite of completed original group."""
from pathlib import Path
import os,json,re,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[]}
def save(): (OUT/'d2-dec05-topology-repair.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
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
def state(label):
 t=full();m=t['work']['scopes']['main'];row={'label':label,'task':t['id'],'scope':m,'visible':p.locator('#app').inner_text(),'ax':p.locator('#app').aria_snapshot(),'mainExposure':exposed('main'),'extensionExposure':exposed('extension'),'attempts':t['attempts'][n:],'extensions':t['extensions'][e:],'screenshot':cap(label),'oldExact':old_exact(b0,r0)}
 x.setdefault('steps',[]).append(row);ctx.storage_state(path=str(OUT/'topology-repair-latest-storage.json'));save();assert all(row['oldExact'].values());return row
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('continuous-scaffold-storage.json'));x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  assert x['archiveSHA256']=={'chromium':'f7d9a0e23132e6c8a9163a4f165ed1e11b021d502f178704ed7dee83091619f4','webkit':'38d0d188d05029aa324bf0b51cac37d666a7f79b415e1b1869158cb79d65d551'}[ENGINE]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2()
  b0,r0,t=restore();n=len(b0['competition']['attempts']);e=len(b0['competition']['extensions'])
  assert tuple(map(int,re.findall(r'\d+',t['prompt'])))==(22,10,8,4)
  state('cold');x['stimulus']='Controlled legal off-by-one wrong answer 71, from 64+7 rather than 64+8; not a unique structural misconception or child diagnosis. Main correct 2*(22+10)+2*4=72. Separate original untouched experimental fork, not replay of original completed group.'
  opts=t['options'];x['options']=opts;save()
  if opts and not any(v.strip()=='71' for v in opts):
   x['status']='DIAGNOSTIC_INPUT_NOT_REPRESENTABLE';x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];save()
  else:
   fill_main('71');click('check');state('wrong-first')
   a=raw(KEY)['competition']['attempts'];assert len(a)==n+1 and not a[-1]['correct'] and a[-1]['firstAttempt']
   click('competitionHint');state('H1')
   q=loc(p,'competitionHintMore')
   if q.count() and q.first.is_enabled():
    q.first.click();ready(p);state('H2')
   else:x['H2Unavailable']=True
   assert not full()['work']['scopes']['main']['help']['solutionSeen']
   fill_main('72');click('check');p.wait_for_function("()=>topicCurrent()?.passed===true",timeout=15000);state('corrected')
   a=raw(KEY)['competition']['attempts'];assert len(a)==n+2 and a[-1]['correct'] and not a[-1]['firstAttempt']
   x['afterRepairExposure']=exposed('extension')
   q=loc(p,'competitionIndependentVariation');x['variantControl']={'count':q.count(),'enabled':bool(q.count() and q.first.is_enabled())};save()
   if x['variantControl']['enabled']:
    q.first.click();ready(p);p.wait_for_function("()=>Boolean(document.querySelector('[data-competition-input=extension]'))",timeout=15000)
    v=p.evaluate("()=>{let t=playerTask(),e=t.competition.extension;return {prompt:e.prompt,kind:e.kind,key:e.key,signature:competitionVariationSignature(t),scope:CompetitionWork.variationId(t)}}")
    x['variant']=v;assert '完全挖在纸片内部' in v['prompt'] and '外边界和洞口边界都计入' in v['prompt']
    x['derivation']='Outer contour 64 retained plus internal hole 2*(8+4)=24, total 88. Outer notch adds depth twice; internal hole adds entire inner perimeter. Independently computed from visible prompt, actual independence classification assessed from exposure.'
    state('variant-before');p.locator('#app [data-competition-input=extension]:visible').fill('88');click('competitionExtensionCheck');p.wait_for_timeout(400);state('variant-after')
    z=raw(KEY)['competition']['extensions'];assert len(z)==e+1 and z[-1]['correct'] and z[-1]['firstAttempt'];x['actualVariantRecord']=z[-1]
   x['oldExact']=old_exact(b0,r0);assert all(x['oldExact'].values());x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['status']='CONTINUOUS_INTERVENTION_OBSERVED'
  ctx.storage_state(path=str(OUT/'topology-repair-latest-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');ctx.storage_state(path=str(OUT/'topology-repair-error-storage.json'))
 except:pass
finally:save();srv.shutdown()
