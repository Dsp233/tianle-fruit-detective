"""Build exactly the union of the two immutable C diagnostic candidates, without a release."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('repo', type=Path)
p.add_argument('isolated_0006', type=Path)
p.add_argument('isolated_two', type=Path)
p.add_argument('output', type=Path)
a = p.parse_args()
sys.path.insert(0, str(a.repo / 'tools'))
from g1_reading_packets import ENTRIES, config, pack, replace_config, unpack

ACTUAL_PUBLISHED = 'fc1c5e500a9b25cdae1314fe52a42fb5df9f27ec'
SOURCE_PRODUCT = '28070a6676ae8afc7db154bcb12888851e3dbb9d'  # byte-exact deployed product, the production entry bytes were verified on Pages separately
CANDIDATE_0006 = 'b465933c749c9ec9a5021c1541919035d48d6359'
CANDIDATE_TWO = 'e58a92b58ce1a874c35504328e54ad3bffb8f551'
ROOT_ENTRY = 'qa/index.html'
read = lambda path: subprocess.check_output(['git', 'show', SOURCE_PRODUCT + ':' + str(path)], cwd=a.repo)
over = lambda root, path: (root / path).read_bytes() if (root / path).is_file() else read(path)
out = {}
cache = {}
checks = []

HEADER = "  const candidates=v?c.extension.misconceptions:c.misconceptions,explicit=candidates?.find(x=>P.equal(input,x.value));\n"
TEXT = "  const text=explicit?.feedback||"
RETURN = '  return {ok:false,status:'
END = "\n }\n return {evaluateInput,diagnose,format:r=>r.text||r.message||''};"
FALLBACK = "targeted[family]?.(c,v)||S.feedback(v?{...c,misconceptions:c.extension.misconceptions}:c,input,v);"
COMBINED_RULE = "(explicit?'authored-misconception':wholePackCheck?'whole-pack-shortfall-check':complementCheck?'complement-target-check':mirrorCheck?'mirror-rotation-equivalence-check':'condition-check')"

def chop(source):
    module, body = source.split(HEADER)
    tests, tail = body.split(TEXT, 1)
    text, result = tail.split(RETURN, 1)
    result, suffix = result.split(END, 1)
    return module, tests, text.strip(), result, suffix

def combine(base, six, two):
    gb, qb, tb, rb, sb = chop(base)
    g6, q6, t6, r6, s6 = chop(six)
    g2, q2, t2, r2, s2 = chop(two)
    assert gb == g6 == g2 and sb == s6 == s2 and qb == ''
    assert tb == FALLBACK and t6 == 'wholePackCheck||' + FALLBACK
    assert t2 == 'complementCheck||mirrorCheck||' + FALLBACK
    base_rule = "(explicit?'authored-misconception':'condition-check')"
    assert rb.count(base_rule) == 1
    assert rb.replace(base_rule, "(explicit?'authored-misconception':wholePackCheck?'whole-pack-shortfall-check':'condition-check')") == r6
    assert rb.replace(base_rule, "(explicit?'authored-misconception':complementCheck?'complement-target-check':mirrorCheck?'mirror-rotation-equivalence-check':'condition-check')") == r2
    assert q6.count('const p=c.math, exactPackItem=') == q2.count('  const p=c.math;') == 1
    assert q2.count('const complementCheck=') == q2.count('const mirrorCheck=') == 1
    # Share the local math alias without rewriting any of the three conditions or feedback texts.
    q2 = q2.replace('  const p=c.math;\n', '', 1)
    assert 'wholePackCheck' not in q2 and 'complementCheck' not in q6 and 'mirrorCheck' not in q6
    return gb+HEADER+q6+q2+TEXT+'wholePackCheck||complementCheck||mirrorCheck||'+FALLBACK+'\n'+RETURN+rb.replace(base_rule, COMBINED_RULE)+END+sb

def comparator(base,six,two,union):
    marker='const CompetitionFeedback=(('
    def lib(text):
        pos=text.index(marker)
        return text[pos:text.index("\nif(typeof module!=='undefined')module.exports=CompetitionFeedback;",pos)]
    js=r'''
const vm=require('vm'),a=require('node:assert/strict');
const mk=task=>({id:task[0],competition:{math:task[1],recipe:task[2],extension:{misconceptions:[]},misconceptions:[]}});
const canonical=v=>String(v??'').trim();
const env={ProblemState:{equal:(a,b)=>canonical(a)===canonical(b)},SubmissionContract:{feedback:(c,i,v)=>'Fallback '+i+' '+v},CompetitionContentContracts:{resolve:(_,scopeId)=>({scopeId,goal:{id:'target'},modelId:'math'})}};
function load(src){return vm.runInNewContext(src+'\nCompetitionFeedback',{...env});}
const mods=[BASE_SOURCE,SIX_SOURCE,TWO_SOURCE,BATCH_SOURCE].map(load);
function call(lib,t,i,scopeId){return JSON.parse(JSON.stringify(lib.diagnose({task:t,input:i,scopeId})))}
const recipes=[
 ['COMP-I-integratedRatioPlan-length-border-1',{tiles:144,price:25},{familyId:'integratedRatioPlan',configurationId:'length-border',generatorRevision:5,seed:1},350,400,1],
 ['COMP-7BA9FB3D',{w:3,h:3,x:2,y:2},{familyId:'routeProbability',generatorRevision:3,seed:1},'3/5','4/7',2],
 ['COMP-3C31976D',{n:5,red:3},{familyId:'rotatingColors',generatorRevision:3,seed:1},'1','10',2]
];
let count=0, targeted=0;
for(const recipe of recipes){
 const task=mk(recipe);const which=recipe[6]??recipe[5];
 const compare=(t,i,scope='main',target=false)=>{
  const [b,s,u,c]=mods.map(lib=>call(lib,t,i,scope));
  const matches=[aDeep(b,s)?0:1,aDeep(b,u)?0:2].filter(Boolean);
  if(target){a.deepEqual(matches,[which]);a.deepEqual(c,mods[which]===mods[1]?s:u);a.ok(!/\d/.test(c.text));targeted++;}
  else{a.deepEqual(matches,[]);a.deepEqual(c,b);}
  count++;
 };
 const v=recipe[3];
 compare(task,v,'main',true);
 compare(task,recipe[4]);
 compare(task,v,'variation:unmodified');
 compare({...task,id:'another'},v);
 for(const replace of [{seed:2},{generatorRevision:31},{familyId:'unknown'},{configurationId:'changed'}]){
  if(Object.keys(replace)[0]==='configurationId'&&which===2)continue;
  compare({...task,competition:{...task.competition,recipe:{...task.competition.recipe,...replace}}},v);
 }
 compare({...task,competition:{...task.competition,math:{...task.competition.math,...(which===1?{tiles:140}:recipe[0]==='COMP-7BA9FB3D'?{x:1}:{red:2})}}},v);
 compare({...task,competition:{...task.competition,misconceptions:[{value:v,feedback:'Existing specific feedback'}]}},v);
}
function aDeep(u,v){return JSON.stringify(u)===JSON.stringify(v)}
console.log(JSON.stringify({targeted,negative:count-targeted,exclusive:targeted===3}))
'''
    for key,value in zip(['BASE_SOURCE','SIX_SOURCE','TWO_SOURCE','BATCH_SOURCE'],[base,six,two,union]):
        js=js.replace(key,json.dumps(lib(value),ensure_ascii=False),1)
    test=json.loads(subprocess.check_output(['node','-'],input=js.encode()))
    assert test=={'targeted':3,'negative':25,'exclusive':True},test
    return test

def build_entry(path):
    cfg=config(read(path).decode())
    refs=[config(over(root,path).decode()) for root in (a.isolated_0006,a.isolated_two)]
    for other in refs:
        assert len(other['math']['scripts'])==len(cfg['math']['scripts'])
    touched=[]
    for i,row in enumerate(cfg['math']['scripts']):
        raw=unpack(row,read)
        rows1,rows2=(q['math']['scripts'][i] for q in refs)
        if b'const CompetitionFeedback=((' not in raw:
            assert rows1==rows2==row,(path,i)
            continue
        touched.append(i)
        assert rows1['kind']==rows2['kind']==row['kind']
        if row['id'] not in cache:
            texts=[raw.decode()]
            for c,r in ((a.isolated_0006,rows1),(a.isolated_two,rows2)):
                texts.append(unpack(r,lambda p:over(c,p)).decode())
            combined=combine(*texts)
            validations=comparator(*texts,combined)
            result=combined.encode()
            subprocess.run(['node','--check','-'],input=result,check=True)
            updated=pack(result,'final-integration',out.__setitem__,kind=row['kind'],key=row.get('key'))
            assert unpack(updated,out.__getitem__)==result
            cache[row['id']]=(rows1['id'],rows2['id'],updated,validations)
        v1,v2,mod,pattern=cache[row['id']]
        assert (v1,v2)==(rows1['id'],rows2['id'])
        cfg['math']['scripts'][i]=mod
        checks.append({'entry':path,'scriptIndex':i,'base':row['id'],'isolated0006':v1,'isolated00250046':v2,'union':mod['id'],'verification':pattern})
    assert len(touched)==1
    base_cfg=config(read(path).decode())
    for i in touched:
        base_cfg['math']['scripts'][i]=cfg['math']['scripts'][i]
    assert base_cfg==cfg
    updated=replace_config(read(path).decode(),cfg).encode()
    assert config(updated.decode())==cfg
    out[path]=updated

for entry in (*ENTRIES,'qa/index.html','qa/normal/index.html'):
    build_entry(entry)

for rel,content in out.items():
    f=a.output/rel
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_bytes(content)
receipt={'publishedBase':ACTUAL_PUBLISHED,'productByteSource':SOURCE_PRODUCT,'independentInputCandidates':[CANDIDATE_0006,CANDIDATE_TWO],'scope':'Exact union of existing C candidates. No new browser replay, no publication, no policy registration, no independent acceptance promotion. New, not present in either previous candidate: merging mutually exclusive check routing only. All three diagnostic messages and guards are inherited byte-for-byte except removal of redundant local variable declaration.','browserEvidenceReuse':{'C0006':'confined to source candidate branch readback; native dual-engine 2 targets and 2 unaffected controls','C00250046':'libfile_997d75ba6ab88191bc5b383653cddfd4','independentStatus':'Inherited records remain valid only for independently tested scope; no new D signoff from this batch.'},'entryPacketChecks':checks,'distinctOriginalModules':len(cache),'fileSHA256':{k:hashlib.sha256(v).hexdigest() for k,v in out.items()}}
receipt_file=a.output/'tools/final-integration/r11_c_dec06_three_diagnostics_batch_receipt.json'
receipt_file.parent.mkdir(parents=True,exist_ok=True)
receipt_file.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'entries':len(checks),'distinctModules':len(cache),'artifacts':len(out)+1,'assertionsPerModule':next(iter(cache.values()))[3]},ensure_ascii=False))
