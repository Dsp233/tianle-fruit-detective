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
from fractions import Fraction
from math import comb
R=Path('/tmp/amc-c-n04-fb03-conditional-transfer0120-dec12')
engine=sys.argv[1]
query=root+'qa/?'+urllib.parse.urlencode(dict(familyId='conditionalBalls',configuration='conditionalBalls',seed=1,generatorRevision=3))
d=dict(engine=engine,formal=expected,formalTree=pin['tree'],target='RC70 §8.3 conditional-sampling/wrong-whole, FB03, RC72 original transfer-0120 conditionalBalls seed1/rev3',
       worksheet='transfer:0120:teaching_review',worksheetSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',
       boundary='Native real teaching UI on pinned shipped Git bytes via localhost. Reuse old whole result as this variation’s intentional stale input, never submit main and never attribute unique learner cause from number. No live public or whole signoff.',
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
  rsp=g.goto(query,wait_until='domcontentloaded',timeout=64000)
  assert rsp.ok and blob(rsp.body())==pin['blobs']['qa/index.html'] and sha(rsp.body())==qaHash
  d['QAEntrySHA256']=sha(rsp.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 conditionalBalls · conditionalBalls · seed 1 · 生成版本 3 · COMP-6411C93D')&&Boolean(document.querySelector('[data-action=competitionIndependentVariation]'))""",timeout=65000,polling=180)
  z=next((v for k,v in obs.items() if module in k),None);assert z and sha(z.body())==module
  d['actuallyLoadedModule']=module
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['mainStem']=g.locator('main article h2').inner_text()
  m=re.search(r'袋中\s*(\d+)\s*个红球、\s*(\d+)\s*个蓝球',d['mainStem'])
  assert m and '至少有一个红球' in d['mainStem'] and '不放回' in d['mainStem'],d['mainStem']
  rr,bb=map(int,m.groups());positive=comb(rr,2);oldDen=positive+rr*bb;newDen=positive+comb(bb,2)
  wrong,right=str(Fraction(positive,oldDen)),str(Fraction(positive,newDen))
  assert (wrong,right)==('5/17','1/2')
  d['independentOracle']={'red':rr,'blue':bb,'targetRedPairs':positive,'oldWholeRedOrMixed':oldDen,'changedWholeSameColourRedOrBlue':newDen,'originalOldValueWrongInVariation':wrong,'correctOnlyForVariation':right}
  g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
  v=g.locator('details.competition-extension');v.wait_for(state='visible')
  d['variantStem']=v.locator('[data-variation-prompt]').inner_text()
  assert '已知两个颜色相同' in d['variantStem'] and '两个都是红球' in d['variantStem']
  d['variantColdAX']=v.aria_snapshot()
  def summary():
   return g.evaluate("""()=>{const t=playerTask(),c=t.competition,w=competitionState(),id=CompetitionWork.variationId(t),vs=w.scopes[id],ms=w.scopes.main,desc=CompetitionContentContracts.resolve(t,id),base=CompetitionContentContracts.resolve(t,'main');return {taskId:t.id,recipe:c.recipe,mode:w.variationMode,variation:{id,goal:desc.goal.id,model:desc.modelId,math:c.extension.problemState.math,currentInput:w.extensionInput,result:w.extensionResult,answer:vs.answerState,hints:vs.help.revealedHintIds},main:{scope:'main',goal:base.goal.id,hints:ms.help.revealedHintIds,answer:ms.answerState,submissionKey:ms.lastSubmissionKey,attempts:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length},attempts:saved.competition.extensions.filter(a=>a.signature===c.signature&&a.scopeId===id).map(a=>({input:a.input,scope:a.scopeId,goal:a.goalId,correct:a.correct,independent:a.independent,hinted:a.hinted,priorMainSolution:a.relatedMainSolutionViewed,key:a.submissionKey}))}}""")
  d['before']=before=summary()
  assert before['mode']=='independent' and before['variation']['math'].get('condition')=='same-color' and before['recipe']['seed']==1 and before['recipe']['generatorRevision']==3
  assert before['main']['attempts']==0 and not before['attempts'] and not before['variation']['hints']
  field=v.locator('input[data-competition-input=extension]');go=v.get_by_role('button',name='检查变式',exact=True)
  def submit(value):
   field.fill(value);assert field.input_value()==value;go.press('Enter')
   out=v.locator('.variation-feedback');out.wait_for(state='visible')
   return {'feedback':out.inner_text(),'status':out.get_attribute('data-answer-status'),'ax':out.aria_snapshot(),'record':summary()}
  d['wrong']=bad=submit(wrong)
  assert bad['status']=='needs_revision' and bad['record']['variation']['result']['scopeId']==before['variation']['id'] and bad['record']['variation']['result']['goalId']==before['variation']['goal']
  assert len(bad['record']['attempts'])==1 and bad['record']['attempts'][0]['correct'] is False and bad['record']['attempts'][0]['independent'] is True
  x=bad['feedback'];d['classificationChecks']={'alignedToSameColour':'同色球对' in x and '新样本范围' in x and '分母' in x,'doesNotReapplyOldWhole':'至少有一个红球' not in x and '只有红或红蓝' not in x,'allowsNeutralCorrectionNoCausalAttribution':'你错把' not in x and '你用了' not in x,'noNumericFinalLeak':not any(y in x for y in ('1/2','二分之一','50%'))}
  d['right']=good=submit(right)
  assert good['status']=='correct' and good['record']['variation']['answer']=='correct'
  assert [a['input'] for a in good['record']['attempts']]==[wrong,right] and [a['correct'] for a in good['record']['attempts']]==[False,True]
  assert all(a['scope']==before['variation']['id'] and a['goal']==before['variation']['goal'] and not a['hinted'] and not a['priorMainSolution'] for a in good['record']['attempts'])
  assert good['record']['attempts'][0]['key']!=good['record']['attempts'][1]['key'] and good['record']['main']==bad['record']['main']==before['main']
  d['verdict']='CHANGED_SAME_COLOUR_WHOLE_APPLIED_IN_REAL_VARIATION' if all(d['classificationChecks'].values()) else 'WEIGHTED_CONTRACT_REVIEW_REAL_FEEDBACK_MISMATCH'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-3100)")
  except Exception:pass
 finally:
  d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
  if 'ctx' in locals():ctx.close()
  if 'b' in locals():b.close()
print(json.dumps({k:(d[k]['feedback'] if k in ('wrong','right') else d[k]) for k in ['engine','verdict','mainStem','variantStem','independentOracle','wrong','right','classificationChecks','lastVisible','error'] if k in d},ensure_ascii=False),flush=True)
assert 'verdict' in d
