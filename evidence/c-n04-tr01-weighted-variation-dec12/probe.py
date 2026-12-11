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
R=Path('/tmp/amc-c-n04-tr01-weighted-variant-dec12')
engine=sys.argv[1]
query=root+'qa/?'+urllib.parse.urlencode(dict(familyId='natural-weighted',configuration='natural-weighted',seed=1,generatorRevision=5))
d=dict(engine=engine,formal=expected,formalTree=pin['tree'],case='RC70 §8.3 weighted-total changed-whole, FB03/TR-01 exact designated k1 and k6; RC72 transfer-0034',
       source='transfer:0034:teaching_review',sourceManifestSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',
       originalSource='RC70 详细工程设计与实施方案 V2.0 v1 §8.3, TR-01; RC72 original transfer-153 worksheet row 34',
       boundary='Exact formal Git bytes local native browsers, not live WAN; original newer removal variant only; leave old swap-weights recipe, main wrong/right and score, all unrelated candidates untouched.',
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
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 natural-weighted · natural-weighted · seed 1 · 生成版本 5 · COMP-')&&Boolean(document.querySelector('main button[data-action=competitionIndependentVariation]'))""",timeout=65000,polling=180)
  z=next((v for k,v in obs.items() if module in k),None);assert z and sha(z.body())==module
  d['actualModuleSHA256']=module
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['mainStem']=g.locator('main article h2').inner_text()
  m=re.search(r'红队与蓝队人数比为\s*(\d+)\s*[:：]\s*(\d+).*红队每人得\s*(\d+)\s*分，蓝队每人得\s*(\d+)\s*分',d['mainStem'])
  assert m,d['mainStem'];r0,b0,lo,hi=map(int,m.groups())
  assert (r0,b0,lo,hi)==(1,3,3,11)
  g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
  v=g.locator('details.competition-extension');v.wait_for(state='visible')
  d['variantInitialUI']=g.locator('main').inner_text()
  d['variantInitialAX']=v.aria_snapshot()
  d['variantStem']=v.locator('[data-variation-prompt]').inner_text()
  d['visibleInitialFigures']=g.locator('main figure').count()
  assert '得分较高队的成员离开' in d['variantStem'] and '至少离开多少人' in d['variantStem']
  y=re.search(r'均分不超过\s*(\d+)',d['variantStem'])
  assert y
  threshold=int(y.group(1));assert threshold==7
  d['differentValidPopulationsFromVisibleFacts']=[]
  for t in [1,2,3]:
   r,bl=r0*t,b0*t;N=r+bl;T=lo*r+hi*bl
   eligible=[k for k in range(bl+1) if N-k>0 and T-k*hi<=threshold*(N-k)]
   assert eligible
   d['differentValidPopulationsFromVisibleFacts'].append(dict(redCount=r,blueCount=bl,initialSum=T,leastRemoval=eligible[0],justBeforeRemovalNumerator=T-(eligible[0]-1)*hi,justBeforeRemovalDenominator=N-eligible[0]+1,atMinimumNumerator=T-eligible[0]*hi,atMinimumDenominator=N-eligible[0]))
  assert [r['leastRemoval'] for r in d['differentValidPopulationsFromVisibleFacts']]==[2,4,6]
  def snapshot():
   return g.evaluate("""()=>{const t=playerTask(),c=t.competition,w=competitionState(),id=CompetitionWork.variationId(t),x=w.scopes[id],m=w.scopes.main;return {taskId:t.id,recipe:c.recipe,mode:w.variationMode,variation:{id,model:CompetitionContentContracts.resolve(t,id).modelId,goal:CompetitionContentContracts.resolve(t,id).goal.id,status:x.answerState,raw:x.input.raw,shownHelp:x.help.revealedHintIds,internalMath:c.extension.problemState.math,authorKey:c.extension.key,result:w.extensionResult},main:{scope:m.scopeId,goal:CompetitionContentContracts.resolve(t,'main').goal.id,raw:m.input.raw,status:m.answerState,key:m.lastSubmissionKey,attempts:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length},attempts:saved.competition.extensions.filter(a=>a.signature===c.signature&&a.scopeId===id).map(a=>({input:a.input,scope:a.scopeId,goal:a.goalId,correct:a.correct,independent:a.independent,key:a.submissionKey,hinted:a.hinted}))}}""")
  d['before']=before=snapshot()
  assert before['recipe']['familyId']=='natural-weighted' and before['recipe']['seed']==1 and before['recipe']['generatorRevision']==5
  assert before['mode']=='independent' and before['variation']['authorKey']=='remove-high-to-target-v2'
  assert before['main']['attempts']==0 and not before['attempts'] and before['main']['goal']!=before['variation']['goal']
  f=v.locator('input[data-competition-input=extension]');go=v.get_by_role('button',name='检查变式',exact=True)
  assert f.input_value()==''
  f.fill('1');assert f.input_value()=='1';go.press('Enter')
  fb=v.locator('.variation-feedback');fb.wait_for(state='visible')
  d['wrongFeedback']={'status':fb.get_attribute('data-answer-status'),'text':fb.inner_text(),'ax':fb.aria_snapshot()}
  d['wrongState']=bad=snapshot()
  assert d['wrongFeedback']['status']=='needs_revision' and bad['variation']['result']['goalId']==before['variation']['goal'] and bad['variation']['result']['scopeId']==before['variation']['id']
  assert len(bad['attempts'])==1 and bad['attempts'][0]['input']=='1' and bad['attempts'][0]['correct'] is False and bad['attempts'][0]['independent'] is True and bad['main']==before['main']
  h=v.locator('.competition-hints')
  h.locator('[data-action=competitionHint]').press('Enter')
  d['H1']=h.locator('[data-hint-id=variation-h1] p').inner_text()
  h.locator('[data-action=competitionHintMore]').press('Enter')
  d['H2']=h.locator('[data-hint-id=variation-h2] p').inner_text()
  d['afterHelpUI']=g.locator('main').inner_text()
  d['afterHelpAX']=v.aria_snapshot()
  d['visibleHelpFigureCount']=v.locator('figure').count()
  d['visibleHelpFigures']=v.locator('figure').all_inner_texts()
  def record(value):
   f.fill(value);assert f.input_value()==value; go.press('Enter')
   state=snapshot()
   assert state['variation']['result']['input']==value and state['variation']['result']['goalId']==before['variation']['goal'] and state['variation']['result']['scopeId']==before['variation']['id'] and state['main']==bad['main']
   feedback={'status':fb.get_attribute('data-answer-status'),'text':fb.inner_text(),'ax':fb.aria_snapshot()}
   return feedback,state
  d['normativeSixFeedback'],d['normativeSixState']=record('6')
  save()
  if d['normativeSixFeedback']['status']!='correct':
   d['runtimeOracleTwoFeedback'],d['runtimeOracleTwoState']=record('2')
  assert all(a['scope']==before['variation']['id'] and a['goal']==before['variation']['goal'] for a in d.get('runtimeOracleTwoState',d['normativeSixState'])['attempts'])
  d['hasCompleteH2Direction']=all(q in d['H2'] for q in ('剩余总分','人数','新均分'))
  clues=['红队3人','蓝队9人','红队有3人','蓝队有9人','原来3人','原来9人','共12人','总人数12','总人数为12','选定12人','按12人','红队人数3','蓝队人数9','原来共12人','总计12人','合计12人','1:3只是比例']
  title=lambda x:re.sub(r'\s+','',x)
  d['initialPopulationClues']=[c for c in clues if c in title(d['variantInitialUI']+d['variantInitialAX'])]
  d['postHelpPopulationClues']=[c for c in clues if c in title(d['afterHelpUI']+d['afterHelpAX'])]
  d['explicitCountsInFigures']=d['visibleHelpFigures']
  d['evidenceVerdict']='NORMATIVE_SIX_ACCEPTED' if d['normativeSixFeedback']['status']=='correct' else 'NORMATIVE_SIX_REJECTED_AND_RUNTIME_ALTERNATE_TESTED'
  d['assessmentBoundary']='Explicit frozen matrix k=6 compared with product checker; actual visible question and help cannot be assumed to provide any hidden absolute counts.'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-4400)")
  except Exception:pass
 finally:
  d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
  if 'ctx' in locals():ctx.close()
  if 'b' in locals():b.close()
keys=['engine','version','mainStem','variantStem','wrongFeedback','H1','H2','normativeSixFeedback','runtimeOracleTwoFeedback','hasCompleteH2Direction','visibleInitialFigures','visibleHelpFigures','initialPopulationClues','postHelpPopulationClues','evidenceVerdict','error','lastVisible']
print(json.dumps({k:d.get(k) for k in keys},ensure_ascii=False),flush=True)
assert 'evidenceVerdict' in d
