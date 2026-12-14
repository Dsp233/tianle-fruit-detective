import fs from 'node:fs';
import assert from 'node:assert/strict';
import {data,ctx,run} from './c_load_exact_release_vm.mjs';
ctx.STORE=data.entryDeclaredStoreKey;ctx.SKILL_DATA=ctx.__AMC8_SKILLS;
ctx.saved=run("({topicPractice:{selectedTopicIds:[],sourceIds:['AMC8'],session:null,nextSeed:1,examIds:[],excludedSkillIds:[]},competition:competitionRestoreRecords(null),rtm1:TransferEvidenceStore.fresh(),attempts:[],skillStage:{},periodicPractice:{}})");
const items={
 A03:['AMC8-2012-04','AMC8-2012-20','AMC8-2019-03'],
 R01:['AMC8-2009-02','AMC8-2010-11','AMC8-2012-01']
};
const serial={};
for(const [target,ids] of Object.entries(items)){
 const plan=run('ExamMappingUI.supplyPlans(SourceCatalog.profile({topicIds:'+
  JSON.stringify(['A01','A02',target])+',sourceIds:["AMC8"]}))');
 serial[target]=ids.map(id=>{
   const matches=plan.filter(p=>p.examId===id&&p.routeId===id+':facts-to-goal');
   assert.equal(matches.length,1);
   const [p]=matches;
   assert.equal(p.training.length,3);
   assert.equal(p.candidate.kind,'exam');
   assert(p.focusTopics.includes(target));
   const app=run('ExamMapping.data.routes['+JSON.stringify(p.routeId)+']');
   const overall=run('ExamMapping.check(ExamMapping.getProblem('+JSON.stringify(id)+'),SourceCatalog.profile({topicIds:'+JSON.stringify(['A01','A02',target])+',sourceIds:["AMC8"]}),{},"practice")');
   assert(overall.eligible&&overall.allowedRouteIds.includes(p.routeId));
   const staged=[...p.training,p.candidate];
   const binds=staged.map(t=>{
     assert(t.definition.prompt&&t.mathKey);
     const d=t.kind==='training'?run('ExamMapping.data.tasks['+JSON.stringify(t.id)+']'):null;
     if(d){assert(d.requiredKnowledge.some(k=>k.startsWith(target+'.'))); assert(d.contentRevision>=1);}
     return {id:t.id,kind:t.kind,stage:t.kind==='exam'?'application':t.definition.role,prompt:t.definition.prompt,mathKey:t.mathKey,
       ...(d?{contentRevision:d.contentRevision}:{}),
       // Oracle is not used by eligibility; it documents the exact existing grading contract for the independent lane.
       answer:t.definition.answerContract,options:t.definition.options??[],targetDirectSkills:(d?.requiredKnowledge??app.requiredKnowledge).filter(k=>k.startsWith(target+'.'))};
   });
   return {examId:id,routeId:p.routeId,taskIds:[...p.taskIds],items:binds};
 });
 assert.equal(new Set(serial[target].flatMap(x=>x.items.map(y=>y.mathKey))).size,12);
}
fs.writeFileSync('fix2-target-binding-reviewed.json',JSON.stringify({base:process.argv[2],program:{mappingBuildId:run('ExamMapping.data.mappingBuildId')},sourceId:'AMC8',records:serial},null,2)+'\n');
console.log(JSON.stringify(Object.fromEntries(Object.entries(serial).map(([k,v])=>[k,v.map(r=>[r.examId,r.items.map(t=>[t.id,t.stage,t.answer?.kind,t.answer?.expected,t.targetDirectSkills])])]))));
