// Exact shipped modules with an isolated profiles and legal picker only; no response or grade.
import {ctx,run,data} from './c_load_exact_release_vm.mjs';
import assert from 'node:assert/strict';
ctx.SKILL_DATA=ctx.__AMC8_SKILLS;
ctx.STORE=data.entryDeclaredStoreKey;ctx.canPersist=true;ctx.progressStore={getStatus:()=>'ready'};ctx.view='home';
ctx.esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const proof=run(`(()=>{
 const copied=v=>JSON.parse(JSON.stringify(v)),
      p=SourceCatalog.profile({topicIds:['G02'],sourceIds:['original']}),
      plot=COMPETITION_REVIEWED.filter(f=>f.origin==='original-g02-single-topic-20261214-v1'),
      chosen=SourceCatalog.eligible(COMPETITION_REVIEWED,p);
 if(plot.length!==5||chosen.length!==5||!chosen.every(f=>plot.some(g=>g.id===f.id)))throw Error('Geometry original-only actual family coverage');
 const keyMap=new Map(),families={},oldUnauthorized=[];
 for(const f of plot){
  families[f.id]=[];
  for(const seed of [1,2,3,4,129,2147483647]){
   const t=competitionCreate(competitionReviewedRecipe(f.id,seed)),c=t.competition,k=CompetitionIdentity.key(t),d=CompetitionContentContracts.resolve(t),v=CompetitionContentContracts.resolve(t,CompetitionWork.variationId(t));
   const routes=SourceCatalog.taskAllowed(t,p),teaching=SourceCatalog.teachingScope(t,p);
   if(!SourceCatalog.taskEligibility(t,p).eligible||routes.length!==1||routes[0].directSkills.join(',')!==t.skillId||!routes[0].requiredSkills.every(x=>x.startsWith('G02.')))throw Error('Wrong geometry eligibility '+f.id+' '+JSON.stringify(routes));
   if(c.sourceProvenance.sourceId!=='original'||c.sourceProvenance.examId||c.sourceProvenance.matchType!=='original'||c.benchmarks.length!==0)throw Error('Original provenance');
   if(!teaching||teaching.variation.allowed!==true||!teaching.variation.requiredSkills.every(x=>x.startsWith('G02.'))||teaching.allowedMethodIndexes.join(',')!=='0'||c.integrated)throw Error('Authored relation/variation');
   if(!d.promptText||v.hints.length!==2||d.scopeId!=='main'||ReasoningGraph.validate(ReasoningGraph.create(c)).length||d.answerContract.value!==c.answer)throw Error('Authored interface '+f.id+' '+JSON.stringify(d));
   if(v.answerContract.value!==c.extension.answer||t.optionIds.length!==5||t.options[t.answer]!==c.answer)throw Error('Authored answer binding');
   const svg=competitionDiagram(c.diagram);
   if(!svg||(f.id==='originalG02ConvexFan'&&(!svg.includes('data-given-vertices="'+c.math.sides+'"')||!svg.includes('对角线留给你自己画'))))throw Error('Missing supported givens figure '+f.id);
   for(const pBad of [{topicIds:['A03'],sourceIds:['original']},{topicIds:['R01'],sourceIds:['original']},{topicIds:['G02'],sourceIds:['AMC8']},{topicIds:['G02'],sourceIds:['original'],examIds:['AMC8-2000-24']},{topicIds:['G02'],sourceIds:['original'],excludedSkillIds:[t.skillId]}])
    if(SourceCatalog.taskEligibility(t,pBad).eligible)oldUnauthorized.push({id:t.id,p:pBad});
   const first=keyMap.get(k);if(first&&first.id!==t.id)throw Error('Seed alias changed public identity');
   if(!first){const row={id:t.id,fixture:c.sourceProvenance.authoredItemId,family:f.id,skill:t.skillId,prerequisiteScope:routes[0].requiredSkills,identity:k,normalizedStructure:f.selectionReasoningKey};keyMap.set(k,row);families[f.id].push(row);}
  }
 }
 if(oldUnauthorized.length||keyMap.size!==10||Object.values(families).some(v=>v.length!==2))throw Error('Original fixed 10 identity control');
 const sequences=[];
 for(const start of [1,2,17,129,2147483644,2147483647]){
  saved={topicPractice:{selectedTopicIds:['G02'],sourceIds:['original'],nextSeed:start,examIds:[],excludedSkillIds:[]},competition:competitionRestoreRecords(null),rtm1:TransferEvidenceStore.fresh(),attempts:[],jointProgress:{},skillStage:{}};
  const session={...p,id:'isolated-ordinary-picker-'+start,total:10,items:[],planSeed:start,mode:'competition-v2'};
  saved.topicPractice.session=session;
  let items=[];
  for(let i=0;i<10;i++){
   const row=topicPickNext(session);if(!row)throw Error('Picker exhausted early '+start+' / '+i);
   const t=topicDescriptor(row).task,k=CompetitionIdentity.key(t);session.items.push(row);items.push({id:t.id,key:k,family:t.competition.recipe.familyId,scope:topicSessionSettings(session).topicIds,contentVersion:t.contentVersion,dataSource:t.competition.sourceProvenance.sourceId});
  }
  if(new Set(items.map(x=>x.key)).size!==10||new Set(items.map(x=>x.family)).size!==5||topicPickNext(session)!==null)throw Error('Not exactly ten unique when history is fresh '+start);
  sequences.push({planSeed:start,families:items.map(x=>x.family),itemIds:items.map(x=>x.id),noSecondEligibleIdentity:true});
 }
 return {families:[...keyMap.values()],sequences,disallowedControls:150,browserLearnerActions:0,gameplaySubmissions:0,mode:'isolated exact module/actual picker proof only, not independent normal session verification'};
})()`,'g02-reviewed-selection-smoke');
assert.equal(proof.families.length,10);
console.log(JSON.stringify({baseline:data.formal,normalCandidateSHA256:data.entrySHA256,...proof},null,2));
