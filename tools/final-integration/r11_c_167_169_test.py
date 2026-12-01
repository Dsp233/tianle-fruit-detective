"""Targeted browser regression for C #167-169; no global mathematics regrading."""
import argparse, functools, hashlib, json, re, threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
p.add_argument("--site",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--engine",required=True);p.add_argument("--public",default="")
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(a.site)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=a.public.rstrip("/")+"/" if a.public else "http://127.0.0.1:"+str(srv.server_port)+"/"
report={"engine":a.engine,"url":url,"checks":{},"errors":[]}
def ready(page):page.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def goto(page,f,seed=1):
 page.goto(url+"qa/?familyId="+f+"&configuration="+f+"&seed="+str(seed)+"&generatorRevision=3",wait_until="domcontentloaded");ready(page)
 rec=page.evaluate("()=>AMC8_QA.current()")
 for k,v in {"familyId":f,"configuration":f,"seed":seed,"generatorRevision":3}.items():assert rec[k]==v,(k,rec)
 return rec
def shot(page,name):
 path=a.out/(a.engine+"-"+name+".png");page.screenshot(path=str(path),full_page=True)
 return {"file":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
def pick(page,value):
 choices=page.locator("#app [data-action=competitionPick]:visible")
 if choices.count():
  hits=[e for e in choices.all() if e.inner_text().strip()==str(value)];assert len(hits)==1,(value,choices.all_inner_texts());hits[0].click()
 else:page.locator('#app [data-competition-input="main"]:visible').fill(str(value))
 page.locator("#app [data-action=check]:visible").first.click();ready(page)
def variation(page,f,answer,identity,keywords):
 rec=goto(page,f);assert page.evaluate("()=>playerTask()?.id")==identity
 # Freeze main answer/variation contract and verify only presentation changes.
 before=page.evaluate("""()=>{const t=playerTask(),c=t.competition;return {id:t.id,recipe:c.recipe,answer:c.answer,variantAnswer:c.extension.answer,signature:c.signature,variantKey:c.extension.key}}""")
 assert str(before["answer"])==str(answer),before
 pick(page,answer)
 page.locator("[data-action=competitionIndependentVariation]:visible").first.click();ready(page)
 ext=page.locator("details.competition-extension:visible").first
 initial=ext.inner_text();assert "朗读提示 1" not in initial
 state=[]
 for level,action in [(1,"competitionHint"),(2,"competitionHintMore")]:
  ext.locator("[data-action="+action+"]:visible:enabled").first.click();ready(page)
  # Compare visual text, accessibility and actual utterance requests to one contract.
  hint=page.evaluate("""(i)=>{const t=playerTask();return CompetitionContentContracts.resolve(t,'variation').hints[i-1]}""",level)
  text=ext.inner_text();ax=ext.aria_snapshot()
  assert hint["prompt"] in text and hint["prompt"] in ax,(f,level,hint,text)
  assert hint["prompt"]==hint["narrationText"]
  assert "比较变式和主问题：已知条件" not in text and "按照变式的新条件重新建立数量关系" not in text
  if level==1:
   later=page.evaluate("()=>CompetitionContentContracts.resolve(playerTask(),'variation').hints[1].prompt")
   assert later not in ext.inner_text() and later not in ax
  # No submitted/prefilled answer. Every actual hint button is exercised.
  assert ext.get_by_role("textbox",name="答案").input_value()==""
  page.evaluate("""()=>{window.__cSpeech=[];if(window.speechSynthesis)window.speechSynthesis.speak=u=>window.__cSpeech.push(u.text)}""")
  ext.get_by_role("button",name=f"朗读第{level}条提示",exact=True).click()
  calls=page.evaluate("()=>window.__cSpeech")
  assert calls and calls[-1]==hint["narrationText"].replace("+","加"),(f,level,calls,hint)
  figures=ext.locator("figure:visible").evaluate_all("""els=>els.map(e=>({html:e.outerHTML,text:e.innerText,rects:[...e.querySelectorAll('svg rect')].map(r=>r.getAttribute('fill'))}))""")
  if f=="divisorPowers":
   assert len(figures)==1 and len(figures[0]["rects"])==28 and len(set(figures[0]["rects"]))==1,figures
   assert "两个指数都须为偶数" not in str(figures) and "两个指数都须为偶数" not in ax
  state.append({"level":level,"hint":hint,"text":text,"ax":ax,"speech":calls,"figures":figures,"shot":shot(page,f+"-h"+str(level))})
 assert state[0]["hint"]["prompt"]!=state[1]["hint"]["prompt"]
 assert all(k in state[1]["hint"]["prompt"] for k in keywords),(f,state[1]["hint"])
 after=page.evaluate("""()=>{const t=playerTask(),c=t.competition;return {id:t.id,recipe:c.recipe,answer:c.answer,variantAnswer:c.extension.answer,signature:c.signature,variantKey:c.extension.key}}""")
 assert before==after,(before,after)
 report["checks"][f]={"identity":rec,"contract":before,"stages":state}
def feedback(page,seed,wrong,identity):
 rec=goto(page,"recurrenceRemainders",seed);assert page.evaluate("()=>playerTask()?.id")==identity
 pick(page,wrong)
 status=page.locator("#app").inner_text()
 assert "这次还没答对" in status and "完整周期" in status and "末段" in status and "最后一项" in status,status
 assert "你漏" not in status
 report["checks"]["feedback-"+str(seed)]={"identity":rec,"text":status,"shot":shot(page,"feedback-"+str(seed))}
def wording(page,f,expected,forbidden):
 rec=goto(page,f)
 page.locator("#app [data-action=competitionShowSolution]:visible").first.click();ready(page)
 solution=page.locator("#app .competition-solutions").inner_text()
 assert expected in solution and forbidden not in solution,solution
 report["checks"]["wording-"+f]={"identity":rec,"text":solution,"shot":shot(page,"wording-"+f)}
cases=[
 ("telescopingDifferences",40,"COMP-C1682453",["抵消","端点"]),
 ("natural-angleRatio",90,"COMP-045F44A7",["内角总和","比例"]),
 ("riverTravel",60,"COMP-FFCA4854",["静水速度","路程"]),
 ("mixedPacks",24,"COMP-FE5D420A",["4a+6b","费用"]),
 ("divisorPowers",28,"COMP-190E8165",["平方","网格"])
]
try:
 with sync_playwright() as pw:
  b=getattr(pw,a.engine).launch(headless=True,**({"args":["--no-sandbox","--disable-dev-shm-usage"]} if a.engine=="chromium" else {}))
  checks=[(x[0],lambda page,x=x:variation(page,*x)) for x in cases]
  checks.extend([("feedback-5",lambda page:feedback(page,5,18,"COMP-E01981F8")),("feedback-2",lambda page:feedback(page,2,33,"COMP-8497CBC3")),("wording-recurrenceBackwards",lambda page:wording(page,"recurrenceBackwards","第k−2项 = 第k项−第k−1项","前一项 = 当前项−紧邻的前项")),("wording-mixedPacks",lambda page:wording(page,"mixedPacks","a为4支装包数，b为6支装包数","4×包数+6×包数"))])
  for name,check in checks:
   ctx=b.new_context(viewport={"width":1024,"height":768});page=ctx.new_page();page.set_default_timeout(15000)
   try:
    if a.public:
     for path in ("index.html","qa/index.html"):
      resp=page.request.get(url+path+"?c167169="+a.engine,headers={"Cache-Control":"no-cache"});assert resp.ok and hashlib.sha256(resp.body()).hexdigest()==hashlib.sha256((a.site/path).read_bytes()).hexdigest(),path
    check(page)
   except Exception as exc:
    report["errors"].append({"name":name,"error":repr(exc)})
    try:shot(page,name+"-failed")
    except Exception:pass
   finally:ctx.close()
  b.close()
 report["status"]="FAIL" if report["errors"] else "PASS"
finally:
 srv.shutdown();(a.out/(a.engine+"-targeted.json")).write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps({"status":report.get("status"),"checks":list(report["checks"]),"errors":report["errors"]},ensure_ascii=False),flush=True)
assert report["status"]=="PASS",report["errors"]
