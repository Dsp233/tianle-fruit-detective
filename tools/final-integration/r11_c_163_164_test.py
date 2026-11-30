"""C-only targeted browser checks; archived D1 output is the reproduction oracle."""
import argparse,functools,hashlib,json,math,re,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for n in ("site","out","visual","rotation"):p.add_argument("--"+n,type=Path,required=True)
p.add_argument("--engine",required=True);p.add_argument("--public",default="")
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
srv=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(a.site)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=a.public.rstrip("/")+"/" if a.public else "http://127.0.0.1:"+str(srv.server_port)+"/"
report={"engine":a.engine,"url":url,"checks":{}}
def read(root,name):return json.loads(next(root.rglob(name)).read_text())
def ready(page):page.wait_for_function("Boolean(window.AMC8_QA)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)
def goto(page,f,seed=1):
    page.goto(url+"qa/?familyId="+f+"&configuration="+f+"&seed="+str(seed)+"&generatorRevision=3",wait_until="domcontentloaded");ready(page)
    rec=page.evaluate("()=>AMC8_QA.current()")
    for k,v in {"familyId":f,"configuration":f,"seed":seed,"generatorRevision":3}.items():
        assert rec[k]==v,(k,rec)
    return rec
def shot(page,name):
    path=a.out/(a.engine+"-"+name+".png");page.screenshot(path=str(path),full_page=True)
    return {"file":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
def diagram(page):
    groups=page.locator("details.competition-extension .scene-strip-rows:visible").evaluate_all("""groups=>groups.map(g=>[...g.querySelectorAll('.scene-strip-row')].map(r=>({label:r.querySelector('b').textContent.trim(),parts:Number(r.querySelector('.scene-strip').dataset.parts),cells:r.querySelectorAll('.scene-strip i').length,value:r.querySelector('span').textContent.trim()}))).filter(rows=>rows.some(r=>r.label==='只取偶数'))""")
    expected=[{"label":"只取偶数","parts":5,"cells":5,"value":"2、4、6、8、10"},{"label":"反向排列","parts":5,"cells":5,"value":"10、8、6、4、2"}]
    assert groups and all(rows==expected for rows in groups),groups
    return groups
def pair(page):
    old=read(a.visual,"d1-current-visual.json");row=next(x for x in old["rows"] if x["caseId"].endswith("I0276"))
    assert not row["errors"]
    for key in ("H1","H2"):
        assert 'data-parts="10"' in row[key]["dom"]["html"] and "1、2、…、10" in row[key]["dom"]["text"]
    rec=goto(page,"pairedSum")
    assert page.evaluate("()=>playerTask()?.id")==row["initial"]["id"]
    # Use D1's existing frozen answer only to enter the variation, not a regrade.
    choices=page.locator("#app [data-action=competitionPick]:visible")
    if choices.count():
        hits=[e for e in choices.all() if e.inner_text().strip()=="55"];assert len(hits)==1;hits[0].click()
    else:page.locator('#app [data-competition-input="main"]:visible').fill("55")
    page.locator("#app [data-action=check]:visible").first.click();ready(page)
    page.locator("[data-action=competitionIndependentVariation]:visible").first.click();ready(page)
    ext=page.locator("details.competition-extension:visible").first
    ext.locator("[data-action=competitionHint]:visible").first.click();ready(page)
    h1=diagram(page);s1=shot(page,"163-h1")
    ext.locator("[data-action=competitionHintMore]:visible:enabled").first.click();ready(page)
    h2=diagram(page);s2=shot(page,"163-h2")
    report["checks"]["163"]={"recipe":rec,"H1":h1,"H2":h2,"shots":[s1,s2],"reusedD1":True}
def rotate(page):
    old=read(a.rotation,"d1-rotation-voice.json")
    prior=old["checks"]["rotation"]
    assert not old["errors"] and "不能把所有有序涂法统一除以 5" in prior["renderedExplanation"]
    rec=goto(page,"rotatingColors")
    for k in ("familyId","configuration","seed","generatorRevision"):assert rec[k]==prior["recipe"][k]
    page.locator("#app [data-action=competitionShowSolution]:visible").first.click();ready(page)
    solution=page.locator("#app .competition-solutions").inner_text()
    assert "10÷5=2" in solution and "互质" in solution and "其他题设若存在" in solution,solution
    assert "不能把所有有序涂法统一除以 5" not in solution
    s=shot(page,"164-coprime")
    # One representative noncoprime generated variant; no answer is submitted.
    noncoprime=None
    for seed in range(2,17):
        rec2=goto(page,"rotatingColors",seed)
        t=page.locator("#app").inner_text()
        m=re.search(r"圆环有\s*(\d+)\s*个等距位置，把其中\s*(\d+)\s*个涂红",t)
        assert m,t[:1000]
        n,red=map(int,m.groups())
        if math.gcd(n,red)>1:
            page.locator("#app [data-action=competitionShowSolution]:visible").first.click();ready(page)
            explanation=page.locator("#app .competition-solutions").inner_text()
            assert "公因数" in explanation and "不能统一除以" in explanation,explanation
            noncoprime={"recipe":rec2,"positions":n,"red":red,"explanation":explanation,"shot":shot(page,"164-noncoprime")}
            break
    assert noncoprime is not None
    report["checks"]["164"]={"recipe":rec,"solution":solution,"shot":s,"noncoprime":noncoprime,"reusedD1":True}
try:
    with sync_playwright() as pw:
        b=getattr(pw,a.engine).launch(headless=True,**({"args":["--no-sandbox","--disable-dev-shm-usage"]} if a.engine=="chromium" else {}))
        for check in (pair,rotate):
            ctx=b.new_context(viewport={"width":1024,"height":768});page=ctx.new_page();page.set_default_timeout(15000)
            if a.public:
                for path in ("index.html","qa/index.html"):
                    resp=page.request.get(url+path+"?c163164="+a.engine,headers={"Cache-Control":"no-cache"})
                    assert resp.ok and hashlib.sha256(resp.body()).hexdigest()==hashlib.sha256((a.site/path).read_bytes()).hexdigest(),path
            check(page);ctx.close()
        b.close()
    report["status"]="PASS"
except Exception as exc:
    report["status"]="FAIL";report["error"]=repr(exc);raise
finally:
    srv.shutdown();(a.out/(a.engine+"-targeted.json")).write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False),flush=True)
