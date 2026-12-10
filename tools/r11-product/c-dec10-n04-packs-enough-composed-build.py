"""Compose only the newly observed FB04 collision atop frozen 0047/0048 candidate."""
import sys,json,copy,subprocess
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools"))
from g1_reading_packets import ENTRIES,config,unpack,pack,replace_config,sha
ids={"34ac1594c2bbd846fc20d022ae42ab5a7bd35a8541c1837c70ed24d6b24ce489","a36de9439ef219fa5406e17408a1f20ace3f174c5dab05c2d55207b7c433222d","d9c242520b730cd8c140dc0f6f81c7db0730822d1b12e3877d4ff6ffe2934a9e"}
a="  const checks=family==='rule-packs-exact'?[...new Set((candidates||[]).filter(x=>P.equal(input,x.value)).map(x=>x.feedback).filter(Boolean))].sort():[];"
b="text:targeted[family](c,v),scopeId,goalId:descriptor.goal.id||'target',modelId:descriptor.modelId,diagnosticRuleId:family+':'+(v?'variation':'main')+':ruleCollision'"
guard="  const exactEnoughCollision=!v&&family==='rule-packs-enough'&&task.id==='COMP-F201ABD0'&&c.recipe.seed===5&&c.recipe.generatorRevision===1&&c.math.ruleVersion===1&&c.math.variant==='packs-enough'&&c.math.context==='brushes'&&c.math.params?.size===3&&c.math.params.single===4&&c.math.params.pack===10&&c.math.params.count===5&&P.equal(input,'20');"
hint="每包3支，题目要求至少买够5支。核对整包和单买组合是否满足数量要求，再比较各个可行方案的总费用。"
def patch(s):
 assert s.count(a)==s.count(b)==1
 return s.replace(a,guard+"\n"+a.replace("family==='rule-packs-exact'?","(family==='rule-packs-exact'||exactEnoughCollision)?"),1).replace(b,b.replace("text:targeted[family](c,v)","text:exactEnoughCollision?"+json.dumps(hint,ensure_ascii=False)+":targeted[family](c,v)"),1)
changes={};files={}
def put(path,body):
 p=root/path
 if path.startswith("assets/") and p.exists():
  assert p.read_bytes()==body;return
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);files[path]=sha(body)
for entry in (*ENTRIES,"qa/index.html","qa/normal/index.html"):
 html=(root/entry).read_text();cfg=config(html);before=copy.deepcopy(cfg);count=0
 for i,row in enumerate(cfg["math"]["scripts"]):
  if row["id"] not in ids:continue
  raw=unpack(row,lambda p:(root/p).read_bytes());s=raw.decode()
  new=patch(s).encode();subprocess.run(["node","--check","-"],input=new,check=True)
  replacement=pack(new,"final-integration",put,kind="js")
  assert unpack(replacement,lambda p:(root/p).read_bytes())==new
  if row["id"] in changes:assert changes[row["id"]]==replacement
  changes[row["id"]]=replacement;cfg["math"]["scripts"][i]=replacement;count+=1
 assert count==1,(entry,count)
 expected=copy.deepcopy(before);expected["math"]["scripts"]=[changes.get(x["id"],x) for x in expected["math"]["scripts"]];assert cfg==expected
 put(entry,replace_config(html,cfg).encode())
assert set(changes)==ids
receipt={"formal":"136d35751b4ae80d9262a2df979baaaa2404652e","frozenParent":"9d4aed088140154ba3aa14f989ad8b6dda519a46","scope":"New exact FB04 packs-enough main seed5 input20. Frozen parent three HINT06 diagnostic packets unchanged, no repeated C self-test.","evidence":"589076773eea358550947270d7895733070ccdbb","files":files,"packetChanges":changes,"feedback":hint,"signoffDelta":0}
Path(sys.argv[2]).write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
print("COMPOSED_BUILD",json.dumps(receipt,ensure_ascii=False))
