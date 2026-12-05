"""Exact saved A/B variation: test actual method-exposure classification, then capture next unseen task. No repeat of main."""
from pathlib import Path
import json,re,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'steps':[]}
def save(): (OUT/'d2-dec05-ab-variant.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def exposure(kind):
 return p.evaluate("kind=>CompetitionIdentity.exposure(saved.competition,playerTask(),kind)",kind)
def mark(label):
 f=full()
 row={'label':label,'current':current(),'work':f['work'],'newAttempts':f['attempts'][n:],'newExtensions':f['extensions'][e:],'oldExact':old_exact(base,rd),'ui':cap(label)}
 x['steps'].append(row);save();assert all(row['oldExact'].values());return row
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('ab-intervention-storage.json'))
  cfg={'vara':('1796097632454-4b1cgb',3,'COMP-1DB721F0',51,3),'varb':('1796097631753-ysrtxr',6,'COMP-4D67A2EE',31,7)}
  hashes={('vara','chromium'):'4501855c8c39c81bae0d07c98df010e42865ee5ee03695d4df707049768d7b3f',('vara','webkit'):'54772cc0dd777f8c6e329506b1b4c6d982048de4cfaa5e8488c2008807de0297',('varb','chromium'):'5398fa3549bd226c0daab774810c02ff11dc3be2d4d85a2c847f866a5d47433d',('varb','webkit'):'38faa553262047e0363d29feff0e1adab84fe432e58db17af68f05ee0f58c393'}
  sid,cur,tid,main,digit=cfg[CASE]
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest();assert x['archiveSHA256']==hashes[(CASE,ENGINE)]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  assert ss['id']==sid and ss['cursor']==cur and ss['items'][cur]['taskId']==tid
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  x['resumeCursor']=full()['cursor'];x['resumeTask']=full()['id']
  if full()['id']!=tid:
   # Native resume has already created an untouched next slot. Preserve it before leaving.
   v0=full();x['autoAdvanced']=current();x['autoAdvancedWork']=v0['work'];save()
   assert v0['cursor']==cur+1 and v0['work']['scopes']['main']['answerState']=='editing'
   w0=v0['work']['scopes']['main'];assert not w0['attemptIds'] and not w0['input'].get('raw') and not w0['input'].get('selectedOptionId') and not w0['help']['revealedHintIds'] and not w0['help']['solutionSeen']
   x['navigationDialogs']=[]
   def confirm_empty(d):
    x['navigationDialogs'].append({'type':d.type,'message':d.message})
    if d.type=='confirm' and '本题有未提交或尚未确认保存的内容' in d.message:d.accept()
    else:d.dismiss()
   p.on('dialog',confirm_empty)
   q=loc(p,'topicPrevious');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
   p.remove_listener('dialog',confirm_empty)
   x['afterPrevious']=current();save()
  assert full()['id']==tid and full()['cursor']==cur
  if not p.locator('#app [data-competition-input=extension]:visible').count():
   q=loc(p,'competitionIndependentVariation');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  v=full()['work']['scopes']['variation:condition-transfer'];assert v['answerState']=='editing' and not v['attemptIds'] and not v['help']['revealedHintIds'] and not v['help']['solutionSeen']
  x['beforeExposure']=exposure('extension');mark('variant-editing')
  prompt=p.evaluate("()=>playerTask().competition.extension.prompt")
  assert prompt==f'改为在原数前面添 {digit}，新数比原数大多少？'
  x['derivation']=f'{100*digit+main}-{main}={100*digit}';x['prompt']=prompt
  q=p.locator('#app [data-competition-input=extension]:visible');assert q.count()==1;q.fill(str(100*digit));click('competitionExtensionCheck');p.wait_for_timeout(400);mark('variant-checked')
  a=raw(KEY)['competition']['extensions'];assert len(a)==e+1 and a[-1]['correct'] and a[-1]['firstAttempt'];x['event']=a[-1]
  x['exposureClassConsistent']=not (x['beforeExposure']['relatedMethod']['recent'] and a[-1].get('independent'))
  x['relatedMethodRecentAtSubmit']=a[-1].get('relatedMethodExposure',{}).get('recent')
  assert len(raw(KEY)['competition']['attempts'])==n
  ctx.storage_state(path=str(OUT/'ab-variant-complete-storage.json'));save()
  q=loc(p,'next');x['nextControl']={'count':q.count(),'enabled':bool(q.count() and q.first.is_enabled())}
  if x['nextControl']['enabled']:
   q.first.click();ready(p);t=current();x['next']=t;mark('next-editing')
   if t['id'] and t['id']!=tid:
    x['nextExposure']=exposure('main');x['nextVariantExposure']=exposure('extension')
    x['oldFamilyStructures']=p.evaluate("()=>saved.competition.attempts.map(a=>({taskId:a.taskId,signature:a.signature,structureKey:a.structureKey,familyId:a.recipe?.familyId}))")
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values());assert len(raw(KEY)['competition']['attempts'])==n and len(raw(KEY)['competition']['extensions'])==e+1
  x['declarationExact']=raw(KEY)['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds'];assert x['declarationExact']
  x['status']='VARIANT_CLASSIFICATION_AND_NEXT_OBSERVED'
  ctx.storage_state(path=str(OUT/'ab-next-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');ctx.storage_state(path=str(OUT/'ab-variant-error-storage.json'))
 except:pass
finally:save();srv.shutdown()
