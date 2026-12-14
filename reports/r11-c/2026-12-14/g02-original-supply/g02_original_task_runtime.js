// Reviewed original single-topic authored supply. This is a finite content registry,
// not an alternate selector, teaching-prerequisite, scorer or progress path.
const OriginalG02ReviewedSupply=(bank=>{
 if(bank?.schemaVersion!==1||bank.sourceId!=='original'||bank.topicIds?.join(',')!=='G02'||bank.families?.length!==5)throw Error('Invalid G02 original source manifest');
 const seen=new Set(),structures=new Set();
 const loadFor=(f,r)=>{
  const text=r.prompt+(r.diagram?.rows?.flat().join('')||''),digits=Math.max(1,...Array.from(r.prompt.matchAll(/\d+/g),x=>x[0].length),r.answer.length);
  const calculationLoad={level:1,operations:f.primary==='G02.01'||f.primary==='G02.05'?0:f.primary==='G02.03'?2:1,enumeration:f.primary==='G02.05'?5:f.primary==='G02.04'?r.math.sides:0,fractional:false,digits,reason:'只用本题给定的几何关系、简短整数量或条件辨读'};
  return {calculationLoad,readingLoad:{level:text.length<100?1:text.length<165?2:3,characters:text.length,reason:'按题干和实际给定表的长度估计'}};
 };
 const families=bank.families.map(f=>{
  if(!/^originalG02[A-Z][A-Za-z]+$/.test(f.id)||!/^G02\.0[1-5]$/.test(f.primary)||structures.has(f.reasoningKey)||f.rows?.length!==2||!f.variationSkills?.every(x=>/^G02\.0[1-5]$/.test(x)))throw Error('Invalid authored geometry family '+f.id);
  structures.add(f.reasoningKey);
  for(const r of f.rows){
   if(seen.has(r.authoredItemId)||!/^G02S-\d\d$/.test(r.authoredItemId)||r.options?.length!==5||new Set(r.options).size!==5||!r.options.includes(r.answer)||r.nodes?.target?.answer!==r.answer)throw Error('Invalid authored geometry case '+r.authoredItemId);
   seen.add(r.authoredItemId);
  }
  return {id:f.id,title:f.title,topicIds:['G02'],origin:bank.collectionId,level:1,
   levelReason:'应用已学的一个几何关系；只核对本题的条件和目标。',insight:f.concept,
   reasoningKey:f.reasoningKey,selectionReasoningKey:f.reasoningKey,structureKey:f.reasoningKey,strategy:f.reasoningKey,
   generatorRevision:3,benchmarkKind:'本站原创拓展，非 AMC8 真题',benchmarks:[],selectionLoads:loadFor(f,f.rows[0])};
 });
 const duplicate=a=>JSON.parse(JSON.stringify(a));
 const figure=(value,mathStateId,statePhase)=>{
  if(!value)return null;
  const d={...duplicate(value),mathStateId,targetQuantityId:'target',statePhase};
  if(d.kind==='rule-table')d.labels=d.rows.map(row=>row.join('：'));
  return d;
 };
 const scope=(family,id,math,prompt,answer,unit,diagram,role,description)=>({
  schemaVersion:1,id,familyId:family,math,normalizedModel:role,quantityDomain:'nonnegative-integer',expectedAnswer:answer,
  relations:[description],quantityIds:Object.keys(math).map(k=>({id:id+':'+k,key:k})),
  goal:{id:id+':target',quantityId:'target',questionText:prompt,unit},
  answerContract:{kind:'exact-rational',value:answer,unit,allowApproximation:false},
  projection:{diagram,diagramPhase:id.endsWith(':variation')?'variation-givens':'givens'},adapterStatus:'explicit'});
 function create(recipe){
  const f=bank.families.find(x=>x.id===recipe.familyId),meta=families.find(x=>x.id===recipe.familyId),seed=recipe.seed;
  if(!f||recipe.engine!==3||recipe.generatorRevision!==3||recipe.configurationId!=null||!Number.isInteger(seed)||seed<1||seed>2147483647)throw Error('Invalid reviewed original geometry recipe');
  const r=f.rows[(seed-1)%f.rows.length],v=r.variation;
  const math=duplicate(r.math),signature=JSON.stringify({engine:1,topicIds:['G02'],family:f.id,math}),id='COMP-'+competitionHash(signature),hint=[...r.nodes.target.hints];
  const mainDiagram=figure(r.diagram,id+':main','givens');
  const problemState=scope(f.id,id+':main',math,r.prompt,r.answer,r.unit,mainDiagram,f.reasoningKey,f.concept);
  const nodes=Object.entries(r.nodes).map(([nodeId,n],i,self)=>{
   const deps=i?[self[i-1][0]]:[];
   return {id:nodeId,prompt:n.question,answer:n.answer,unit:n.unit,prerequisiteIds:deps,inputIds:deps,outputId:nodeId,
    requiredSkillIds:[f.primary],rule:{kind:'family-quantity-relation',statement:n.question},relationRuleId:f.reasoningKey+':'+nodeId,
    acceptedExpressions:[n.answer],hints:[...n.hints],errorCheck:n.error,disclosure:'current-node-only',
    ...(n.choices?{choices:[...n.choices],inputType:'choice',kind:'decision'}:{inputType:'numeric',kind:'quantity'})};
  });
  const route={id:'geometry-conditions',name:f.title,requiredSkills:[f.primary],nodes},routes=[route];
  const authoredGraph={schemaVersion:1,graphRevision:4,familyId:f.id,configurationId:'default',goal:problemState.goal,coverageStatus:'authored',routes};
  const vd=figure(v.diagram,id+':variation','variation-givens');
  const vs=scope(f.id,id+':variation',duplicate(v.conditions),v.prompt,v.answer,v.unit,vd,f.reasoningKey,f.concept);
  const extension={kind:'condition-change',key:'condition-transfer',prompt:v.prompt,answer:v.answer,signature:JSON.stringify({main:signature,variation:'condition-transfer'}),
   math:vs.math,answerContract:vs.answerContract,solution:v.solution,hints:[...v.hints],diagram:vd,topicIds:['G02'],solutionFrames:[],problemState:vs};
  const options=[...r.options],methods=[{name:f.title,routeId:route.id,steps:[...r.solution]}],loads=loadFor(f,r);
  return {id,contentVersion:93,skillId:f.primary,phase:'挑战',mode:'competition',prompt:r.prompt,options,optionIds:options.map(x=>id+':'+x),answer:options.indexOf(r.answer),
   competition:{family:f.id,title:f.title,level:meta.level,levelReason:meta.levelReason,reasoningKey:f.reasoningKey,insight:f.concept,benchmarkKind:meta.benchmarkKind,benchmarks:[],
   topicIds:['G02'],recipe:{engine:3,familyId:f.id,seed,generatorRevision:3},math,signature,prompt:r.prompt,options,answer:r.answer,answerContract:problemState.answerContract,methods,extension,
   hints:hint,diagram:mainDiagram,hintDiagram:mainDiagram?{...mainDiagram,stage:{kind:'hint',text:hint[1]}}:null,problemState,routes,authoredGraph,reasoningCoverage:'authored',
   skillContractKey:f.id+'@2',sourceProvenance:{sourceId:'original',matchType:'original',configurationId:'default',authoredCollection:bank.collectionId,authoredItemId:r.authoredItemId,
   reference:bank.sourceCitations[Number(f.primary.slice(-1))-1],sourceStatus:'authored-original-not-exam'},
   quality:{schemaVersion:1,familyId:f.id,modelId:f.reasoningKey,configurationKey:f.reasoningKey,requiredTopics:['G02'],question:r.prompt,goal:problemState.goal,
   variationSpec:{change:'只按变式明确给出的条件或目标重新判断',decision:'辨认仍然适用的已学几何关系',transferStrength:'changed-goal-or-condition',newStrategyClaim:false},...loads},...loads}};
 }
 return {families,create};
})(window.__AMC8_ORIGINAL_G02_SUPPLY);
