"""D1 only missing cold wrong -> scaffold -> correct -> new independent structure and speech cancellation.
Synthetic browser probes, not existing persona journeys, not general math correctness credit.
"""
import os, re, json, hashlib, subprocess, traceback, time
from pathlib import Path
from fractions import Fraction
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);BASE='167981868986a3ee8c63de294565c6055daa9b5e'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==BASE
OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
ENGINE=os.environ['D_ENGINE'];FAMILY=os.environ['D_CASE'];PUB='https://dsp233.github.io/tianle-fruit-detective/'
SEED={'numberAppend':183,'polygonTurn':189,'chartAverage':197}[FAMILY]
report={'formal':BASE,'engine':ENGINE,'family':FAMILY,'seed':SEED,'checks':{},'errors':[]}
def save():
 (OUT/'d1-cold-scaffold.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def loc(p,a):return p.locator('#app [data-action='+a+']:visible')
def shot(p,n):
 f=OUT/(n+'.png');p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def cap(p,n):
 return {'text':p.locator('#app').inner_text(),'shot':shot(p,n),'state':p.evaluate("""()=>{let t=playerTask(),w=topicSession()?.items?.[0]?.draft?.work;return {taskId:t?.id,active:w?.activeScopeId,workId:w?.workId,main:w?.scopes?.main,variant:w?.scopes?.[w?.activeScopeId],attempts:saved.competition?.attempts||[],extensions:saved.competition?.extensionAttempts||[]}}""")}
def identity(p):
 r=p.request.get(PUB+'index.html?d1cold='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});h=hashlib.sha256(r.body()).hexdigest()
 assert r.ok and h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest()
 return h
def choose(p,v):
 q=loc(p,'competitionPick')
 if q.count():
  hits=[x for x in q.all() if x.inner_text().strip()==str(v)]
  assert len(hits)==1,(v,q.all_inner_texts());hits[0].click()
 else:
  inp=p.locator('#app [data-competition-input="main"]:visible')
  assert inp.count()==1;inp.fill(str(v))
 loc(p,'check').first.click();ready(p)
def state(x):return x['state']['main']['answerState']
def voice(p):
 # Record real page calls. No assertion of acoustical playback. Deterministic speech backend
 # exposes one zh-CN voice in otherwise voice-less headless test to exercise cancel paths.
 z={};report['checks']['voice']=z
 before=cap(p,'voice-initial');z['before']=before
 q=loc(p,'competitionRead');assert q.count()==1
 q.click();z['afterRead']=cap(p,'voice-read');z['callsAfterRead']=p.evaluate('window.__d1Voice')
 stop=p.locator('[data-action=speechStop]:visible');assert stop.count()
 stop.first.click();z['afterStop']=cap(p,'voice-stop');z['callsAfterStop']=p.evaluate('window.__d1Voice')
 q.click();z['callsAfterReplay']=p.evaluate('window.__d1Voice')
 # Native topic exit, not navigation via JS.
 loc(p,'topicExit').first.click();ready(p);z['afterExit']=cap(p,'voice-exit') if loc(p,'competitionRead').count() else {'text':p.locator('#app').inner_text(),'shot':shot(p,'voice-exit')}
 z['callsAfterExit']=p.evaluate('window.__d1Voice')
 z['workExactBeforeExit']=before['state']==z['afterStop']['state']
 z['scope']='Native actual controls against deterministic synthetic speech backend; no real audible audio or device claim.'
 save()
def cold(p):
 z={};report['checks']['cold']=z
 a=cap(p,'cold');z['before']=a;prompt=p.locator('.task-title').first.inner_text()
 if FAMILY=='numberAppend':
  m=re.search(r'末尾添上数字\s*(\d).*?比原数大\s*(\d+)',prompt);assert m,prompt
  d,D=map(int,m.groups());ans=Fraction(D-d,9);wrong=Fraction(D-d,10)
  assert ans.denominator==1
  z['derivation']=f'(差{D}−末位{d})/9={ans}; 错误试探为除10而非9 ({wrong})'
 else:
  m=re.search(r'(\d+)\s*边形',prompt);assert m,prompt
  n=int(m[1]);ans=Fraction(360,n);wrong=180-ans;z['derivation']=f'360/{n}={ans}; 错误试探为内角{wrong}'
 choices=loc(p,'competitionPick').all_inner_texts()
 if str(wrong) not in choices and choices:
  wrong=next(Fraction(v) for v in choices if Fraction(v)!=ans)
  z['wrongIsDiagnostic']=False
 else:z['wrongIsDiagnostic']=True
 z['wrongInput']=str(wrong);z['correctInput']=str(ans)
 assert wrong!=ans
 choose(p,wrong);z['wrong']=cap(p,'wrong');save()
 assert state(z['wrong'])=='incorrect',state(z['wrong'])
 # Capture native feedback plus two graded hints, never open solution.
 q=loc(p,'competitionHint');assert q.count();q.first.click();ready(p);z['H1']=cap(p,'h1')
 q=loc(p,'competitionHintMore')
 if q.count() and q.first.is_enabled():q.first.click();ready(p);z['H2']=cap(p,'h2')
 save()
 choose(p,ans);z['repair']=cap(p,'repair');save()
 assert state(z['repair'])=='correct'
 q=loc(p,'competitionIndependentVariation');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 z['variantBefore']=cap(p,'variant-before');ext=p.locator('details.competition-extension:visible').first
 vtext=ext.inner_text();z['variantText']=vtext
 if FAMILY=='numberAppend':
  m=re.search(r'前面添\s*(\d)',vtext);assert m,vtext
  v=100*int(m[1]);z['variantDerivation']='前置数字占百位，差值为100×数字，与末尾添数的9倍关系不同'
 else:
  assert '一半' in vtext and '累计' in vtext,vtext
  v=Fraction(360,n)*(n//2);z['variantDerivation']='逐顶点转角×指定整数半数顶点'
 inp=ext.locator('input:visible');assert inp.count()==1,inp.count();inp.fill(str(v))
 ext.locator('[data-action=competitionExtensionCheck]:visible').first.click();ready(p)
 z['variantAfter']=cap(p,'variant-after');save()
 p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z['reload']=cap(p,'variant-reload');save()
with sync_playwright() as pw:
 b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
 ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True)
 if FAMILY=='chartAverage':
  ctx.add_init_script("""(()=>{const calls=[];window.__d1Voice=calls;let pending=null;const v={name:'D1 test zh-CN',lang:'zh-CN',voiceURI:'d1-test',localService:true,default:true};const fake={getVoices:()=>[v],speak(u){pending=u;calls.push({action:'speak',text:u.text});},cancel(){calls.push({action:'cancel',pending:pending?.text||null});pending=null;},pause(){calls.push({action:'pause'})},resume(){calls.push({action:'resume'})},get speaking(){return !!pending},get pending(){return false},get paused(){return false},addEventListener(){},removeEventListener(){}};Object.defineProperty(window,'speechSynthesis',{value:fake,configurable:true});if(!window.SpeechSynthesisUtterance)window.SpeechSynthesisUtterance=class{constructor(text){this.text=text}};})()""")
 p=ctx.new_page();p.set_default_timeout(15000)
 try:
  report['identityBefore']=identity(p)
  p.goto(PUB+'qa/?familyId='+FAMILY+'&configuration='+FAMILY+'&seed='+str(SEED)+'&generatorRevision=3',wait_until='domcontentloaded')
  p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
  report['recipe']=p.evaluate('()=>AMC8_QA.current()');save()
  (voice if FAMILY=='chartAverage' else cold)(p)
 except Exception:report['errors'].append(traceback.format_exc())
 try:report['identityAfter']=identity(p)
 except Exception:report['errors'].append(traceback.format_exc())
 ctx.storage_state(path=str(OUT/'d1-cold-storage.json'));save();ctx.close();b.close()
print(json.dumps({'family':FAMILY,'engine':ENGINE,'errors':report['errors'],'checks':list(report['checks'])},ensure_ascii=False))
