"""Only RC79-C17 original explicitly reviewed remediation route. No replay of saved profiles."""
import os,json,traceback,hashlib
from pathlib import Path
# Reuse existing native navigation helpers only; pinned formal replaces old historical base.
src=Path("tools/r11-product/d-v3-public-natural-only-20261128.py").read_text()
exec(src.split("# New assertions on restored actual synthetic profiles only.")[0].replace("fcef9785308363379b028129871c92700e1f93d4","167981868986a3ee8c63de294565c6055daa9b5e"))
ENGINE=os.environ["D_ENGINE"]
report={"formal":"167981868986a3ee8c63de294565c6055daa9b5e","engine":ENGINE,"steps":[],"errors":[]}
def capture(p,label):
 a=active(p)
 report["steps"].append({"label":label,"active":a,"record":state_report(p),"body":p.locator("#app").inner_text(),"shot":snap(p,label)})
 return a
def click(p,action):
 q=loc(p,action);assert q.count() and q.first.is_enabled(),(action,q.count());q.first.click();ready(p)
def pick(p,value):
 q=p.locator('[data-action=rtmChoice][data-value="'+value+'"]:visible');assert q.count()==1,(value,q.count());q.click();ready(p);click(p,"rtmSubmit")
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({"args":["--no-sandbox"]} if ENGINE=="chromium" else {}))
  ctx=b.new_context(viewport={"width":1024,"height":768});p=ctx.new_page();p.set_default_timeout(15000)
  p.on("pageerror",lambda e:report["errors"].append(str(e)))
  p.on("dialog",lambda d:d.accept() if "家长" in d.message or d.type=="beforeunload" else d.dismiss())
  res=p.request.get(PUB+"index.html?d1="+str(time.time_ns()),headers={"Cache-Control":"no-cache"}) if "time" in globals() else p.request.get(PUB+"index.html",headers={"Cache-Control":"no-cache"})
  report["identity"]=hashlib.sha256(res.body()).hexdigest();assert report["identity"]==hashlib.sha256((ROOT/"index.html").read_bytes()).hexdigest()
  math_home(p);select_scope(p,["A01","A02","L01","L02"])
  choose_group(p,"AMC8-2000-01")
  a=capture(p,"01-parent-before")
  assert a["id"]=="RTM-2000-01-DECISION",a["id"]
  # Freeze reference-chain reasoning from original reviewed source: 40 / 2 - 3, not (40-3)/2.
  assert "40" in p.locator("#app").inner_text()
  pick(p,"wrong_reference");wrong=capture(p,"02-parent-first-wrong")
  assert wrong["feedback"]["outcome"]=="INCORRECT"
  click(p,"rtmHint");parent=capture(p,"03-parent-hint")
  if not loc(p,"rtmDiagnostic").count() or not loc(p,"rtmDiagnostic").first.is_enabled():
   report["disposition"]="EXPLICIT_REVIEW_ROUTE_NOT_NATIVE_AVAILABLE"
  else:
   click(p,"rtmDiagnostic");probe=capture(p,"04-probe")
   assert probe["id"]=="RTM-2000-01-CONTRAST" and probe["attemptId"]!=parent["attemptId"]
   # Changing reference from half to whole: 40-3, not 40/2-3.
   pick(p,"same");bad=capture(p,"05-probe-confirms-reference-error");assert bad["feedback"]["outcome"]=="INCORRECT"
   pick(p,"changed_reference");good=capture(p,"06-probe-remedied")
   assert good["feedback"]["outcome"]=="VERIFIED" and good["feedback"]["level"] is None and good["feedback"]["evidenceScope"]=="remediation_support_only"
   click(p,"rtmNext");returned=capture(p,"07-original-returned")
   assert returned["attemptId"]==parent["attemptId"] and returned["input"]==parent["input"] and returned["helpLevel"]==parent["helpLevel"]
   pick(p,"chain");corrected=capture(p,"08-original-corrected");assert corrected["feedback"]["outcome"]=="VERIFIED"
   click(p,"rtmNext");fresh=capture(p,"09-canonical-contrast")
   assert fresh["id"]=="RTM-2000-01-CONTRAST" and fresh["attemptId"]!=probe["attemptId"]
   pick(p,"changed_reference");capture(p,"10-canonical-contrast-answered")
   click(p,"rtmNext");integration=capture(p,"11-new-integration")
   assert integration["id"]=="RTM-2000-01-INTEGRATION"
   assert "54" in p.locator("#app").inner_text()
   p.locator("[data-rtm-input]:visible").fill("14");ready(p);click(p,"rtmSubmit")
   result=capture(p,"12-new-integration-answered");assert result["feedback"]["outcome"]=="VERIFIED"
   report["disposition"]="OBSERVED"
  ctx.storage_state(path=str(OUT/"d1-native-remediation-storage.json"));ctx.close();b.close()
except Exception:report["errors"].append(traceback.format_exc())
finally:
 srv.shutdown()
 (OUT/"d1-native-remediation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({"engine":ENGINE,"steps":[s["label"] for s in report["steps"]],"disposition":report.get("disposition"),"errors":report["errors"]},ensure_ascii=False))
