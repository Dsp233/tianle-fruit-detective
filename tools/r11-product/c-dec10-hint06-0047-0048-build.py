"""Patch only the two original D1 stepwiseRoute diagnostic gaps."""
import sys,json,copy,subprocess
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools"))
from g1_reading_packets import ENTRIES,config,unpack,pack,replace_config,sha
guard="c.recipe?.engine===3&&c.recipe.familyId==='stepwiseRoute'&&(c.recipe.configurationId==null||c.recipe.configurationId==='stepwiseRoute')&&c.recipe.seed===1&&c.recipe.generatorRevision===3&&m.w===2&&m.h===2&&m.x===1&&m.y===1"
main='如果把经过P的完整路线条数除以全部路线条数，先核对题目是不是让每条完整路线等可能。这里是在每个岔口选择合法方向；到边界只剩一个方向时必须走它，完整路线的概率不一定相同。'
target='如果只算了一种到达P的顺序，请检查先向右再向上、先向上再向右这两种不同事件是否都计入；分别按岔口规则求它们的概率，再相加。'
h2='到达P可以先向右再向上，也可以先向上再向右。分别沿两种顺序把各步的概率相乘，再把两个互斥事件的概率相加。'
a="  return base;\n }\n function relExpression(m)"
b="function competitionDirectedFeedback(task,input,evidence){\n const c=task.competition,m=c.math;"
def patch(s):
 assert s.count(a)==s.count(b)==1
 ins="   if(id==='stepwiseRoute'&&"+guard+"){\n    const n=base.routes.find(r=>r.id==='family-quantities')?.nodes.find(n=>n.id==='target'&&n.prompt==='逐条相乘再合并经过指定点的事件，概率是多少？'&&n.prerequisiteIds.includes('decision-1')&&n.prerequisiteIds.includes('decision-2'));\n    if(n&&math.equal(n.answer,'1/2')&&n.hints[1]==='把涉及同一量的条件放在一起；先只核对当前目标。'&&n.errorCheck==='这个数代表哪个量？把它代回当前使用的条件，再核对单位。')n.exactErrorDiagnostic={input:'1/4',text:"+json.dumps(target,ensure_ascii=False)+",h2:"+json.dumps(h2,ensure_ascii=False)+"};\n   }\n"
 return s.replace(a,ins+a,1).replace(b,b+"\n if(task.id==='COMP-251266BC'&&c.family==='stepwiseRoute'&&"+guard+"&&ProblemState.equal(input,'2/3'))return "+json.dumps(main,ensure_ascii=False)+";",1)
changes={};files={}
def put(path,body):
 p=root/path
 if path.startswith("assets/") and p.exists():
  assert p.read_bytes()==body;return
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);files[path]=sha(body)
for entry in (*ENTRIES,"qa/index.html","qa/normal/index.html"):
 html=(root/entry).read_text();cfg=config(html);before=copy.deepcopy(cfg);count=0
 for i,row in enumerate(cfg["math"]["scripts"]):
  if row["id"] not in {"b7d8dcc65318a45ad720ddcd4d7b1a6addbf4672c31626b95fdc265d85f1acb5","b816c43c2d1fb74431ee0ce7fa67333c602f5f94e7db1db407f274ff33afad19","177dbe28df00f8bf4c65d09077e134cf54b608fc051790627fa64692f102b65f"}:continue
  raw=unpack(row,lambda p:(root/p).read_bytes());s=raw.decode()
  assert b in s
  new=patch(s).encode();subprocess.run(["node","--check","-"],input=new,check=True)
  replacement=pack(new,"final-integration",put,kind="js")
  assert unpack(replacement,lambda p:(root/p).read_bytes())==new
  if row["id"] in changes:assert changes[row["id"]]==replacement
  changes[row["id"]]=replacement;cfg["math"]["scripts"][i]=replacement;count+=1
 assert count==1,(entry,count)
 expected=copy.deepcopy(before);expected["math"]["scripts"]=[changes.get(x["id"],x) for x in expected["math"]["scripts"]];assert cfg==expected
 put(entry,replace_config(html,cfg).encode())
assert len(changes)==3,changes
receipt={"base":"136d35751b4ae80d9262a2df979baaaa2404652e","D1":"3979fa3e6ec22bf1cc2c2e06c2ee429f00e1c64e","scope":"0047 main 2/3 and 0048 structured target 1/4 only","files":files,"packetChanges":changes,"main":main,"target":target,"H2":h2,"signoffDelta":0}
Path(sys.argv[2]).write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
print("C0047_0048_BUILD",json.dumps(receipt,ensure_ascii=False))
