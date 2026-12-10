"""C self-test only, actual dual-browser UI. Does not substitute independent D1."""
import argparse, functools, hashlib, json, threading, re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
p.add_argument("--baseline",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
p.add_argument("--out",type=Path,required=True);p.add_argument("--engine",required=True);p.add_argument("--sha",required=True)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def serve(path):
 s=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(path)))
 threading.Thread(target=s.serve_forever,daemon=True).start()
 return s,"http://127.0.0.1:"+str(s.server_port)+"/"
old,oldurl=serve(a.baseline);new,newurl=serve(a.candidate)
report={"engine":a.engine,"sha":a.sha,"kind":"C actual UI self-test; not D1 independent","rows":[]}
query="qa/?familyId=stepwiseRoute&configuration=stepwiseRoute&seed=1&generatorRevision=3"
def ready(p):p.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def q(p,act):return p.locator('#app [data-action="'+act+'"]:visible')
def click(p,act):
 el=q(p,act);assert el.count(),act;el.first.click();ready(p)
def pick(p,value):
 el=q(p,'competitionPick').filter(has_text=re.compile("^"+re.escape(value)+"$"));assert el.count()==1,(value,q(p,"competitionPick").all_inner_texts())
 el.click();click(p,"check")
def text(p):return p.locator("#app").inner_text()
def capture(p,name):
 v={"text":text(p),"ax":p.locator("#app").aria_snapshot()}
 p.screenshot(path=str(a.out/(a.engine+"-"+name+".png")),full_page=True)
 return v
def run(browser,url,label,case,patched):
 ctx=browser.new_context(viewport={"width":1024,"height":768});p=ctx.new_page();p.set_default_timeout(15000)
 try:
  p.goto(url+query,wait_until="domcontentloaded");ready(p)
  identity=p.evaluate("()=>AMC8_QA.current()")
  assert (identity["familyId"],identity["configuration"],identity["seed"],identity["generatorRevision"])==("stepwiseRoute","stepwiseRoute",1,3),identity
  contract=p.evaluate("""()=>{let t=playerTask(),c=t.competition;return {id:t.id,recipe:c.recipe,math:c.math,prompt:t.prompt,answer:c.answer,signature:c.signature,extension:c.extension,options:[...t.options].sort(),graph:ReasoningGraph.create(c)}}""")
  assert contract["id"]=="COMP-251266BC",contract["id"]
  assert str(contract["answer"])=="1/2",contract["answer"]
  # Remove only intended contextual metadata from comparison, retaining all other graph details.
  graph=contract["graph"]
  for r in graph["routes"]:
   for n in r["nodes"]:
    if r["id"]=="family-quantities" and n["id"]=="target":
     specific=n.pop("exactErrorDiagnostic",None)
     if patched:assert specific and specific["input"]=="1/4"
     else:assert specific is None
  figures=p.locator("#app figure:visible").evaluate_all("els=>els.map(e=>e.outerHTML)")
  o={"case":case,"identity":identity,"contract":contract,"figures":figures}
  if case=="0047":
   pick(p,"2/3");o["wrong"]=capture(p,label+"-0047-wrong")
   assert "这次还没答对" in o["wrong"]["text"],o["wrong"]
   if patched:
    assert all(k in o["wrong"]["text"] for k in ["岔口","边界只剩一个方向","完整路线的概率不一定相同"])
    assert "完整路线的概率不一定相同" in o["wrong"]["ax"]
   else:assert "逐段检查完整路线" in o["wrong"]["text"]
   pick(p,"1/2");o["right"]=capture(p,label+"-0047-right");assert "答对了" in o["right"]["text"]
  else:
   click(p,"reasoningOpen");
   route=p.locator('[data-action=reasoningRoute][data-code=family-quantities]:visible');assert route.count()==1;route.click();ready(p)
   for stage,answer in [("decision-1","每个岔口的合法方向"),("route-count","4"),("decision-2","沿唯一方向的概率为1")]:
    panel=p.locator('.reasoning-panel');assert panel.get_attribute("data-reasoning-stage")==stage,(stage,panel.inner_text())
    field=panel.locator('[data-competition-input=reasoning]');field.fill(answer);click(p,"reasoningCheck")
    assert "这一步与条件一致" in text(p)
   panel=p.locator('.reasoning-panel');assert panel.get_attribute("data-reasoning-stage")=="target"
   field=panel.locator('[data-competition-input=reasoning]');field.fill("1/4");click(p,"reasoningCheck")
   o["wrong"]=capture(p,label+"-0048-wrong")
   click(p,"reasoningHint");o["H1"]=p.locator(".reasoning-hint").inner_text()
   click(p,"reasoningHint");o["H2"]=capture(p,label+"-0048-H2")
   if patched:
    assert "先向右再向上、先向上再向右" in o["wrong"]["text"]
    assert all(k in o["H2"]["text"] for k in ["先向右再向上","先向上再向右","互斥事件"])
    assert "互斥事件" in o["H2"]["ax"]
   else:assert "把涉及同一量的条件放在一起" in o["H2"]["text"]
   assert panel.locator('[data-competition-input=reasoning]').input_value()=="1/4"
   panel.locator('[data-competition-input=reasoning]').fill("1/2");click(p,"reasoningCheck")
   o["right"]=capture(p,label+"-0048-right");assert "这一步与条件一致" in o["right"]["text"]
  return o
 finally:ctx.close()
try:
 with sync_playwright() as pw:
  b=getattr(pw,a.engine).launch(headless=True,**({"args":["--no-sandbox","--disable-dev-shm-usage"]} if a.engine=="chromium" else {}))
  for case in ("0047","0048"):
   prev=run(b,oldurl,"baseline",case,False);cur=run(b,newurl,"candidate",case,True)
   assert prev["contract"]==cur["contract"],"unintended task/graph change"
   assert prev["figures"]==cur["figures"],"figure changed"
   if case=="0048":assert prev["H1"]==cur["H1"]
   report["rows"].append({"case":case,"baseline":prev,"candidate":cur,"status":"PASS"})
  b.close()
 report["status"]="PASS"
finally:
 old.shutdown();new.shutdown()
 (a.out/"result.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print("C0047_0048_RESULT",json.dumps({"status":report.get("status","FAIL"),"engine":a.engine,"passed":[x["case"] for x in report["rows"]]},ensure_ascii=False))
assert report["status"]=="PASS"
