"""Residual E07: exact deployed joint/raffle primary and support evaluator, without stubbed graders.
Synthetic explicit work states; no prior answer regrade or learner behavior claim."""
import os,json,re,hashlib,subprocess,sys
from pathlib import Path
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'
out=Path('r11-probe-output');out.mkdir(exist_ok=True)
root=Path(os.environ['D_PRODUCT'])
assert subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()==FORMAL
sys.path.insert(0,str(root/'tools'))
from g1_reading_packets import config,unpack
srcs={p['id']:unpack(p,lambda n:(root/n).read_bytes()).decode() for p in config((root/'index.html').read_text())['math']['scripts']}
for pid,s in srcs.items()():assert hashlib.sha256(s.encode()).hexdigest()==pid
names='setsBelongs setsFlags setsState setsMembers setsTally setsCoverage setsRouteCategory setsGrade factorPairs factorValues factorState factorGrade groupingTotals groupingState groupingDigitAnswers groupingGrade combinItems combinCanonical combinValid combinAll combinRule combinState combinGrade jointState jointNumber jointExtendedNumber jointSignatureKey jointSignatureEquivalent raffleEventKey raffleNominal raffleTickets raffleTicketSignature rafflePoolMember raffleWinner raffleState raffleResponseReady raffleGrade raffleAct'.split()
parts={};manifest={}
for n in names:
 for pid,s in srcs.items():
  m=re.search(r'^function '+n+r'\(',s,re.M)
  if not m:continue
  e=re.search(r'\n(?:function |const |let |\x27use strict\x27;|//)',s[m.end():])
  assert e,n
  body=s[m.start():m.end()+e.start()].strip()
  assert n not in parts,n
  parts[n]=body;manifest[n]={'packet':pid,'sha256':hashlib.sha256(body.encode()).hexdigest()}
assert set(parts)==set(names),(set(names)-set(parts))
pid,s=next((k,v) for k,v in srcs.items() if 'const JOINT_SIGNATURE_METADATA=' in v)
meta=re.search(r'^const JOINT_SIGNATURE_METADATA=.*$',s,re.M).group()
manifest['JOINT_SIGNATURE_METADATA']={'packet':pid,'sha256':hashlib.sha256(meta.encode()).hexdigest()}
js=r'''
let draft={};const rows=[];
function t(name,fn,expected){try{let actual=fn();rows.push({name,actual,expected,pass:JSON.stringify(actual)===JSON.stringify(expected)})}catch(e){rows.push({name,error:String(e),expected,pass:false})}}
const clone=x=>JSON.parse(JSON.stringify(x));
const sets={task:{mode:'setsLab',kind:'identity',target:'U',people:[{id:'a',name:'同名',group:'R'},{id:'b',name:'同名',group:'O'},{id:'c',name:'丙',group:'Y'},{id:'d',name:'丁',group:'N'}],joint:{params:{pool:'all',event:'membership',eventKey:'A'}}},work:{registry:{a:['A'],b:['A','B'],c:['B'],d:['N']},zones:{a:'R',b:'O',c:'Y',d:'N'},answer:4,moves:8},base:{grade:setsGrade,state:setsState},wins:['P:a','P:b'],ratio:[1,2]};
const factor={task:{mode:'factorLab',kind:'count',numbers:[6],joint:{params:{pool:'all',event:'even'}}},work:{cards:[{pairs:[[1,6],[2,3]],collected:[1,2,3,6],count:4}],moves:8},base:{grade:factorGrade,state:factorState},wins:['F:0:2','F:0:6'],ratio:[1,2]};
const digits={task:{mode:'groupingLab',kind:'digits',pools:[[0,1,2],[1,2]],rule:{different:true},joint:{params:{pool:'all',event:'even'}}},work:{entries:['12','21'],moves:4},base:{grade:groupingGrade,state:groupingState},wins:['N:12'],ratio:[1,2]};
const combinations={task:{mode:'combinLab',kind:'enumerate',models:[{type:'order',ordered:false,size:2,name:'小队',items:[{id:'a'},{id:'b'},{id:'c'}]}],joint:{params:{pool:'all',event:'contains-last'}}},work:{models:[{records:[{id:'1',tuple:['a','b'],bin:'a'},{id:'2',tuple:['a','c'],bin:'a'},{id:'3',tuple:['b','c'],bin:'b'}],answer:3}],moves:9},base:{grade:combinGrade,state:combinState},wins:['C:0:2','C:0:3'],ratio:[2,3]};
function setup(f,order=false){draft={work:clone(f.work),joint:{responses:{}}};const task=f.task;if(order){
 if(task.mode==='setsLab'){draft.work.registry={d:['N'],c:['B'],b:['B','A'],a:['A']}}
 else if(task.mode==='factorLab'){draft.work.cards[0].pairs.reverse();draft.work.cards[0].collected.reverse()}
 else if(task.kind==='digits')draft.work.entries.reverse();
 else{draft.work.models[0].records.reverse();for(const r of draft.work.models[0].records)r.tuple.reverse()}
 }
 raffleAct('rafflePrint',{},task,f.base);
 for(let id of (order?[...f.wins].reverse():f.wins))raffleAct('raffleWinner',{id},task,f.base);
 draft.joint.responses={numerator:String(f.ratio[0]),denominator:String(f.ratio[1])};
}
function grade(f){let a=raffleGrade(f.task,f.base);return [a.ok,a.nativeAnchorPassed,a.supportAnchorPassed,a.observedErrors]}
for(const [key,f] of Object.entries({sets,factor,digits,combinations})){
 t(key+' both anchors actual',()=>{setup(f);return grade(f)},[true,true,true,[]]);
 t(key+' legally reordered states and tickets',()=>{setup(f,true);return grade(f)},[true,true,true,[]]);
 t(key+' equivalent fraction via actual joint parser',()=>{setup(f);draft.joint.responses={numerator:String(f.ratio[0]*2),denominator:String(f.ratio[1]*2)};return grade(f)},[true,true,true,[]]);
 t(key+' invalid denominator',()=>{setup(f);draft.joint.responses.denominator='0';return grade(f)},[false,true,false,['event-fraction-response']]);
 t(key+' unknown input',()=>{setup(f);draft.joint.responses.numerator='?';return grade(f)},[false,true,false,['event-fraction-response']]);
 t(key+' wrong identity but same count',()=>{setup(f);let w=raffleState(),not=w.pool.find(id=>!w.winners.includes(id));w.winners[0]=not;return grade(f)},[false,true,false,['winning-identity-condition']]);
 t(key+' duplicate pool identity',()=>{setup(f);let w=raffleState();w.pool[0]=w.pool[1];return grade(f)},[false,true,false,['draw-pool-condition']]);
 t(key+' actual primary rejection with support intact',()=>{setup(f);if(key==='sets')draft.work.answer=3;else if(key==='factor')draft.work.cards[0].count=3;else if(key==='digits')draft.work.entries=['12','21','12'];else draft.work.models[0].answer=2;
 // For digits, duplicated source card changes printed identity too.
 return grade(f)},key==='digits'?[false,false,false,['primary-operation-condition','printed-identity-changed']]:[false,false,true,['primary-operation-condition']]);
 t(key+' stale printed signature',()=>{setup(f);raffleState().signature='stale';return grade(f)},[false,true,false,['printed-identity-changed']]);
}
// Restricted factor pool: independently fixed even winners and actual native action order.
let r={...factor,task:clone(factor.task)};r.task.joint.params={pool:'restricted',poolNumeric:{min:2},event:'even'};
t('cannot lock before nonempty pool or choose winners before lock',()=>{draft={work:clone(r.work),joint:{responses:{}}};raffleAct('rafflePrint',{},r.task,r.base);return [raffleAct('rafflePoolLock',{},r.task,r.base),raffleAct('raffleWinner',{id:'F:0:2'},r.task,r.base)]},[false,false]);
function restricted(order){draft={work:clone(r.work),joint:{responses:{}}};raffleAct('rafflePrint',{},r.task,r.base);for(const id of order)raffleAct('rafflePoolTicket',{id},r.task,r.base);raffleAct('rafflePoolLock',{},r.task,r.base);for(const id of ['F:0:6','F:0:2'])raffleAct('raffleWinner',{id},r.task,r.base);draft.joint.responses={numerator:'2',denominator:'3'};return grade(r)}
t('restricted valid pool one order',()=>restricted(['F:0:2','F:0:3','F:0:6']),[true,true,true,[]]);
t('restricted valid pool other order',()=>restricted(['F:0:6','F:0:2','F:0:3']),[true,true,true,[]]);
t('restricted wrong pool with same count',()=>restricted(['F:0:2','F:0:1','F:0:6']),[false,true,false,['draw-pool-condition']]);
t('reopen invalidates winner selection',()=>{restricted(['F:0:2','F:0:3','F:0:6']);raffleAct('rafflePoolReopen',{},r.task,r.base);return [raffleState().poolLocked,raffleState().winners.length,Boolean(raffleResponseReady(r.task))]},[false,0,false]);
for(const [input,expected] of [[' 3.0 ',3],['-2',-2],['1000000',1000000],['1000001',null],['1e3',null],['3/4',null],['1+2',null],['',null],[3,null]])t('joint decimal '+JSON.stringify(input),()=>jointNumber(input),expected);
for(const [input,expected] of [['3/4',.75],['6/8',.75],['0.75',.75],['-3/-4',.75],['3/0',null],['3/ 4',null],['3/4/5',null],['1e3',null],['1000001',null]])t('joint extended '+JSON.stringify(input),()=>jointExtendedNumber(input),expected);
const a=JSON.stringify(['native','binding',{count:3,fee:2,id:'old'}]),b=JSON.stringify(['native','binding',{fee:2,count:3,id:'new'}]);
for(const [label,v,expected] of [['metadata and order',b,true],['different quantity',JSON.stringify(['native','binding',{count:4,fee:2}]),false],['invalid raw','?',false],['array payload',JSON.stringify(['native','binding',[]]),false],['unknown arity',JSON.stringify(['native','binding']),false]])t('joint signature '+label,()=>jointSignatureEquivalent(a,v),expected);
console.log(JSON.stringify(rows));
'''
src=meta+'\n'+'\n'.join(parts.values())+'\n'+js
r=subprocess.run(['node','-'],input=src,text=True,capture_output=True)
if r.returncode:raise RuntimeError(r.stderr)
rows=json.loads(r.stdout)
res={'formal':FORMAL,'manifest':manifest,'rows':rows,'counts':{'total':len(rows),'passed':sum(v['pass'] for v in rows)},'scope':'Exact pure source actual primary and joint raffle graders, actual action functions, explicit independent synthetic states; no live browser, learner, or entire E07 claim.'}
(out/'d1-e07-raffle.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
print(res['counts'])
for row in rows:
 if not row['pass']:print(json.dumps(row,ensure_ascii=False))
