"""Continue exact saved P-C tenth editing slot. Functional completion only, not unseen structure/T2/T3."""
from pathlib import Path
import json, hashlib, traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'errors':[],'scope':'P-C tenth original functional completion; no T2/T3 or new whole-contract credit'}
def save(): (OUT/'d2-dec05-pc-final-slot.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('pc-last-next-storage.json'))
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  assert x['archiveSHA256']=={'chromium':'ae60531b8fae7ca84939264cbefa99468c5ae67d083718c5003987e6d0fe58f1','webkit':'36c1872051f7f04786eaa6891930c19288fd89b907bfbc4838a1d9e5ea610bc6'}[ENGINE]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session']
  assert ss['id']=='1796101263393-h6vhcu' and ss['cursor']==9 and ss['items'][9]['taskId']=='COMP-C41E5837' and not ss['items'][9]['passed']
  assert len(base['competition']['attempts'])==26 and len(base['competition']['extensions'])==2
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  x['before']=current();x['beforeUI']=cap('pc-tenth-editing');save()
  assert x['before']['id']=='COMP-C41E5837' and x['before']['answerState']=='editing' and not x['before']['help']['solutionSeen'] and not x['before']['help']['revealedHintIds']
  assert '21' in x['before']['prompt'] and '88' in x['before']['options'] and '宽 1' in x['before']['prompt']
  x['derivation']='(21+2)^2-21^2=529-441=88; same family earlier, functional transit only'
  enter('88');click('check');ready(p)
  n=raw(KEY);a=n['competition']['attempts'];x['newEvent']=a[26:];x['after']=current();x['afterUI']=cap('pc-tenth-checked');x['oldExact']=old_exact(base,rd);save()
  assert len(a)==27 and a[-1].get('correct') and a[-1].get('firstAttempt') and all(x['oldExact'].values())
  assert n['competition']['extensions']==base['competition']['extensions']
  x['sameDeclaration']=n['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds'];assert x['sameDeclaration']
  q=loc(p,'next');x['nextControl']={'count':q.count(),'enabled':bool(q.count() and q.first.is_enabled())}
  if x['nextControl']['enabled']:
   q.first.click();ready(p)
  x['endUI']=cap('pc-tenth-end');x['endSession']=raw(KEY)['topicPractice'].get('session');x['finalOldExact']=old_exact(base,rd);assert all(x['finalOldExact'].values())
  assert len(raw(KEY)['competition']['attempts'])==27 and raw(KEY)['competition']['extensions']==base['competition']['extensions']
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  x['status']='OBSERVED_FUNCTIONAL_FINAL_SLOT'
  ctx.storage_state(path=str(OUT/'pc-final-slot-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error')
 except:pass
finally:save();srv.shutdown()
