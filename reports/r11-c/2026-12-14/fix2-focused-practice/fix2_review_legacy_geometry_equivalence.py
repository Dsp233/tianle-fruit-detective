"""Read-only proof that the no-target original G02 route/data remain valid; no learner rerun."""
from pathlib import Path
from hashlib import sha256
import json
B=Path('g02-single-topic-candidate/normal-decoded')
C=Path('fix2-focused-practice-candidate/normal-decoded')
S=lambda p:sha256(p.read_bytes()).hexdigest()
old=json.loads((B/'exact-wire-source.json').read_bytes())
new=json.loads((C/'exact-wire-source.json').read_bytes())
assert old['entrySHA256']=='08ef662ca57836305d48c3c8d7087d9cfbad79d5a4aeb2428b61e8953bf7eb6c'
assert new['entrySHA256']=='9c84498c0149329d2f48fa1291ec309be0439fd0420131dcf963c4a087d2a18e'
assert old['declaredReleaseSettings']==new['declaredReleaseSettings'] and old['entryDeclaredStoreKey']==new['entryDeclaredStoreKey']
assert set(old['roles'])==set(new['roles'])
changes=[r for r in old['roles'] if old['roles'][r]['id']!=new['roles'][r]['id']]
assert set(changes)=={'scripts-10.js','scripts-11.js'}
proof={}
f=(B/'scripts-10.js').read_text();g=(C/'scripts-10.js').read_text()
for name in ['topicDescriptor','topicSessionSettings','topicCurrentEligibility','topicOpenCurrent','topicFinish','topicPickNext','topicAdvance','topicSummaryPage','competitionSubmit']:
 a='function '+name+'('
 if name=='competitionSubmit' and a not in f:continue
 def section(s):
  p=s.index(a);q=s.find('\nfunction ',p+len(a))
  return s[p:q if q!=-1 else len(s)].strip()
 x=section(f);y=section(g);assert x==y,name
 proof[name]=sha256(x.encode()).hexdigest()
sourceG02=next(i for i,v in old['roles'].items() if v.get('key')=='__AMC8_ORIGINAL_G02_SUPPLY')
assert S(B/sourceG02)==S(C/sourceG02)==old['roles'][sourceG02]['id']
print(json.dumps({'status':'same original G02 authored bank, ability guards and pick/advance/grade kernels in no-target mode',
 'previousG02Official':'2be0937bd807c5428dfaea2771b06169252485aa',
 'previousOriginalEnrollment':'8fc9e8d1857d3a25a2d32234296884572fcfaacf',
 'changedRoles':changes,'actualSameKernels':proof,'sameG02OfficialDataSHA256':S(B/sourceG02),
 'otherRolesByteIdentical':len(old['roles'])-len(changes),'noLearnerRerun':True},ensure_ascii=False,indent=2))
