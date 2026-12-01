"""C167 returned-quantity H2 only; run against exact frozen checkout."""
import copy, json, subprocess, sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools"))
from g1_reading_packets import ENTRIES, config, pack, replace_config, unpack, sha
h1="给每次取走的分数圈出它对应的整体；后一次还以剩余量为整体吗？"
oldh2="把最初总数看作一整个量，两次取出的量都按题目指定的整体表示；用原量减去两次用量。"
newh2="把最初总数看作一整个量，两次取出的量都按题目指定的整体表示；从原量减去第一次取出量，加上中间放回的量，再减去第二次取出量。"
old=f"guidance('fractionBackwards fractionSharedRemainder','{h1}','{oldh2}');"
new=f"guidance('fractionBackwards','{h1}','{oldh2}');\n guidance('fractionSharedRemainder','{h1}','{newh2}');"
changes={}; files={}
def put(path,body):
    p=root/path
    if path.startswith("assets/") and p.exists():
        assert p.read_bytes()==body,path
        return
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(body); files[path]=sha(body)
def patch(s):
    assert s.count(old)==1, ("anchor",s.count(old))
    return s.replace(old,new,1)
source="tools/final-integration/r11_c_167_169_fixes.py"
put(source,patch((root/source).read_text(encoding="utf-8")).encode())
for name in (*ENTRIES,"qa/index.html"):
    html=(root/name).read_text(encoding="utf-8");cfg=config(html);before=copy.deepcopy(cfg)
    rows=cfg["math"]["scripts"];count=0
    for i,row in enumerate(rows):
        raw=unpack(row,lambda n:(root/n).read_bytes())
        s=raw.decode("utf-8")
        if old not in s:continue
        revised=patch(s).encode()
        subprocess.run(["node","--check","-"],input=revised,check=True)
        replacement=pack(revised,"final-integration",put,kind="js")
        assert unpack(replacement,lambda n:(root/n).read_bytes())==revised
        if row["id"] in changes:assert changes[row["id"]]==replacement
        changes[row["id"]]=replacement;rows[i]=replacement;count+=1
    assert count==1,(name,count)
    expected=copy.deepcopy(before)
    expected["math"]["scripts"]=[changes.get(x["id"],x) for x in expected["math"]["scripts"]]
    assert cfg==expected
    put(name,replace_config(html,cfg).encode())
assert len(changes)==2,changes  # normal and QA packets; exactly one per entry
print("C167_RETURNED_PATCH "+json.dumps({"files":files,"packetChanges":changes,"allOtherConfigurationUnchanged":True},ensure_ascii=False),flush=True)
Path(sys.argv[2]).write_text(json.dumps({"files":files,"packetChanges":changes,"allOtherConfigurationUnchanged":True},ensure_ascii=False,indent=2))
