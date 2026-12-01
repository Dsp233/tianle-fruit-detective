"""D2 exact unfinished scopes: native resume of archived multi and two cross profiles, no repeated answers."""
import os,json,time,re,traceback
from pathlib import Path
from fractions import Fraction as F
src=Path('tools/r11-product/d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(src[:src.index('\ndef main():')])
oldsolve=solve
def solve(q):
 t=q['prompt']
 m=re.fullmatch(r'一个长方形的长变成原来的\s*(\d+(?:/\d+)?)，面积保持不变。原来的宽是\s*(\d+)，新的宽是多少？',t)
 if m:
  a,b=F(m[1]),F(m[2]);v=b/a;return str(v),f'面积守恒，原宽{b}除以长的倍率{a}得{v}'
 return oldsolve(q)
def put(z):
 x['checks'][CASE]=z;save()
def resume():
 math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled(),controls(p);q.first.click();ready(p)
def multi():
 ready_profile(p);base=raw(KEY);rd=events(RKEY);ss=base['topicPractice']['session']
 assert ss['id']=='1796095951500-6tuhqg' and ss['cursor']==6 and sum(a['passed'] for a in ss['items'])==6
 z={'session':ss['id'],'priorSix':[a['taskId'] for a in ss['items'] if a['passed']],'rows':[]};put(z)
 resume();assert current()['id']=='COMP-6D643256'
 for i in range(6,10):
  q=current();row={'index':i,'before':q};z['rows'].append(row);put(z)
  assert q['cursor']==i and q['answerState']=='editing' and q['eligibility']['eligible']
  val,why=solve(q);row['value']=val;row['derivation']=why;put(z)
  n=len(raw(KEY)['competition']['attempts']);t=time.monotonic();fill_main(val);click('check');row['responseMs']=(time.monotonic()-t)*1000
  a=raw(KEY)['competition']['attempts'];assert len(a)==n+1 and a[-1]['correct'] and a[-1]['firstAttempt']
  row['event']=a[-1];row['after']=current();row['shot']=snap(p,'multi-'+str(i));row['oldExact']=old_exact(base,rd);assert all(row['oldExact'].values());put(z)
  if i<9:click('next')
 z['finalSession']=raw(KEY)['topicPractice']['session'];return z
def cross():
 ready_profile(p);base=raw(KEY);rd=events(RKEY);rs=raw(RKEY)['session'];assert rs['day']==4 and rs['questionIndex']==0
 z={'profile':CASE,'readingBefore':rs};put(z)
 reading_home(p);q=loc(p,'rdResume');assert q.count() and q.first.is_enabled(),controls(p);q.first.click();rdready(p);assert rdstate(p)['snapshot']['session']['id']==rs['id']
 if loc(p,'rdReadDone').count():rdclick('rdReadDone')
 z['readingQuestion']=cap('cross-read');put(z)
 # Same saved unsubmitted actual question. Speech is software trace only.
 q=loc(p,'rdSpeakQuestion')
 if q.count() and q.first.is_enabled():q.first.click();rdready(p)
 opts=[v for v in loc(p,'rdPick').all() if norm(rdclean(v))=='3次'];assert len(opts)==1,controls(p)
 z['readingDerivation']='0→7，每步2或3，两步最多6，2+2+3=7，故最少3次';opts[0].click();rdclick('rdSubmit')
 a=[e for k,e in events(RKEY).items() if k not in rd and e.get('type')=='attempt'];assert len(a)==1 and a[0]['correct'];z['readingAttempt']=a[0];z['readingFeedback']=cap('cross-reading-feedback');put(z)
 # Restore exactly the originally authorized topics, no out-of-profile additions.
 actual_original_scope(TARGETS['A' if CASE=='crossa' else 'B']);q=current();assert q['answerState']=='editing' and q['eligibility']['eligible'];z['math']=q;val,why=solve(q);z['derived']=val;z['derivation']=why;put(z)
 if loc(p,'competitionRead').count():click('competitionRead');z['speech']=cap('math-read')
 z['graph']=sketch_actual(q);z['graphUI']=cap('graph');put(z)
 n=len(raw(KEY)['competition']['attempts'])
 if CASE=='crossb':
  vals=[a for a in q['options'] if F(norm(a))!=F(val)]
  fill_main(vals[0] if vals else str(F(val)+1));click('check');a=raw(KEY)['competition']['attempts'];assert len(a)==n+1 and not a[-1]['correct'];z['wrong']=a[-1];z['wrongUI']=cap('wrong');put(z)
  click('competitionHint');z['H1']=cap('H1')
  if loc(p,'competitionHintMore').count() and loc(p,'competitionHintMore').first.is_enabled():click('competitionHintMore');z['H2']=cap('H2')
 fill_main(val);click('check');a=raw(KEY)['competition']['attempts'];assert a[-1]['correct'];z['mathSubmissions']=a[n:];z['final']=cap('correct');z['oldExact']=old_exact(base,rd);assert all(z['oldExact'].values());z['voice']=p.evaluate('()=>window.__d2Voice||[]');return z
def fatigue():
 ready_profile(p);base=raw(KEY);rd=events(RKEY);rs=raw(RKEY)['session'];reading_home(p);rdclick('rdResume')
 z={'initial':cap('before-rest'),'before':rdstate(p)['snapshot']['session']};put(z)
 rdclick('rdPause');z['rest']=cap('rest');z['restState']=rdstate(p)['snapshot']['session'];put(z)
 p.wait_for_timeout(1500);z['restAfter']=rdstate(p)['snapshot']['session'];q=loc(p,'rdResume')
 if not q.count():q=loc(p,'rdPause')
 assert q.count() and q.first.is_enabled(),controls(p);q.first.click();rdready(p)
 z['resume']=cap('resume');z['resumed']=rdstate(p)['snapshot']['session'];z['sameSession']=z['resumed']['id']==rs['id'];z['oldExact']=old_exact(base,rd);assert z['sameSession'] and all(z['oldExact'].values());return z
def main():
 global p,ctx,browser
 with sync_playwright() as pw:
  browser=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  files=list(Path('/tmp/d-latest').rglob('*-storage.json'));assert len(files)==1,files
  ctx=browser.new_context(storage_state=json.loads(files[0].read_text()),viewport={'width':1024,'height':768},has_touch=True,accept_downloads=True,record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  if CASE.startswith('cross'):
   ctx.add_init_script("""(()=>{const calls=[];window.__d2Voice=calls;let pending=null,paused=false;const v={name:'trace zh-CN',lang:'zh-CN',voiceURI:'trace',localService:true,default:true};Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(t){this.text=t;this.voice=null;this.lang='zh-CN'}},configurable:true});Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[v],speak(u){pending=u;calls.push({action:'speak',text:u.text});if(u.onstart)u.onstart({})},cancel(){calls.push({action:'cancel',pending:pending?.text||null});pending=null;paused=false},pause(){paused=true;calls.push({action:'pause'})},resume(){paused=false;calls.push({action:'resume'})},get speaking(){return !!pending},get pending(){return false},get paused(){return paused},addEventListener(){},removeEventListener(){}},configurable:true})})()""")
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)));p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '草稿' in d.message or '家长' in d.message else d.dismiss())
  try:
   x['identityBefore']=ident2();save();x['checks'][CASE]={'multi':multi,'crossa':cross,'crossb':cross,'fatigue':fatigue}[CASE]()
  except Exception as e:
   x['errors'].append(traceback.format_exc());x['lastError']=repr(e)
   try:x['last']=cap('last-error')
   except:pass
  finally:
   try:x['identityAfter']=ident2()
   except Exception:x['errors'].append(traceback.format_exc())
   ctx.storage_state(path=str(OUT/'d2-dec01-storage.json'));ctx.close();browser.close();save()
try:main()
except Exception:x['errors'].append(traceback.format_exc());save()
finally:
 srv.shutdown();print('D2_RESUME '+json.dumps({'case':CASE,'errors':x['errors'],'keys':list(x['checks'].get(CASE,{}))},ensure_ascii=False),flush=True)
