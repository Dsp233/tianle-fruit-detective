"""Reproduce two AMC8 R1.1 C candidate fixes against the exact pinned base."""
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

reading_packet=unpack(config(edits['index.html'].decode())['reading']['scripts'][1],edits.__getitem__).decode()
helper=reading_packet[reading_packet.index(" function renderAfterDraft"):reading_packet.index(" function handle(action,d={})")]
verify=r"""
const {strict:a}=require('assert');
const mk=(action, values={})=>({dataset:{action,...values},isConnected:true,closest:s=>s==='.rd-question',focus(opts){a.equal(opts.preventScroll,true);document.activeElement=this;}});
const body={isConnected:true,closest:()=>null};let survivors;let other=null;let renders=0;
const document={body,activeElement:body,querySelectorAll:s=>{a.equal(s,'.rd-question button[data-action]:not(:disabled)');return survivors;}};
const host={render(){renders++;if(document.activeElement!==body)document.activeElement.isConnected=false;document.activeElement=other||body;}};
const focus=(action,data,source,replacements,expected,newFocus=null)=>{
 document.activeElement=source;survivors=replacements;other=newFocus;
 renderAfterDraft(action,data);a.equal(document.activeElement,expected);
};
let plus=mk('rdWpLoop',{value:'1'}),minus=mk('rdWpLoop',{value:'-1'});
focus('rdWpLoop',{action:'rdWpLoop',value:'1'},mk('rdWpLoop',{value:'1'}),[minus,plus],plus);
focus('rdWpLoop',{action:'rdWpLoop',value:'-1'},mk('rdWpLoop',{value:'-1'}),[plus],plus);
let cargo1=mk('rdCargoPick',{item:'1',trip:'1'}),cargo2=mk('rdCargoPick',{item:'1',trip:'2'});
focus('rdCargoPick',{action:'rdCargoPick',item:'1',trip:'2'},mk('rdCargoPick',{item:'1',trip:'2'}),[cargo1,cargo2],cargo2);
focus('rdCargoPick',{action:'rdCargoPick',item:'1',trip:'2'},body,[cargo1,cargo2],body);
focus('rdCargoPick',{action:'rdCargoPick',item:'1',trip:'2'},mk('rdCargoPick',{item:'1',trip:'2'}),[cargo1,cargo2],plus,plus);
a.equal(renders,5);
"""
subprocess.run(['node','-'],input=(helper+verify).encode(),check=True)
demo_row=next(row for row in config(rd('index.html').decode())['math']['data'] if row.get('key')=='__AMC8_STATIC_DEMO_TASKS')
skill_row=next(row for row in config(rd('index.html').decode())['math']['data'] if row.get('key')=='__AMC8_SKILLS')
demo_tasks=json.loads(unpack(demo_row,rd))
skills=json.loads(unpack(skill_row,rd))
assert len(demo_tasks)==179
math_packet=next(unpack(r,lambda p:edits[p] if p in edits else rd(p)).decode() for r in config(edits['index.html'].decode())['math']['scripts'] if r['parts'][0] in edits)
expression=next(ln for ln in math_packet.splitlines() if 'const boardTask=' in ln)
verify="const {strict:a}=require('assert');\nconst SKILL_DATA="+json.dumps(skills,ensure_ascii=False)+";\nconst demos="+json.dumps(demo_tasks,ensure_ascii=False)+";\nfor (const task of Object.values(demos)) {\n"+expression+"\na.equal(typeof boardTask.context,'string');a.ok(boardTask.context.trim());if(task.context?.trim())a.equal(boardTask,task);a.equal(boardTask.id,task.id);a.equal(boardTask.demoSteps,task.demoSteps);}\n"
subprocess.run(['node','-'],input=verify.encode(),check=True)
receipt={"baseline":baseline,"purpose":"C candidate only. D1 demonstration heading and D2 edit focus. No independent signoff or release.","preexistingEvidence":{"D1":"caa03304,8c0fdf7e,25ef2a37","D2":"9c0129d7,f0fa2773,56572494,7d090015"},"validation":{"entryPacketRepackRoundTrip":5,"nodeSyntax":"PASS","mathDisplayTaskNormalization":{"staticAuthoredDemos":179,"scope":"helper behavior only; all original IDs, steps and existing contexts preserved"},"focusRestoreUnitScenarios":5,"browserCandidateProbe":"HOLD: read-only Dot filesystem refuses Playwright profile creation (EROFS); actual browser retest pending"},"candidateArtifacts":{k:sha(v) for k,v in edits.items()}}
wr("tools/final-integration/r11_c_dec06_demo_focus_candidate_receipt.json",json.dumps(receipt,ensure_ascii=False,indent=2).encode()+b'\n')
