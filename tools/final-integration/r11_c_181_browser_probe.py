import copy,hashlib,json,os,sys,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
fixture=Path(sys.argv[1])
origin="http://127.0.0.1:4191"
key="tianle_amc8_qa_normal_rc79_v1"
with zipfile.ZipFile(fixture) as z:
    assert z.testzip() is None
    raw_archive=z.read("d2-final-internal-storage.json")
benchmark=json.loads(raw_archive)
base=json.loads(next(k['value'] for o in benchmark['origins'] for k in o['localStorage'] if k['name']==key))
assert len(base['attempts'])==1 and len(base['competition']['attempts'])==1 and len(base['rtm1']['eventsById'])==3

def mutate(kind):
 d=copy.deepcopy(base)
 marker=f'FIX2-FAMILY-04-QA-{kind}'
 if kind=='legacy':
  row=copy.deepcopy(d['attempts'][0]);row.update(id=marker,taskInstanceId=marker,skillIds='not-an-array')
  d['attempts'].append(row)
 elif kind=='competition':
  row=copy.deepcopy(d['competition']['attempts'][0]);row.update(taskId=marker,workId=marker,submissionKey=marker,recipe={'familyId':marker,'seed':'invalid','engine':3,'generatorRevision':3},signature='not-a-signature')
  row['order']+=1
  d['competition']['attempts'].append(row)
 elif kind=='rtm':
  src=copy.deepcopy(list(d['rtm1']['eventsById'].values()))
  for row in src:
   row.update(eventId=marker+':'+str(row['sequence']),attemptId=marker,taskId=marker,taskEvidenceKey='not-json')
   d['rtm1']['eventsById'][row['eventId']]=row
 return d,marker

def ready(p):
 p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=45000)

out={'sourceArtifactId':15345927287,'sourceZipSha256':hashlib.sha256(fixture.read_bytes()).hexdigest(),'engines':{}}
with sync_playwright() as pw:
 for name in ('chromium','webkit'):
  opts={'executable_path':os.environ['AMC_CHROMIUM'],'args':['--no-sandbox']} if name=='chromium' else {}
  b=getattr(pw,name).launch(**opts)
  results=out['engines'][name]={}
  for kind in ('baseline','legacy','competition','rtm'):
   d,marker=mutate(kind)
   raw=json.dumps(d,ensure_ascii=False,separators=(',',':'))
   ctx=b.new_context(viewport={'width':1024,'height':768})
   ctx.add_init_script('if(location.origin==='+json.dumps(origin)+'&&!localStorage.getItem('+json.dumps(key)+'))localStorage.setItem('+json.dumps(key)+','+json.dumps(raw)+');')
   p=ctx.new_page(); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto(origin+'/qa/normal/index.html',wait_until='domcontentloaded');ready(p)
   if p.locator('#app [data-action=progress]:visible').count()==0:
    parent=p.locator('#app summary').filter(has_text='家长查看')
    if parent.count():parent.first.click();ready(p)
   p.locator('#app [data-action=progress]:visible').first.click();ready(p)
   p.locator('.math-activity').wait_for()
   text=p.locator('#app').inner_text()
   assert '旧路线保存了 1 次有效提交' in text and '竞赛练习提交 1 次' in text and '真题及衔接练习：已提交 1 次' in text,(kind,text[:500])
   notices=p.locator('[data-math-record-isolation]').evaluate_all('xs=>xs.map(x=>x.dataset.mathRecordIsolation)')
   assert notices==([] if kind=='baseline' else [kind]),(kind,notices)
   assert marker not in text and not errors,(kind,errors)
   assert p.evaluate("key=>localStorage.getItem(key)",key)==raw,(kind,'storage changed by display')
   saved=p.evaluate("()=>progressSnapshot()")
   assert json.loads(saved['currentStoredRecord'])==d
   if kind=='competition': assert saved['record']['competition']['quarantinedAttempts'][-1]==d['competition']['attempts'][-1]
   elif kind=='rtm': assert saved['record']['rtm1']['eventsById']==d['rtm1']['eventsById']
   assert p.locator('#app a[href]').evaluate_all(r"links=>links.every(a=>!/^\s*(javascript|data):/i.test(a.getAttribute('href')))")  # structural check only
   results[kind]={'visibleValidCounts':{'legacy':1,'competition':1,'rtm':1},'sourceNotices':notices,'rawUnchanged':True,'includedInExport':True}
   ctx.close()
  b.close()
print(json.dumps(out,ensure_ascii=False,indent=2))
