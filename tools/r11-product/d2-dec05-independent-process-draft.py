"""Resume exact native fresh oppositeScale editing frontier; only self-authored process and persistence.
No final answer submission, no guidance or answer reveal, no change of profile."""
from pathlib import Path
import json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'contracts':['D1:M13','D1:R25','D1:MT-16','D2:M10'],'sourceRun':47484090648,'steps':[],'errors':[]}
def save(): (OUT/'d2-dec05-independent-process-draft.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def capture(label):
 q=current();w=full()['work'];m=w['scopes']['main']['model']
 row={'label':label,'current':q,'work':w,'model':m,'oldExact':old_exact(base,rd),'noAnswer':raw(KEY)['competition']['attempts']==base['competition']['attempts'],'exposure':p.evaluate("()=>CompetitionIdentity.exposure(saved.competition,playerTask(),'main')"),'visible':p.locator('#app').inner_text(),'shot':cap(label)}
 assert all(row['oldExact'].values()) and row['noAnswer']
 x['steps'].append(row);ctx.storage_state(path=str(OUT/(label+'-storage.json')));save();return row
def resume():
 math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 assert current()['id']=='COMP-BA0D926E'
def open_model():
 if not p.locator('[data-competition-input=relation]:visible').count():click('competitionModelToggle');ready(p)
def open_note():
 q=p.locator('summary:visible').filter(has_text='记下我的思路')
 if not p.locator('[data-competition-input=notes]:visible').count() and q.count():q.first.click()
 return p.locator('[data-competition-input=notes]:visible')
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('final-storage.json'));x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()),record_video_dir=str(OUT/'video'))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd=events(RKEY);n=len(base['competition']['attempts'])
  resume();r=capture('cold-resumed');t=r['current'];assert '8/4' in t['prompt'] and '40' in t['prompt'] and '面积保持不变' in t['prompt']
  assert t['answerState']=='editing' and t['eligibility']['allowedRouteIds']==['representative-area']
  assert not any(r['exposure'].get(k) for k in ['attempted','hinted','solutionViewed','uncertain'])
  assert not r['exposure']['relatedMethod']['recent']
  note='面积=长×宽。新长是原长的8/4=2倍，面积保持不变，所以新宽=原宽÷2=40÷2=20。回代：2×20=40，面积不变。'
  relation='新宽=原宽/(8/4)'
  x['independentDerivation']=note;x['targetRelation']=relation
  open_model()
  selected=[]
  for skill in ['G01.03','R01.04','A02.05']:
   q=p.locator('[data-action=competitionTool][data-code="'+skill+'"]')
   if q.count()==1:
    parent=q.locator('xpath=ancestor::details[1]')
    if parent.count() and parent.get_attribute('open') is None:parent.locator('summary').first.click()
    if q.is_visible() and q.is_enabled():q.click();ready(p);selected.append(skill)
  x['toolsSelectedByActualControls']=selected
  q=p.locator('[data-competition-input=relation]:visible');assert q.count()==1;q.fill(relation);click('competitionRelationCheck');ready(p)
  r=capture('self-authored-relation-checked')
  x['actualRelationFeedback']=r['model'].get('feedback');x['verifiedRelations']=r['model'].get('relations');x['processVerified']=r['model'].get('processVerified')
  assert not x['processVerified'],'Unsupported model must not promote draft'
  q=open_note();assert q.count()==1;q.fill(note);p.wait_for_timeout(300);r=capture('independent-note-entered')
  p.reload(wait_until='domcontentloaded');ready(p);resume();open_model()
  q=p.locator('[data-competition-input=relation]:visible');x['relationExactAfterRefresh']=q.count()==1 and q.input_value()==relation
  q=open_note();x['noteExactAfterRefresh']=q.count()==1 and q.input_value()==note
  r=capture('independent-process-restored')
  x['toolsExactAfterRefresh']=r['model'].get('selectedSkillIds')==x['steps'][-2]['model'].get('selectedSkillIds')
  assert x['relationExactAfterRefresh'] and x['noteExactAfterRefresh'] and x['toolsExactAfterRefresh']
  assert not any(r['exposure'].get(k) for k in ['attempted','hinted','solutionViewed','uncertain']) and not r['exposure']['relatedMethod']['recent']
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  x['disposition']='ACTUAL_INDEPENDENT_DRAFT_PRESERVED_BUT_STRUCTURED_VERIFICATION_UNSUPPORTED_NO_ANSWER'
  ctx.storage_state(path=str(OUT/'final-storage.json'));save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'error-storage.json'));cap('error')
 except:pass
finally:save();srv.shutdown()
