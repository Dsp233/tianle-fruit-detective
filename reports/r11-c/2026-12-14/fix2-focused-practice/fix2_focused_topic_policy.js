// Explicit opt-in practice target. The current, independently reviewed
// connected routes are selected by mathematical goal at every delivered
// position, not by the broader topic tags of a parent route alone.
const FocusedTopicPractice=(()=>{
 const book=__REVIEWED_FOCUS_BOOK__;
 const target=value=>typeof value==='string'&&Object.hasOwn(book,value)?value:null;
 const preferred=state=>target(state?.practiceTargetTopicId);
 function routeFor(topic,descriptor){
  return target(topic)?book[topic].find(x=>x.examId===descriptor?.examId&&x.routeId===descriptor?.routeId)||null:null;
 }
 function actualItem(row,item,stage){
  const expected=row?.items.find(x=>x.id===item?.id);
  return !!expected&&item.kind===expected.kind&&stage===expected.stage&&item.mathKey===expected.mathKey&&item.definition?.prompt===expected.prompt&&
   (item.kind==='training'?ExamMapping.data.tasks[item.id]?.contentRevision===expected.contentRevision&&
    ExamMapping.data.tasks[item.id].requiredKnowledge.some(k=>k.startsWith(row.topic+'.')):item.examId===row.examId);
 }
 function matchingPlans(qualified,profile,topic){
  if(!target(topic)||!profile.topicIds.includes(topic)||!profile.sourceIds.includes('AMC8'))return [];
  return qualified.filter(plan=>{
   const row=routeFor(topic,plan),draft=row&&{...row,topic};
   return !!row&&plan.focusTopics.includes(topic)&&plan.taskIds.length===row.items.length-1&&
    plan.training.length===plan.taskIds.length&&plan.taskIds.every((id,i)=>id===row.items[i].id&&plan.training[i].id===id&&actualItem(draft,plan.training[i],plan.training[i].definition?.role))&&
    actualItem(draft,plan.candidate,'application');
  });
 }
 function itemAllowed(topic,descriptor,item,stage,known){
  const row=routeFor(topic,descriptor);
  if(!row||!actualItem({...row,topic},item,stage)||!known.topicIds.includes(topic)||
    !known.sourceIds.includes('AMC8')||ExamMapping.getProblem(row.examId)?.sourceId!=='AMC8')return false;
  const p=ExamMapping.getProblem(row.examId), mapping=ExamMapping.check(p,known,{},'practice');
  return mapping.eligible&&mapping.allowedRouteIds.includes(row.routeId)&&ConnectedLearning.review(p).eligible&&
    (item.kind==='exam'||ExamMapping.taskAllowed(ExamMapping.data.tasks[item.id],known).eligible);
 }
 function availability(known,topic,count){
  const name=topicNames([topic]);
  const info=(available,code,message,missingSkillIds=[])=>({available,count,code,reasonCode:code,message,missingSkillIds});
  if(!known.topicIds.includes(topic))return info(false,'FOCUS_TARGET_NOT_DECLARED','专项不会等同于已掌握声明；只有确实学过时，才把'+name+'加入已学范围。');
  if(!known.sourceIds.includes('AMC8'))return info(false,'FOCUS_SOURCE_REQUIRED','此专项使用已审核的 AMC8 衔接练习。当前未选择该来源，不会换成其他主题或来源。');
  if(count)return info(true,'FOCUS_REVIEWED_SUPPLY','本组只练'+name+'。题内可用已掌握的先修知识，不会单独出先修题凑数。');
  const selected=book[topic].filter(row=>!known.examIds.length||known.examIds.includes(row.examId));
  const completed=new Set(known.declaredSkillIds);
  const gaps=selected.map(row=>{
   const route=ExamMapping.data.routes[row.routeId];
   return route?SourceCatalog.closure([...route.requiredSkills,...row.items.filter(t=>t.kind==='training').flatMap(t=>ExamMapping.data.tasks[t.id]?.requiredKnowledge||[])]).filter(id=>!completed.has(id)):null;
  }).filter(Boolean).sort((a,b)=>a.length-b.length);
  if(gaps[0]?.length)return info(false,'FOCUS_PREREQUISITES_MISSING','当前已学范围缺少这项专项练习的先修知识；仅在确实掌握时声明，不自动补选。',gaps[0]);
  return info(false,'FOCUS_NO_ELIGIBLE_ITEMS','按当前范围、来源、题号、负担限制和作答记录，暂没有更多'+name+'专项合格新题。不用其他主题或已答对的题凑数。');
 }
 return {target,preferred,matchingPlans,itemAllowed,availability};
})();
function topicPracticeTarget(){return FocusedTopicPractice.preferred(saved.topicPractice)}
function topicPracticeTargetMatches(session){return topicPracticeTarget()===FocusedTopicPractice.preferred(session)}
function topicFocusControls(target){
 return '<section class="panel" data-topic-practice-target><h2>本次练习目标</h2><p>上面的已学范围决定可用知识，下面的目标决定练什么。专项只在题内使用已学先修，不单独出先修题。</p><div class="stage-buttons" role="group" aria-label="选择本次练习目标">'+
  [['all','不限单一目标（原选法）'],['A03',topicNames(['A03'])+'专项'],['R01',topicNames(['R01'])+'专项']].map(([id,label])=>
   '<button type="button" class="'+((target||'all')===id?'primary':'secondary')+'" data-action="topicPracticeTarget" data-code="'+id+'" aria-pressed="'+((target||'all')===id)+'">'+esc(label)+'</button>').join('')+
  '</div><p class="tiny-note">目前专项使用已审核的 AMC8 衔接题；不改变家长声明或以往记录。</p></section>';
}
