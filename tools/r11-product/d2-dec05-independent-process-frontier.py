"""Exact completed P-C profile: fresh normal supply, independent process before answer.
No routine correct submission, no skipping, no scope change; no hidden answer/solution use."""
from pathlib import Path
import json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'contracts':['D1:M13','D1:R25','D1:MT-16','D2:M10'],'sourceRun':47477823567,'steps':[],'errors':[]}
def save(): (OUT/'d2-dec05-independent-process-frontier.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def visible_controls():
 return p.evaluate("""()=>[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled}))""")
def snapstep(label):
 q=current();r={'label':label,'current':q,'controls':visible_controls(),'work':full()['work'],'oldExact':old_exact(base,rd),'shot':cap(label)}
 x['steps'].append(r);assert all(r['oldExact'].values());ctx.storage_state(path=str(OUT/(label+'-storage.json')));save();return r
def profile():
 return p.evaluate("""()=>{let s=topicSession();return {session:s?.id,skills:s?.declaredSkillIds,source:s?.sourceIds,topics:s?.topicIds,level:s?.difficulty}}""")
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('final-storage.json'))
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd=events(RKEY);s0=base['topicPractice']['session'];n=len(base['competition']['attempts'])
  assert len(s0['items'])==10 and all(i.get('passed') or i.get('autoExcluded') for i in s0['items'])
  x['originalProfile']={k:s0.get(k) for k in ['id','declaredSkillIds','sourceIds','topicIds','difficulty']};x['oldAttempts']=n
  math_home(p);q=loc(p,'topicStart');assert q.count() and q.first.is_enabled(),visible_controls();q.first.click();ready(p)
  r=snapstep('new-group-cold');t=r['current'];s1=raw(KEY)['topicPractice']['session'];x['newProfile']=profile()
  assert s1['id']!=s0['id'] and all(s1.get(k)==s0.get(k) for k in ['declaredSkillIds','sourceIds','topicIds'])
  assert t['answerState']=='editing' and t['eligibility']['eligible'] and t['id'] not in [i.get('taskId') for i in s0['items']]
  exposure=p.evaluate("()=>CompetitionIdentity.exposure(saved.competition,playerTask(),'main')");x['exposure']=exposure
  assert not any(exposure.get(k) for k in ['attempted','hinted','solutionViewed','uncertain'])
  x['modelSupported']=p.evaluate("()=>!!CompetitionModelWorkspace.contract(playerTask(),'main')")
  x['diagram']=p.evaluate("""()=>[...document.querySelectorAll('#app .competition-diagram,#app figure')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,rect:e.getBoundingClientRect().toJSON()}))""")
  try: val,why=solve(t);x['independentDerivation']={'value':str(val),'reason':str(why)}
  except Exception as e: x['solverUnsupported']=str(e);val=None
  if val is not None and not x['modelSupported']:
   # Preserve independent explanation via actual visible notes; do not count answer.
   q=p.locator('summary:visible').filter(has_text='记下我的思路')
   if q.count():q.first.click()
   q=p.locator('[data-competition-input=notes]:visible');assert q.count()==1,visible_controls()
   note=str(why)+'；目标值：'+str(val)
   q.fill(note);p.wait_for_timeout(250);r=snapstep('independent-notes-entered')
   assert len(raw(KEY)['competition']['attempts'])==n
   # Exact self-authored note must survive normal exit/resume and refresh.
   p.reload(wait_until='domcontentloaded');ready(p);math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
   assert current()['id']==t['id'];q=p.locator('summary:visible').filter(has_text='记下我的思路')
   if q.count() and not p.locator('[data-competition-input=notes]:visible').count():q.first.click()
   z=p.locator('[data-competition-input=notes]:visible');assert z.count()==1
   x['noteExactAfterRefresh']=z.input_value()==note;assert x['noteExactAfterRefresh'];snapstep('notes-restored')
   x['disposition']='INDEPENDENT_DRAFT_RESTORED_MODEL_UNSUPPORTED_NO_FINAL_SUBMISSION'
  elif x['modelSupported']:
   x['disposition']='FRESH_NATIVE_STRUCTURED_PROCESS_FRONTIER_READY_NO_ANSWER'
  else:x['disposition']='PROMPT_REQUIRES_MANUAL_INDEPENDENT_DERIVATION_NO_SUBMISSION'
  assert len(raw(KEY)['competition']['attempts'])==n
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  ctx.storage_state(path=str(OUT/'final-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try: x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'error-storage.json'));cap('error')
 except:pass
finally:save();srv.shutdown()
