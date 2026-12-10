"""C-side actual candidate UI check only, not independent D2."""
import sys,json,functools,threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]);engine=sys.argv[2];sha=sys.argv[3];out=Path("candidate-evidence");out.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(root)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{srv.server_port}/qa/?"+urlencode({"familyId":"rule-packs-enough","configuration":"finite-purchase:packs-enough","seed":5,"generatorRevision":1})
report={"scope":"C actual candidate UI, newly observed FB04 only","candidate":sha,"engine":engine,"signoffDelta":0}
def ready(p):p.wait_for_function("Boolean(window.AMC8_QA)&&typeof playerTask==='function'&&Boolean(playerTask()?.competition)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=45000)
def record(p,name):
 p.screenshot(path=str(out/f"{engine}-{name}.png"),full_page=True)
 return {"text":p.locator("#app").inner_text(),"AX":p.locator("#app").aria_snapshot()}
def submit(p,value):
 f=p.locator('form[data-competition-form=main]')
 matches=[x for x in f.locator('[data-action=competitionPick]').all() if x.inner_text().strip()==value]
 if len(matches)==1:matches[0].click()
 else:
  field=f.locator('input:not([type=hidden]):visible');assert field.count()==1;field.fill(value)
 f.locator('[data-action=check]').click();ready(p)
 return f.locator('[data-answer-status]').first.get_attribute("data-answer-status")
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch(headless=True,**({"args":["--no-sandbox","--disable-dev-shm-usage"]} if engine=="chromium" else {}))
  p=b.new_page(viewport={"width":1024,"height":768})
  p.goto(url,wait_until="domcontentloaded");ready(p)
  identity=p.evaluate("""()=>{let t=playerTask(),c=t.competition;return {id:t.id,recipe:c.recipe,math:c.math,answer:c.answer,prompt:t.prompt,options:t.options,misconceptions:c.misconceptions}}""")
  assert identity["id"]=="COMP-F201ABD0" and identity["recipe"]["seed"]==5 and str(identity["answer"])=="18"
  assert identity["math"]["params"]=={"size":3,"single":4,"pack":10,"count":5}
  report["identity"]=identity
  assert submit(p,"20")=="needs_revision";report["wrong"]=record(p,"wrong")
  hint="每包3支，题目要求至少买够5支。核对整包和单买组合是否满足数量要求，再比较各个可行方案的总费用。"
  assert hint in report["wrong"]["text"] and hint in report["wrong"]["AX"]
  assert "18" not in hint
  diag=p.evaluate("""()=>CompetitionFeedback.diagnose({task:playerTask(),input:'20',scopeId:'main'})""")
  report["diagnostic"]=diag
  assert diag["diagnosticRuleId"]=="rule-packs-enough:main:ruleCollision" and len(diag["ruleCollision"]["matchedChecks"])==2 and diag["text"]==hint
  assert submit(p,"18")=="correct";report["right"]=record(p,"right")
  report["status"]="PASS"
  b.close()
finally:
 srv.shutdown()
 (out/f"{engine}.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print("NEW_FB04_RESULT",json.dumps({"engine":engine,"status":report.get("status","FAIL"),"diagnostic":report.get("diagnostic")},ensure_ascii=False))
assert report["status"]=="PASS"
