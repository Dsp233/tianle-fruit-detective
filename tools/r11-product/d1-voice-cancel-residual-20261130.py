"""Residual Q10 native stop/cancel, no answers or hint replay, published hash pinned."""
import asyncio,json,os,hashlib,traceback,subprocess,time
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(os.environ["D_PRODUCT"]); OUT=Path("r11-probe-output"); OUT.mkdir(exist_ok=True)
FORMAL="167981868986a3ee8c63de294565c6055daa9b5e"
assert subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()==FORMAL
PUB="https://dsp233.github.io/tianle-fruit-detective/"
ENGINE=os.environ["D_ENGINE"]
report={"formal":FORMAL,"engine":ENGINE,"checks":{},"errors":[]}
async def shot(p,n):
 f=OUT/(n+".png");await p.screenshot(path=str(f),full_page=True);return {"file":f.name,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()}
async def events(p):return await p.evaluate("()=>window.__voiceEvents")
async def snapshot(p):
 return await p.evaluate("""()=>{let w=competitionState();return {task:playerTask()?.id,help:w.scopes.main.help,attempts:saved.competition?.attempts||[]}}""")
async def main():
 async with async_playwright() as pw:
  b=await getattr(pw,ENGINE).launch(headless=True,**({"args":["--no-sandbox"]} if ENGINE=="chromium" else {}))
  ctx=await b.new_context(viewport={"width":1024,"height":768})
  await ctx.add_init_script("""(()=>{window.__voiceEvents=[];let s=window.speechSynthesis;if(!s)return;for(let k of ['speak','cancel','pause','resume']){let f=s[k].bind(s);s[k]=function(...a){window.__voiceEvents.push({action:k,text:a[0]?.text||null,at:Date.now()});return f(...a)}}})()""")
  p=await ctx.new_page();p.set_default_timeout(12000)
  p.on("pageerror",lambda e:report["errors"].append(str(e)))
  r=await p.request.get(PUB+"index.html?d1res="+str(time.time_ns()),headers={"Cache-Control":"no-cache"})
  report["identity"]={"response":hashlib.sha256(await r.body()).hexdigest(),"expected":hashlib.sha256((ROOT/"index.html").read_bytes()).hexdigest()}
  assert r.ok and report["identity"]["response"]==report["identity"]["expected"]
  await p.goto(PUB+"qa/?familyId=outsideAngle&configuration=outsideAngle&seed=1&generatorRevision=3",wait_until="domcontentloaded")
  await p.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
  z=report["checks"]; z["before"]=await snapshot(p)
  q=p.locator("#app [data-action=competitionRead]:visible").first
  stop=p.locator('[data-action=speechStop]:visible').first
  await q.click(); z["readCalls"]=await events(p)
  z["stopControl"]=await stop.count()
  await stop.click(); z["afterStopCalls"]=await events(p);z["afterStop"]=await snapshot(p);z["stopShot"]=await shot(p,"stop")
  await q.click(); z["beforeSwitchCalls"]=await events(p)
  target=p.locator(".topbar [data-action=reading]:visible").first
  await target.click()
  await p.wait_for_function("Boolean(window.__AMC8_ReadingRuntime)",timeout=60000)
  z["afterSwitchCalls"]=await events(p);z["switchShot"]=await shot(p,"switch")
  z["checks"]={"explicitCancel":any(x["action"]=="cancel" for x in z["afterStopCalls"][len(z["readCalls"]):]),"stateUnchanged":z["before"]==z["afterStop"],"switchCancel":any(x["action"]=="cancel" for x in z["afterSwitchCalls"][len(z["beforeSwitchCalls"]):]),"speechRequested":any(x["action"]=="speak" for x in z["readCalls"])}
  await ctx.close();await b.close()
try:asyncio.run(main())
except Exception:report["errors"].append(traceback.format_exc())
finally:(OUT/"d1-voice-cancel.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({"engine":ENGINE,"checks":report["checks"].get("checks"),"errors":report["errors"]},ensure_ascii=False))
