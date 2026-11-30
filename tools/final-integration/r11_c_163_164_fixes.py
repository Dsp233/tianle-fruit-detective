"""C #163/#164: exact presentation-only deltas over the frozen formal and QA packets."""
import argparse, copy, json, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from g1_reading_packets import ENTRIES, config, pack, replace_config, unpack, sha
BASE="167981868986a3ee8c63de294565c6055daa9b5e"
SCENE={
    "03094be26da2347ba544eb2ffdbc1186c97fdcd28851a257123636aac8826c4d",
    "dd694a238884c30dc2cee11949e597de55a27a9b00c5b38a21b436a120cf81c4",
}
ROTATION={
    "8ea43cf1e719685aefa78b398f41189b23a03f152f8c6a669cac8fd92c8e2542",
    "e9f5f9e5d36b4702f8cfaa4494999dc6f350b9dd488bba47a12a511a11b5ea35",
}
OLD_SCENE="case 'pairedSum':return strips([row(v?'只取偶数':'连续整数',m.n,\x601、2、…、\u0024{m.n}\x60),row('反向排列',m.n,\x60\u0024{m.n}、…、2、1\x60)],'对应位置配对',{pairing:true});"
NEW_SCENE="""case 'pairedSum':{
    if(!v)return strips([row('连续整数',m.n,\x601、2、…、\u0024{m.n}\x60),row('反向排列',m.n,\x60\u0024{m.n}、…、2、1\x60)],'对应位置配对',{pairing:true});
    const evens=Array.from({length:Math.floor(m.n/2)},(_,i)=>2*(i+1));
    return strips([row('只取偶数',evens.length,evens.join('、')),row('反向排列',evens.length,evens.slice().reverse().join('、'))],'对应位置配对',{pairing:true});
   }"""
OLD_ROTATION="所以有 \u0024{groups.length} 种。有的图案自身会在较小角度旋转后重合，不能把所有有序涂法统一除以 \u0024{n}。"
NEW_ROTATION="""所以有 \u0024{groups.length} 种。\u0024{!Array.from({length:n-1},(_,i)=>i+2).some(d=>n%d===0&&red%d===0)?\x60本题有 \u0024{n} 个位置、\u0024{red} 个红色位置，两数互质。若较小角度旋转后重合，整圈就由相同的小段重复组成，重复次数（大于1）必须同时整除位置数与红色数；本题不可能。因此每个旋转等价类都有 \u0024{n} 种带编号涂法，本题可以用 \u0024{choose(n,red)}÷\u0024{n}=\u0024{groups.length}。其他题设若存在较小角度旋转后重合的图案，则须检查各类大小，不能统一除以位置数。\x60:\x60本题的位置数和红色数存在大于1的公因数，可能有由相同小段重复组成、在较小角度旋转后重合的图案；须按实际旋转等价类计数，不能统一除以 \u0024{n}。\x60}"""
def revise(raw, ident):
    s=raw.decode("utf-8")
    old,new=(OLD_SCENE,NEW_SCENE) if ident in SCENE else (OLD_ROTATION,NEW_ROTATION)
    assert s.count(old)==1,("frozen anchor",ident,s.count(old))
    return s.replace(old,new,1).encode("utf-8")
def apply(site,out):
    overlay=out/"overlay"; overlay.mkdir(parents=True,exist_ok=False)
    files={}; changes={}
    def put(path,body):
        if path.startswith("assets/") and (site/path).exists():
            assert (site/path).read_bytes()==body
        for dest in (site/path,overlay/path):
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(body)
        files[path]=sha(body)
    for name in (*ENTRIES,"qa/index.html"):
        html=(site/name).read_text(encoding="utf-8"); cfg=config(html); before=copy.deepcopy(cfg)
        rows=cfg["math"]["scripts"]
        assert sum(x["id"] in SCENE for x in rows)==1
        assert sum(x["id"] in ROTATION for x in rows)==1
        for i,row in enumerate(rows):
            ident=row["id"]
            if ident not in SCENE|ROTATION:continue
            raw=unpack(row,lambda n:(site/n).read_bytes()); revised=revise(raw,ident)
            subprocess.run(["node","--check","-"],input=revised,check=True)
            new=pack(revised,"final-integration",put,kind="js")
            assert unpack(new,lambda n:(site/n).read_bytes())==revised
            if ident in changes:assert changes[ident]==new
            changes[ident]=new; rows[i]=new
        expect=copy.deepcopy(before)
        expect["math"]["scripts"]=[changes.get(x["id"],x) for x in expect["math"]["scripts"]]
        assert cfg==expect
        put(name,replace_config(html,cfg).encode("utf-8"))
    assert set(changes)==SCENE|ROTATION
    report={"base":BASE,"scope":"#163 even-only pairedSum diagram; #164 rotation explanation; formal and existing QA surface","packetChanges":changes,"files":files,"allOtherConfigurationUnchanged":True}
    (out/"candidate-manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("C163_164_CANDIDATE "+json.dumps(report,ensure_ascii=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--site",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();apply(a.site,a.out)
