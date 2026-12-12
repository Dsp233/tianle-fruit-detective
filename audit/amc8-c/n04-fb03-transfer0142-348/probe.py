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
def raw(k):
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
R=Path('/tmp/amc-c-n04-fb03-fraction-whole-transfer0142-348-dec12')
engine=sys.argv[1]
from fractions import Fraction
qaRule=dict(familyId='rule-fraction-reverse',configuration='fraction-wholes:fraction-reverse',seed=1,generatorRevision=3)
query=root+'qa/?'+urllib.parse.urlencode(qaRule)
d=dict(engine=engine,case='RC70 §8.3 scoped whole/unit; RC72 N04 FB03 original transfer-0142 only', rowSHA256='3c37df43e09b4add42c2607f1d2cf91b9367af9cb2cf3ce0c8f1464fd1bfde7d',formal=expected,tree='cda6a27cb51f7a204840697829a09678645d9411',recipe=qaRule,scope='standalone second-fraction-of-first-use variant, new whole vs original post-first remainder',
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
  assert a.ok and blob(a.body())==currentFiles['qa/index.html'] and sha(a.body())==qaHash
  d['actualEntrySHA256']=sha(a.body())
  g.wait_for_function("""()=>document.body.innerText.includes('已加载 rule-fraction-reverse · fraction-wholes:fraction-reverse · seed 1 · 生成版本 3 · COMP-')&&Boolean(document.querySelector('main button[data-action=competitionIndependentVariation]'))""",timeout=65000,polling=200)
  z=next((r for k,r in obs.items() if module in k),None);assert z and sha(z.body())==module and blob(z.body())==currentFiles['assets/final-integration/'+module+'.json']
  d['actualAssetSHA256']=module
  guide=g.get_by_role('button',name='知道了，开始学习',exact=True)
  if guide.count() and guide.first.is_visible():guide.first.press('Enter')
  d['mainStem']=g.locator('main article h2').inner_text()
  m=re.search(r'第一次用掉最初[^，。]+\s*1/(\d+)，第二次用掉剩下[^，。]+\s*1/(\d+)，最后剩\s*(\d+(?:/\d+)?)\s*(张|升)。最初有多少',d['mainStem'])
  assert m,d['mainStem']
  oldD1,oldD2,left0,oldUnit=m.groups();oldD1=int(oldD1);oldD2=int(oldD2);oldLeft=Fraction(left0)
  original=oldLeft/Fraction(oldD1-1,oldD1)/Fraction(oldD2-1,oldD2)
  def figures(x):
   figs=x.locator('figure')
   return [{'innerText':figs.nth(i).inner_text(),'ax':figs.nth(i).aria_snapshot()} for i in range(figs.count()) if figs.nth(i).is_visible()]
  d['mainFigures']=figures(g.locator('main'))
  g.get_by_role('button',name='单独做变式',exact=True).press('Enter')
  v=g.locator('details.competition-extension');v.wait_for(state='visible')
  d['variationStem']=v.locator('[data-variation-prompt]').inner_text()
  d['variationColdAx']=v.aria_snapshot()
  d['variationColdFigures']=figures(v)
  vmatch=re.search(r'沿用原来的\s*(\d+(?:/\d+)?)\s*(张|升)。第一次仍用掉原量的\s*1/(\d+)，第二次改为用掉[“”「」「]*第一次用掉的量[“”「」]*的\s*1/(\d+)。最后剩多少',d['variationStem'])
  assert vmatch,d['variationStem']
  vtotal,vunit,vd1,vd2=vmatch.groups();vtotal=Fraction(vtotal);vd1=int(vd1);vd2=int(vd2)
  assert vtotal==original and vunit==oldUnit and (vd1,vd2)==(oldD1,oldD2)
  firstUsed=vtotal/vd1;firstRemaining=vtotal-firstUsed
  wrongOldWhole=vtotal-firstUsed-firstRemaining/vd2
  newCorrect=vtotal-firstUsed-firstUsed/vd2
  assert firstUsed!=firstRemaining and wrongOldWhole==oldLeft and wrongOldWhole!=newCorrect
  d['oracleFromActualQuestion']={'mainStartingAmount':str(original),'firstUsed':str(firstUsed),'firstRemaining':str(firstRemaining),'newSecondWhole':str(firstUsed),'wrongUsingMainSecondWhole':str(wrongOldWhole),'correctRemaining':str(newCorrect),'unit':vunit}
  def state():
   return g.evaluate("""()=>{const t=playerTask(),c=t.competition,w=competitionState(),id=CompetitionWork.variationId(t),x=w.scopes[id],main=w.scopes.main,scope=CompetitionContentContracts.resolve(t,id),base=CompetitionContentContracts.resolve(t,'main'); return {taskId:t.id,recipe:c.recipe,mode:w.variationMode,variation:{scope:id,goal:scope.goal,raw:x.input.raw,status:x.answerState,model:scope.modelId,result:w.extensionResult,reveals:x.help.revealedHintIds},main:{scope:'main',goal:base.goal,raw:main.input.raw,status:main.answerState,hints:main.help.revealedHintIds,attempts:saved.competition.attempts.filter(a=>a.signature===c.signature&&a.scopeId==='main').length},attempts:saved.competition.extensions.filter(a=>a.signature===c.signature&&a.scopeId===id).map(a=>({input:a.input,scope:a.scopeId,goal:a.goalId,correct:a.correct,independent:a.independent,hinted:a.hinted,priorMainSolution:a.relatedMainSolutionViewed,key:a.submissionKey}))}}""")
  d['before']=before=state()
  assert before['taskId'].startswith('COMP-') and before['recipe']['familyId']=='rule-fraction-reverse' and before['recipe']['seed']==1 and before['recipe']['generatorRevision']==3 and before['mode']=='independent'
  assert before['main']['attempts']==0 and before['attempts']==[] and before['variation']['reveals']==[]
  assert before['main']['goal']['id']!=before['variation']['goal']['id'],before
  assert before['variation']['scope']=='variation:second-fraction-of-first-use' and before['variation']['goal']['name']=='remaining-amount',before
  f=v.locator('input[data-competition-input=extension]');go=v.get_by_role('button',name='检查变式',exact=True)
  assert f.input_value()==''
  def submit(value):
   f.fill(str(value));assert f.input_value()==str(value);go.press('Enter')
   box=v.locator('.variation-feedback');box.wait_for(state='visible')
   return {'input':str(value),'feedback':box.inner_text(),'status':box.get_attribute('data-answer-status'),'ax':box.aria_snapshot(),'state':state()}
  d['priorValueWrong']=bad=submit(wrongOldWhole);save()
  assert bad['status']=='needs_revision' and bad['state']['variation']['result']['scopeId']==before['variation']['scope'] and bad['state']['variation']['result']['goalId']==before['variation']['goal']['id']
  assert bad['state']['attempts'][0]['correct'] is False and bad['state']['attempts'][0]['independent'] is True
  h=v.locator('.competition-hints')
  h.locator('[data-action=competitionHint]').press('Enter')
  d['H1']=h.locator('[data-hint-id=variation-h1] p').inner_text()
  d['variationH1Figures']=figures(v)
  h.locator('[data-action=competitionHintMore]').press('Enter')
  d['H2']=h.locator('[data-hint-id=variation-h2] p').inner_text()
  d['variationH2Figures']=figures(v)
  d['correctNewTarget']=good=submit(newCorrect);save()
  assert good['status']=='correct' and good['state']['variation']['result']['scopeId']==before['variation']['scope'] and good['state']['variation']['result']['goalId']==before['variation']['goal']['id']
  assert [(x['input'],x['correct'],x['hinted'],x['independent']) for x in good['state']['attempts']]==[(str(wrongOldWhole),False,False,True),(str(newCorrect),True,True,False)]
  assert good['state']['main']==bad['state']['main']==before['main']
  assert all(x['goal']==before['variation']['goal']['id'] and x['scope']==before['variation']['scope'] and not x['priorMainSolution'] for x in good['state']['attempts'])
  def show(q):return '第一次用掉' in q or '第一次用量' in q or '第一次用去' in q or '第一次的用量' in q
  hs=[d['H1'],d['H2']]
  figs=[f for l in ('variationColdFigures','variationH1Figures','variationH2Figures') for f in d[l]]
  d['observedChecks']={'newPromptSeparatesFirstUseFromRemaining': show(d['variationStem']), 'H2UsesFirstUseAsWhole':show(d['H2']) and ('第二次' in d['H2'] or '第二个' in d['H2']), 'immediateNamesNewWhole':show(bad['feedback']), 'fallsBackWithoutAssertingOldRemainingIsCorrect':not any('第二次应以剩下' in v for v in [bad['feedback'],*hs]), 'figureAndAXExposeSecondWhole':any(show(z['ax']) and show(z['innerText']) for z in figs) if figs else None,'noNumericFinalLeak':not any(re.search(rf'(?<!\d){re.escape(str(newCorrect))}(?!\d)',q) for q in [bad['feedback'],*hs,d['variationColdAx'],*[f['ax'] for f in figs]])}
  d['verdict']='VARIATION_CHANGED_WHOLE_SAME_SCOPE_WRONG_THEN_CORRECT_OBSERVED'
 except Exception as e:
  d['error']=repr(e)
  try:d['lastVisible']=g.evaluate("()=>document.body.innerText.slice(-3800)")
  except Exception:pass
 finally:d['end']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();ctx.close();b.close()
print(json.dumps({k:(d[k]['feedback'] if k in ('priorValueWrong','correctNewTarget') else d[k]) for k in ['engine','version','verdict','mainStem','mainFigures','variationStem','priorValueWrong','correctNewTarget','H1','H2','observedChecks','variationColdFigures','variationH1Figures','variationH2Figures','lastVisible','error'] if k in d},ensure_ascii=False),flush=True)
assert 'verdict' in d
