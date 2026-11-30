"""Only current confirmation of archived rotation wording and exit speech cancellation."""
import os,json,hashlib,subprocess,time,traceback,re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);BASE='167981868986a3ee8c63de294565c6055daa9b5e'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==BASE
OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
ENGINE=os.environ['D_ENGINE'];CASE=os.environ['D_CASE'];PUB='https://dsp233.github.io/tianle-fruit-detective/'
report={'formal':BASE,'engine':ENGINE,'case':CASE,'errors':[],'checks':{}}
def save():(OUT/'d1-rotation-voice.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def identity(p):
 r=p.request.get(PUB+'index.html?d1confirm='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});h=hashlib.sha256(r.body()).hexdigest()
 assert r.ok and h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest()
 return h
def cap(p,n):
 f=OUT/(n+'.png');p.screenshot(path=str(f),full_page=True);return {'text':p.locator('#app').inner_text(),'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def rotate(p):
 p.goto(PUB+'qa/?familyId=rotatingColors&configuration=rotatingColors&seed=1&generatorRevision=3',wait_until='domcontentloaded')
 p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z={'recipe':p.evaluate('()=>AMC8_QA.current()'),'initial':cap(p,'rotate-initial')};report['checks']['rotation']=z
 p.locator('#app [data-action=competitionShowSolution]:visible').first.click();ready(p)
 z['solution']=cap(p,'rotate-solution');z['renderedExplanation']=p.locator('#app .competition-solutions').inner_text()
 # Independent finite check, do not submit any answers.
 from itertools import combinations
 arrangements=[tuple(1 if i in red else 0 for i in range(5)) for red in combinations(range(5),3)]
 orbits={min(x[k:]+x[:k] for k in range(5)) for x in arrangements}
 z['enumeration']={'arrangements':len(arrangements),'orbits':len(orbits),'orbitSizes':sorted({len({x[k:]+x[:k] for k in range(5)}) for x in arrangements})}
 save()
def voice(p):
 # Normal public portal, not QA. Actual native controls with a deterministic speech backend.
 p.goto(PUB,wait_until='domcontentloaded')
 p.wait_for_function('Boolean(document.querySelector("[data-home-hub]"))',timeout=60000)
 p.locator('[data-home-hub] [data-action=home]').first.click()
 p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
 z={'home':cap(p,'normal-math-home')};report['checks']['voice']=z;save()
 # Use normal parent selection to enter a representative legacy math task.
 q=p.locator('#app [data-action=topicParentUnlock]:visible')
 if q.count() and '确认调整' in q.first.inner_text():q.first.click();ready(p)
 for code in ['A01','A02']:
  q=p.locator('#app [data-action=topicSelect][data-code="'+code+'"]:visible')
  if q.count() and q.first.get_attribute('aria-pressed')!='true':q.first.click();ready(p)
 q=p.locator('#app [data-action=topicStart]:visible')
 assert q.count() and q.first.is_enabled(),z['home']['text']
 q.first.click();ready(p)
 z['initial']=cap(p,'normal-task');save()
 q=p.locator('#app [data-action=competitionRead]:visible,#app [data-action=speak]:visible,#app [data-action=rtmSpeak]:visible')
 if not q.count():q=p.get_by_role('button',name=re.compile('朗读题目'))
 assert q.count(),z['initial']['text'];q.first.click()
 z['afterSpeak']=p.evaluate('window.__d1Voice')
 assert any(x['action']=='speak' for x in z['afterSpeak'])
 # Test the actual normal module-switch control, not the explicit stop which already passed.
 p.locator('[data-action=reading]:visible').first.click()
 p.wait_for_function("Boolean(window.__AMC8_ReadingRuntime)&&window.__AMC8_ReadingRuntime.engine().status().status==='ready'",timeout=60000)
 z['afterSwitch']=cap(p,'normal-reading');z['callsAfterSwitch']=p.evaluate('window.__d1Voice');save()
with sync_playwright() as pw:
 b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
 ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True)
 if CASE=='voice':
  ctx.add_init_script("""(()=>{const calls=[];window.__d1Voice=calls;let pending=null;const v={name:'D1 test zh-CN',lang:'zh-CN',voiceURI:'d1-test',localService:true,default:true};const fake={getVoices:()=>[v],speak(u){pending=u;calls.push({action:'speak',text:u.text});},cancel(){calls.push({action:'cancel',pending:pending?.text||null});pending=null;},pause(){calls.push({action:'pause'})},resume(){calls.push({action:'resume'})},get speaking(){return !!pending},get pending(){return false},get paused(){return false},addEventListener(){},removeEventListener(){}};Object.defineProperty(window,'speechSynthesis',{value:fake,configurable:true});if(!window.SpeechSynthesisUtterance)window.SpeechSynthesisUtterance=class{constructor(text){this.text=text}};})()""")
 p=ctx.new_page();p.set_default_timeout(15000)
 try:report['identityBefore']=identity(p);save();(rotate if CASE=='rotation' else voice)(p)
 except Exception:report['errors'].append(traceback.format_exc())
 try:report['identityAfter']=identity(p)
 except Exception:report['errors'].append(traceback.format_exc())
 ctx.storage_state(path=str(OUT/'d1-rotation-voice-storage.json'));save();ctx.close();b.close()
print(json.dumps({'case':CASE,'engine':ENGINE,'errors':report['errors']},ensure_ascii=False))
