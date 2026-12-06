"""R1.1 C #179: repair three static, read-only teaching demonstrations."""
from itertools import permutations
import copy
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from g1_reading_packets import ENTRIES, compact, config, pack, replace_config, unpack

FILES = (*ENTRIES, "qa/index.html", "qa/normal/index.html")
TARGETS = {"N04.06":"D-N04-06-1", "G03.04":"D-G03-04-1", "C03.02":"D-C03-02-1"}


def step(action, **data):
    return {"action":action, "data":{k:str(v) for k,v in data.items()}}


def update(t, prompt, explain, context, steps, **fields):
    t.update(**fields, context=context, prompt=prompt, explain=explain,
             demoNarration=f"{prompt} {explain}", demoSteps=steps)
    t["generation"]["parameters"].update(**fields, context=context, prompt=prompt, explain=explain)


def edit(data):
    before = copy.deepcopy(data)
    assert all(data[k]["id"] == v for k,v in TARGETS.items())
    n, g, c = (data[k] for k in TARGETS)
    assert n["target"] == 1 and g["remove"] == [[3,0]] and c["models"][0]["repeat"] is True
    update(n, "按●、●、■、▲重复，从第1个开始数，第12个落在周期内第几位？",
           "每4个是一整轮。数完12个正好是3整轮，余0。余0不是第0位，而是刚数完那一轮的最后一位：第4位▲。",
           "走满整轮，余数是0", [step("cycleRound") for _ in range(3)]+[step("cycleChoice", value=4)], target=12)
    update(g, "从4行5列的长方形上边剪去中间一格（第3列第1行），再数一数剩下的面积和缺口的边。",
           "原来20格，剪1格后剩19平方格。缺口少了原来朝外的1条边，却露出3条新边，所以周长从18增加到20个单位。剪角格时少2条也新露出2条，周长反而不变。",
           "上边的非角缺口", [step("compositeCut",row=0,col=2)]+[step("compositeAnswer",delta=1) for _ in range(19)], remove=[[0,2]])
    model = copy.deepcopy(c["models"][0])
    model["repeat"] = False
    ids = [o["id"] for o in model["items"]]
    steps = []
    queues = list(permutations(ids, model["size"]))
    for queue in queues:
        steps.append(step("combinBin", index=0,id=queue[0]))
        for slot, ident in enumerate(queue):
            steps.extend([step("combinSlot",index=0,slot=slot),step("combinCard",index=0,id=ident)])
        steps.append(step("combinRecord",index=0))
    steps.extend(step("combinAmount",index=0,delta=1) for _ in queues)
    update(c, "用3张编号卡代表3个人，排到第1、2、3位。每人只能占一个位置：一共有几种排队法？",
           "第一位有3种选法；选过的人不能再排。第二位余2人，第三位只剩1人，所以共有3×2×1＝6种。",
           "有序排队，每张卡只用一次", steps, models=[model])
    assert set(data)==set(before) and all(data[k]==before[k] for k in data if k not in TARGETS)
    for k in TARGETS:
        for field in ("id","skillId","phase","contentVersion","mode","kind"):
            assert data[k][field]==before[k][field]
    return data


def build(root):
    read=lambda path:(root/path).read_bytes()
    write=lambda path,body:(root/path).write_bytes(body)
    h={name:read(name).decode() for name in FILES}
    d={name:config(text) for name,text in h.items()}
    old, = (r for r in d[ENTRIES[0]]["math"]["data"] if r.get("key")=="__AMC8_STATIC_DEMO_TASKS")
    body=compact(edit(json.loads(unpack(old,read))))
    new=pack(body,"final-integration",write,kind=old["kind"],key=old["key"])
    assert body==unpack(new,read)
    for name in FILES:
        assert d[name]["math"]["data"].count(old)==1
        d[name]["math"]["data"]=[new if row==old else row for row in d[name]["math"]["data"]]
        write(name,replace_config(h[name],d[name]).encode())


if __name__=="__main__":
    build(ROOT)
