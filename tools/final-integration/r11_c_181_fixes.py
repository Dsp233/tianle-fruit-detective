"""R1.1 C #181: isolate malformed records in the parent progress display."""
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from g1_reading_packets import ENTRIES,config,pack,replace_config,unpack

HELPERS=r'''
function mathParentLegacyEligible(a){
 return a&&typeof a.taskInstanceId==='string'&&a.taskInstanceId.length>0&&
  (a.skillIds==null||Array.isArray(a.skillIds)&&a.skillIds.every(x=>typeof x==='string'));
}
// Borrow only a display projection. Do not repair, renumber or write the source log.
function mathParentRtmProjection(raw){
 const inspected=TransferEvidenceStore.inspect(raw);
 if(!raw||typeof raw!=='object'||!raw.eventsById||typeof raw.eventsById!=='object'||Array.isArray(raw.eventsById)||
    TransferEvidenceStore.inspect({...raw,eventsById:{}}).readOnly)
  return {...inspected,excludedAttempts:0,excludedUnassigned:0};
 const invalid=new Set(),groups=new Map(),byOrdinal=new Map();let unassigned=0;
 for(const [id,e] of Object.entries(raw.eventsById)){
  if(typeof e?.attemptId!=='string'||!e.attemptId){unassigned++;continue}
  if(!groups.has(e.attemptId))groups.set(e.attemptId,[]);
  groups.get(e.attemptId).push([id,e]);
  let keyOk=e.taskEvidenceKey==null;
  if(typeof e.taskEvidenceKey==='string'){
   try{const parsed=JSON.parse(e.taskEvidenceKey);keyOk=!!parsed&&typeof parsed==='object'&&!Array.isArray(parsed)&&!!parsed.task&&typeof parsed.presentedPrompt==='string'}catch(_){}
  }
  if(!keyOk||TransferEvidenceStore.inspect({...raw,eventsById:{[id]:e}}).readOnly)invalid.add(e.attemptId);
 }
 for(const [aid,records] of groups)if(!invalid.has(aid))for(const [,e] of records){
  const first=byOrdinal.get(e.recordOrdinal);
  if(first!==undefined){invalid.add(aid);invalid.add(first)}
  else byOrdinal.set(e.recordOrdinal,aid);
 }
 if(!invalid.size&&!unassigned)return {...inspected,excludedAttempts:0,excludedUnassigned:0};
 const clean=Object.fromEntries([...groups].filter(([aid])=>!invalid.has(aid)).flatMap(([,records])=>records));
 return {...TransferEvidenceStore.inspect({...raw,eventsById:clean}),excludedAttempts:invalid.size,
  excludedUnassigned:unassigned,historyIncomplete:true};
}
function mathParentRecordNotice(source,count,unit='条'){
 return count?'<p role="status" data-math-record-isolation="'+source+'">'+
  ({legacy:'旧路线',competition:'竞赛练习',rtm:'真题和衔接',rtmUnknown:'真题和衔接'}[source])+
  '：有 '+count+' '+unit+'异常记录未计入；原始记录保留，可从完整记录导出。</p>':'';
}
'''


def once(s,a,b):
    assert s.count(a)==1,(a[:120],s.count(a))
    return s.replace(a,b)


def competition(s):
    a=s.index("function competitionRestoreRecords(old)")
    b=s.index("function competitionVariationSignature",a)
    block=s[a:b]
    block=once(block,"attempts:[],views:","attempts:[],quarantinedAttempts:Array.isArray(old?.quarantinedAttempts)?[...old.quarantinedAttempts]:[],views:")
    block=once(block,")))continue;state.attempts.push","))){state.quarantinedAttempts.push(a);continue}state.attempts.push")
    block=once(block,".slice(0,1200):''})}catch{}",".slice(0,1200):''})}catch{state.quarantinedAttempts.push(a)}")
    return s[:a]+block+s[b:]


def parent(s):
    s=once(s,"function mathActivityPanel(){",HELPERS+"\nfunction mathActivityPanel(){")
    a=s.index("function mathActivityPanel(){")
    b=s.index("function progressPage(){",a)
    t=s[a:b]
    t=once(t,"const legacy=Array.isArray(saved.attempts)?saved.attempts:[];",
           "const sourceLegacy=Array.isArray(saved.attempts)?saved.attempts:[],legacy=sourceLegacy.filter(mathParentLegacyEligible);")
    t=once(t,"const inspected=TransferEvidenceStore.inspect(saved.rtm1);",
           "const inspected=mathParentRtmProjection(saved.rtm1);")
    t=once(t,"const trulyIndependent=!conflict", "const trulyIndependent=!inspected.historyIncomplete&&!conflict")
    t=once(t,"const linked=inspected.readOnly",
           "const linked=mathParentRecordNotice('rtm',inspected.excludedAttempts,'组')+mathParentRecordNotice('rtmUnknown',inspected.excludedUnassigned)+(inspected.readOnly")
    t=once(t,"+(rows.length?'':'<p>还没有真题或衔接练习的提交记录。</p>');",
           "+(rows.length?'':'<p>还没有真题或衔接练习的提交记录。</p>'));")
    t=once(t,"const reviewQueue=inspected.readOnly?'':",
           "const reviewQueue=inspected.readOnly||inspected.historyIncomplete?'':")
    t=once(t,"const independentQueue=inspected.readOnly?'':",
           "const independentQueue=inspected.readOnly||inspected.historyIncomplete?'':")
    t=once(t,"已完成练习中无帮助未见首答正确 '+independentCorrectCount+' 次。未知帮助或组状态不计为独立。</p><ol>",
           "'+(inspected.historyIncomplete?'部分记录已隔离，本页不计算独立首答。':'已完成练习中无帮助未见首答正确 '+independentCorrectCount+' 次。未知帮助或组状态不计为独立。')+'</p><ol>")
    t=once(t,"linked+independentQueue+reviewQueue+mathLegacyDetails(legacy)",
           "mathParentRecordNotice('legacy',sourceLegacy.length-legacy.length)+mathParentRecordNotice('competition',saved.competition?.quarantinedAttempts?.length||0)+linked+independentQueue+reviewQueue+mathLegacyDetails(legacy)")
    s=s[:a]+t+s[b:]
    a=s.index("function progressPage(){")
    b=s.index("function catalogPageHtml(){",a)
    t=s[a:b]
    t=once(t," const routes=", " const parentLegacy=saved.attempts.filter(mathParentLegacyEligible);\n const routes=")
    t=once(t,"旧路线保存了 ${saved.attempts.length}", "旧路线保存了 ${parentLegacy.length}")
    t=t.replace("assessmentEvidenceCounts(saved.attempts)","assessmentEvidenceCounts(parentLegacy)")
    t=once(t,"saved.attempts.slice(-12)","parentLegacy.slice(-12)")
    return s[:a]+t+s[b:]


def build(root):
    read=lambda p:(root/p).read_bytes()
    write=lambda p,b:(root/p).write_bytes(b)
    memo={}
    for filename in (*ENTRIES,"qa/index.html","qa/normal/index.html"):
        original=read(filename).decode()
        cfg=config(original)
        rows=cfg["math"]["scripts"]
        touched=0
        for i,row in enumerate(rows):
            body=unpack(row,read)
            f=parent if b"function mathActivityPanel(){" in body else competition if b"function competitionRestoreRecords(old)" in body else None
            if f is None:
                continue
            touched+=1
            if row["id"] not in memo:
                revised=f(body.decode()).encode()
                subprocess.run(["node","--check","-"],input=revised,check=True)
                memo[row["id"]]=pack(revised,"final-integration",write,kind=row["kind"],key=row.get("key"))
                assert unpack(memo[row["id"]],read)==revised
            rows[i]=memo[row["id"]]
        assert touched==2,(filename,touched)
        write(filename,replace_config(original,cfg).encode())


if __name__=="__main__":
    build(ROOT)
