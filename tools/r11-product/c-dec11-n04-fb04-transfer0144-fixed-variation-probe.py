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
R=Path('/tmp/amc-c-n04-fb04-fixed-variation-dec11')
refs=[(1,'M72-I0716'),(2,'M72-I0717'),(129,'M72-I0718'),(2147483646,'M72-I0719'),(2147483647,'M72-I0720')]
engine=sys.argv[1]
d=dict(engine=engine,formal=expected,tree=pin['tree'],case='RC72 N04 FB04 original transfer-0144 fixed-seed independent variation only',manifest='instance-environments.csv SHA256 daca1ed1bf99fbb4f05745d8af590852296c55250a28b8dc9b825ea58acd6cf9',retainedMain='1e2920a1c1cee654b54a2fbfa45b5262f641ee17',retainedSupplementary='e329e4d4aa296fd1108a4db4ac4b7c3056325be7',
 boundary='Only original fixed seed ordinary variation controls, native exact #346 published bytes on loopback, not live public. Retain main and seed70; none re-run.',started=datetime.datetime.now(datetime.timezone.utc).isoformat(),runs=[])
def save():(R/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 f={'chromium':'v341-e2e/Editorial_Chromium_Runtime/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opts=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opts.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 b=getattr(w,engine).launch(timeout=45000,**opts);d['version']=b.version
 for seed,rowId in refs:
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=ctx.new_page();g.set_default_timeout(16000)
  p=dict(seed=seed,rowId=rowId,errors=[]);d['runs'].append(p)
  query=root+'qa/?'+urllib.parse.urlencode(dict(familyId='rule-packs-exact',configuration='finite-purchase:packs-exact',seed=seed,generatorRevision=3))
  try:
   obs={}
   g.on('response',lambda x:obs.update({x.url:x}) if x.ok else p['errors'].append([x.status,x.url]))
   g.on('pageerror',lambda e:p['errors'].append(str(e)))
   a=g.goto(query,wait_until='domcontentloaded',timeout=61500)
   assert a.ok and blob(a.body())==pin['blobs']['qa/index.html'] and sha(a.body())==qaHash
   p['actualEntrySHA256']=sha(a.body())
   g.wait_for_function("""seed=>document.body.innerText.includes('已加载 rule-packs-exact · finite-purchase:packs-exact · seed '+seed+' · 生成版本 3 · COMP-')&&Boolean(document.querySelector('main button[data-action=competitionIndependentVariation]'))""",arg=seed,timeout=61000,polling=150)
   z=next((x for k,x in obs.items() if module in k),None);assert z and sha(z.body())==module
   p['actualLoadedModuleSHA256']=module
   guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
   if guide.count() and guide.first.is_visible():guide.first.press('Enter')
   def state():
    return g.evaluate("""()=>{const t=playerTask(),c=t.competition,w=competitionState(),id=CompetitionWork.variationId(t),x=w.scopes[id],map=CompetitionContentContracts.resolve(t,id),y=w.scopes.main;return {recipe:c.recipe,taskId:t.id,main:{scope:y.scopeId,goal:CompetitionContentContracts.resolve(t,'main').goal.id,answer:y.answerState,hints:y.help.revealedHintIds,key:y.lastSubmissionKey,attemptCount:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length,collisionEvents:saved.competition.events.filter(a=>a.signature===c.signature&&a.ruleCollision).length},variationModel:map.modelId,variationScope:id,variationGoal:map.goal.id,requirement:c.extension.problemState.math.requirement,parameters:c.extension.problemState.math,mode:w.variationMode,answer:x.answerState,hints:x.help.revealedHintIds,picked:x.input.raw,result:w.extensionResult,diagnosticCandidates:(c.extension.misconceptions??[]).map(o=>({input:o.value,text:o.feedback})),attempts:saved.competition.extensions.filter(a=>a.signature===c.signature&&a.scopeId===id).map(a=>({input:a.input,scope:a.scopeId,goal:a.goalId,correct:a.correct,independent:a.independent,priorMainSolution:a.relatedMainSolutionViewed,key:a.submissionKey,hinted:a.hinted}))}}""")
   start=state();p['before']=start
   assert start['recipe']['seed']==seed and start['recipe']['generatorRevision']==3 and start['main']['scope']=='main' and start['main']['attemptCount']==0 and start['attempts']==[] and start['variationScope'].startswith('variation:') and start['variationModel']=='finite-purchase'
   p['visibleMainStem']=g.locator('main article h2').inner_text()
   assert '恰好买' in p['visibleMainStem']
   g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
   v=g.locator('details.competition-extension');v.wait_for(state='visible')
   p['visibleVariationStem']=v.locator('[data-variation-prompt]').inner_text()
   m=re.search(r'单[支棵本件]\s*(\d+)\s*元，(\d+)\s*[支棵本件]装每包\s*(\d+)\s*元.*至少要买够\s*(\d+)\s*[支棵本件]，允许多买',p['visibleVariationStem'])
   assert m,p['visibleVariationStem'];single,size,pack,count=map(int,m.groups())
   planned=[{'packs':n,'singles':max(0,count-n*size),'bought':max(count,n*size),'cost':n*pack+max(0,count-n*size)*single} for n in range((count+size-1)//size+1)]
   assert all(y['bought']>=count for y in planned)
   wrong=count*single;right=min(y['cost'] for y in planned)
   assert wrong>right
   p['oracle']={'parametersVisible':dict(size=size,single=single,pack=pack,count=count),'allSinglesWrong':wrong,'leastLegalExpense':right,'actualEligiblePlans':planned,
                'overPurchaseCandidate':planned[-1] if planned[-1]['bought']>count else None}
   before=state();p['enteredVariation']=before
   assert before['mode']=='independent' and before['requirement']=='at-least' and before['main']==start['main'] and before['attempts']==[]
   fi=v.locator('input[data-competition-input=extension]');go=v.get_by_role('button',name='检查变式',exact=True)
   assert fi.input_value()==''
   fi.fill(str(wrong));assert fi.input_value()==str(wrong);go.press('Enter')
   f=v.locator('.variation-feedback');f.wait_for(state='visible')
   p['wrongVisible']={'answer':wrong,'text':f.inner_text(),'status':f.get_attribute('data-answer-status'),'ax':f.aria_snapshot()};bad=state();p['actualWrongState']=bad
   assert p['wrongVisible']['status']=='needs_revision' and bad['answer']=='incorrect' and bad['result']['scopeId']==before['variationScope'] and bad['result']['goalId']==before['variationGoal']
   match={x['text'] for x in bad['diagnosticCandidates'] if str(x['input'])==str(wrong) and x['text']}
   p['howManyActualRulesMatchWrong']=len(match)
   assert len(match)<=1 and not bad['result'].get('ruleCollision') and 'ruleCollision' not in bad['result'].get('diagnosticRuleId','')
   assert '本次允许多买' in p['wrongVisible']['text'] and '恰好符合条件' not in p['wrongVisible']['text'] and str(right) not in p['wrongVisible']['text'],p['wrongVisible']
   assert len(bad['attempts'])==1 and bad['attempts'][0]['correct'] is False and bad['attempts'][0]['input']==str(wrong) and bad['attempts'][0]['independent'] is True and not bad['attempts'][0]['hinted'] and not bad['attempts'][0]['priorMainSolution']
   fi.fill(str(right));assert fi.input_value()==str(right);go.press('Enter')
   p['rightVisible']={'answer':right,'text':f.inner_text(),'status':f.get_attribute('data-answer-status'),'ax':f.aria_snapshot()};good=state();p['actualRightState']=good
   assert p['rightVisible']['status']=='correct' and '变式答案正确' in p['rightVisible']['text'] and good['answer']=='correct'
   assert [a['correct'] for a in good['attempts']]==[False,True] and [a['input'] for a in good['attempts']]==[str(wrong),str(right)]
   assert all(a['scope']==before['variationScope'] and a['goal']==before['variationGoal'] for a in good['attempts'])
   assert good['attempts'][0]['key']!=good['attempts'][1]['key'] and good['main']==bad['main']==start['main']
   p['verdict']='AT_LEAST_VARIATION_ISOLATED_NO_FALSE_COLLISION_AND_TRUE_SCORE'
  except Exception as e:
   p['error']=repr(e)
   try:p['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-3000)")
   except Exception:pass
  finally:save();ctx.close()
 b.close()
d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();d['passed']=sum(x.get('verdict')=='AT_LEAST_VARIATION_ISOLATED_NO_FALSE_COLLISION_AND_TRUE_SCORE' for x in d['runs']);save()
print(json.dumps(dict(engine=engine,passed=d['passed'],runs=[{k:x.get(k) for k in ('seed','rowId','howManyActualRulesMatchWrong','wrongVisible','rightVisible','verdict','error')} for x in d['runs']]),ensure_ascii=False),flush=True)

