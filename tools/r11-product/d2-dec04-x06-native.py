"""Exact X06 P-C x R-A isolated profile composition, native read access before a genuinely new math task.
No previously completed answer replays; software speech trace only, acoustic acceptance excluded."""
import json,os,hashlib,traceback,copy
from pathlib import Path
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'errors':[]}
def save(): (OUT/'d2-x06-native.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def item(st,key):return next(v for o in st['origins'] for v in o['localStorage'] if v['name']==key)
try:
 ma=next(Path('/tmp/d-math').rglob('method-cold-storage.json'));ra=next(Path('/tmp/d-reading').rglob('d2-dec01-storage.json'));m=json.loads(ma.read_text());r=json.loads(ra.read_text())
 x['mathArchiveSHA256']=hashlib.sha256(ma.read_bytes()).hexdigest();x['readingArchiveSHA256']=hashlib.sha256(ra.read_bytes()).hexdigest()
 base=json.loads(item(m,KEY)['value']);reading=json.loads(item(r,RKEY)['value']);assert base['topicPractice']['session']['id']=='1796101263393-h6vhcu' and reading['session']['id']=='mx4556a2-baq9dbw7-session-1'
 # Original X06 permits separately frozen math/reading starting states, isolated copy only.
 item(m,RKEY)['value']=item(r,RKEY)['value']
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  ctx=b.new_context(viewport={'width':1024,'height':768},storage_state=m,record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  ctx.add_init_script("""(()=>{const calls=[];window.__d2Voice=calls;let pending=null;const v={name:'D2 test zh-CN',lang:'zh-CN',voiceURI:'d2-test',localService:true,default:true};const speech={getVoices:()=>[v],speak(u){pending=u;calls.push({action:'speak',text:u.text});},cancel(){calls.push({action:'cancel',pending:pending?.text||null});pending=null;},pause(){calls.push({action:'pause'})},resume(){calls.push({action:'resume'})},get speaking(){return !!pending},get pending(){return false},get paused(){return false},addEventListener(){},removeEventListener(){}};Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(text){this.text=text}},configurable:true});Object.defineProperty(window,'speechSynthesis',{value:speech,configurable:true});})()""")
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);rd0=events(RKEY);b0=raw(KEY);assert all(old_exact(base,{e['id']:e for e in reading['events']}).values())
  reading_home(p);q=loc(p,'rdResume')
  if q.count() and q.first.is_enabled():q.first.click();rdready(p)
  x['readingBefore']=cap('original-r-a-reading');x['readingStateBefore']=raw(RKEY)['session'];save()
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  old=current();assert old['id']=='COMP-8262DBA3' and old['cursor']==8
  # This exact cold math task was independently accepted in separate runs; don't repeat it.
  x['skippedPriorAccepted']=old;ctx.storage_state(path=str(OUT/'before-skip-storage.json'))
  def dialog(d):
   x['skipDialog']={'type':d.type,'message':d.message};d.accept() if '离开可能丢失草稿' in d.message else d.dismiss()
  p.once('dialog',dialog);click('topicSkip');p.wait_for_timeout(500)
  q=current();x['newMath']=q;x['newScreen']=cap('x06-new-math-cold');save()
  assert q['id'] and q['id']!=old['id'] and q['cursor']>old['cursor'] and q['session']==old['session'] and q['answerState']=='editing'
  assert p.evaluate("()=>SourceCatalog.profile(topicSession()).declaredSkillIds")==base['topicPractice']['session']['declaredSkillIds']
  assert q['eligibility']['eligible'] if 'eligible' in q['eligibility'] else bool(q['eligibility']['allowedRouteIds'])
  x['history']=p.evaluate("()=>CompetitionIdentity.exposure(saved.competition,playerTask())");assert not x['history']['attempted'] and not x['history']['hinted'] and not x['history']['solutionViewed']
  bwork=full();x['beforeHelp']=bwork['work']['scopes']['main']['help'];z=loc(p,'competitionRead');assert z.count() and z.first.is_enabled();z.first.click();ready(p)
  x['speechTrace']=p.evaluate("()=>window.__d2Voice");x['speechScreen']=cap('x06-access-read');x['afterReadHelp']=full()['work']['scopes']['main']['help']
  assert x['beforeHelp']==x['afterReadHelp'] and full()['attempts']==bwork['attempts'];save()
  assert any(t['action']=='speak' and t.get('text') for t in x['speechTrace'])
  # Independent solver reads ONLY visible problem and options, not key or stored task answer.
  try: val,why=solve(q)
  except Exception as e:
   x['disposition']='COLD_ACCESS_REACHED_NEEDS_INDEPENDENT_DERIVATION';x['solverGap']=repr(e);ctx.storage_state(path=str(OUT/'x06-read-cold-storage.json'));save()
  else:
   x['derivation']={'value':val,'reason':why};save()
   n=len(raw(KEY)['competition']['attempts']);fill_main(val);click('check');p.wait_for_timeout(500)
   new=raw(KEY)['competition']['attempts'][n:];x['submission']=new;x['feedback']=cap('x06-answer');save()
   assert len(new)==1 and new[0]['taskId']==q['id'] and new[0]['firstAttempt'] and new[0]['firstCorrect'] and new[0]['strategyIndependent'] and not new[0]['hinted'] and not new[0]['priorSolutionViewed']
   x['disposition']='NATIVE_ACCESS_ONLY_AND_NEW_INDEPENDENT_FIRST';reading_home(p);z=loc(p,'rdResume')
   if z.count() and z.first.is_enabled():z.first.click();rdready(p)
   x['readingAfter']=cap('x06-return-r-a');x['readingStateAfter']=raw(RKEY)['session']
  x['oldExact']=old_exact(base,rd0);assert all(x['oldExact'].values());x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'x06-final-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
