"""Remaining PATH-09 actual pending speech/rest/resume on the already completed R-A item.
No new grade, no replay of prior software stop/exit-only test, no acoustic claim."""
import os,json,hashlib,traceback
from pathlib import Path
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'errors':[],'steps':[]}
def save(): (OUT/'d2-read-pause.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def trace():
 return p.evaluate("()=>({calls:window.__d2Voice,speaking:speechSynthesis.speaking,paused:speechSynthesis.paused,pending:window.__d2Pending?.text||null})")
def step(n):
 z={'name':n,'trace':trace(),'ui':cap(n),'session':raw(RKEY).get('session')};x['steps'].append(z);save();return z
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  a=next(Path('/tmp/d-latest').rglob('x06-final-storage.json'));x['archiveSHA256']=hashlib.sha256(a.read_bytes()).hexdigest()
  ctx=b.new_context(storage_state=json.loads(a.read_text()),viewport={'width':1024,'height':768},record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  ctx.add_init_script("""(()=>{const calls=[];window.__d2Voice=calls;let pending=null,paused=false;const v={name:'trace zh-CN',lang:'zh-CN',voiceURI:'trace',localService:true,default:true};Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(t){this.text=t;this.voice=null;this.lang='zh-CN'}},configurable:true});Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[v],speak(u){pending=u;window.__d2Pending=u;calls.push({action:'speak',text:u.text});if(u.onstart)u.onstart({})},cancel(){calls.push({action:'cancel',pending:pending?.text||null});pending=null;window.__d2Pending=null;paused=false},pause(){paused=true;calls.push({action:'pause',pending:pending?.text||null})},resume(){paused=false;calls.push({action:'resume',pending:pending?.text||null})},get speaking(){return !!pending},get pending(){return false},get paused(){return paused},addEventListener(){},removeEventListener(){}},configurable:true})})()""")
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd0=events(RKEY)
  reading_home(p);rdclick('rdResume');q=step('restored-r-a')
  assert q['session']['id']=='mx4556a2-baq9dbw7-session-1'
  rdclick('rdSpeakQuestion');a0=step('spoken-question-pending');assert a0['trace']['pending']
  rdclick('rdPause');p0=step('actual-rest-during-pending-voice')
  p.wait_for_timeout(1200);p1=step('held-rest')
  q=loc(p,'rdResume')
  if not q.count():q=loc(p,'rdPause')
  assert q.count() and q.first.is_enabled();q.first.click();rdready(p);z=step('resume-after-rest')
  rdclick('rdSpeakQuestion');b0=step('new-request-after-resume');assert b0['trace']['pending']
  q=loc(p,'rdVoiceStop')
  if not q.count():q=loc(p,'rdStop')
  assert q.count() and q.first.is_enabled();q.first.click();rdready(p);b1=step('explicit-stop-after-resume')
  rdclick('rdSpeakQuestion');c0=step('pending-before-actual-next');assert c0['trace']['pending']
  rdclick('rdNext');c1=step('actual-next-question')
  x['oldExact']=old_exact(base,rd0);x['noNewAttempt']=not any(e.get('type')=='attempt' for k,e in events(RKEY).items() if k not in rd0)
  x['identityAfter']=ident2();ctx.storage_state(path=str(OUT/'read-pause-final-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
