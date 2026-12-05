"""FIX2-DEVICE-03 remaining synthetic speech denial -> text -> explicit retry.
No real permission prompt, audible success, learner grade or formal edits."""
import json,hashlib,traceback
from pathlib import Path
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'contract':'FIX2-DEVICE-03','status':'NOT_STARTED','steps':[],'errors':[],'scope':'Real browser and native UI with explicitly injected speech backend not-allowed error and synthetic retry; not real permission dialog or audible Chinese speech.'}
def save(): (OUT/'d2-voice-denial-retry.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def capture(label):
 r={'label':label,'trace':p.evaluate("()=>({calls:window.__qaVoice.calls,mode:window.__qaVoice.mode})"),'ui':cap(label),'session':raw(RKEY).get('session'),'newEvents':[v for k,v in events(RKEY).items() if k not in rd0]}
 x['steps'].append(r);save();return r
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('read-pause-final-storage.json'))
  x['sourceArchiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(storage_state=json.loads(archive.read_text()),viewport={'width':1024,'height':768},record_video_dir=str(OUT/'video'))
  ctx.add_init_script("""(()=>{const qa=window.__qaVoice={mode:'denied',calls:[]};let current=null,playing=false,seq=0;const v={name:'synthetic zh-CN',lang:'zh-CN',voiceURI:'synthetic-qa',localService:true,default:true};Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(t){this.text=t;this.voice=null;this.lang='zh-CN'}},configurable:true});Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[v],speak(u){let id=++seq;current=u;qa.calls.push({action:'speak',mode:qa.mode,text:u.text});setTimeout(()=>{if(id!==seq)return;if(qa.mode==='denied'){current=null;playing=false;qa.calls.push({action:'error',error:'not-allowed',text:u.text});u.onerror?.({error:'not-allowed',utterance:u});}else{playing=true;qa.calls.push({action:'synthetic-start',text:u.text});u.onstart?.({utterance:u});setTimeout(()=>{if(id!==seq)return;current=null;playing=false;qa.calls.push({action:'synthetic-end',text:u.text});u.onend?.({utterance:u});},200)}},30)},cancel(){seq++;qa.calls.push({action:'cancel',text:current?.text||null});current=null;playing=false},pause(){qa.calls.push({action:'pause'})},resume(){qa.calls.push({action:'resume'})},get speaking(){return playing},get pending(){return !!current&&!playing},get paused(){return false},addEventListener(){},removeEventListener(){}},configurable:true})})()""")
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2();ready_profile(p);base=raw(KEY);rd0=events(RKEY)
  reading_home(p);q=loc(p,'rdResume')
  if q.count() and q.first.is_enabled():q.first.click();rdready(p)
  before=capture('restored-before-denial');assert before['session']['id']=='mx4556a2-baq9dbw7-session-1'
  q=loc(p,'rdSpeakQuestion');assert q.count() and q.first.is_enabled()
  q.first.click();p.wait_for_timeout(1000);rdready(p)
  denied=capture('injected-not-allowed')
  assert any(c['action']=='error' and c.get('error')=='not-allowed' for c in denied['trace']['calls'])
  # The UI, exact event statuses and button state are evidence; no assumption about the product's error wording.
  q=loc(p,'rdSpeakQuestion');x['retryAvailableAfterError']=bool(q.count() and q.first.is_enabled())
  x['questionVisibleAfterError']=bool(p.locator('#app').inner_text().strip())
  x['sameSessionAfterError']=denied['session']['id']==before['session']['id']
  x['sameQuestionAfterError']=denied['session'].get('questionIndex')==before['session'].get('questionIndex')
  assert x['retryAvailableAfterError']
  p.evaluate("()=>{window.__qaVoice.mode='recovered'}")
  q.first.click();p.wait_for_timeout(1000);rdready(p)
  after=capture('explicit-retry-synthetic-recovery')
  x['recoveryCallbacks']=[c for c in after['trace']['calls'] if c['action'] in ('synthetic-start','synthetic-end')]
  x['oldExact']=old_exact(base,rd0);x['noNewAttempt']=not any(e.get('type')=='attempt' for k,e in events(RKEY).items() if k not in rd0)
  x['sameSessionAfterRetry']=after['session']['id']==before['session']['id'];x['sameQuestionAfterRetry']=after['session'].get('questionIndex')==before['session'].get('questionIndex')
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  assert all(x['oldExact'].values()) and x['noNewAttempt'] and x['sameSessionAfterError'] and x['sameSessionAfterRetry']
  assert any(c['action']=='synthetic-end' for c in x['recoveryCallbacks'])
  ctx.storage_state(path=str(OUT/'voice-denial-retry-final-storage.json'));x['status']='OBSERVED_REVIEW_REQUIRED';save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:capture('error')
 except:pass
finally:save();srv.shutdown()
