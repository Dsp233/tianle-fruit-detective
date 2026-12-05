import hashlib,json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path.cwd()
sys.path.insert(0,str(root/'tools'))
from g1_reading_packets import config,unpack
c=config((root/'index.html').read_text())
row,=[r for r in c['math']['scripts'] if b'function statementFigureSource(f)' in unpack(r,lambda x:(root/x).read_bytes())]
js=unpack(row,lambda x:(root/x).read_bytes()).decode()
a=js.index("function statementFigureSource(f)");b=js.index("function givenRayDiagram",a)
i=js.index("function statementFigures(a)");j=js.index("function statementTable",i)
code=js[a:b]+js[i:j]
evidence=json.loads(Path('../amc8-batch3-evidence/crops182.json').read_text())
with sync_playwright() as pw:
 for name in ('chromium','webkit'):
  opts={'executable_path':os.environ['AMC_CHROMIUM'],'args':['--no-sandbox']} if name=='chromium' else {}
  browser=getattr(pw,name).launch(**opts);p=browser.new_page()
  p.goto('http://127.0.0.1:4188/index.html#math')
  p.wait_for_function('window.__AMC8_MATH_NAV&&window.__AMC8_CHILD_FORMS',timeout=60000)
  for exam,expected in evidence["crops"].items():
   out=p.evaluate("""([src,exam])=>{
    const esc=x=>String(x).replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
    const givenRayDiagram=()=>'';
    const forms=window.__AMC8_CHILD_FORMS.problems;
    const r=ConnectedLearning.review(ExamMapping.data.problems[exam]);
    const active=r.record?.givenFigures??[];
    const f=forms[exam].givenFigures[0];
    const render=eval('(()=>{'+src+';return statementFigures;})()');
    const d=document.createElement('section');d.dataset.c182=exam;
    d.innerHTML=render({definition:{givenFigures:active}});document.body.append(d);
    return {reviewed:r.eligible,reason:r.reasonCodes,formHash:f.sha256,activeHash:active[0]?.sha256,
      historicalAssetStillAvailable:Object.values(window.__AMC8_SOURCE_FIGURES).some(x=>typeof x==='string'&&x.includes(exam==='AMC8-2006-04'?'fe75651f':'0b88a780'))};
   }""",[code,exam])
   assert out['reviewed'] and out['formHash']==expected['current']==out['activeHash'] and out['historicalAssetStillAvailable'],out
   fig=p.locator('[data-c182="'+exam+'"] [data-rtm-statement-image]')
   fig.evaluate('img=>img.decode()')
   assert fig.evaluate('img=>[img.naturalWidth,img.naturalHeight]')==expected['size']
   url=fig.get_attribute('src');r=p.request.get(url)
   assert r.ok and hashlib.sha256(r.body()).hexdigest()==expected['current']
   evidence.setdefault('browser',{}).setdefault(name,{})[exam]={"eligible":True,"resolvedHash":out["activeHash"],"nativeRenderer":True,"decoded":True}
  browser.close()
print(json.dumps(evidence,ensure_ascii=False,indent=2))
