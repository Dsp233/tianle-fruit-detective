from pathlib import Path
from copy import deepcopy
from hashlib import sha256
import base64,gzip,json,re,subprocess,sys
sys.path.insert(0,'run/tools')
from g1_reading_packets import config,replace_config,unpack,pack
SHA=lambda b:sha256(b).hexdigest()
ROOT='2be0937bd807c5428dfaea2771b06169252485aa'
D=Path('fix2-focused-practice-candidate');O=D/'product';VM=D/'normal-decoded';O.mkdir(parents=True,exist_ok=True);VM.mkdir(exist_ok=True)
git=lambda *x:subprocess.check_output(['git','-C','run',*x])
old=lambda path:git('show',ROOT+':'+path)
bankfile=Path('fix2-target-binding-reviewed.json').read_bytes();bank=json.loads(bankfile)
assert bank['base']==ROOT and tuple(bank['records'])==('A03','R01')
book={topic:[{'examId':r['examId'],'routeId':r['routeId'],'items':[{k:v for k,v in item.items() if k not in ['answer','options','targetDirectSkills']} for item in r['items']]} for r in routes] for topic,routes in bank['records'].items()}
for topic,rows in book.items():
 assert len(rows)==3 and all(len(r['items'])==4 for r in rows)
 assert len({t['mathKey'] for r in rows for t in r['items']})==12
policy=Path('fix2_focused_topic_policy.js').read_text().replace('__REVIEWED_FOCUS_BOOK__',json.dumps(book,ensure_ascii=False,separators=(',',':')))
def rep(s,a,b):
    if s.count(a)!=1:raise ValueError(('anchor',str(a[:165]),s.count(a)))
    return s.replace(a,b,1)
def append_before(s,a,b):return rep(s,a,b+a)
def topic_patches(s):
    s=append_before(s,"let sourceExamCandidate='';",policy+'\n')
    s=rep(s," const state=saved.topicPractice,sourceIds=state.sourceIds", " const focus=topicPracticeTarget(),state=saved.topicPractice,sourceIds=state.sourceIds")
    s=rep(s," const connected=ExamMappingUI.enabled()&&ExamMappingUI.connectedAvailability()>0;",
            " const connected=focus?availability?.available===true:ExamMappingUI.enabled()&&ExamMappingUI.connectedAvailability()>0;")
    s=rep(s,"${connected?'当前选择可在练习中自动衔接通过题目形式审核的真题。':'当前范围有 '+pool.length+' 个可用结构配置。'}${!pool.length&&!connected?'暂无匹配。'+esc(availability?.message||SourceCatalog.explain(COMPETITION_REVIEWED,{...state,topicIds}).message)+'':''}",
          "${focus?esc(availability?.message||'专项只用已审核的 AMC8 衔接题。'):connected?'当前选择可在练习中自动衔接通过题目形式审核的真题。':'当前范围有 '+pool.length+' 个可用结构配置。'}${!focus&&!pool.length&&!connected?'暂无匹配。'+esc(availability?.message||SourceCatalog.explain(COMPETITION_REVIEWED,{...state,topicIds}).message):''}")
    s=rep(s," const source=old?.session;\n // Preserve the old navigation snapshot", " const practiceTarget=FocusedTopicPractice.preferred(old);if(practiceTarget)state.practiceTargetTopicId=practiceTarget;\n const source=old?.session;\n // Preserve the old navigation snapshot")
    s=rep(s," if(ExamMappingUI.beginConnected(settings,options))return;\n if(ExamMappingUI.childEntryEnabled()", " const focus=topicPracticeTarget();\n if(ExamMappingUI.beginConnected(settings,options))return;\n if(focus){feedback={ok:false,status:'awaiting_focused_supply',text:FocusedTopicPractice.availability(settings,focus,0).message};render();return}\n if(ExamMappingUI.childEntryEnabled()")
    s=rep(s,"function topicResume(){const s=topicSession();if(!s)return;if(ExamMappingUI.childEntryEnabled()", "function topicResume(){const s=topicSession();if(!s||topicPracticeTarget())return;if(ExamMappingUI.childEntryEnabled()")
    s=rep(s," if(availability.available||!saved.topicPractice.selectedTopicIds.length)return '';",
            " const focus=topicPracticeTarget();if(availability.available||!focus&&!saved.topicPractice.selectedTopicIds.length)return '';")
    s=rep(s,"missing=(availability.missingSkillIds||[]).slice(0,8),original=!p.examIds.length", "missing=(availability.missingSkillIds||[]).slice(0,8),original=!focus&&!p.examIds.length")
    a=""" const selected=topicIds(saved.topicPractice.selectedTopicIds),session=topicSession(),unfinished=session&&(!ExamMappingUI.childEntryEnabled()||!topicLegacyExamSession(session))&&(topicFrontier()<session.items.length||session.items.length<session.total&&!session.exhausted);
 const availability=SourceCatalog.explain(COMPETITION_REVIEWED,{...saved.topicPractice,topicIds:selected});
 const connected=ExamMappingUI.connectedStatus(),resumeConnected=connected?.status==='active',connectedCount=selected.length?ExamMappingUI.connectedAvailability():0;
 if(connectedCount){"""
    b=""" const focus=topicPracticeTarget(),selected=topicIds(saved.topicPractice.selectedTopicIds),session=topicSession(),unfinished=!focus&&session&&(!ExamMappingUI.childEntryEnabled()||!topicLegacyExamSession(session))&&(topicFrontier()<session.items.length||session.items.length<session.total&&!session.exhausted);
 const known=SourceCatalog.profile({...saved.topicPractice,topicIds:selected}),connected=ExamMappingUI.connectedStatus(),
  retainedConnected=connected?.status==='active',resumeConnected=retainedConnected&&topicPracticeTargetMatches(connected),connectedCount=selected.length?ExamMappingUI.connectedAvailability(known):0;
 const availability=focus?FocusedTopicPractice.availability(known,focus,connectedCount):SourceCatalog.explain(COMPETITION_REVIEWED,{...saved.topicPractice,topicIds:selected});
 if(!focus&&connectedCount){"""
    s=rep(s,a,b)
    s=rep(s," else if(ExamMappingUI.childEntryEnabled()&&!SourceCatalog.eligible(COMPETITION_REVIEWED,{...saved.topicPractice,topicIds:selected})"," else if(!focus&&ExamMappingUI.childEntryEnabled()&&!SourceCatalog.eligible(COMPETITION_REVIEWED,{...saved.topicPractice,topicIds:selected})")
    s=rep(s,"<p>选好学过的知识，就可以开始挑战。想换知识范围，请家长确认。</p>", "<p>先确认确实学过的知识。也可以另外选择本组只练的目标。</p>")
    s=rep(s,"</div><p class=\"topic-availability\" data-pool-status=", "</div>${focus?'<p data-active-practice-target=\"'+focus+'\"><b>本次只练：</b>'+esc(topicNames([focus]))+'</p>':''}<p class=\"topic-availability\" data-pool-status=")
    s=rep(s,"${sourceSelectionPanel(selected,availability)}</fieldset>", "${ExamMappingUI.childEntryEnabled()?topicFocusControls(focus):''}${sourceSelectionPanel(selected,availability)}</fieldset>")
    s=rep(s,"${selected.length?'出题范围：'+selected.length+' 个主题 · 每组最多 10 题':'选择主题后开始'}", "${focus?'专项：'+esc(topicNames([focus]))+' · 每组最多 10 题':selected.length?'出题范围：'+selected.length+' 个主题 · 每组最多 10 题':'选择主题后开始'}")
    s=rep(s,"${topicSelectionGuidance(availability)}${resumeConnected?", "${topicSelectionGuidance(availability)}${retainedConnected&&!resumeConnected?'<p class=\"tiny-note\">原组和作答仍保留。切回原组的练习目标可继续，或按当前目标另开一组。</p>':''}${resumeConnected?")
    s=rep(s,"if(['topicSelect','topicClear'].includes(action)&&!parentMathEdit)", "if(['topicSelect','topicClear','topicPracticeTarget'].includes(action)&&!parentMathEdit)")
    s=append_before(s," if(action==='topicStart'){if(view==='home'||view==='topicSummary')topicStart();return true}", """ if(action==='topicPracticeTarget'){
  if(view!=='home'||!ExamMappingUI.childEntryEnabled())return true;
  const next=FocusedTopicPractice.target(data.code);if(!next&&data.code!=='all')return true;
  if(!canPersist||progressStore.getStatus()!=='ready'){feedback={ok:false,text:'当前记录暂不能写入，练习目标没有更改。'};render();return true}
  const p=saved.topicPractice,previous=p.practiceTargetTopicId;
  if(next)p.practiceTargetTopicId=next;else delete p.practiceTargetTopicId;
  feedback=null;const result=persist();if(!result?.ok&&!result?.pending){if(previous)p.practiceTargetTopicId=previous;else delete p.practiceTargetTopicId;feedback={ok:false,text:'练习目标未能保存，请按保存状态提示重试。'}}
  render();return true
 }
""")
    return s

def connected_patches(s):
    s=rep(s,"   connectedGroupId:a.connectedGroupId||null,connectedStage:a.connectedStage||null,readinessSnapshot:a.readinessSnapshot||null,",
      "   connectedGroupId:a.connectedGroupId||null,connectedStage:a.connectedStage||null,readinessSnapshot:a.readinessSnapshot||null,\n   ...(a.practiceTargetTopicId?{practiceTargetTopicId:a.practiceTargetTopicId}:{}),")
    s=rep(s,"  const known=profile(),p=ExamMapping.getProblem(a.examId||a.originProblemGroupId);\n  if(!p||childEntryEnabled()", """  const known=profile(),p=ExamMapping.getProblem(a.examId||a.originProblemGroupId);
  if(a===active()){
   const group=readState()?.sessions.connected;
   const focus=FocusedTopicPractice.preferred(a),declaredFocus=topicPracticeTarget();
   if(focus||declaredFocus||a.connectedGroupId===group?.groupId&&group?.practiceTargetTopicId!==undefined){
    if(!focus||!a.connectedGroupId||group?.groupId!==a.connectedGroupId||focus!==FocusedTopicPractice.preferred(group)||!topicPracticeTargetMatches(group)||
      !FocusedTopicPractice.itemAllowed(focus,a.connectedTarget,a,a.connectedStage,known))return false;
   }
  }
  if(!p||childEntryEnabled()""")
    s=rep(s,"  stop();const old=active();if(options.connectedGroup?.attemptIds.length>=10)", """  stop();const old=active(),group=options.connectedGroup;
  const focus=FocusedTopicPractice.preferred(group);
  if(focus||topicPracticeTarget()||group?.practiceTargetTopicId!==undefined){
   if(!group||!focus||!topicPracticeTargetMatches(group)||!FocusedTopicPractice.itemAllowed(focus,group.target,options.candidate,options.connectedStage,profile())){
    message='此题没有通过当前专项及已掌握范围检查，原记录已保留。';open('examMapping');return
   }
  }
  if(options.connectedGroup?.attemptIds.length>=10)""")
    s=rep(s,"   connectedTarget:options.connectedGroup?.target?{examId:options.connectedGroup.target.examId,routeId:options.connectedGroup.target.routeId}:null,relatedPracticeOf,",
      "   connectedTarget:options.connectedGroup?.target?{examId:options.connectedGroup.target.examId,routeId:options.connectedGroup.target.routeId}:null,relatedPracticeOf,\n   ...(focus?{practiceTargetTopicId:focus}:{}),")
    s=rep(s,"||!g.profileSnapshot)return null;", "||!g.profileSnapshot||g.practiceTargetTopicId!==undefined&&!FocusedTopicPractice.preferred(g))return null;")
    s=rep(s," function connectedPlans(p=profile()){return ConnectedLearning.focusPlans(supplyPlans(p),p)}", """ function connectedPlans(p=profile(),focus=topicPracticeTarget()){
  if(focus&&(!p.topicIds.includes(focus)||!p.sourceIds.includes('AMC8')))return [];
  const qualified=supplyPlans(p);
  return focus?FocusedTopicPractice.matchingPlans(qualified,p,focus):ConnectedLearning.focusPlans(qualified,p)
 }""")
    s=rep(s,"  const group=JSON.parse(JSON.stringify(savedGroup));\n  if(!ExamMapping.compatibleBuild(group.mappingBuildId))", """  const group=JSON.parse(JSON.stringify(savedGroup)),focus=FocusedTopicPractice.preferred(group);
  if(!topicPracticeTargetMatches(group)||group.practiceTargetTopicId!==undefined&&!focus){
   message='保留组的专项与当前目标不同；原作答和草稿仍保留。';open('examMapping');return
  }
  if(!ExamMapping.compatibleBuild(group.mappingBuildId))""")
    s=rep(s,"  const p=profile(),plans=preparedPlans||connectedPlans(p),step=ConnectedLearning.nextFromPlans(group.periodic?.newOnly?PeriodicPractice.unseenPlans(plans,history()):plans,group);\n  if(!step.candidate){",
      "  const p=profile(),plans=preparedPlans||connectedPlans(p,focus),step=ConnectedLearning.nextFromPlans(group.periodic?.newOnly?PeriodicPractice.unseenPlans(plans,history()):plans,group);\n  if(!step.candidate||focus&&!FocusedTopicPractice.itemAllowed(focus,step.target,step.candidate,step.stage,p)){")
    s=rep(s,"  if(!childEntryEnabled())return false;const basePlans=connectedPlans(p),plans=options.periodic?.newOnly?PeriodicPractice.unseenPlans(basePlans,history()):basePlans;if(!plans.length)return false;",
      "  if(!childEntryEnabled())return false;const focus=topicPracticeTarget(),basePlans=connectedPlans(p,focus),plans=options.periodic?.newOnly?PeriodicPractice.unseenPlans(basePlans,history()):basePlans;if(!plans.length)return false;")
    s=rep(s,"  const group=ConnectedLearning.freshGroup(p,readState()?.sessions.nextSeed||1);group.supplyFocusTopics=",
      "  const group=ConnectedLearning.freshGroup(p,readState()?.sessions.nextSeed||1);if(focus)group.practiceTargetTopicId=focus;group.supplyFocusTopics=")
    s=rep(s,"group.supplyFocusTopics=[...new Set(plans.flatMap(plan=>plan.focusTopics||[]).filter(id=>p.topicIds.includes(id)))];", "group.supplyFocusTopics=focus?[focus]:[...new Set(plans.flatMap(plan=>plan.focusTopics||[]).filter(id=>p.topicIds.includes(id)))];")
    s=rep(s,"g.coveredFocusTopics=[...new Set([...(g.coveredFocusTopics||[]),...ConnectedLearning.routeTopics(g.target?.routeId)])];", "g.coveredFocusTopics=g.practiceTargetTopicId?[g.practiceTargetTopicId]:[...new Set([...(g.coveredFocusTopics||[]),...ConnectedLearning.routeTopics(g.target?.routeId)])];")
    s=rep(s,"'为 '+esc(ConnectedLearning.routeTopics(a.connectedTarget?.routeId).filter(id=>group.profileSnapshot.topicIds.includes(id)).map(id=>SKILL_DATA.units.find(unit=>unit.id===id)?.title||id).join('、')||'当前目标')", "'为 '+esc(a.practiceTargetTopicId?topicNames([a.practiceTargetTopicId]):ConnectedLearning.routeTopics(a.connectedTarget?.routeId).filter(id=>group.profileSnapshot.topicIds.includes(id)).map(id=>SKILL_DATA.units.find(unit=>unit.id===id)?.title||id).join('、')||'当前目标')")
    s=rep(s,"  const group=connectedStatus();if(!group||group.status!=='active')return;\n  const a=active();",
      "  const group=connectedStatus();if(!group||group.status!=='active')return;\n  if(!topicPracticeTargetMatches(group)){message='原组作答已保留；切回原练习目标才能继续。';open('examMapping');return}\n  const a=active();")
    s=rep(s,"  if(!a||!group||a.diagnosticOf||a.feedback?.outcome!=='VERIFIED'||group.attemptIds.length>=group.total)return null;\n  const plans=connectedPlans(profile()),step=",
      "  if(!a||!group||a.diagnosticOf||a.feedback?.outcome!=='VERIFIED'||group.attemptIds.length>=group.total||!topicPracticeTargetMatches(group))return null;\n  const plans=connectedPlans(profile(),FocusedTopicPractice.preferred(group)),step=")
    s=rep(s,"  const a=active(),group=connectedStatus();if(!a?.connectedGroupId||a.connectedGroupId!==group?.groupId)return false;",
      """  const a=active(),group=connectedStatus();
  if(FocusedTopicPractice.preferred(a)||topicPracticeTarget()){
   if(!group||a?.connectedGroupId!==group.groupId||!topicPracticeTargetMatches(group)||!requireCurrentScope())return true
  }
  if(!a?.connectedGroupId||a.connectedGroupId!==group?.groupId)return false;""")
    s=rep(s,"  const group=connectedStatus();if(!group||group.status==='active')return;\n  const descriptor=group.deferredTargets", """  const group=connectedStatus();if(!group||group.status==='active')return;
  if(!topicPracticeTargetMatches(group)){message='原保留任务未改变；切回原练习目标才能继续。';render();return}
  const focus=FocusedTopicPractice.preferred(group),descriptor=group.deferredTargets""")
    s=rep(s,"  const p=profile(),checked=ConnectedLearning.deferredPlan(descriptor,originals(p),candidates('training',p),p,history(),readState());",
      "  const p=profile(),checked=ConnectedLearning.deferredPlan(descriptor,originals(p),candidates('training',p),p,history(),readState(),focus?connectedPlans(p,focus):null);")
    s=rep(s,"  const next=ConnectedLearning.freshGroup(p,readState().sessions.nextSeed||1);\n  next.target=JSON.parse", "  const next=ConnectedLearning.freshGroup(p,readState().sessions.nextSeed||1);if(focus)next.practiceTargetTopicId=focus;\n  next.target=JSON.parse")
    s=rep(s,"  const wanted=(g.profileSnapshot.topicIds||[]).filter(id=>!['A01','A02'].includes(id)),attempted=", "  const focus=FocusedTopicPractice.preferred(g),wanted=focus?[focus]:(g.profileSnapshot.topicIds||[]).filter(id=>!['A01','A02'].includes(id)),attempted=")
    s=rep(s,"  const plans=retained.length?ChildReviewStatus.withReviewSnapshot(()=>ConnectedLearning.plans(source,training,p,past,s)):[];\n  const checked=retained.map",
      "  const prepared=retained.length?ChildReviewStatus.withReviewSnapshot(()=>ConnectedLearning.plans(source,training,p,past,s)):[],plans=!topicPracticeTargetMatches(g)?[]:focus?FocusedTopicPractice.matchingPlans(prepared,p,focus):prepared;\n  const checked=retained.map")
    s=rep(s,"<p>完成 ${completed} 道；另有", "${focus?'<p data-connected-practice-target=\"'+focus+'\"><b>专项：</b>'+esc(topicNames([focus]))+' · 本组只安排这一主题。</p>':''}<p>完成 ${completed} 道；另有")
    s=rep(s,"${g.status==='exhausted'?'<p>当前范围暂时没有更多通过题目形式检查的新题，可以回到首页继续其他练习。</p>':''}",
      "${g.status==='exhausted'?(focus?'<p data-focused-exhausted>当前没有更多符合本专项、已学范围及来源的合格新题；不会用其他主题或已答对的题凑数。</p>':'<p>当前范围暂时没有更多通过题目形式检查的新题，可以回到首页继续其他练习。</p>'):''}")
    s=rep(s,"  if(!a||a.diagnosticOf||a.finished||a.feedback?.outcome!=='INCORRECT')return null;", "  if(!a||a.diagnosticOf||a.finished||FocusedTopicPractice.preferred(a)||a.feedback?.outcome!=='INCORRECT')return null;")
    s=rep(s,'data-rtm-task="${esc(a.id)}">','data-rtm-task="${esc(a.id)}"${a.practiceTargetTopicId?\' data-practice-target="\'+esc(a.practiceTargetTopicId)+\'"\':\'\'}>')
    s=rep(s,"   ${connectedSupportAdvice(a.connectedGroupId?group:null)}${a.relatedPracticeOf?",
       "   ${a.practiceTargetTopicId?'<p class=\"tiny-note\" data-current-practice-target><b>本组只练：</b>'+esc(topicNames([a.practiceTargetTopicId]))+'</p>':''}${connectedSupportAdvice(a.connectedGroupId?group:null)}${a.relatedPracticeOf?")
    s=rep(s," function input(value){\n  if(pendingWrite", " function input(value){\n  if(topicPracticeTarget()&&!currentScopeAllowed())return;\n  if(pendingWrite")
    s=rep(s,"  if(hint&&!requireCurrentScope())return;","  if((hint||topicPracticeTarget())&&!requireCurrentScope())return;")
    s=rep(s," function resumeMonthly(attemptId){\n", " function resumeMonthly(attemptId){\n  if(topicPracticeTarget())return false; // Resume legacy reviews with the same old record after opting out of one-target practice.\n")
    s=rep(s," function returnFromDiagnostic(){\n", " function returnFromDiagnostic(){\n  if(topicPracticeTarget())return;\n")
    s=rep(s,"  if(action==='rtmNext'){if(active()?.monthlyReturn", "  if(action==='rtmNext'&&(topicPracticeTarget()||FocusedTopicPractice.preferred(active()))&&!requireCurrentScope())return true;\n  if(action==='rtmNext'){if(active()?.monthlyReturn")
    s=rep(s,"  if(action==='rtmStart')start(['training','practice','exam_holdout'].includes(data.mode)?data.mode:'practice');",
      "  if((action==='rtmStart'||action==='rtmPathway')&&topicPracticeTarget()){message='专项启用时，请从首页开始或继续指定目标。';open('home');return true}\n  if(action==='rtmStart')start(['training','practice','exam_holdout'].includes(data.mode)?data.mode:'practice');")
    return s

files={}
def out_file(p,b):
    target=O/p;target.parent.mkdir(exist_ok=True,parents=True);target.write_bytes(b);files[p]=SHA(b)
def exact_packet(q,read,i=None):
    try:return unpack(q,read)
    except ValueError:
        assert i==11 and q['id']=='868b419c61d174b06664a7165774ecb8bffa44e26e81500f9315f468d15a565d'
        parts=[read(p) for p in q['parts']]
        assert all(SHA(b)==Path(p).stem for p,b in zip(q['parts'],parts))
        b=gzip.decompress(b''.join(base64.b64decode(json.loads(part)['gz']) for part in parts))
        assert SHA(b)=='b8a535d3b0f6c3e352a0dff2e4c6af51dc88ae138bc7516cefa7fc25f0bd60ab' and b'const ExamMappingUI=' in b
        return b
entries=['index.html','amc8/index.html','source/index.html']
diff={}
for e in entries:
    raw=old(e);c=config(raw.decode());prior=deepcopy(c)
    payloads={i:exact_packet(c['math']['scripts'][i],old,i) for i in [10,11]}
    assert SHA(payloads[10]).startswith('70f0bc87')
    replacements={10:topic_patches(payloads[10].decode()).encode(),11:connected_patches(payloads[11].decode()).encode()}
    for i,b in replacements.items():
        c['math']['scripts'][i]=pack(b,'final-integration',out_file,kind='js')
    built=replace_config(raw.decode(),c).encode()
    check=config(built.decode())
    assert c==check
    for i in replacements:check['math']['scripts'][i]=prior['math']['scripts'][i]
    assert check==prior and replace_config(built.decode(),check)==raw.decode()
    out_file(e,built)
    diff[e]={'beforeSHA256':SHA(raw),'afterSHA256':SHA(built),'changedOnlyMathJSIndexes':[10,11],
      'exactBeforeModules':{i:SHA(b) for i,b in payloads.items()},
      'exactAfterModules':{i:SHA(b) for i,b in replacements.items()}}
    if e=='index.html':
        read=lambda p:(O/p).read_bytes() if (O/p).exists() else old(p)
        roles={}
        for g in ('data','scripts','optionalData'):
            for i,row in enumerate(c['math'][g]):
                b=exact_packet(row,read,i if g=='scripts' else None)
                name=f"{g}-{i}."+('js' if row['kind']=='js' else 'json')
                (VM/name).write_bytes(b)
                roles[name]={'key':row.get('key'),'id':SHA(b),'bytes':len(b),'wirePackets':row['parts']}
        settings=re.findall(r'window\.__AMC8_RELEASE=(\{[^\n]+?\});',built.decode());assert len(settings)==1
        (VM/'exact-wire-source.json').write_text(json.dumps({'formal':ROOT,'entrySHA256':SHA(built),'entrySurface':e,
          'entryDeclaredStoreKey':c['store'],'declaredReleaseSettings':json.loads(settings[0]),'roles':roles,
          'scope':'local exact mixed mastery / chosen focused target candidate'},ensure_ascii=False,indent=2)+'\n')
m={'scope':'Explicit single A03/R01 practice target; legacy/no target unchanged; unchanged actual source and teaching requirements.',
   'base':ROOT,'tree':git('show','-s','--format=%T',ROOT).decode().strip(),'files':files,'entries':diff,
   'separateDeclaredKnowledge':True,'newContentAdded':0,'exactReviewedFocusOracleSHA256':SHA(bankfile),
   'qaUnchanged':{p:SHA(old(p)) for p in ('qa/index.html','qa/normal/index.html')},
   'mathDataUnchangedAllEntries':True,'preserveGeometryAlreadyProved':True}
(D/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'base':ROOT,'files':len(files),'normalSHA256':files['index.html'],
 'manifestSHA256':SHA((D/'manifest.json').read_bytes()),'qaUnchanged':m['qaUnchanged'],'onlyRoles':[10,11]}))
