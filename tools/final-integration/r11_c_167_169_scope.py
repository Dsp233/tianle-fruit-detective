"""Compare frozen and candidate contracts on the exact 151 D1 variation configurations.
This is a presentation/identity comparison, not a mathematics correctness regrade."""
import argparse,functools,json,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for name in ("frozen","candidate","original","out"):p.add_argument("--"+name,type=Path,required=True)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
old=json.loads(next(a.original.rglob("d1-visual-semantic-chromium-*.json")).read_text())
report={"scope":"original D1 151 configured variations","historicalFormal":old["formal"],"shard":old["shard"],"rows":[],"errors":[]}
class H(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def serve(root):
 s=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(root)))
 threading.Thread(target=s.serve_forever,daemon=True).start()
 return s
servers=[serve(a.frozen),serve(a.candidate)]
def snapshot(page,srv,recipe):
 qs=urlencode({k:recipe[k] for k in ("familyId","configuration","seed","generatorRevision")})
 page.goto("http://127.0.0.1:"+str(srv.server_port)+"/qa/?"+qs,wait_until="domcontentloaded")
 page.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
 return page.evaluate("""()=>{const t=playerTask(),c=t.competition,m=CompetitionContentContracts.resolve(t,'main'),v=CompetitionContentContracts.resolve(t,'variation');
 return {qa:AMC8_QA.current(),taskId:t.id,identity:CompetitionIdentity.key(t),recipe:c.recipe,signature:c.signature,variantKey:c.extension.key,
 main:{answer:c.answer,answerContract:m.answerContract,goal:m.goal,prompt:m.promptText,diagram:m.diagram,hints:m.hints},
 variant:{answer:c.extension.answer,answerContract:v.answerContract,goal:v.goal,prompt:v.promptText,diagram:v.diagram,hints:v.hints},
 attempts:saved.competition?.attempts||[],extensions:saved.competition?.extensions||[]}}""")
def stable(s):
 v={k:v for k,v in s["variant"].items() if k not in ("hints","diagram")}
 return {**{k:v for k,v in s.items() if k!="variant"},"variant":v}
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
  contexts=[browser.new_context(viewport={"width":1024,"height":768}) for _ in servers]
  pages=[ctx.new_page() for ctx in contexts]
  for origin in old["rows"]:
   row={"caseId":origin["caseId"],"recipe":origin["recipe"]}
   report["rows"].append(row)
   try:
    before,after=[snapshot(page,srv,origin["recipe"]) for page,srv in zip(pages,servers)]
    assert before["taskId"]==after["taskId"]==origin["phase"]["initial"]["id"],(before["taskId"],after["taskId"],origin["phase"]["initial"]["id"])
    assert stable(before)==stable(after),"non-presentation contract changed"
    assert all(after["qa"].get(k)==origin["recipe"][k] for k in ("familyId","configuration","seed","generatorRevision")),after["qa"]
    fam=origin["recipe"]["familyId"]
    if fam=="divisorPowers":
     assert after["variant"]["diagram"]["even"] is False and after["variant"]["diagram"]["a"]==before["variant"]["diagram"]["a"] and after["variant"]["diagram"]["b"]==before["variant"]["diagram"]["b"]
    else:assert before["variant"]["diagram"]==after["variant"]["diagram"],"unrelated diagram changed"
    hints=after["variant"]["hints"];assert len(hints)>=2 and hints[0]["prompt"]!=hints[1]["prompt"]
    assert all(h["prompt"]==h["narrationText"] for h in hints)
    for hint in hints:
     assert not any(g in hint["prompt"] for g in ["比较变式和主问题：已知条件","按照变式的新条件重新建立数量关系","请按这个关系自己完成变式的判断或计算","本次条件是“"]),hint
    row.update({"taskId":after["taskId"],"mainPrompt":after["main"]["prompt"],"variantPrompt":after["variant"]["prompt"],"oldHints":before["variant"]["hints"],"hints":hints,"answerIdentityPreserved":True,"variantKey":after["variantKey"],"status":"PASS"})
   except Exception as exc:
    row.update({"status":"FAIL","error":repr(exc)});report["errors"].append({"caseId":row["caseId"],"recipe":row["recipe"],"error":repr(exc)})
   (a.out/"scope.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
  for ctx in contexts:ctx.close()
  browser.close()
finally:
 for s in servers:s.shutdown()
 report["pass"]=sum(r["status"]=="PASS" for r in report["rows"])
 report["count"]=len(report["rows"]);report["status"]="FAIL" if report["errors"] else "PASS"
 (a.out/"scope.json").write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps({"shard":report["shard"],"status":report["status"],"pass":report["pass"],"count":report["count"],"errors":report["errors"]},ensure_ascii=False),flush=True)
assert report["status"]=="PASS",report["errors"]
