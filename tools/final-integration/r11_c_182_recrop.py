"""Recrop only the two missing right-hand labels from the locked source paper."""
import argparse
import copy
import json
from pathlib import Path
import sys
import fitz

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from g1_reading_packets import ENTRIES,compact,config,pack,replace_config,sha,unpack

PAPER="9634def3843f642aed5eac96a3f7035201ac3c69e8a18d59432ff6d8862f2748"
FILES=(*ENTRIES,"qa/index.html","qa/normal/index.html")
LOCKED={
 "AMC8-2006-04":("fe75651fc8670d4ec4263c3f337e78b5e5517b4eabd4141c27f8667c9e531b99",(212,132,398,306)),
 "AMC8-2006-05":("0b88a780f1f48b5e61993c9be4693b51674d1a5000f774d60a1bcb03662ab353",(206,488,407,679)),
}


def build(root,source):
    read=lambda path:(root/path).read_bytes()
    write=lambda path,body:(root/path).write_bytes(body)
    assert sha(source.read_bytes())==PAPER
    page=fitz.open(source)[1]
    entries={name:read(name).decode() for name in FILES}
    parsed={name:config(content) for name,content in entries.items()}
    rows={r.get("key"):r for r in parsed[ENTRIES[0]]["math"]["data"]}
    keys=["__AMC8_CHILD_FORMS","__AMC8_SOURCE_FIGURES"]
    child,figs=(json.loads(unpack(rows[k],read)) for k in keys)
    original=copy.deepcopy(child)
    before_figs=copy.deepcopy(figs)
    evidence={}
    for exam,(old_hash,box) in LOCKED.items():
        f,=(item for item in child["problems"][exam]["givenFigures"] if item["sha256"]==old_hash)
        assert f["paperSha256"]==PAPER and f["page"]==2 and sha(read(figs[old_hash]))==old_hash
        clip=fitz.Rect(*box)
        inspected=page.get_pixmap(matrix=fitz.Matrix(1.35,1.35),alpha=False)
        crop=page.get_pixmap(matrix=fitz.Matrix(2,2),clip=clip,alpha=False)
        b=crop.tobytes("png")
        digest=sha(b)
        assert digest not in figs
        path=f"assets/loading-r1/{digest}.png"
        write(path,b)
        f.update(sha256=digest,cropPdfPoints=list(box),inspectedRenderSize=[inspected.width,inspected.height],
                 inspectedCropPixels=list((clip*fitz.Matrix(1.35,1.35)).irect))
        figs[digest]=path
        evidence[exam]={"previous":old_hash,"current":digest,"path":path,"page":2,"boxPdfPoints":list(box),
                        "size":[crop.width,crop.height]}
    assert all(figs[k]==v for k,v in before_figs.items())
    assert all(child[k]==v for k,v in original.items() if k!="problems")
    changed={k for k,v in child["problems"].items() if v!=original["problems"][k]}
    assert changed==set(LOCKED)
    assert all({k:v for k,v in child["problems"][e].items() if k!="givenFigures"}==
               {k:v for k,v in original["problems"][e].items() if k!="givenFigures"} for e in changed)
    new={}
    for k,d in zip(keys,(child,figs),strict=True):
        body=compact(d);new[k]=pack(body,"final-integration",write,kind=rows[k]["kind"],key=k)
        assert body==unpack(new[k],read)
    for name in FILES:
        c=parsed[name]
        assert all(c["math"]["data"].count(rows[k])==1 for k in keys)
        c["math"]["data"]=[new.get(row.get("key"),row) for row in c["math"]["data"]]
        write(name,replace_config(entries[name],c).encode())
    print(json.dumps({"paperSha256":PAPER,"crops":evidence},ensure_ascii=False,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    build(ROOT,p.parse_args().source)
