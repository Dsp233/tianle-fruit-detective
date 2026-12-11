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
R=Path('/tmp/amc-c-n04-fb03-shadow-feedback-dec11')
engine=sys.argv[1]
q=root+'qa/?'+urllib.parse.urlencode(dict(familyId='shadowSimilarity',configuration='shadowSimilarity',seed=1,generatorRevision=3))
d=dict(engine=engine,formal=expected,formalTree=pin['tree'],case='N04 FB03 original RC72 transfer-0100; fixed V3-P3-002 old-height labeling / scope handoff',
       source='transfer:0100:teaching_review',rowSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',
       inheritedGraph='5ee9936613508cd08f0fa13da58292921b65a7b4',
       boundary='No artwork or label verification repeated; normal independent numeric variation wrong-to-right only, exact Git formal bytes served locally not live WAN. The stale input from the visible question is not a claim about historical recorded answer.',
       started=datetime.datetime.now(datetime.timezone.utc).isoformat(), errors=[])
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
  a=g.goto(q,wait_until='domcontentloaded',timeout=64000)
  assert a.ok and blob(a.body())==pin['blobs']['qa/index.html'] and sha(a.body())==qaHash
  d['QAEntrySHA256']=sha(a.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 shadowSimilarity · shadowSimilarity · seed 1 · 生成版本 3 · COMP-3A4A6738')&&Boolean(document.querySelector('main button[data-action=competitionIndependentVariation]'))""",timeout=65000,polling=180)
  z=next((v for k,v in obs.items() if module in k),None);assert z and sha(z.body())==module
  d['actualModuleSHA256']=module
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['mainStem']=g.locator('main article h2').inner_text()
  m=re.search(r'小杆高\s*(\d+)，影长\s*(\d+)。.*大杆的影长\s*(\d+)，.*大杆高多少',d['mainStem'])
  assert m,d['mainStem'];h,s,bs=map(int,m.groups())
  assert s==2*h and bs%2==0
  g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
  v=g.locator('details.competition-extension');v.wait_for(state='visible')
  d['variationStem']=v.locator('[data-variation-prompt]').inner_text()
  assert '大杆高度不变' in d['variationStem'] and '影长变为刚才的一半' in d['variationStem'] and '小杆同一时刻的影长' in d['variationStem']
  wrong,right=s,s//2
  d['mathematics']={'fromMainStem':{'oldSmallShadow':s,'oldBigShadow':bs},'fromVariationStem':{'newBigShadow':bs//2},'staleSmallerShadowInput':wrong,'newSmallShadowBySharedFactor':right}
  def state():
   return g.evaluate("""()=>{const t=playerTask(),c=t.competition,w=competitionState(),id=CompetitionWork.variationId(t),x=w.scopes[id],m=w.scopes.main;return {taskId:t.id,recipe:c.recipe,mode:w.variationMode,variation:{id:x.scopeId,goal:CompetitionContentContracts.resolve(t,id).goal.id,status:x.answerState,raw:x.input.raw,result:w.extensionResult,reveals:x.help.revealedHintIds},main:{scope:m.scopeId,goal:CompetitionContentContracts.resolve(t,'main').goal.id,raw:m.input.raw,status:m.answerState,key:m.lastSubmissionKey,reveals:m.help.revealedHintIds,attempts:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length},attempts:saved.competition.extensions.filter(a=>a.signature===c.signature&&a.scopeId===id).map(a=>({input:a.input,scope:a.scopeId,goal:a.goalId,correct:a.correct,independent:a.independent,priorMainSolution:a.relatedMainSolutionViewed,key:a.submissionKey,hinted:a.hinted}))}}""")
  d['before']=before=state(); assert before['variation']['goal']=='shadowSimilarity:variation:small-shadow' and before['main']['goal']=='shadowSimilarity:main:target'
  assert before['mode']=='independent' and before['main']['attempts']==0 and not before['attempts'] and not before['variation']['reveals']
  f=v.locator('input[data-competition-input=extension]');go=v.get_by_role('button',name='检查变式',exact=True)
  assert f.input_value()==''
  f.fill(str(wrong));assert f.input_value()==str(wrong);go.press('Enter')
  out=v.locator('.variation-feedback');out.wait_for(state='visible')
  d['wrongFeedback']={'input':wrong,'status':out.get_attribute('data-answer-status'),'text':out.inner_text(),'ax':out.aria_snapshot()}
  d['wrongState']=bad=state()
  assert bad['variation']['result']['scopeId']==before['variation']['id'] and bad['variation']['result']['goalId']==before['variation']['goal']
  assert bad['variation']['status']=='incorrect' and d['wrongFeedback']['status']=='needs_revision' and len(bad['attempts'])==1 and bad['attempts'][0]['input']==str(wrong) and not bad['attempts'][0]['correct']
  assert not bad['attempts'][0]['hinted'] and bad['main']==before['main']
  hint=v.locator('.competition-hints')
  hint.locator('button[data-action=competitionHint]').press('Enter')
  # Only read textual teaching guidance this time; diagram already archived.
  d['actualScopedTextHint']=hint.locator('[data-hint-id=variation-h1] p').inner_text()
  assert d['actualScopedTextHint']
  assert not re.search(r'(?:^|[^0-9])'+str(right)+r'(?:$|[^0-9])', d['wrongFeedback']['text']+' '+d['actualScopedTextHint'])
  f.fill(str(right));assert f.input_value()==str(right);go.press('Enter')
  d['rightFeedback']={'input':right,'status':out.get_attribute('data-answer-status'),'text':out.inner_text(),'ax':out.aria_snapshot()}
  d['rightState']=good=state()
  assert d['rightFeedback']['status']=='correct' and good['variation']['status']=='correct' and good['main']==before['main']
  assert [r['input'] for r in good['attempts']]==[str(wrong),str(right)] and [r['correct'] for r in good['attempts']]==[False,True]
  assert all(r['goal']==before['variation']['goal'] and r['scope']==before['variation']['id'] and r['independent'] and not r['priorMainSolution'] for r in good['attempts'])
  assert good['attempts'][0]['key']!=good['attempts'][1]['key']
  text=d['wrongFeedback']['text']+' '+d['actualScopedTextHint']
  d['semanticChecks']={'variationFeedbackHasNewCondition':('变' in d['wrongFeedback']['text'] or '新' in d['wrongFeedback']['text']),
    'guideRefersToHeightAndShadow':all(v in text for v in ('影长','高度')) or ('杆的高' in text and '影长' in text),
    'noStaleWrongTarget':not bool(re.search(r'求大杆高|计算大杆高|大杆高度是多少',text)),
    'scopeAndScoring':True}
  d['verdict']='ACTUAL_SMALL_SHADOW_SCOPE_SCORING_AND_GUIDANCE' if all(d['semanticChecks'].values()) else 'OBSERVED_GAP_REQUIRES_CONTRACT_COMPARISON'
 except Exception as e:
  d['error']=repr(e)
  try:d['endVisible']=g.evaluate("()=>document.body.innerText.slice(-4400)")
  except Exception:pass
 finally:
  d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
  if 'ctx' in locals():ctx.close()
  if 'b' in locals():b.close()
print(json.dumps({k:d.get(k) for k in ['version','mathematics','wrongFeedback','actualScopedTextHint','rightFeedback','semanticChecks','verdict','error','endVisible']},ensure_ascii=False),flush=True)
assert 'verdict' in d
