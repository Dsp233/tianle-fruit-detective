"""Reproduce and check the exact three C candidate H2 replacements."""
import sys,subprocess,json,base64,re
sys.path.insert(0,'tools')
from g1_reading_packets import *
baseline='5910a8e694d8ba649ef6833ee1da9d569dfbca79'
rd=lambda p:subprocess.check_output(['git','show',baseline+':'+str(p)])
edits={}
wr=lambda p,b:edits.__setitem__(p,b)
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
def math(s):
 return once(s,'const board=taskBoard(task).replace(','''// Demonstrations without authored context still need a readable board heading.
 const boardTask=typeof task.context==='string'&&task.context.trim()?task:{...task,context:SKILL_DATA.skills.find(s=>s.id===task.skillId)?.title||'操作示范'};
 const board=taskBoard(boardTask).replace(''')
def reading(s):
 entry=" function handle(action,d={}){"
 helper=""" // Updating a draft replaces the buttons. Restore the same enabled control
 // only when it had focus before the repaint; mouse-only and navigation paths stay unchanged.
 function renderAfterDraft(action,d){
  const old=document.activeElement,area=old?.closest('.rd-question');
  const hadFocus=!!area&&old.dataset.action===action&&Object.keys(d).every(k=>old.dataset[k]===d[k]);
  host.render();
  if(!hadFocus||old.isConnected||document.activeElement!==document.body)return;
  const controls=[...document.querySelectorAll('.rd-question button[data-action]:not(:disabled)')].filter(el=>el.dataset.action===action);
  const same=controls.find(el=>Object.keys(d).every(k=>el.dataset[k]===d[k]));
  (same||controls[0])?.focus({preventScroll:true});
 }
"""
 s=once(s,entry,helper+entry)
 lines=s.splitlines(keepends=True)
 prefixes=("  if(String(action).startsWith('rdWp'))","  if(action==='rdCargoPick')")
 for prefix in prefixes:
  ii=[i for i,line in enumerate(lines) if line.startswith(prefix)];assert len(ii)==1
  i=ii[0];lines[i]=once(lines[i],'host.render();return true;','renderAfterDraft(action,d);return true;')
 return ''.join(lines)
memo={}
for entry in (*ENTRIES,"qa/index.html","qa/normal/index.html"):
 html=rd(entry).decode();cfg=config(html)
 for k,tag,mut in [('math',b'const board=taskBoard(task).replace(',math),('reading',b"if(action==='rdCargoPick')",reading)]:
  hits=0
  for i,row in enumerate(cfg[k]['scripts']):
   orig=unpack(row,rd)
   if tag not in orig:continue
   hits+=1
   if row['id'] not in memo:
    body=mut(orig.decode()).encode()
    subprocess.run(['node','--check','-'],input=body,check=True)
    packed=pack(body,'final-integration',wr,kind=row['kind'],key=row.get('key'))
    assert unpack(packed,edits.__getitem__)==body
    memo[row['id']]=packed
   cfg[k]['scripts'][i]=memo[row['id']]
  assert hits==1,(entry,k,hits)
 wr(entry,replace_config(html,cfg).encode())

from pathlib import Path
h2out={}
def latest(p):return edits[p] if p in edits else rd(p)
replacements={
 "balanceCancel":{"family-quantities":{"extra-boxes":"从两边各移走与盒子较少的一边同样多的盒子。只看盒子较多的一边还留下几个；砝码的克数不是盒子个数。"}},
 "overlapProbability":{"three-regions":{"shared-width":"只看水平方向：第二块方形向右移过的那一段不会重叠。用边长减去水平位移；向上移动的量留给共享高度。"}},
 "rectangleDiagonalArea":{"family-quantities":{"rectangle-area":"这一小步先求完整长方形。把长和宽相乘；对角线把面积平分，是下一小步才用的条件。"}}
}
patch=''.join('   '+json.dumps(family)+':'+json.dumps(routes,ensure_ascii=False,separators=(',',':'))+',\n' for family,routes in replacements.items())
memo={}
for entry in (*ENTRIES,"qa/index.html","qa/normal/index.html"):
 html=latest(entry).decode();cfg=config(html);hits=0
 for i,row in enumerate(cfg['math']['scripts']):
  raw=unpack(row,latest)
  if b'const confirmedH2=' not in raw:continue
  hits+=1
  if row['id'] not in memo:
   s=raw.decode();new=once(s,'  const confirmedH2={\n','  const confirmedH2={\n'+patch)
   subprocess.run(['node','--check','-'],input=new.encode(),check=True)
   memo[row['id']]=pack(new.encode(),'final-integration',h2out.__setitem__,kind=row['kind'],key=row.get('key'))
   assert unpack(memo[row['id']],h2out.__getitem__)==new.encode()
   segment=lambda v:v[v.index('  const confirmedH2='):v.index('  return base;\n }\n function relExpression')]
   js=r"""const a=require('node:assert/strict');
function project(fn){
 const rows=[['balanceCancel','family-quantities','extra-boxes'],['overlapProbability','three-regions','shared-width'],['rectangleDiagonalArea','family-quantities','rectangle-area'],['reverseDigits','digit-pairs','candidate-count'],['cubeProbability','family-quantities','one-edge'],['cubeProbability','family-quantities','all-edges'],['threeGroupBalance','reference-B','unit-B'],['balanceCancel','family-quantities','unmatched-control']];
 return rows.map(([id,route,node],i)=>{const base={routes:[{id:route,nodes:[{id:node,hints:['H1-'+i,'把涉及同一量的条件放在一起；先只核对当前目标。','H3-'+i], answer:'unchanged-'+i}]}]};
  fn(id,base);return base.routes[0].nodes[0];
 });
}
const old=project((id,base)=>{OLD});
const cur=project((id,base)=>{NEW});
a.equal(old.length,8);a.deepEqual(old.slice(3),cur.slice(3));
const expected=EXPECTED;
for(let i=0;i<3;i++){a.notEqual(old[i].hints[1],cur[i].hints[1]);a.equal(cur[i].hints[1],expected[i]);a.deepEqual({...old[i],hints:[old[i].hints[0],expected[i],old[i].hints[2]]},cur[i]);}
"""
   anchors=[v for route in replacements.values() for nodes in route.values() for v in nodes.values()]
   js=js.replace('OLD',segment(s)).replace('NEW',segment(new)).replace('EXPECTED',json.dumps(anchors,ensure_ascii=False))
   subprocess.run(['node','-'],input=js.encode(),check=True)
  cfg['math']['scripts'][i]=memo[row['id']]
 assert hits==1,(entry,hits)
 h2out[entry]=replace_config(html,cfg).encode()
h2out['tools/final-integration/r11_c_dec06_h2_candidate_receipt.json']=(json.dumps({'baseline':baseline,'priorCandidate':'2a88cec581a99d2373bd3647af0291eb0b994269','d1Evidence':'657832f5','scope':replacements,'tests':{'entryPacketRepackRoundTrip':5,'nodeSyntax':'PASS','focusedProjectionCases':3,'unchangedHistoricalH2Cases':4,'unchangedUntargetedControlCases':1,'nativeBrowser':'Pending separately. Candidate only; no public deployment or D1 signoff.'},'candidateArtifacts':{k:sha(v) for k,v in h2out.items()}},ensure_ascii=False,indent=2)+'\n').encode()
