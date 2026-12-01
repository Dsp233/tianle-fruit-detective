"""Only the affected returned-quantity family; compare the frozen baseline."""
import argparse, functools, hashlib, json, re, threading, zipfile, csv, io, time
from fractions import Fraction
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
p.add_argument("--baseline",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
p.add_argument("--out",type=Path,required=True);p.add_argument("--engine",required=True);p.add_argument("--public",default="");p.add_argument("--sha",required=True)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def serve(root):
 s=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(root)))
 threading.Thread(target=s.serve_forever,daemon=True).start()
 return s,"http://127.0.0.1:"+str(s.server_port)+"/"
oldserver,oldurl=serve(a.baseline)
newserver,newurl=serve(a.candidate)
if a.public:newurl=a.public.rstrip("/")+"/"
oldh2="把最初总数看作一整个量，两次取出的量都按题目指定的整体表示；用原量减去两次用量。"
newh2="把最初总数看作一整个量，两次取出的量都按题目指定的整体表示；从原量减去第一次取出量，加上中间放回的量，再减去第二次取出量。"
h1="给每次取走的分数圈出它对应的整体；后一次还以剩余量为整体吗？"
report={"engine":a.engine,"candidate":a.sha,"public":bool(a.public),"rows":[]}
def ready(p):p.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def q(p,action):return p.locator('#app [data-action="'+action+'"]:visible')
def click(p,action):
 t=q(p,action);assert t.count() and t.first.is_enabled(),action;t.first.click();ready(p)
def norm(v):
 try:return Fraction(str(v).strip())
 except:return None
def saved_state(p):
 return p.evaluate("()=>{let w=competitionState();return {scope:w.scopes[w.activeScopeId],extensions:saved.competition?.extensions||[],attempts:saved.competition?.attempts||[]}}")
def figure(ex):
 return ex.locator("figure:visible").evaluate_all("es=>es.map(e=>({text:e.innerText,svg:[...e.querySelectorAll('svg')].map(s=>s.outerHTML)}))")
def run(browser,url,row,new):
 ctx=browser.new_context(viewport={"width":1024,"height":768})
 ctx.add_init_script("""(()=>{let pending=null;window.__voice=[];const v={name:'test',lang:'zh-CN',voiceURI:'test',localService:true,default:true};Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(text){this.text=text}},configurable:true});Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[v],speak(u){pending=u;window.__voice.push({action:'speak',text:u.text})},cancel(){window.__voice.push({action:'cancel',pending:pending?.text||null});pending=null},get speaking(){return !!pending},get pending(){return false},get paused(){return false},addEventListener(){},removeEventListener(){}},configurable:true})})()""")
 page=ctx.new_page();page.set_default_timeout(15000)
 try:
  fam,cfg,seed,rev=row
  page.goto(url+"qa/?familyId="+fam+"&configuration="+cfg+"&seed="+str(seed)+"&generatorRevision="+str(rev),wait_until="domcontentloaded");ready(page)
  identity=page.evaluate("()=>AMC8_QA.current()")
  assert (identity["familyId"],identity["configuration"],identity["seed"],identity["generatorRevision"])==row,identity
  before=page.evaluate("""()=>{const t=playerTask(),c=t.competition;return {id:t.id,prompt:t.prompt,recipe:c.recipe,answer:c.answer,signature:c.signature,extension:c.extension,mainAnswerContract:CompetitionContentContracts.resolve(t,'main').answerContract}}""")
  assert "放回" in before["prompt"] and "最初总数" in before["extension"]["prompt"],before
  expected=before["answer"]
  if cfg=="fractionSharedRemainder" and seed==1 and rev==3:
   assert str(expected)=="48" and norm(before["extension"]["answer"])==54,before
  choices=q(page,"competitionPick")
  if choices.count():
   hits=[e for e in choices.all() if norm(e.inner_text())==norm(expected)];assert len(hits)==1;hits[0].click()
  else:
   box=page.locator('[data-competition-input=main]:visible,[data-competition-input=final]:visible');assert box.count()==1;box.fill(str(expected))
  click(page,"check")
  assert page.evaluate("()=>competitionState().scopes.main.answerState")=="correct"
  click(page,"competitionIndependentVariation")
  ex=page.locator("details.competition-extension[open]:visible");assert ex.count()==1
  initial=ex.inner_text();state0=saved_state(page);stages=[]
  for level,act in [(1,"competitionHint"),(2,"competitionHintMore")]:
   target=ex.locator('[data-action='+act+']:visible');assert target.count()==1;target.click();ready(page)
   hint=page.evaluate("(i)=>CompetitionContentContracts.resolve(playerTask(),'variation').hints[i-1]",level)
   text=ex.inner_text();ax=ex.aria_snapshot()
   expected_hint=h1 if level==1 else (newh2 if new else oldh2)
   assert hint["prompt"]==expected_hint and hint["narrationText"]==expected_hint,(row,level,hint)
   assert expected_hint in text and expected_hint in ax,(row,level,text)
   if level==1:assert newh2 not in text and oldh2 not in text
   answer=ex.get_by_role("textbox",name="答案");assert answer.count()==1 and answer.input_value()==""
   btn=ex.locator('[data-action=competitionReadHint]:visible');assert btn.count()
   n=len(page.evaluate('window.__voice'));btn.last.click()
   page.wait_for_function("n=>window.__voice.slice(n).some(x=>x.action==='speak')",arg=n,timeout=8000)
   calls=page.evaluate('window.__voice')[n:];assert any(v.get("text")==expected_hint for v in calls),calls
   stages.append({"hint":hint,"text":text,"ax":ax,"speech":calls,"figures":figure(ex)})
   if new and seed==1:
    page.screenshot(path=str(a.out/(a.engine+"-"+cfg+"-h"+str(level)+".png")),full_page=True)
   if q(page,"speechStop").count():q(page,"speechStop").first.click();ready(page)
  state2=saved_state(page)
  assert state2["scope"]["answerState"]=="editing"
  assert state0["extensions"]==state2["extensions"] and state0["attempts"]==state2["attempts"],"history changed by hint"
  return {"contract":before,"initial":initial,"stages":stages,"historyUnchanged":True}
 finally:ctx.close()
with zipfile.ZipFile(a.baseline/'muse/rc73/rc73-muse-acceptance-kit.zip') as z:
 rows=list(csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))))
 configs=sorted({(x['familyId'],x['configurationId'],int(x['generatorRevision'])) for x in rows if x['familyId']=='fractionSharedRemainder' and x['environment']=='native_chrome'})
assert configs, "no affected configs in frozen ledger"
# All historical family configurations, plus two seed changes on the same generator path.
cases=[(f,c,s,r) for f,c,r in configs for s in (1,2,3)]
report["configurationCount"]=len(configs)
try:
 with sync_playwright() as pw:
  browser=getattr(pw,a.engine).launch(headless=True,**({"args":["--no-sandbox","--disable-dev-shm-usage"]} if a.engine=="chromium" else {}))
  if a.public:
   ctx=browser.new_context();page=ctx.new_page()
   for i in range(40):
    try:
     r=page.request.get(newurl+"amc8-g1-release.json?c167="+str(time.time_ns()),headers={"Cache-Control":"no-cache"})
     if r.ok and r.json()=={"mode":"release","sourceSha":a.sha}:break
    except Exception:pass
    time.sleep(15)
   else:raise AssertionError("public release receipt mismatch")
   import subprocess
   paths=subprocess.check_output(["git","-C",str(a.candidate),"diff","--name-only","d81d3d2527a240ec745016a5f432e504c92077aa",a.sha],text=True).splitlines()
   paths=[x for x in paths if x.endswith("index.html") or x.startswith("assets/final-integration/")]
   report["publicHashes"]={}
   for path in paths:
    r=page.request.get(newurl+path+"?c167="+str(time.time_ns()),headers={"Cache-Control":"no-cache"})
    assert r.ok and r.body()==(a.candidate/path).read_bytes(),path
    report["publicHashes"][path]=hashlib.sha256(r.body()).hexdigest()
   ctx.close()
  for row in cases:
   prev=run(browser,oldurl,row,False);cur=run(browser,newurl,row,True)
   assert prev["contract"]==cur["contract"],("task or grading data changed",row)
   assert prev["initial"]==cur["initial"],("initial text changed",row)
   assert prev["stages"][0]["hint"]==cur["stages"][0]["hint"],("H1 changed",row)
   for i in (0,1):assert prev["stages"][i]["figures"]==cur["stages"][i]["figures"],("figure changed",row,i)
   report["rows"].append({"recipe":row,"baseline":prev,"candidate":cur,"status":"PASS"})
  if a.public:
   ctx=browser.new_context();r=ctx.request.get(newurl+"amc8-g1-release.json?c167after="+str(time.time_ns()),headers={"Cache-Control":"no-cache"})
   assert r.ok and r.json()=={"mode":"release","sourceSha":a.sha};ctx.close()
  browser.close()
 report["status"]="PASS"
finally:
 oldserver.shutdown();newserver.shutdown()
 (a.out/"returned-result.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print("C167_RETURNED_RESULT "+json.dumps({"status":report.get("status","FAIL"),"engine":a.engine,"configs":configs,"passed":len(report["rows"]),"total":len(cases),"publicHashes":report.get("publicHashes",{})},ensure_ascii=False),flush=True)
assert report["status"]=="PASS"
