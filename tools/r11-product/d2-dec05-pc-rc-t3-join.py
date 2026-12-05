"""Join exact P-C T3 response and existing R-C paused reading archive through actual normal navigation.
No repeat of main, reading answers, voice or fatigue; preserve event histories and capture both channels."""
from pathlib import Path
import json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'rows':[]}
def save(): (OUT/'d2-dec05-pc-rc-t3-join.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def checkpoint(label):
 ctx.storage_state(path=str(OUT/(label+'-storage.json')));ctx.storage_state(path=str(OUT/'pc-rc-t3-latest-storage.json'));save()
def mark(label):
 v={'label':label,'mathSession':raw(KEY).get('topicPractice',{}).get('session'),'readingSession':raw(RKEY).get('session'),'visible':p.locator('#app').inner_text(),'ui':cap(label),'oldExact':old_exact(base,rd)}
 x['rows'].append(v);save();assert all(v['oldExact'].values());return v
def confirm_empty(d):
 x.setdefault('dialogs',[]).append({'type':d.type,'message':d.message})
 if d.type=='confirm' and '本题有未提交或尚未确认保存的内容' in d.message:d.accept()
 else:d.dismiss()
def reach():
 math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 v=full();x.setdefault('resume',[]).append(current())
 if v['id']!='COMP-F171AA62':
  assert v['cursor']==4 and v['work']['scopes']['main']['answerState']=='editing'
  w=v['work']['scopes']['main'];assert not w['attemptIds'] and not w['input'].get('raw') and not w['input'].get('selectedOptionId') and not w['help']['revealedHintIds'] and not w['help']['solutionSeen']
  checkpoint('untouched-next')
  p.on('dialog',confirm_empty);q=loc(p,'topicPrevious');assert q.count() and q.first.is_enabled();q.first.click();ready(p);p.remove_listener('dialog',confirm_empty)
 v=full();assert v['id']=='COMP-F171AA62' and v['cursor']==3 and v['work']['scopes']['main']['answerState']=='correct';return v
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('t3-native-latest-storage.json'))
  hashes={'chromium':'a406b817eb052eb31a41d4b0d0be0bfa4fe2619b7cadf1fcf135193015d5ecbc','webkit':'1214dae73c591d46df6cc28b9334e6187262671cdf0e0856dfb66a7d5ced0f7d'}
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest();assert x['archiveSHA256']==hashes[ENGINE]
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);read0=raw(RKEY)['session'];ss=base['topicPractice']['session'];n=len(base['competition']['attempts']);e=len(base['competition']['extensions'])
  assert ss['items'][3]['taskId']=='COMP-F171AA62' and ss['items'][3]['passed'] and len(ss['declaredSkillIds'])==75
  assert read0['id']=='mx0gujw0-w2cgv0wm-session-6' and read0['day']==64
  ev=base['competition']['attempts'][-1];assert ev['taskId']=='COMP-F171AA62' and ev['correct'] and ev['firstAttempt'] and ev['strategyIndependent']
  # Read-only original R-C start state, normal visible reading entry and same saved session.
  reading_home(p);mark('rc-entry')
  q=loc(p,'rdResume');assert q.count() and q.first.is_enabled();q.first.click();rdready(p)
  cur=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c?.question?.id,material:c?.material?.id,prompt:c?.question?.prompt,session:window.__AMC8_ReadingRuntime.engine().snapshot().session}}")
  x['readingRestored']=cur;assert raw(RKEY)['session']['id']==read0['id'] and raw(RKEY)['session']['day']==64
  mark('rc-exact-resume');checkpoint('rc-resumed')
  # No answer/hint/voice actions. Use visible return-to-math or normal home navigation.
  hit=[q for q in p.locator('#app [data-action]:visible').all() if norm(rdclean(q))==norm('回到数学') and q.is_enabled()]
  if len(hit)==1:hit[0].click();ready(p)
  else:p.locator('header [data-action=home]:visible').first.click();ready(p)
  x['after']=reach();mark('pc-t3-restored');checkpoint('pc-restored')
  assert x['after']['attempts']==base['competition']['attempts'] and x['after']['extensions']==base['competition']['extensions']
  assert raw(KEY)['topicPractice']['session']['id']==ss['id'] and raw(KEY)['topicPractice']['session']['declaredSkillIds']==ss['declaredSkillIds']
  x['readNewAttempts']=[a for k,a in events(RKEY).items() if k not in rd and a.get('type')=='attempt'];assert not x['readNewAttempts']
  x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['status']='EXACT_RC_PC_T3_CROSS_MODULE_LINK';checkpoint('final');ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');checkpoint('error')
 except:pass
finally:save();srv.shutdown()
