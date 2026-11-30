"""Exact published judgment API residual cases, synthetic inputs, no learner answer replay."""
import os,json,hashlib,subprocess,re,sys
from pathlib import Path
root=Path(os.environ["D_PRODUCT"])
formal="167981868986a3ee8c63de294565c6055daa9b5e"
assert subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()==formal
sys.path.insert(0,str(root/"tools"))
from g1_reading_packets import config,unpack
out=Path("r11-probe-output");out.mkdir(exist_ok=True)
mods={}
for p in config((root/"index.html").read_text())["math"]["scripts"]:
 s=unpack(p,lambda n:(root/n).read_bytes()).decode()
 assert hashlib.sha256(s.encode()).hexdigest()==p["id"]
 for name in ["ProblemState","JudgmentEvidence"]:
  marker=re.search(r"const\s+"+name+r"\s*=\s*\(\(",s)
  if marker:
   end=s.find("\nif(typeof module",marker.start())
   if end<0:
    end=s.index("\n})();",marker.start())+len("\n})();") if name=="ProblemState" else s.index(":ProblemState);",marker.start())+len(":ProblemState);")
   body=s[marker.start():end]
   assert name not in mods
   mods[name]={"packet":p["id"],"sha256":hashlib.sha256(body.encode()).hexdigest(),"source":body}
assert set(mods)=={"ProblemState","JudgmentEvidence"},list(mods)
js=r'''
const rows=[];
function t(label,c,input,help,expected){let x=JudgmentEvidence.evaluate(c,input,help),actual=[x.outcome,x.level];rows.push({label,contract:c,input,help,expected,actual,pass:JSON.stringify(actual)===JSON.stringify(expected)})}
const v=["VERIFIED","E2"],w=["INCORRECT",null],u=["UNRECOGNIZED",null],h=["VERIFIED","E1"];
let c={kind:"rational",expected:"3/4"};
for(let x of ["6/8","0.75","(2+1)/4","1-1/4","3÷4"])t("rational alternative",c,x,{},v);
for(let x of ["0.74","3/5","-3/4"])t("rational unequal",c,x,{},w);
for(let x of ["3/0","unknown","", "3/4米","1+".repeat(81)+"1"])t("rational unknown",c,x,{},u);
c={kind:"set",expected:[2,4,6]};for(let x of ["6,4,2","2；6；4","4 6 2"])t("set order",c,x,{},v);
for(let x of ["2,2,6","2,4","2,4,6,8","2,4,7"])t("set wrong",c,x,{},w);
for(let x of ["2,x,6","2,4.0,6","2,1234567890,6",Array(101).fill("2").join(",")])t("set unknown",c,x,{},u);
c={kind:"vector",expected:[2,4,6]};t("vector ordered",c,"2,4,6",{},v);t("vector reordered",c,"6,4,2",{},w);t("vector unknown",c,"2,,x",{},u);
c={kind:"choice",expected:"B"};t("choice right",c,"B",{},v);t("choice wrong",c,"A",{},w);t("choice empty",c,"",{},u);
for(let x of [{methodHelpCount:1},{answerRevealed:true},{methodExposed:true}])t("assisted not E2",c,"B",x,h);
t("unknown contract",{kind:"unsupported"},"B",{},u);
for(let grant of [true,false]){let x=JudgmentEvidence.task({answerContract:c,grantsJudgmentEvidence:grant},"B",{}),actual=[x.outcome,x.level,x.evidenceScope],expected=grant?["VERIFIED","E2","local_decision_prompt"]:["VERIFIED",null,"outcome_only"];rows.push({label:"grant boundary",grant,actual,expected,pass:JSON.stringify(actual)===JSON.stringify(expected)})}
console.log(JSON.stringify(rows));
'''
src="\n".join(mods[k]["source"] for k in ["ProblemState","JudgmentEvidence"])+"\n"+js
res=subprocess.run(["node","-e","require('vm').runInNewContext(require('fs').readFileSync(0,'utf8'),{console})"],input=src,text=True,capture_output=True)
if res.returncode:raise RuntimeError(res.stderr)
rows=json.loads(res.stdout)
report={"formal":formal,"modules":{k:{a:b for a,b in v.items() if a!="source"} for k,v in mods.items()},"rows":rows,"counts":{"total":len(rows),"passed":sum(x["pass"] for x in rows)},"scope":"Exact source independent judgment evaluator, synthetic rational/set/vector/choice contracts. No learner regrading or full browser route assertion."}
(out/"d1-judgment-boundaries.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report["counts"])
