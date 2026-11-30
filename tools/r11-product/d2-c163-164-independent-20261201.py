"""Independent D2 only the two C release presentation regressions, exact original D1 recipes.
No math regrade, no formal write, no synthetic clock, no original child data."""
import hashlib,json,os,time,traceback,subprocess
from pathlib import Path
from itertools import combinations
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);BASE='2cd04c699904ed252a774f4f2cb2dc211f6da4c3';PUB='https://dsp233.github.io/tianle-fruit-detective/'
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==BASE
OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
ENGINE=os.environ['D_ENGINE'];result={'formal':BASE,'engine':ENGINE,'checks':{},'errors':[]}
def ready(p):
 p.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def visible(p,a):return p.locator('#app [data-action='+a+']:visible')
def shot(p,name):
 f=OUT/(name+'.png');p.screenshot(path=str(f),full_page=True);return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def identity(p):
 rows=[]
 for f in ('index.html','amc8/index.html','source/index.html','qa/index.html'):
  resp=p.request.get(PUB+f+'?d2c='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});h=hashlib.sha256(resp.body()).hexdigest();expect=hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
  rows.append({'file':f,'actual':h,'expected':expect,'status':resp.status});assert resp.ok and h==expect,(f,h,expect)
 r=p.request.get(PUB+'amc8-g1-release.json?d2c='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});assert r.ok and r.json()['sourceSha']==BASE,r.text()
 return {'receipt':r.json(),'files':rows}
def entry(p,fam,expected):
 p.goto(PUB+'qa/?familyId='+fam+'&configuration='+fam+'&seed=1&generatorRevision=3',wait_until='domcontentloaded');ready(p)
 a=p.evaluate('()=>AMC8_QA.current()');assert a['taskId']==expected and a['familyId']==fam and a['configuration']==fam and a['seed']==1 and a['generatorRevision']==3,a
 return a
def state(p):
 return p.evaluate("""()=>{let t=playerTask(),w=competitionState();return {id:t.id,prompt:t.prompt,signature:t.competition.signature,active:w.activeScopeId,scopes:Object.fromEntries(Object.entries(w.scopes).map(([k,v])=>[k,{input:v.input,answerState:v.answerState,help:v.help,attemptIds:v.attemptIds,lastSubmissionKey:v.lastSubmissionKey}])),attempts:saved.competition.attempts||[],extensions:saved.competition.extensions||[]}}""")
def pairing(p):
 z={'recipe':entry(p,'pairedSum','COMP-3F7E4F7B'),'before':state(p)}
 assert '1 到 10' in z['before']['prompt']
 a=visible(p,'competitionIndependentVariation');assert a.count() and a.first.is_enabled();a.first.click();ready(p)
 ext=p.locator('details.competition-extension:visible').first
 assert '只加其中的偶数' in ext.inner_text()
 z['variantBefore']=state(p);assert z['variantBefore']['active'].startswith('variation:')
 def read(name):
  q=ext.locator('figure.competition-scene:visible');assert q.count()==1
  rows=q.locator('.scene-strip-row').evaluate_all("""xs=>xs.map(x=>({label:x.querySelector('b').innerText,values:x.querySelector('span').innerText,parts:Number(x.querySelector('.scene-strip').dataset.parts),cells:x.querySelectorAll('.scene-strip i').length,rects:[...x.querySelectorAll('.scene-strip i')].map(e=>e.getBoundingClientRect().toJSON())}))""")
  vals=[[int(v) for v in r['values'].split('、')] for r in rows]
  assert vals==[[2,4,6,8,10],[10,8,6,4,2]],rows
  assert len(rows)==2 and all(r['parts']==r['cells']==5 for r in rows),rows
  assert all(abs(a['x']-b['x'])<1 and abs(a['width']-b['width'])<1 for a,b in zip(rows[0]['rects'],rows[1]['rects'])),rows
  assert all(a+b==12 for a,b in zip(*vals))
  return {'rows':rows,'pairSums':[a+b for a,b in zip(*vals)],'text':q.inner_text(),'html':q.evaluate('e=>e.outerHTML'),'shot':shot(p,name)}
 ext.locator('[data-action=competitionHint]:visible').first.click();ready(p);z['H1']=read('pairedSum-H1')
 ext.locator('[data-action=competitionHintMore]:visible:enabled').first.click();ready(p);z['H2']=read('pairedSum-H2')
 z['after']=state(p);z['attemptsExact']=z['before']['attempts']==z['after']['attempts'] and z['before']['extensions']==z['after']['extensions']
 assert z['attemptsExact'] and z['before']['signature']==z['after']['signature']
 return z
def rotation(p):
 z={'recipe':entry(p,'rotatingColors','COMP-3C31976D'),'before':state(p)}
 assert '5 个等距位置' in z['before']['prompt'] and '3 个涂红' in z['before']['prompt']
 patterns={tuple(int(i in red) for i in range(5)) for red in combinations(range(5),3)}
 orbits={min(tuple(x[k:]+x[:k]) for k in range(5)) for x in patterns}
 sizes=sorted({len({tuple(x[k:]+x[:k]) for k in range(5)}) for x in patterns})
 assert len(patterns)==10 and len(orbits)==2 and sizes==[5]
 z['independentEnumeration']={'arrangements':len(patterns),'orbits':len(orbits),'orbitSizes':sizes}
 visible(p,'competitionShowSolution').first.click();ready(p);t=p.locator('#app').inner_text()
 assert '两数互质' in t and '重复次数' in t and '本题可以用 10÷5=2' in t and '其他题设' in t and '不能统一除以位置数' in t,t
 z['explanation']=t;z['shot']=shot(p,'rotatingColors-solution');z['after']=state(p)
 z['attemptsExact']=z['before']['attempts']==z['after']['attempts'] and z['before']['extensions']==z['after']['extensions']
 assert z['attemptsExact'] and z['before']['signature']==z['after']['signature']
 return z
with sync_playwright() as pw:
 b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
 for name,fn in [('pairedSum',pairing),('rotatingColors',rotation)]:
  c=b.new_context(viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:result['errors'].append(str(e)))
  try:
   result['identityBefore']=identity(p);result['checks'][name]=fn(p);result['identityAfter']=identity(p)
  except Exception:
   result['errors'].append(name+': '+traceback.format_exc());shot(p,name+'-failure')
  finally:
   c.close();(OUT/'d2-c163-164-independent.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 b.close()
print(json.dumps({'engine':ENGINE,'checks':list(result['checks']),'errors':result['errors']},ensure_ascii=False))
if result['errors'] or len(result['checks'])!=2:raise SystemExit(1)
