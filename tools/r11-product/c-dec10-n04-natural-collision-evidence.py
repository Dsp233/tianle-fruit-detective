"""N04 FB04: probe naturally shipped diagnostic collisions, not altered fixtures.
C exploratory evidence only; no whole-contract credit or independent signoff.
"""
import json,sys,re,hashlib
from pathlib import Path
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright
engine=sys.argv[1];out=Path("evidence");out.mkdir(exist_ok=True)
origin="https://dsp233.github.io/tianle-fruit-detective/"
formal="136d35751b4ae80d9262a2df979baaaa2404652e"
cases=[("rule-join-piece","joined-length:join-piece"),("rule-weighted-mean","weighted-total:weighted-mean"),("rule-weighted-score","weighted-total:weighted-score"),("rule-packs-enough","finite-purchase:packs-enough")]
report={"scope":"N04 FB04 bounded new real shipped main diagnostic collisions, seed2-5, four original configurations. No modified fixture, no injected application state, no baseline retest.","formal":formal,"engine":engine,"discoveries":[],"actual":[],"errors":[],"signoffDelta":0}
def marker(ctx):return ctx.request.get(origin+"amc8-g1-release.json",headers={"Cache-Control":"no-cache"}).json()["sourceSha"]
def ready(page):page.wait_for_function("Boolean(window.AMC8_QA)&&typeof playerTask==='function'&&Boolean(playerTask()?.competition)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=45000)
def record(page):
 return {"text":page.locator("#app").inner_text(),"AX":page.locator("#app").aria_snapshot()}
def submit(page,value):
 form=page.locator('form[data-competition-form=main]')
 opts=form.locator('[data-action=competitionPick]')
 matches=[x for x in opts.all() if x.inner_text().strip()==str(value)]
 if len(matches)==1:matches[0].click()
 else:
  fields=form.locator('input:not([type=hidden]):visible')
  if fields.count()!=1:raise ValueError("natural wrong value is not available in main UI")
  fields.fill(str(value))
 form.locator('[data-action=check]').click();ready(page)
 return form.locator('[data-answer-status]').first.inner_text(),form.locator('[data-answer-status]').first.get_attribute("data-answer-status")
def exact_oracle(family,math,answer):
 # A separate arithmetic check; only use known actual generator parameter keys.
 p=math.get("params",math)
 from fractions import Fraction as F
 if family=="rule-join-piece":
  n,piece,lap=map(lambda k:F(p[k]),("n","piece","lap"));expected=n*piece-(n-1)*lap
 elif family=="rule-weighted-mean":
  a,b,low,high=map(lambda k:F(p[k]),("a","b","low","high"));expected=(a*low+b*high)/(a+b)
 elif family=="rule-weighted-score":
  a,b,mean,high=map(lambda k:F(p[k]),("a","b","mean","high"));expected=((a+b)*mean-b*high)/a
 elif family=="rule-packs-enough":
  size,single,pack,count=map(lambda k:int(p[k]),("size","single","pack","count"));expected=min(n*pack+max(0,count-n*size)*single for n in range((count+size-1)//size+1))
 else:raise ValueError("unknown oracle")
 return str(expected), F(str(answer))==F(expected)
with sync_playwright() as pw:
 browser=getattr(pw,engine).launch(headless=True,**({"args":["--no-sandbox","--disable-dev-shm-usage"]} if engine=="chromium" else {}))
 report["version"]=browser.version
 ctx=browser.new_context(viewport={"width":1024,"height":768})
 report["markerBefore"]=marker(ctx);assert report["markerBefore"]==formal
 for family,configuration in cases:
  for seed in range(2,6):
   page=ctx.new_page();page.set_default_timeout(12000)
   try:
    url=origin+"qa/?"+urlencode({"familyId":family,"configuration":configuration,"seed":seed,"generatorRevision":1})
    res=page.goto(url,wait_until="domcontentloaded");ready(page)
    d=page.evaluate("""()=>{const t=playerTask(),c=t.competition,ms=c.misconceptions||[];const collisions=[];for(const x of ms){if(ProblemState.equal(x.value,c.answer))continue;const matched=[...new Set(ms.filter(y=>ProblemState.equal(x.value,y.value)).map(y=>y.feedback).filter(Boolean))];if(matched.length>1&&!collisions.some(y=>ProblemState.equal(y.input,x.value)))collisions.push({input:x.value,matched});}return {id:t.id,recipe:c.recipe,math:c.math,answer:c.answer,prompt:t.prompt,options:t.options,misconceptions:ms,collisions};}""")
    assert d["recipe"]["familyId"]==family and d["recipe"]["seed"]==seed and d["recipe"]["generatorRevision"]==1,d["recipe"]
    row={"url":url,"status":res.status,"task":d,"ui":record(page)["text"][:2500]}
    report["discoveries"].append(row)
    if not d["collisions"]:continue
    for collision in d["collisions"][:1]:
     inp=collision["input"]
     if str(inp) not in [str(x) for x in (d.get("options") or [])] and page.locator('form[data-competition-form=main] input:not([type=hidden]):visible').count()!=1:
      row["unavailableNativeInput"]=str(inp);continue
     expected,ok=exact_oracle(family,d["math"],d["answer"])
     assert ok,("independent arithmetic differs",expected,d["answer"],d["math"])
     feedback,status=submit(page,inp);wrong=record(page)
     diagnosis=page.evaluate("""input=>CompetitionFeedback.diagnose({task:playerTask(),input,scopeId:'main'})""",str(inp))
     page.screenshot(path=str(out/f"{engine}-{family}-{seed}-wrong.png"),full_page=True)
     right,correctstatus=submit(page,expected)
     page.screenshot(path=str(out/f"{engine}-{family}-{seed}-right.png"),full_page=True)
     item={"family":family,"seed":seed,"id":d["id"],"math":d["math"],"input":inp,"matched":collision["matched"],"feedback":feedback,"wrongStatus":status,"wrongUI":wrong,"diagnosisReadOnly":diagnosis,"oracle":expected,"right":right,"correctStatus":correctstatus,"bothRulesRecorded":set(diagnosis.get("ruleCollision",{}).get("matchedChecks",[]))==set(collision["matched"])}
     report["actual"].append(item)
     assert status!="correct" and correctstatus=="correct",item
    if any(x["family"]==family for x in report["actual"]):break
   except Exception as ex:report["errors"].append({"family":family,"seed":seed,"error":str(ex)[:1500]})
   finally:page.close()
 report["markerAfter"]=marker(ctx);assert report["markerAfter"]==formal
 ctx.close();browser.close()
report["status"]="OBSERVED_BOUNDED_NATIVE_SCOPE"
(out/f"{engine}.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print("N04_RESULT",json.dumps({"engine":engine,"discovered":len(report["discoveries"]),"actual":[{k:v for k,v in x.items() if k in ["family","seed","id","input","matched","feedback","wrongStatus","oracle","correctStatus","bothRulesRecorded"]} for x in report["actual"]],"errors":report["errors"]},ensure_ascii=False))
