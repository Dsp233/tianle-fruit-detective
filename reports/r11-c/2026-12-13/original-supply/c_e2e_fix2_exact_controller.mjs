import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {data,ctx,run,setTime} from './c_load_exact_release_vm.mjs';
const base=Date.parse('2026-12-13T07:36:30Z');
let renders=0,writes=0,mem=null;
ctx.STORE=data.entryDeclaredStoreKey;
ctx.SKILL_DATA=ctx.__AMC8_SKILLS;
ctx.canPersist=true;ctx.homePortal=null;ctx.parentMathEdit=false;ctx.view='home';ctx.feedback=null;
ctx.progressStore={getStatus:()=> 'ready'};
ctx.render=()=>{renders++};
ctx.open=v=>{ctx.view=v};
ctx.persist=()=>{mem=JSON.parse(JSON.stringify(ctx.saved));writes++;return {ok:true,pending:false}};
ctx.esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
ctx.scrollTo=()=>{};
let reset=(sourceIds=['AMC8'])=>{
 setTime(base);renders=0;writes=0;mem=null;
 Object.assign(ctx,{view:'home',parentMathEdit:false,homePortal:null,feedback:null,canPersist:true});
 ctx.saved=run(`({topicPractice:{selectedTopicIds:[],sourceIds:${JSON.stringify(sourceIds)},session:null,legacySession:null,nextSeed:1,examIds:[],excludedSkillIds:[]},competition:competitionRestoreRecords(null),rtm1:TransferEvidenceStore.fresh(),attempts:[],skillStage:{},pendingFormal:{},jointProgress:{},periodicPractice:{}})`);
 run(`(()=>{const seed={v:0x172c91};Math.random=()=>((seed.v=(Math.imul(seed.v,1664525)+1013904223)>>>0)/4294967296)})()`);
};
const scopes=run('SKILL_DATA.units.map(u=>({id:u.id,title:u.title}))');assert.equal(scopes.length,33);
const census=[];
for(const scope of scopes){
 for(const sources of [['AMC8'],['original'],['AMC8','original']]){
  reset(sources);let row=run(`(()=>{const p=SourceCatalog.profile({topicIds:[${JSON.stringify(scope.id)}],sourceIds:${JSON.stringify(sources)},declaredSkillIds:SKILL_DATA.skills.map(s=>s.id)}),connected=ExamMappingUI.supplyPlans(p),original=SourceCatalog.eligible(COMPETITION_REVIEWED,p).filter(f=>f.sourceId==='original');return {p,connected:ConnectedLearning.focusPlans(connected,p).map(a=>({exam:a.examId,route:a.routeId,focus:a.focusTopics,tasks:a.taskIds,cluster:a.structureClusterId})),original:original.map(a=>({family:a.id,configuration:a.configurationId??null,routes:a.allowedRouteIds}))}})()`);
  if(row.p.topicIds.join(',')!==scope.id||!row.p.declaredSkillIds.every(x=>x.startsWith(scope.id+'.')))throw Error('scope broadened '+scope.id);
  census.push({scope:scope.id,sources,...row});
 }
}
const scenarios=[];
for(const id of ['A03','R01','G02']){
 reset(['AMC8']);
 run(`topicHandleAction('topicParentUnlock',{});topicHandleAction('topicSelect',{code:${JSON.stringify(id)}});`);
 const states=run("({p:SourceCatalog.profile({...saved.topicPractice,topicIds:saved.topicPractice.selectedTopicIds}),initialSupply:ExamMappingUI.connectedAvailability(),diagnostic:SelectionDiagnostics.explain()})");
 assert.deepEqual(Array.from(states.p.topicIds),[id]);assert.equal(run('window.AMC8_QA===undefined && ExamMappingUI.childEntryEnabled()'),true);
 let trace=[];let transitions=[];
 for(let n=1;n<=10;n++){
  setTime(base+n*137);
  if(n===1||states.initialSupply===0){run("topicStart();");}
  else run("ExamMappingUI.handle('rtmNext',{});");
  const before=run(`(()=>{const x=ExamMappingUI.exportDraft().record,a=x.sessions.active,g=x.sessions.connected;return {group:g??null,active:a??null,original:saved.topicPractice.session,feedback:feedback??null,history:ExamMappingUI.history(),selected:saved.topicPractice.selectedTopicIds}})()`);
  const a=before.active,g=before.group,prev=trace.at(-1)?.attemptId;
  if(a&&!a.finished&&a.attemptId!==prev&&g?.status==='active'){
   assert.equal(a.profileSnapshot.topicIds.join(','),id);
   const gate=run(`(()=>{const a=ExamMappingUI.exportDraft().record.sessions.active,p=a.profileSnapshot,t=ExamMapping.data.tasks[a.id],exam=ExamMapping.getProblem(a.originProblemGroupId);return {eligibility:t?ExamMapping.taskAllowed(t,p):ExamMapping.check(exam,p,ExamMappingUI.history(),'practice'),required:t?.requiredKnowledge??ExamMapping.data.routes[a.connectedTarget.routeId].requiredSkills,source:exam.sourceId,problem:exam.examId,rawMath:t?.mathFacts??exam.mathFacts,presentationReview:ConnectedLearning.review(exam).eligible}})()`);
   assert.equal(gate.eligibility.eligible,true);assert.equal(gate.presentationReview,true);assert(gate.required.every(k=>k.startsWith(id+'.')));
   const ans=String(a.definition.answerContract.expected),tone=a.definition.answerContract.kind;
   if(tone==='choice')run(`ExamMappingUI.handle('rtmChoice',{value:${JSON.stringify(ans)}});`);
   else{
    const input=ctx.domHandlers.input.filter(fn=>fn.toString().includes('rtmInput'));
    assert.equal(input.length,1);input[0]({target:{dataset:{rtmInput:'1'},value:ans}});
   }
   run("ExamMappingUI.handle('rtmSubmit',{});");
   const result=run(`(()=>{const d=ExamMappingUI.exportDraft().record,a=d.sessions.active;const e=TransferEvidenceStore.attempt(d,a.attemptId);return {id:a.id,attemptId:a.attemptId,ordinal:a.submissionOrdinal,feedback:a.feedback,firstEvent:e.firstSubmission,help:e.helpCount}})()`);
   assert.equal(result.attemptId,a.attemptId);assert.equal(result.ordinal,1);assert.equal(result.feedback.outcome,'VERIFIED');assert.equal(result.firstEvent.input,ans);
   trace.push({n,attemptId:a.attemptId,taskId:a.id,kind:a.kind,stateRole:a.connectedStage,structureCluster:a.structureClusterId,mathOrParameterKey:a.mathKey,exactMathFacts:gate.rawMath,reviewedOriginal:gate.problem,requiredKnowledge:gate.required,originalSource:gate.source,presentation:a.presentationKind,grade:result.feedback.outcome,firstSubmissionOrdinal:result.ordinal,noHints:result.help===0,actualSelectedTopic:Array.from(a.profileSnapshot.topicIds)});
   transitions.push({n,outcome:'supplied_and_verified',active:a.id,groupStatus:g.status});
  }else{
   const why=before.feedback?.text??run('SelectionDiagnostics.explain()').message;
   transitions.push({n,outcome:'no_new_offer',activePreviouslyFinished:a?.finished??null,groupStatus:g?.status??null,originalFallback:!!before.original,reason:why});
   assert(!before.original);
  }
 }
 let scopeHTML,stats;
 try {scopeHTML=run(`ExamMappingUI.page()`)}catch(e){scopeHTML='[controller-only fixture: unneeded optional UI renderer dependencies: '+e.message+']'}
 stats=run(`TransferEvidenceStore.statistics(ExamMappingUI.exportDraft().record)`);
 assert.equal(stats.shown,trace.length);assert.equal(stats.submitted,trace.length);
 if(id==='G02'){
  assert.equal(trace.length,4);assert.equal(new Set(trace.map(z=>z.mathOrParameterKey)).size,4);assert.equal(new Set(trace.map(z=>z.structureCluster)).size,1);
  assert(transitions.slice(4).every(r=>r.groupStatus==='exhausted'));
  assert(/当前范围暂时没有更多通过题目形式检查的新题/.test(scopeHTML),scopeHTML.slice(0,700));
  const n=run("ExamMappingUI.connectedAvailability()");assert.equal(n,0);
 }else{
  assert.equal(trace.length,0);assert(transitions.every(t=>t.reason.includes('已掌握')&&!t.originalFallback));
 }
 scenarios.push({singleTopic:id,settingsExactly:states.p,offeredConnectedPlansAtStart:states.initialSupply,initialDiagnostic:states.diagnostic,actualRealControllerInvocations:transitions,actualEligibleSuppliesInIsolatedRuntime:trace.length,actualSupply:trace,statistics:stats,totalNumberOfDistinctStructureClusters:new Set(trace.map(r=>r.structureCluster)).size,totalNumberOfDistinctMathParameterKeys:new Set(trace.map(r=>r.mathOrParameterKey)).size,normalStatusText:scopeHTML.match(/[^<>]*当前范围暂时没有更多通过题目形式检查的新题[^<>]*/)?.[0]??null,isolatedMemoryWrites:writes,claimedRealBrowserOrOfficialUserGrades:false});
}
console.log(JSON.stringify({formal:data.formal,entrySHA256:data.entrySHA256,sourceScope:{exactAsLinkedReleaseRows:data.roles,originalContractDefinition:'RC72 reconstructed E2E-04 P-C single-topic 10 consecutive; FIX2-P1-04 fractions/ratio/geometry each ten and transparent no-supply within actual knowledge',isolatedClockApplied:true,noRealLearnerActions:true,browserFigureParityInherited:'a9e508919c6a7e4ee16d85afbe12d38d158da478'},actualNormalController:'SourceCatalog.profile + topicHandleAction + topicStart + ExamMappingUI connected controller + TransferEvidenceStore + production Answer/Grade',allLegalSingleTopicProfiles:census,threeExactObligations:scenarios},null,2));
