"""Delivery patch for confirmed main-question H2 cases in #178."""
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from g1_reading_packets import ENTRIES,config,pack,replace_config,unpack

PLACEMENT="  return base;\n }\n function relExpression"
SNIPPET='''  // Replace the placeholder only for the confirmed main-question relation nodes.
  const confirmedH2={
   reverseDigits:{'digit-pairs':{'candidate-count':'按十位从小到大列。每选一个十位，就用题目给的数字和减去十位求个位；检验个位是一个数字而且小于十位，然后只数保留下的数。'}},
   cubeProbability:{'family-quantities':{'one-edge':'沿一条棱从一角数到另一角。两端各是一块角上的小立方体，从这条棱的总块数中各扣去一块，只数中间。','all-edges':'把外棱分为上面一圈、下面一圈和连接上下的竖棱。分组数后合计；一条棱只数一次。'}},
   threeGroupBalance:{'reference-B':{'unit-B':'先用已经去掉多余量、补回不足量的净总人数。把这个净总量平均分到刚才数出的相同份数，每一份就是乙组。'}}
  }[id];
  if(confirmedH2)for(const r of base.routes)for(const n of r.nodes){
   const next=confirmedH2[r.id]?.[n.id];
   if(next&&n.hints[1]==='把涉及同一量的条件放在一起；先只核对当前目标。')n.hints=[n.hints[0],next,...n.hints.slice(2)];
  }
'''


def build(root):
    read=lambda p:(root/p).read_bytes()
    write=lambda p,b:(root/p).write_bytes(b)
    made={}
    for filename in (*ENTRIES,"qa/index.html","qa/normal/index.html"):
        original=read(filename).decode()
        cfg=config(original)
        rows=cfg["math"]["scripts"]
        touched=0
        for i,row in enumerate(rows):
            body=unpack(row,read)
            if b"const ReasoningGraph=((" not in body:
                continue
            touched+=1
            if row["id"] not in made:
                source=body.decode()
                assert source.count(PLACEMENT)==1
                generated=source.replace(PLACEMENT,SNIPPET+PLACEMENT).encode()
                subprocess.run(["node","--check","-"],input=generated,check=True)
                made[row["id"]]=pack(generated,"final-integration",write,kind=row["kind"],key=row.get("key"))
                assert unpack(made[row["id"]],read)==generated
            rows[i]=made[row["id"]]
        assert touched==1,(filename,touched)
        write(filename,replace_config(original,cfg).encode())


if __name__=="__main__":
    build(ROOT)
