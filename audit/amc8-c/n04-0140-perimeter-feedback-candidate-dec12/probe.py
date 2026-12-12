from pathlib import Path
from playwright.sync_api import sync_playwright
import datetime,hashlib,sys,json,urllib.parse,os,re
R=Path('/tmp/amc-c-0054-public-dec11')
from zipfile import ZipFile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import PurePosixPath
from threading import Thread
A=Path('/tmp/amc-c-integrated-rebase-03-07-08')
pin=json.loads((R/'verified-formal.json').read_text())
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for k,h in pin['blobs'].items():assert blob((A/'output'/k).read_bytes())==h
D=Path('/tmp/amc-r11-efc-to-f055-official-anchors-dec12')
pins348=json.loads((D/'expected.json').read_text())
currentFiles={r['path']:r['sha'] for r in pins348}
assert all(blob((D/k).read_bytes())==h for k,h in currentFiles.items())
C=Path('/tmp/amc-c-n04-0140-feedback-candidate-dec12')
cv=json.loads((C/'static.json').read_text()); paths={x['path']:x for x in cv['files']}
oldReceipts=Path('/tmp/amc-c-n04-fb03-ratio-goal-transfer0140-348-dec12')
assert cv['base']=='f055cf6b0389bdd1868bedb9d6650399d5035b24'
assert all(blob((C/'out'/k).read_bytes())==x['gitBlob'] for k,x in paths.items())
qaCandidate=next(x for x in cv['entries'] if x['entry']=='qa/index.html')
def raw(k):
 if k in paths:return (C/'out'/k).read_bytes()
 if k in currentFiles:return (D/k).read_bytes()

 for p in (A/'output'/k,A/'formal'/k,A/'minimal-static'/k):
  if p.is_file():
   b=p.read_bytes()
   if re.fullmatch(r'[a-f0-9]{64}',p.stem):assert hashlib.sha256(b).hexdigest()==p.stem
   return b
 raise KeyError(k)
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

expected='f055cf6b0389bdd1868bedb9d6650399d5035b24'
qaHash='ee77afd54313da9d74b879ebf174222386574602e111e011cb8e0c0a72e9c2c3'
module='d6eec8826b2a755ce96b646f268051c9a5dd2cca68b239d72bbc82dfb5057bc1'
sha=lambda b:hashlib.sha256(b).hexdigest()
R=C
engine=sys.argv[1]
qid='COMP-C5D8ED6B'
qaRule=dict(familyId='rule-ratio-length',configuration='ratio-perimeter:ratio-length',seed=1,generatorRevision=3)
query=root+'qa/?'+urllib.parse.urlencode(qaRule)
d=dict(engine=engine,case='RC70 §8.3 ratio-perimeter feedback scope; RC72 N04 FB03 original transfer-0140 only', rowSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',formal=expected,tree='cda6a27cb51f7a204840697829a09678645d9411',recipe=qaRule,scope='standalone variation:find-perimeter-from-width',candidateQA=qaCandidate['updatedSHA256'],priorNegative=cv['originalNegative'],
 boundary='Native app with immutable formal #348 byte-pinned local HTTP, independent isolated synthetic study account for each browser. No old main submission, no asset modification, no prior #348 public regression re-run, no candidate; checked actual actions, UI, accessible tree and read-only state identity.',started=datetime.datetime.now(datetime.timezone.utc).isoformat(),errors=[])
def save():(R/(engine+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 f={'chromium':'/tmp/amc8-r153-shared-runtime-53a15d6c-dec12/bin/chromium','webkit':'amc8-test-runtime/browsers/webkit-2227/minibrowser-wpe/MiniBrowser'}[engine]
 opts=dict(executable_path=os.path.abspath(f),headless=True)
 if engine=='chromium':opts.update(ignore_default_args=['--disable-dev-shm-usage'],args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer','--no-zygote'])
 b=getattr(w,engine).launch(timeout=45000,**opts);d['version']=b.version
 ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True);g=ctx.new_page();g.set_default_timeout(16500)
 try:
  obs={}
  g.on('response',lambda x:obs.update({x.url:x}) if x.ok else d['errors'].append([x.status,x.url]))
  g.on('pageerror',lambda e:d['errors'].append(str(e)))
  a=g.goto(query,wait_until='domcontentloaded',timeout=62000)
  assert a.ok and blob(a.body())==paths['qa/index.html']['gitBlob'] and sha(a.body())==qaCandidate['updatedSHA256']
  d['actualEntrySHA256']=sha(a.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 rule-ratio-length · ratio-perimeter:ratio-length · seed 1 · 生成版本 3 · COMP-C5D8ED6B')&&Boolean(document.querySelector('main button[data-action=competitionIndependentVariation]'))""",timeout=65000,polling=200)
  z=next((r for k,r in obs.items() if module in k),None);assert z and sha(z.body())==module and blob(z.body())==currentFiles['assets/final-integration/'+module+'.json']
  d['actualUnchangedReasoningAssetSHA256']=module
  k=qaCandidate['module']['new']['parts'][0]
  change=next((x for u,x in obs.items() if u.endswith(k)),None)
  assert change and sha(change.body())==paths[k]['sha256'] and blob(change.body())==paths[k]['gitBlob']
  d['actualCandidateFeedbackAssetSHA256']=sha(change.body())
  d['actualCandidateFeedbackAssetGitBlob']=blob(change.body())
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['mainStem']=g.locator('main article h2').inner_text()
  m=re.search(r'宽与长之比是\s*(\d+):(\d+)，一周长\s*(\d+)\s*米。长是多少米',d['mainStem']);assert m,d['mainStem']
  ratioA,ratioB,oldPerimeter=map(int,m.groups())
  mainLength=oldPerimeter*ratioB//(2*(ratioA+ratioB))
  assert (ratioA,ratioB,oldPerimeter,mainLength)==(1,3,64,24)
  def figures(x):
   figs=x.locator('figure')
   return [{'innerText':figs.nth(i).inner_text(),'ax':figs.nth(i).aria_snapshot()} for i in range(figs.count()) if figs.nth(i).is_visible()]
  d['mainFigures']=figures(g.locator('main'))
  g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
  v=g.locator('details.competition-extension');v.wait_for(state='visible')
  d['variationStem']=v.locator('[data-variation-prompt]').inner_text()
  d['variationColdAx']=v.aria_snapshot()
  d['variationColdFigures']=figures(v)
  vmatch=re.search(r'宽.+长.+?(\d+)\s*[:：]\s*(\d+)[，,。].*?宽(?:是|为)?\s*(\d+)\s*米',d['variationStem'])
  assert vmatch and ('一周' in d['variationStem'] or '周长' in d['variationStem']),d['variationStem']
  va,vb,vw=map(int,vmatch.groups());assert va==ratioA and vb==ratioB and vw%va==0
  newLength=vw*vb//va;newPerimeter=2*(vw+newLength)
  assert newPerimeter!=mainLength and newPerimeter>0
  d['oracleFromActualQuestion']={'oldMainLength':mainLength,'newKnownWidth':vw,'newCalculatedLength':newLength,'newCorrectPerimeter':newPerimeter,'widthToLengthRatio':[va,vb]}
  def state():
   return g.evaluate("""()=>{const t=playerTask(),c=t.competition,w=competitionState(),id=CompetitionWork.variationId(t),x=w.scopes[id],main=w.scopes.main,scope=CompetitionContentContracts.resolve(t,id),base=CompetitionContentContracts.resolve(t,'main'); return {taskId:t.id,recipe:c.recipe,mode:w.variationMode,variation:{scope:id,goal:scope.goal,raw:x.input.raw,status:x.answerState,model:scope.modelId,result:w.extensionResult,reveals:x.help.revealedHintIds},main:{scope:'main',goal:base.goal,raw:main.input.raw,status:main.answerState,hints:main.help.revealedHintIds,attempts:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length},attempts:saved.competition.extensions.filter(a=>a.signature===c.signature&&a.scopeId===id).map(a=>({input:a.input,scope:a.scopeId,goal:a.goalId,correct:a.correct,independent:a.independent,hinted:a.hinted,priorMainSolution:a.relatedMainSolutionViewed,key:a.submissionKey}))}}""")
  d['before']=before=state()
  previous=json.loads((oldReceipts/(engine+'.json')).read_text())
  assert (d['mainStem'],d['variationStem'],d['variationColdAx'],before['main'],before['variation'])==(previous['mainStem'],previous['variationStem'],previous['variationColdAx'],previous['before']['main'],previous['before']['variation'])
  assert before['taskId']==qid and before['recipe']['seed']==1 and before['recipe']['generatorRevision']==3 and before['mode']=='independent'
  assert before['main']['attempts']==0 and before['attempts']==[] and before['variation']['reveals']==[]
  assert before['main']['goal']['id']!=before['variation']['goal']['id'],before
  assert before['variation']['scope'].startswith('variation:rules-v1:ratio-perimeter:') and before['variation']['goal']['id']=='rule-ratio-length:variation:perimeter' and json.loads(before['variation']['scope'].split(':',3)[3])=={'a':str(va),'b':str(vb),'width':str(vw)},before
  f=v.locator('input[data-competition-input=extension]');go=v.get_by_role('button',name='检查变式',exact=True)
  assert f.input_value()==''
  def submit(value):
   f.fill(str(value));assert f.input_value()==str(value);go.press('Enter')
   box=v.locator('.variation-feedback');box.wait_for(state='visible')
   return {'input':value,'feedback':box.inner_text(),'status':box.get_attribute('data-answer-status'),'ax':box.aria_snapshot(),'state':state()}
  d['priorValueWrong']=bad=submit(mainLength)
  assert bad['status']=='needs_revision' and bad['state']['variation']['result']['scopeId']==before['variation']['scope'] and bad['state']['variation']['result']['goalId']==before['variation']['goal']['id']
  assert bad['state']['attempts'][0]['correct'] is False and bad['state']['attempts'][0]['independent'] is True
  assert '完整一周，不是其中一条边' in bad['feedback'] and '两条长和两条宽合起来' in bad['feedback'] and '标出所求边' not in bad['feedback'],bad
  assert '标出所求边' in previous['priorValueWrong']['feedback']
  assert bad['state']['variation']['result'].get('diagnosticRuleId')==previous['priorValueWrong']['state']['variation']['result'].get('diagnosticRuleId')
  h=v.locator('.competition-hints')
  h.locator('[data-action=competitionHint]').press('Enter')
  d['H1']=h.locator('[data-hint-id=variation-h1] p').inner_text()
  d['variationH1Figures']=figures(v)
  h.locator('[data-action=competitionHintMore]').press('Enter')
  d['H2']=h.locator('[data-hint-id=variation-h2] p').inner_text()
  d['variationH2Figures']=figures(v)
  for k in ('H1','H2','variationH1Figures','variationH2Figures'):
   assert d[k]==previous[k],(k,d[k],previous[k])
  d['correctNewTarget']=good=submit(newPerimeter)
  assert good['status']=='correct' and good['state']['variation']['result']['scopeId']==before['variation']['scope'] and good['state']['variation']['result']['goalId']==before['variation']['goal']['id']
  assert [(x['input'],x['correct'],x['hinted'],x['independent']) for x in good['state']['attempts']]==[(str(mainLength),False,False,True),(str(newPerimeter),True,True,False)]
  assert good['state']['main']==bad['state']['main']==before['main']
  assert all(x['goal']==before['variation']['goal']['id'] and x['scope']==before['variation']['scope'] and not x['priorMainSolution'] for x in good['state']['attempts'])
  d['observedChecks']={'newPromptUsesKnownWidthAndAsksForFullPerimeter': bool(vmatch) and ('一周' in d['variationStem'] or '周长' in d['variationStem']), 'H2FindPerimeterProperly':('两条长' in d['H2'] and '两条宽' in d['H2'] and ('周长' in d['H2'] or '一周' in d['H2'])), 'noNumericFinalLeak':not any(re.search(rf'(?<!\d){newPerimeter}(?!\d)',q) for q in [bad['feedback'],d['H1'],d['H2'],d['variationColdAx']]),'noStaleLiteralMainGoal':not any('长是多少米' in q for q in [bad['feedback'],d['H1'],d['H2'],d['variationColdAx']])}
  assert all(d['observedChecks'].values()) and d['priorValueWrong']['state']['attempts'][0]['goal']==previous['priorValueWrong']['state']['attempts'][0]['goal']
  assert d['correctNewTarget']['feedback']==previous['correctNewTarget']['feedback']
  d['verdict']='EXACT_WRONG_VARIANT_NOW_CHECKS_FULL_PERIMETER_ORIGINAL_SCORE_GRAPH_HINT_AND_SCOPE_UNCHANGED'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-3800)")
  except Exception:pass
 finally:d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();ctx.close();b.close()
print(json.dumps({k:(d[k]['feedback'] if k in ('priorValueWrong','correctNewTarget') else d[k]) for k in ['engine','version','verdict','mainStem','mainFigures','variationStem','priorValueWrong','correctNewTarget','H1','H2','observedChecks','variationColdFigures','variationH1Figures','variationH2Figures','lastVisible','error'] if k in d},ensure_ascii=False),flush=True)
assert 'verdict' in d
