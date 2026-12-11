from pathlib import Path
from playwright.sync_api import sync_playwright
import datetime,hashlib,sys,json,urllib.parse,os,re
R=Path('/tmp/amc-c-0054-public-dec11')
from zipfile import ZipFile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import PurePosixPath
from threading import Thread
A=Path('/tmp/amc-c-integrated-rebase-03-07-08')
Z=ZipFile('/tmp/amc-c-ce0-exact-restore-dec11/candidate.zip')
P=Z.namelist()[0]
assert Z.comment.decode()=='ce0e8e97199912fd96d3d7d8823a21c0b9da962e'
pin=json.loads((R/'verified-formal.json').read_text())
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for k,h in pin['blobs'].items():assert blob((A/'output'/k).read_bytes())==h
def raw(k):
 for p in (A/'output'/k,A/'formal'/k):
  if p.is_file():return p.read_bytes()
 return Z.read(P+k)
class Site(SimpleHTTPRequestHandler):
 def do_GET(self):
  k=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).lstrip('/')
  if not k or k.endswith('/'):k+='index.html'
  if '..' in PurePosixPath(k).parts:return self.send_error(404)
  try:b=raw(k)
  except KeyError:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type',self.guess_type(k));self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def log_message(self,*a):pass
web=ThreadingHTTPServer(('127.0.0.1',0),Site)
Thread(target=web.serve_forever,daemon=True).start()
root=f'http://127.0.0.1:{web.server_port}/'

expected='efc1a47bd5c0f91a04b776162b3ef10e954c5f2e'
qaHash='97e5b3ba44f4a6fe552afa76bab8d59e4ede2bb98da2abee8b338987605339cf'
module='b14bf35f14da71778999c665dec280dc87925a65de776ff0ed4098ede84510d4'
sha=lambda b:hashlib.sha256(b).hexdigest()
R=Path('/tmp/amc-c-n04-fb03-group-goal-transfer0149-dec12')
engine=sys.argv[1]
query=root+'qa/?'+urllib.parse.urlencode(dict(familyId='threeGroupBalance',configuration='change-goal',seed=1,generatorRevision=4))
d=dict(engine=engine,formal=expected,formalTree=pin['tree'],target='RC70 §8.3 three-group/goal-reference-mismatch, RC72 FB03 transfer-0149 (M72-I0741)',
      worksheet='transfer:0149:teaching_review',worksheetSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',
      boundary='Only original standalone variant switches from requested group B to C; no main score, candidate work, different configuration, direct history modification, or WAN. Actual numerical response is a check possibility, not proof of learner reasoning.',
      started=datetime.datetime.now(datetime.timezone.utc).isoformat(),errors=[])
def save():(R/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 f={'chromium':'v341-e2e/Editorial_Chromium_Runtime/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opts=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opts.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 try:
  b=getattr(w,engine).launch(timeout=45000,**opts);d['version']=b.version
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=ctx.new_page();g.set_default_timeout(16500)
  obs={}
  g.on('response',lambda x:obs.update({x.url:x}) if x.ok else d['errors'].append([x.status,x.url]))
  g.on('pageerror',lambda e:d['errors'].append(str(e)))
  a=g.goto(query,wait_until='domcontentloaded',timeout=64000)
  assert a.ok and blob(a.body())==pin['blobs']['qa/index.html'] and sha(a.body())==qaHash
  d['QAEntrySHA256']=sha(a.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 threeGroupBalance · change-goal · seed 1 · 生成版本 4 · COMP-')&&Boolean(document.querySelector('main button[data-action=competitionIndependentVariation]'))""",timeout=65000,polling=180)
  z=next((v for k,v in obs.items() if module in k),None);assert z and sha(z.body())==module
  d['actuallyLoadedModuleSHA256']=module
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['mainStem']=g.locator('main article h2').inner_text()
  m=re.search(r'共有\s*(\d+)\s*人。甲组比乙组多\s*(\d+)\s*人，丙组人数是乙组的\s*(\d+)\s*倍。乙组有多少人',d['mainStem'])
  assert m,d['mainStem'];T,D,K=map(int,m.groups());assert (T,D,K)==(54,6,2) and (T-D)%(2+K)==0
  B=(T-D)//(2+K);A=B+D;C=K*B
  assert A+B+C==T and B==12 and C==24
  d['oracleFromActualQuestion']={'A':A,'B':B,'C':C,'oldTargetShown':'乙','oldCorrectWrongInVariation':B,'newTargetShown':'丙','variationCorrect':C}
  g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
  v=g.locator('details.competition-extension');v.wait_for(state='visible')
  d['variationStem']=v.locator('[data-variation-prompt]').inner_text()
  d['variationColdAx']=v.aria_snapshot()
  assert re.search(r'三组仍共\s*54\s*人，甲比乙多\s*6\s*人，丙是乙\s*2\s*倍。丙有多少人',d['variationStem']),d['variationStem']
  def state():
   return g.evaluate("""()=>{const t=playerTask(),c=t.competition,w=competitionState(),id=CompetitionWork.variationId(t),x=w.scopes[id],main=w.scopes.main,scope=CompetitionContentContracts.resolve(t,id),base=CompetitionContentContracts.resolve(t,'main'); return {taskId:t.id,recipe:c.recipe,mode:w.variationMode,variation:{scope:id,goal:scope.goal,raw:x.input.raw,status:x.answerState,model:scope.modelId,dMath:c.extension.problemState.math,result:w.extensionResult,reveals:x.help.revealedHintIds},main:{scope:'main',goal:base.goal,raw:main.input.raw,status:main.answerState,hints:main.help.revealedHintIds,attempts:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length},attempts:saved.competition.extensions.filter(a=>a.signature===c.signature&&a.scopeId===id).map(a=>({input:a.input,scope:a.scopeId,goal:a.goalId,correct:a.correct,independent:a.independent,hinted:a.hinted,priorMainSolution:a.relatedMainSolutionViewed,key:a.submissionKey}))}}""")
  d['before']=before=state()
  assert before['recipe']['seed']==1 and before['recipe']['generatorRevision']==4 and before['recipe']['configurationId']=='change-goal' and before['mode']=='independent'
  assert before['main']['attempts']==0 and before['attempts']==[] and before['variation']['reveals']==[]
  f=v.locator('input[data-competition-input=extension]');go=v.get_by_role('button',name='检查变式',exact=True)
  assert f.input_value()==''
  def submit(value):
   f.fill(str(value));assert f.input_value()==str(value);go.press('Enter')
   box=v.locator('.variation-feedback');box.wait_for(state='visible')
   return {'input':value,'feedback':box.inner_text(),'status':box.get_attribute('data-answer-status'),'ax':box.aria_snapshot(),'state':state()}
  d['priorValueWrong']=bad=submit(B)
  assert bad['status']=='needs_revision' and bad['state']['variation']['result']['scopeId']==before['variation']['scope'] and bad['state']['variation']['result']['goalId']==before['variation']['goal']['id']
  assert bad['state']['attempts'][0]['correct'] is False and bad['state']['attempts'][0]['independent'] is True
  h=v.locator('.competition-hints')
  h.locator('[data-action=competitionHint]').press('Enter')
  d['H1']=h.locator('[data-hint-id=variation-h1] p').inner_text()
  figs=v.locator('figure')
  d['actualVariantFigures']=[{'innerText':figs.nth(i).inner_text(),'ax':figs.nth(i).aria_snapshot()} for i in range(figs.count())]
  h.locator('[data-action=competitionHintMore]').press('Enter')
  d['H2']=h.locator('[data-hint-id=variation-h2] p').inner_text()
  d['correctNewTarget']=good=submit(C)
  assert good['status']=='correct' and good['state']['variation']['result']['scopeId']==before['variation']['scope'] and good['state']['variation']['result']['goalId']==before['variation']['goal']['id']
  assert [(x['input'],x['correct'],x['hinted'],x['independent']) for x in good['state']['attempts']]==[('12',False,False,True),('24',True,True,False)]
  assert good['state']['main']==bad['state']['main']==before['main']
  assert all(x['goal']==before['variation']['goal']['id'] and x['scope']==before['variation']['scope'] and not x['priorMainSolution'] for x in good['state']['attempts'])
  d['observedChecks']={'distinctGoals':before['main']['goal']['id']!=before['variation']['goal']['id'],'firstFeedbackExplicitGoal':('丙' in bad['feedback'] or '哪一组' in bad['feedback'] or '哪组' in bad['feedback']),'H2MentionsActualRequestedGroup':('丙' in d['H2'] and ('乙' in d['H2'] or '所求' in d['H2'])),'noWrongIdenticalCausation':('你算的是乙' not in bad['feedback'] and '你直接用了乙' not in bad['feedback']),'noNumericFinalLeak':not any('24' in q or '二十四' in q for q in [bad['feedback'],d['H1'],d['H2']])}
  d['verdict']='VARIATION_GOAL_TARGETED_FEEDBACK_AND_SCORING' if all(d['observedChecks'].values()) else 'VARIATION_SCORE_SCOPE_OBSERVED_CHECK_FEEDBACK_FOR_MISMATCH'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-4200)")
  except Exception:pass
 finally:
  d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
  if 'ctx' in locals():ctx.close()
  if 'b' in locals():b.close()
print(json.dumps({k:(d[k]['feedback'] if k in ('priorValueWrong','correctNewTarget') else d[k]) for k in ['engine','version','verdict','mainStem','variationStem','priorValueWrong','correctNewTarget','H1','H2','observedChecks','actualVariantFigures','lastVisible','error'] if k in d},ensure_ascii=False),flush=True)
assert 'verdict' in d
