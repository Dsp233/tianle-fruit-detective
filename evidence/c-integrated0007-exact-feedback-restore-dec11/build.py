from pathlib import Path
from zipfile import ZipFile
from copy import deepcopy
import json,hashlib,sys,subprocess,gzip,base64
sys.path.insert(0,'amc8-c-repair/tools')
from g1_reading_packets import config,unpack,pack,replace_config
B=Path('/tmp/amc-c-integrated0007-restore-dec11'); O=B/'out'
R=Path('/tmp/amc-c-integrated-rebase-03-07-08')
Z=ZipFile('/tmp/amc-c-ce0-exact-restore-dec11/candidate.zip');P=Z.namelist()[0]
assert Z.comment==b'ce0e8e97199912fd96d3d7d8823a21c0b9da962e'
pin=json.loads((B/'pins.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for q,h in pin['blobs'].items():assert blob((R/'output'/q).read_bytes())==h,q
def read(k):
 for root in (R/'output',R/'formal'):
  q=root/k
  if q.is_file():return q.read_bytes()
 return Z.read(P+k)
def write(k,b):
 q=O/k;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(b)
oldLine=b"  if(row.feedback?.ok===false){if(checked.recordAttempt&&!checked.ok){restoredFeedback={ok:false,status:'needs_revision'};restoredFeedback.text=competitionDirectedFeedback(task,input,restoredFeedback)}else if(!checked.recordAttempt&&row.feedback.status===checked.status)restoredFeedback=checked;}"
newLine="""  if(row.feedback?.ok===false){
   if(checked.recordAttempt&&!checked.ok){
    restoredFeedback={ok:false,status:'needs_revision'};
    // Reuse the existing exact diagnosis only for the matching saved perimeter mixed-purchase attempt; do not trust stored prose.
    const main=restoredDraft.work?.scopes?.main;
    const linkedPerimeterMixedPurchaseMiss=task.id==='COMP-I-integratedRatioPlan-perimeter-fence-1'&&ProblemState.equal(input,'304')&&row.feedback.status==='needs_revision'&&typeof main?.lastSubmissionKey==='string'
     &&saved.competition.attempts.some(a=>a.taskId===task.id&&a.signature===c.signature&&a.sessionId===source.id&&a.at>=row.openedAt&&a.scopeId==='main'&&a.goalId==='perimeter-fence-cost'&&a.inputMode==='free'&&a.correct===false&&a.submissionKey===main.lastSubmissionKey&&ProblemState.equal(a.freeInput,input));
    restoredFeedback.text=(linkedPerimeterMixedPurchaseMiss?competitionExactIntegratedMiss(task,input)?.text:null)||competitionDirectedFeedback(task,input,restoredFeedback);
   }else if(!checked.recordAttempt&&row.feedback.status===checked.status)restoredFeedback=checked;
  }""".encode()
anchor=oldLine
entries=[q for q in pin['blobs'] if q.endswith('index.html')];assert len(entries)==5
es=[]
for e in entries:
 h=read(e).decode();cfg=config(h); ks=[]
 for i,row in enumerate(cfg['math']['scripts']):
  try:old=unpack(row,read)
  except ValueError:
   raw=gzip.decompress(b''.join(base64.b64decode(json.loads(read(q))['gz']) for q in row['parts']))
   assert anchor not in raw
   continue
  if anchor in old:ks.append((i,row,old))
 assert len(ks)==1,e
 i,row,old=ks[0]
 assert old.count(anchor)==1 and newLine not in old
 assert sha(old)==row['id'] and all(sha(read(q))==Path(q).stem for q in row['parts'])
 new=old.replace(oldLine,newLine,1)
 assert new.replace(newLine,oldLine,1)==old
 subprocess.run(['node','--check','-'],input=new,check=True)
 newrow=pack(new,'final-integration',write,kind='js')
 assert unpack(newrow,lambda q:(O/q).read_bytes())==new
 c=deepcopy(cfg);c['math']['scripts'][i].update(newrow)
 hh=replace_config(h,c);assert replace_config(hh,cfg)==h
 rev=config(hh); rev['math']['scripts'][i]=row;assert rev==cfg
 write(e,hh.encode())
 es.append(dict(entry=e,entrySHA256=sha(hh.encode()),oldEntrySHA256=sha(h.encode()),index=i,oldPayloadSHA256=sha(old),newPayloadSHA256=sha(new),oldParts=row['parts'],newParts=newrow['parts']))
files=[dict(path=str(q.relative_to(O)),n=q.stat().st_size,sha=blob(q.read_bytes()),fileSHA256=sha(q.read_bytes())) for q in sorted(O.rglob('*')) if q.is_file()]
assert len(files)==8
d=dict(base=pin['base'],baseTree=pin['tree'],source='6c364d065bb751afc0295d4ac6b09f1d464016de',case='integrated 0007 COMP-I-integratedRatioPlan-perimeter-fence-1 seed1 rev5 perimeter-fence main wrong304; restore same stored exact attempt only',oldBlock=oldLine.decode(),newBlock=newLine.decode(),knownFeedback='如果只比较了整包买法，试试先买一些整包，再把缺的围栏板用单块补足，比较费用。',entries=es,files=files,scopeProof='Only replace topicRestoreState wrong rendering branch; reuses existing exact diagnostic under same identity/session/wrong value/submission key. Reverse reconstructs old module and every other statement. Only perimeter-fence seed 1 wrong 304 is recognized through the existing exact diagnostic. Integrated 0003, 0008/270, generic and empty/correct feedback paths remain unchanged. No new data fields, no regrading, no H1/H2 change, no write to formal or gating.',wholeDelta=0)
(B/'static.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'files':files,'qa':next(z for z in es if z['entry']=='qa/index.html')},ensure_ascii=False))
