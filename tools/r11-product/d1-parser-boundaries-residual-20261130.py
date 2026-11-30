"""Only untested parser/alternative-expression assertions, exact deployed packet. No learner regrade."""
import os,json,hashlib,subprocess,re,sys
from pathlib import Path
root=Path(os.environ["D_PRODUCT"])
assert subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()=="167981868986a3ee8c63de294565c6055daa9b5e"
sys.path.insert(0,str(root/"tools"))
from g1_reading_packets import config,unpack
out=Path("r11-probe-output");out.mkdir(exist_ok=True)
packets=config((root/"index.html").read_text())["math"]["scripts"]
mods={}
for p in packets:
 s=unpack(p,lambda n:(root/n).read_bytes()).decode()
 assert hashlib.sha256(s.encode()).hexdigest()==p["id"]
 for name in ["RelationExpression","CompetitionModelWorkspace","CompetitionRelations"]:
  marker=re.search(r"const\s+"+name+r"\s*=\s*\(\(\)\s*=>\s*\{",s)
  if marker:
   end=s.index("\n})();",marker.start())+len("\n})();")
   body=s[marker.start():end]
   assert name not in mods
   mods[name]={"packet":p["id"],"sha256":hashlib.sha256(body.encode()).hexdigest(),"source":body}
assert set(mods)=={"RelationExpression","CompetitionModelWorkspace","CompetitionRelations"},list(mods)
js=r'''
const results=[];
function test(group,label,fn,expected){
 try{let actual=fn();results.push({group,label,actual,expected,pass:JSON.stringify(actual)===JSON.stringify(expected)})}
 catch(e){results.push({group,label,error:String(e),expected,pass:expected==="THROWS"})}
}
for(const [a,b,expected] of [
 ["2甲+3乙","3乙+甲+甲",true],["甲=2乙","2甲=4乙",true],["2甲+4=10","甲=3",true],["乙+2甲=12","12=2甲+乙",true],
 ["甲/2+0.5甲","甲",true],["(甲+乙)*2","2甲+2乙",true],["甲=2","甲=3",false],["甲+乙","甲-乙",false],
 ["甲*乙","甲",false],["甲/0","甲",false],["甲=2=3","甲=2",false],["丁+甲","甲",false],["甲","甲=0",false],
 ["0=0","甲=0",false],["甲-甲=0","甲=0",false],["甲+1.25","甲+5/4",true],["乙","甲+1",false]
])test("linear","equiv:"+a+" vs "+b,()=>RelationExpression.equivalent(a,b),expected);
test("linear","alias substitution",()=>RelationExpression.equivalent("乙+甲","3甲",{乙:"2甲"}),true);
test("linear","recognized but wrong equation",()=>RelationExpression.recognizes({linearContract:{expected:["甲=2"]}},"甲=3"),true);
test("linear","wrong rejected",()=>RelationExpression.accepts({linearContract:{expected:["甲=2"]}},"甲=3"),false);
test("linear","oversize",()=>RelationExpression.parse("1+".repeat(100)+"1")===null,true);
for(const [a,b,expected] of [
 ["甲+乙+丙","丙+(乙+甲)",true],["甲*乙*丙","丙*(乙*甲)",true],["总人数×2","2*总人数",true],
 ["甲-乙","乙-甲",false],["甲/乙","乙/甲",false],["甲>=乙","乙>=甲",false],["甲>=乙","甲≥乙",true],
 ["甲-(乙+丙)","(甲-乙)-丙",false]
])test("workspace","canonical:"+a+" vs "+b,()=>CompetitionModelWorkspace.canonical(CompetitionModelWorkspace.parse(a))===CompetitionModelWorkspace.canonical(CompetitionModelWorkspace.parse(b)),expected);
for(const a of ["","甲+","甲=乙","甲[0]","甲;乙","(甲+乙","1".repeat(161)])test("workspace","invalid:"+a,()=>CompetitionModelWorkspace.parse(a)===null,true);
for(const [n,d,expected] of [[2,4,"1/2"],[-3,-6,"1/2"],[3,-6,"-1/2"],[0,8,"0"],[6,3,"2"]])test("rational","normalize:"+n+"/"+d,()=>CompetitionRelations.format(CompetitionRelations.q(n,d)),expected);
for(const [n,d] of [[1,0],[Number.MAX_SAFE_INTEGER+1,1],[1.2,1]])test("rational","invalid:"+n+"/"+d,()=>CompetitionRelations.q(n,d),"THROWS");
console.log(JSON.stringify(results));
'''
# Standalone declarations from the exact immutable deployed JS, not rewritten parser copies.
src="\n".join(m["source"] for m in mods.values())+"\n"+js
res=subprocess.run(["node","-"],input=src,text=True,capture_output=True,check=True)
rows=json.loads(res.stdout)
report={"formal":"167981868986a3ee8c63de294565c6055daa9b5e","modules":{k:{a:b for a,b in v.items() if a!="source"} for k,v in mods.items()},"rows":rows,"counts":{"total":len(rows),"passed":sum(x["pass"] for x in rows)},"scope":"Pure exact source parser/equivalence/normalization only. No new integrated task or end-answer test, no full native or all grader claim."}
(out/"d1-parser-boundaries.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report["counts"]))
