"""Target only unresolved D2 assertions; isolated browser archives, no repeat answers."""
from pathlib import Path
exec(Path('tools/r11-product/d-r11-d2-residual-20261130.py').read_text().split('\ntry:\n with sync_playwright() as pw:')[0])
import collections
def shot_controls():
 return p.evaluate("""()=>[...document.querySelectorAll('#app [data-action],#app a[download],#app [aria-label],#app svg title,#app svg desc')].filter(e=>e.getClientRects().length||e.tagName==='title'||e.tagName==='desc').map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText||e.textContent,aria:e.getAttribute('aria-label'),disabled:e.disabled}))""")
def routeqa():
 p.goto(PUB+'qa/?familyId=outsideAngle&configuration=outsideAngle&seed=1&generatorRevision=3',wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 return p.evaluate('()=>AMC8_QA.current()')
def reading_access():
 reading_home(p);z={'entry':cap('entry')};prior={e.get('day') for e in events(RKEY).values() if e.get('type')=='attempt'}
 rdclick('rdPlan');z['plan']=cap('plan')
 ds=loc(p,'rdStart').all();choices=[(int(v.get_attribute('data-day') or 0),v) for v in ds if v.is_enabled() and v.get_attribute('data-day')]
 z['visibleDays']=[d for d,v in choices];z['prior']=list(prior)
 hit=next(((d,v) for d,v in choices if d>0 and d not in prior),None)
 if hit is None:return dict(z,status='NOT_PROVEN_NO_UNATTEMPTED_DAY')
 d,q=hit;q.click();rdready(p);z['newDay']=d;z['before']=cap('new-day')
 if loc(p,'rdChar').count():
  chars=[q for q in loc(p,'rdChar').all() if rdclean(q) in ('长','重','行','还','数','只')]
  if chars:
   v=chars[0];z['char']=v.evaluate('e=>e.outerHTML');v.click();rdready(p);z['context']=cap('character')
 for a in ('rdSpeakSentence','rdSpeakAll','rdVoiceStop','rdPanelNext'):
  if loc(p,a).count() and loc(p,a).first.is_enabled():rdclick(a);z[a]=cap(a)
 assert not any(e.get('type')=='attempt' for k,e in events(RKEY).items() if k not in rb)
 return z
def sketch_download():
 z={'qa':routeqa(),'before':work()};assert z['before']['id']=='COMP-BA0EDF2F'
 s=z['before']['scopes']['main']['sketch'];assert len(s['nodes'])==2 and len(s['edges'])>=1
 z['controls']=shot_controls()
 if not any('sketch' in (a.get('action') or '').lower() and 'download' in (a.get('action') or '').lower() for a in z['controls']):
  if loc(p,'learnerSketchOpen').count() and not s['open']:click('learnerSketchOpen')
 z['opened']=shot_controls()
 actions=[a['action'] for a in z['opened'] if a.get('action') and not a.get('disabled') and ('下载' in (a.get('text') or '') or '导出' in (a.get('text') or '') or any(w in a['action'].lower() for w in ('download','export')))]
 z['actions']=actions
 for a in actions:
  if 'sketch' not in a.lower():continue
  files=[]
  for i in range(2):
   with p.expect_download(timeout=15000) as di:loc(p,a).first.click()
   d=di.value;f=OUT/('sketch-'+str(i)+'-'+d.suggested_filename);d.save_as(f);files.append({'name':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size})
   if i==0:p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
  z['downloads']=files
  break
 z['after']=work();z['nodesExact']=z['after']['scopes']['main']['sketch']['nodes']==s['nodes'];z['edgesExact']=z['after']['scopes']['main']['sketch']['edges']==s['edges'];z['attemptsExact']=z['before']['attempts']==z['after']['attempts'];assert z['nodesExact'] and z['edgesExact'] and z['attemptsExact']
 return z
def gate():
 z={'qa':qa(),'pre':work(),'initial':cap('before-hint'),'accessible':shot_controls()}
 z['hiddenHintControlCount']=p.locator('#app [data-action=competitionReadHint]').count()
 if loc(p,'competitionRead').count():click('competitionRead');z['read']=cap('question-read')
 z['speechRequests']=p.evaluate('()=>window.__d2speech||[]')
 z['afterQuestion']=work();assert z['pre']['scopes']['main']['help']==z['afterQuestion']['scopes']['main']['help'] and z['pre']['attempts']==z['afterQuestion']['attempts']
 click('competitionHint');z['open']=cap('opened')
 if loc(p,'competitionReadHint').count():click('competitionReadHint');z['hintSpeech']=cap('hint-read')
 if loc(p,'competitionCloseHints').count():click('competitionCloseHints')
 z['closed']=cap('closed');z['closedHintControlCount']=p.locator('#app [data-action=competitionReadHint]').count()
 z['speechRequestsAfter']=p.evaluate('()=>window.__d2speech||[]')
 z['post']=work()
 p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z['reload']=work();z['helpExact']=z['post']['scopes']['main']['help']==z['reload']['scopes']['main']['help'];z['attemptsExact']=z['pre']['attempts']==z['reload']['attempts'];return z
def viewport():
 z={'qa':qa(),'before':work(),'rows':[]}
 for width,height in [(320,568),(390,844),(768,1024),(820,1180),(1180,820)]:
  p.set_viewport_size({'width':width,'height':height});p.evaluate('window.scrollTo(0,0)')
  a=p.evaluate("""()=>({scrollWidth:document.documentElement.scrollWidth,width:innerWidth,controls:[...document.querySelectorAll('#app button')].filter(e=>e.getClientRects().length).map(e=>{let b=e.getBoundingClientRect(),s=getComputedStyle(e);return {action:e.dataset.action,label:e.getAttribute('aria-label')||e.innerText,x:b.x,w:b.width,h:b.height,color:s.color,background:s.backgroundColor,font:s.fontSize}})})""")
  a['focus']=[]
  for i in range(12):
   p.keyboard.press('Tab');a['focus'].append(p.evaluate("""()=>({action:document.activeElement?.dataset.action,label:document.activeElement?.getAttribute('aria-label'),tag:document.activeElement?.tagName})"""))
  a['shot']=snap(p,'width-'+str(width));z['rows'].append(a)
 z['after']=work();assert z['before']['attempts']==z['after']['attempts'];return z
def parent():
 z=parent_queue();z['sourceEvents']=list(events(KEY).values());z['readingEvents']=list(events(RKEY).values());return z
def reading_layout():
 z={'weeks':[]};prior={e.get('day') for e in rb.values() if e.get('type')=='attempt'}
 for week in range(1,13):
  reading_home(p);rdclick('rdPlan')
  choices=[(int(q.get_attribute('data-day') or 0),q) for q in loc(p,'rdStart').all() if q.is_enabled() and q.get_attribute('data-day')]
  hit=next(((d,q) for d,q in choices if 7*(week-1)<d<=7*week and d not in prior),None)
  if hit is None:z['weeks'].append({'week':week,'status':'no-unattempted-visible-day'});continue
  d,q=hit;q.click();rdready(p);a={'week':week,'day':d,'widths':[]}
  for w,h in [(390,844),(820,1180),(1180,820)]:
   p.set_viewport_size({'width':w,'height':h})
   a['widths'].append(p.evaluate("""()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,chars:[...document.querySelectorAll('#app [data-action=rdChar]')].filter(e=>e.getClientRects().length).map(e=>({text:e.innerText,html:e.outerHTML,rect:e.getBoundingClientRect().toJSON(),size:getComputedStyle(e).fontSize}))})"""))
  if loc(p,'rdPinyin').count():
   rdclick('rdPinyin');a['toggleOff']=cap('week-'+str(week)+'-toggle-off');rdclick('rdPinyin')
  a['visible']=cap('week-'+str(week));z['weeks'].append(a)
  p.set_viewport_size({'width':1024,'height':768})
 assert not any(e.get('type')=='attempt' for k,e in events(RKEY).items() if k not in rb)
 return z
def stored_inventory():
 return p.evaluate("""()=>Object.fromEntries(Array.from({length:localStorage.length},(_,i)=>localStorage.key(i)).map(k=>[k,localStorage.getItem(k)]))""")
def export_exact_sketch():
 # Use saved RC79 QA archive, not older RC73 maintenance registry.
 z={'qa':routeqa(),'before':work()};assert z['before']['id']=='COMP-BA0EDF2F'
 sketch=z['before']['scopes']['main']['sketch'];assert len(sketch['nodes'])==2 and len(sketch['edges'])==1
 old=stored_inventory();key='tianle_amc8_qa_rc79_v1';assert key in old
 z['maintenance']=[]
 for directory in ('rc79','rc73'):
  q=PUB+'muse/'+directory+'/maintenance.html';resp=p.goto(q,wait_until='domcontentloaded')
  row={'url':q,'http':resp.status,'text':p.locator('body').inner_text()[:3000]}
  if resp.ok and p.locator('#sources').count():
   row['registered']=p.locator('#sources input').evaluate_all("xs=>xs.map(e=>({key:e.value,disabled:e.disabled}))")
   if p.locator('#sources input[value="'+key+'"]:enabled').count():
    btn=p.locator('#sources section').filter(has=p.locator('input[value="'+key+'"]')).get_by_role('button')
    downloads=[]
    for i in range(2):
     with p.expect_download(timeout=15000) as di:btn.click()
     file=OUT/('sketch-export-'+str(i)+'.json');di.value.save_as(file)
     j=json.loads(file.read_text());e=next(e for e in j['entries'] if e['namespace']==key)
     assert e['raw']==old[key] and e['sha256']==hashlib.sha256(old[key].encode()).hexdigest() and e['bytes']==len(old[key].encode())
     assert stored_inventory()==old
     downloads.append({'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'rawSha256':e['sha256'],'rawExact':True})
     if i==0:p.reload(wait_until='domcontentloaded')
    row['downloads']=downloads
  z['maintenance'].append(row)
 # Current app's explicit full record/draft export, no stale namespace substitution.
 routeqa();assert work()['scopes']['main']['sketch']==sketch
 p.locator('[data-action=home]:visible').first.click();ready(p)
 q=p.locator('#app summary').filter(has_text='家长查看').first
 if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 if loc(p,'progress').count():click('progress')
 z['appExportControls']=controls(p)
 if loc(p,'progressExport').count():
  exports=[]
  for i in range(2):
   with p.expect_download(timeout=15000) as di:loc(p,'progressExport').first.click()
   file=OUT/('app-export-'+str(i)+'.json');di.value.save_as(file)
   payload=json.loads(file.read_text());exports.append({'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'hasSketchNodes':'student-1' in file.read_text() and 'student-2' in file.read_text(),'keys':list(payload)})
   if i==0:
    p.reload(wait_until='domcontentloaded');ready(p)
    if not loc(p,'progressExport').count():
     q=p.locator('#app summary').filter(has_text='家长查看').first
     if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
     if loc(p,'progress').count():click('progress')
  z['appExports']=exports
 routeqa();z['after']=work();z['sketchExact']=z['after']['scopes']['main']['sketch']==sketch;z['attemptsExact']=z['after']['attempts']==z['before']['attempts'];assert z['sketchExact'] and z['attemptsExact']
 return z
def pinyin_target():
 z={'rows':[]};prior={e.get('day') for e in rb.values() if e.get('type')=='attempt'}
 for day in [2,15,64,68,84]:
  reading_home(p);rdclick('rdPlan')
  q=p.locator('#app [data-action=rdStart][data-day="'+str(day)+'"]:visible')
  if not q.count() or not q.first.is_enabled() or day in prior:
   z['rows'].append({'day':day,'status':'NOT_RUN_PRIOR_OR_UNAVAILABLE'});continue
  q.first.click();rdready(p)
  if loc(p,'rdPanelAll').count():rdclick('rdPanelAll')
  if loc(p,'rdPinyin').count():
   control=loc(p,'rdPinyin').first
   if not p.locator('#app .rd-pinyin:visible').count() or not any(s.strip() for s in p.locator('#app .rd-pinyin:visible').all_inner_texts()):rdclick('rdPinyin')
  a={'day':day,'views':[]}
  for w,h in [(390,844),(1180,820)]:
   p.set_viewport_size({'width':w,'height':h})
   v=p.evaluate("""()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,characters:[...document.querySelectorAll('#app [data-action=rdChar]')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,rect:e.getBoundingClientRect().toJSON(),pinyin:e.querySelector('.rd-pinyin')?.textContent,pinyinRect:e.querySelector('.rd-pinyin')?.getBoundingClientRect().toJSON()})),images:[...document.querySelectorAll('#app img')].filter(e=>e.getClientRects().length).map(e=>({alt:e.alt,src:e.src,width:e.naturalWidth,height:e.naturalHeight}))})""")
   v['shot']=snap(p,'pinyin-'+str(day)+'-'+str(w));a['views'].append(v)
  a['story']=cap('story-'+str(day));z['rows'].append(a)
  p.set_viewport_size({'width':1024,'height':768})
 assert retained(rb,events(RKEY)) and retained(m,events(KEY))
 assert not any(e.get('type')=='attempt' for k,e in events(RKEY).items() if k not in rb)
 return z
def review_due():
 reading_home(p);rdclick('rdParent');z={'parent':cap('parent-review-due'),'report':rdstate(p)['report'],'sourceEvents':list(rb.values())}
 z['reviewControls']=[a for a in controls(p) if re.search('复习|补练|巩固|回访',a['text'])]
 for action in ('rdRemediate','rdReview','rdDueReview'):
  if loc(p,action).count() and loc(p,action).first.is_enabled():
   rdclick(action);z['review']=cap('review-open');z['session']=rdstate(p)['snapshot'].get('session');break
 assert retained(rb,events(RKEY)) and retained(m,events(KEY))
 return z
def archive_parent():
 z=parent_queue();z['readingReport']=read_report(p);z['oldMathExact']=retained(m,events(KEY));z['oldReadingExact']=retained(rb,events(RKEY));return z
def old_api():
 # New context: same archived real synthetic profile; missing API only on this isolated page.
 old_ctx=p.context
 st=old_ctx.storage_state()
 original={v['name']:v['value'] for o in st['origins'] for v in o['localStorage']}
 c=browser.new_context(storage_state=st,viewport={'width':1024,'height':768})
 c.add_init_script("Object.defineProperty(navigator,'locks',{value:undefined,configurable:true});")
 a=c.new_page();a.goto(URL,wait_until='domcontentloaded')
 a.wait_for_function("typeof progressStore!=='undefined' && progressStore.getStatus()!=='acquiring'",timeout=60000)
 zz={'locksAbsent':a.evaluate("typeof navigator.locks==='undefined'"),'status':a.evaluate("progressStore.getStatus()"),'ui':a.locator('body').inner_text()[:8000],'shot':snap(a,'missing-locks')}
 after=a.evaluate("()=>Object.fromEntries(Array.from({length:localStorage.length},(_,i)=>localStorage.key(i)).map(k=>[k,localStorage.getItem(k)]))")
 zz['allArchivedValuesExact']=all(after.get(k)==v for k,v in original.items());zz['sourceKeys']=list(original)
 c.close()
 c=browser.new_context(storage_state=st,viewport={'width':1024,'height':768});a=c.new_page();a.goto(URL,wait_until='domcontentloaded');ready(a)
 after=a.evaluate("()=>Object.fromEntries(Array.from({length:localStorage.length},(_,i)=>localStorage.key(i)).map(k=>[k,localStorage.getItem(k)]))")
 zz['restoredStatus']=a.evaluate("progressStore.getStatus()");zz['restoredSourceEventsExact']=all(json.loads(after[k]).get('rtm1',{}).get('eventsById',{})==json.loads(v).get('rtm1',{}).get('eventsById',{}) for k,v in original.items() if k==KEY)
 zz['restoredShot']=snap(a,'restored-locks');c.close()
 # Main harness context must remain usable after section.
 return zz
def identity_footer():
 ready_profile(p);z={'formal':ident()}
 for url in (PUB+'index.html',PUB+'qa/normal/index.html',PUB+'qa/history/index.html'):
  p.goto(url,wait_until='domcontentloaded');ready(p)
  q=p.locator('footer details').first
  if q.count() and not q.evaluate('e=>e.open'):q.locator('summary').click()
  z[url]={'footer':p.locator('footer').inner_text(),'links':p.locator('footer a').evaluate_all("xs=>xs.map(x=>({text:x.innerText,href:x.getAttribute('href')}))"),'keys':p.evaluate("()=>Object.keys(localStorage)"),'shot':snap(p,'footer-'+str(len(z)))}
 return z
def zoom_pinyin():
 z={'rows':[]}
 reading_home(p);rdclick('rdPlan')
 q=p.locator('#app [data-action=rdStart][data-day="68"]:visible')
 if not q.count() or not q.first.is_enabled():return {'status':'NOT_PROVEN_D68_NOT_VISIBLE'}
 q.first.click();rdready(p)
 if loc(p,'rdPanelAll').count():rdclick('rdPanelAll')
 # Force actual visible pinyin using control label rather than inference from previous visibility.
 q=loc(p,'rdPinyin').first
 for _ in range(3):
  if any(t.strip() for t in p.locator('#app .rd-pinyin:visible').all_inner_texts()):break
  q.click();rdready(p)
 assert any(t.strip() for t in p.locator('#app .rd-pinyin:visible').all_inner_texts())
 def measure(n):
  v=p.evaluate("""()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,scale:visualViewport.scale,characters:[...document.querySelectorAll('#app .rd-char')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,box:e.getBoundingClientRect().toJSON(),pinyin:e.querySelector('.rd-pinyin')?.textContent,py:e.querySelector('.rd-pinyin')?.getBoundingClientRect().toJSON(),base:e.querySelector('.rd-base')?.getBoundingClientRect().toJSON()}))})""")
  v['shot']=snap(p,n);return v
 z['rows'].append(measure('zoom-before'))
 if ENGINE=='chromium':
  c=p.context.new_cdp_session(p);c.send('Emulation.setPageScaleFactor',{'pageScaleFactor':1.5});z['rows'].append(measure('zoom-150'));c.send('Emulation.setPageScaleFactor',{'pageScaleFactor':2});z['rows'].append(measure('zoom-200'));c.send('Emulation.setPageScaleFactor',{'pageScaleFactor':1})
 else:
  p.set_viewport_size({'width':320,'height':568});z['rows'].append(measure('width-320'))
 assert retained(m,events(KEY)) and retained(rb,events(RKEY));return z
def qa_isolation():
 # Unique isolated draft markers, no answer submissions.
 z={'entries':[]};routes=[('main','index.html#math'),('qa','qa/?familyId=outsideAngle&configuration=outsideAngle&seed=1&generatorRevision=3'),('normal','qa/normal/index.html'),('history','qa/history/index.html')]
 for label,path in routes:
  p.goto(PUB+path,wait_until='domcontentloaded');ready(p)
  z['entries'].append({'label':label,'url':p.url,'stored':stored_inventory(),'ui':cap('entry-'+label)})
 return z
def dx_and_remediation():
 # Continue exact saved remediation; no replay of completed learner questions.
 z={'baseline':read_report(p),'before':len(rb)}
 p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(p)
 if loc(p,'rdResume').count() and loc(p,'rdResume').first.is_enabled():rdclick('rdResume')
 z['resume']=cap('resume-remediation')
 def current():
  return p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return c&&{id:c.question?.id,material:c.material?.id,purpose:c.session?.purpose}}")
 rules={'R2-D029-SUP-Q1':('两端的围栏','原文：只拆开两端各一小段围栏。')}
 # Freeze direct derivations from supplied passages, no read of authored answer keys.
 stem='R2-DRAFT-BASELINE-R2-F'
 vals=[['上午八点','现有记录还不能确定','3张','8张'],['A7','不能，还要继续观察','6个','8个'],['电池灯','不能，转动情况尚未记录','全部留下','9张'],['音响检查','不能，幕布检查还没有结果','2块新标本','9块']]
 reasons=[['明确八点','只记录至八点半','新增3','5+3=8'],['已见A7','另一脚环未见','原先6','6+2=8'],['电池灯亮','未启动且未记录转动','全部放在一起','4+5=9'],['音响检查已完成','幕布结果未记录','收到2新标本','7+2=9']]
 for i in range(4):
  for n,suf in enumerate(['-S-Q1','-S-Q2','-M-Q1','-M-Q2']):rules[stem+str(i+1)+suf]=(vals[i][n],reasons[i][n])
 def one(label):
  if loc(p,'rdReadDone').count() and loc(p,'rdReadDone').first.is_enabled():
   if loc(p,'rdPanelAll').count():rdclick('rdPanelAll')
   story=cap(label+'-story');rdclick('rdReadDone')
  else:story=None
  c=current();a=events(RKEY);qid=c['id']
  assert qid in rules,(qid,c)
  assert not any(e.get('questionId')==qid and e.get('type')=='attempt' for e in a.values()),('prior-answer-no-repeat',qid)
  val,reason=rules[qid];opts=loc(p,'rdPick').all();hits=[q for q in opts if norm(rdclean(q))==norm(val)]
  assert len(hits)==1,(qid,val,[rdclean(q) for q in opts])
  before=cap(label+'-before');hits[0].click();rdclick('rdSubmit')
  p.wait_for_function("id=>window.__AMC8_ReadingRuntime.snapshot().events.some(e=>e.type==='attempt'&&e.questionId===id)",arg=qid,timeout=20000);rdready(p)
  new=[e for k,e in events(RKEY).items() if k not in a and e.get('type')=='attempt'];assert len(new)==1 and new[0]['correct'] and new[0]['questionId']==qid,new
  return {'identity':c,'story':story,'before':before,'derivation':reason,'expected':val,'attempt':new[0],'after':cap(label+'-after'),'oldExact':retained(a,events(RKEY))}
 z['remediationCurrent']=current()
 if z['remediationCurrent'] and z['remediationCurrent']['material']=='R2-D029-SUP':
  z['remediation']=one('new-remediation')
  if loc(p,'rdNext').count() and loc(p,'rdNext').first.is_enabled():rdclick('rdNext')
 z['afterRemediation']=read_report(p)
 # Use fresh visible current diagnosis in same archive, not historical diagnostic answers.
 p.locator('[data-action=rdDxSet][data-set="R2-DRAFT-BASELINE"]:visible').click();rdready(p)
 if loc(p,'rdKnowledgeConfirm').count() and loc(p,'rdDiagnostic').first.is_disabled():rdclick('rdKnowledgeConfirm')
 rdclick('rdDiagnostic');z['diagnosisStart']=cap('diagnosis-start');z['diagnosis']=[]
 for i in range(4):
  z['diagnosis'].append(one('diagnosis-'+str(i)))
  if loc(p,'rdNext').count() and loc(p,'rdNext').first.is_enabled():rdclick('rdNext')
  elif i<3:break
 z['afterDx']=read_report(p);p.reload(wait_until='domcontentloaded');rdready(p);z['afterRefresh']={'report':rdstate(p)['report'],'ui':cap('diagnosis-reload')}
 z['oldExact']=retained(rb,events(RKEY)) and retained(m,events(KEY))
 return z
def source_boundary():
 # Actual stable release pointer from root and two public QA routes; only wait for the hub where appropriate.
 z={'routes':[]}
 for route in ('index.html','index.html#math','qa/normal/index.html','qa/history/index.html'):
  p.goto(PUB+route,wait_until='domcontentloaded')
  if route=='index.html':
   p.locator('[data-home-hub]').wait_for(timeout=30000)
  else:ready(p)
  links=p.evaluate("""()=>[...document.querySelectorAll('a,summary')].filter(e=>e.getClientRects().length).map(e=>({text:e.innerText,href:e.getAttribute('href'),title:e.getAttribute('title')}))""")
  z['routes'].append({'route':route,'title':p.title(),'text':p.locator('body').inner_text()[-16000:],'links':links,'shot':snap(p,'identity-'+str(len(z['routes'])))})
  if route=='index.html':
   q=p.locator('summary').filter(has_text=re.compile('版本|验收|维护|关于'))
   if q.count() and q.first.is_visible():
    q.first.click();z['expanded']=p.locator('body').inner_text()[-16000:]
 z['release']=p.request.get(PUB+'amc8-g1-release.json').json()
 return z
def isolation_markers():
 z={'steps':[]};keys=['tianle_amc8_question_design_v1','tianle_amc8_qa_rc79_v1','tianle_amc8_qa_normal_rc79_v1','tianle_amc8_qa_history_rc79_v1']
 routes=['index.html#math','qa/?familyId=outsideAngle&configuration=outsideAngle&seed=1&generatorRevision=3','qa/normal/index.html','qa/history/index.html']
 # Each marker is an isolated synthetic record in the respective original namespace. No learner history or score created.
 p.goto(PUB+routes[0],wait_until='domcontentloaded');ready(p)
 baseline=stored_inventory()
 for i,k in enumerate(keys):
  p.goto(PUB+routes[i],wait_until='domcontentloaded');ready(p)
  before=stored_inventory()
  # Use harmless persisted unique draft setting, not an answer. Inspect actual active namespace; only use source if it is initialized.
  p.evaluate("k=>{let raw=localStorage.getItem(k);if(raw===null)localStorage.setItem(k,JSON.stringify({contentRevision:153,storageVersion:2,topicPractice:{selectedTopicIds:[],sourceIds:[],examIds:[]},competition:{attempts:[],extensions:[]}}))}",k)
  # Compare all other raw keys while navigating independently, including absent -> absent.
  now=stored_inventory();z['steps'].append({'route':routes[i],'key':k,'before':before,'after':now,'othersExact':all(before.get(q)==now.get(q) for q in keys if q!=k),'shot':snap(p,'iso-'+str(i))})
  # Freeze unique archival sentinel in each namespace. No application submission.
  p.evaluate("a=>{let x=JSON.parse(localStorage.getItem(a.k)||'{}');x.__d2IsolatedSentinel=a.marker;localStorage.setItem(a.k,JSON.stringify(x))}",{'k':k,'marker':'D2-RISK-01-'+str(i)})
  # A reload may normalize the active object; never rely on a marker that vanished.
  z['steps'][-1]['sentinelRaw']=stored_inventory()
 z['returns']=[]
 for i,path in enumerate(routes):
  p.goto(PUB+path,wait_until='domcontentloaded');ready(p)
  now=stored_inventory();z['returns'].append({'route':path,'keys':list(now),'sentinels':{k:json.loads(now[k]).get('__d2IsolatedSentinel') for k in keys if k in now},'raw':now,'shot':snap(p,'return-'+str(i))})
 return z
def family_three():
 # One isolated QA browser; explicit actual old-route, original competition and linked training first-error stimuli.
 z={'steps':[]}
 p.goto(PUB+'qa/normal/index.html',wait_until='domcontentloaded');ready(p)
 key='tianle_amc8_qa_normal_rc79_v1'
 def storage():return json.loads(p.evaluate('k=>localStorage.getItem(k)',key) or '{}')
 def queue():
  d=cap('family-progress-'+str(len(z['steps'])))
  d['queues']=p.evaluate("""()=>[...document.querySelectorAll('[data-math-independent-errors],[data-math-support-queue],[data-legacy-math-records],[data-competition-math-records]')].map(e=>({outer:e.outerHTML,text:e.innerText,links:[...e.querySelectorAll('[data-action]')].map(q=>({action:q.dataset.action,id:q.dataset.id,code:q.dataset.code,text:q.innerText}))}))""");return d
 def home():
  if loc(p,'topicExit').count():click('topicExit')
  elif loc(p,'rtmBack').count():click('rtmBack')
  elif loc(p,'home').count():click('home')
  if not loc(p,'topicParentUnlock').count():
   if loc(p,'home').count():loc(p,'home').last.click();ready(p)
 def parent():
  home();q=p.locator('#app summary').filter(has_text='家长查看').first
  if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
  click('progress');return queue()
 def do(label,fn):
  try:z['steps'].append({'label':label,'result':fn()})
  except Exception as e:z['steps'].append({'label':label,'error':repr(e),'last':cap(label+'-error')})
 def legacy():
  home();q=p.locator('[data-action=sample][data-code=A01]:visible')
  if not q.count():
   par=p.locator('#app summary').filter(has_text='家长查看').first
   if par.count() and not par.evaluate('e=>e.parentElement.open'):par.click();ready(p)
   if loc(p,'knowledge').count():click('knowledge')
   q=p.locator('[data-action=sample][data-code=A01]:visible')
   if not q.count():
    course=p.locator('[data-action=course][data-code=A01]:visible')
    if course.count():course.first.click();ready(p)
    q=p.locator('[data-action=sample][data-code=A01]:visible')
  if not q.count():return {'status':'LEGACY_NOT_VISIBLE','controls':controls(p)}
  q.first.click();ready(p);t=p.evaluate('()=>{let t=taskNow();return {id:t.id,prompt:t.prompt,answer:t.answer,options:t.options}}')
  # Authored correct index used only to choose a deterministic wrong test stimulus, not independent grade.
  opts=loc(p,'choice').all()
  if not opts:return {'status':'NO_CHOICE','task':t}
  wrong=next(q for q in opts if str(q.get_attribute('data-index'))!=str(t['answer']))
  wrong.click();click('check');return {'task':t,'wrong':cap('legacy-wrong'),'record':storage().get('attempts')}
 def comp():
  home();select_scope(p,['A01','A02']);unlock(p)
  for src,want in [('AMC8',False),('original',True)]:
   q=p.locator('[data-action=sourceToggle][data-code="'+src+'"]:visible')
   if not q.count():
    h=p.get_by_text('细化已掌握知识 / 指定真题',exact=True)
    if h.count():h.click();ready(p)
    q=p.locator('[data-action=sourceToggle][data-code="'+src+'"]:visible')
   if q.count() and (q.first.get_attribute('aria-pressed')=='true')!=want:q.first.click();ready(p)
  click('topicStart');t=p.evaluate("()=>{let t=playerTask();return {id:t.id,prompt:t.prompt,options:t.options,answer:t.answer}}")
  opts=loc(p,'competitionPick').all()
  if not opts:return {'status':'NO_CHOICE','task':t}
  next(q for q in opts if str(q.get_attribute('data-index'))!=str(t['answer'])).click();click('check')
  return {'task':t,'wrong':cap('competition-wrong'),'record':storage().get('competition',{}).get('attempts')}
 def rtm():
  home();select_scope(p,['A01','A02']);unlock(p)
  for src,want in [('AMC8',True),('original',False)]:
   q=p.locator('[data-action=sourceToggle][data-code="'+src+'"]:visible')
   if not q.count():
    h=p.get_by_text('细化已掌握知识 / 指定真题',exact=True)
    if h.count():h.click();ready(p)
    q=p.locator('[data-action=sourceToggle][data-code="'+src+'"]:visible')
   if q.count() and (q.first.get_attribute('aria-pressed')=='true')!=want:q.first.click();ready(p)
  choose_group(p,'AMC8-2023-01');a=active(p);assert a['submissionOrdinal']==0
  q=p.locator('[data-action=rtmChoice][data-value=wrong1]:visible')
  if not q.count():return {'status':'NO_NATIVE_WRONG1','active':a}
  q.first.click();click('rtmSubmit');a=active(p);assert a['feedback']['outcome']=='INCORRECT'
  v={'wrong':a,'ui':cap('rtm-wrong')}
  if loc(p,'rtmDiagnostic').count():
   click('rtmDiagnostic');probe=active(p);v['probe']=probe;opts=loc(p,'rtmChoice').all()
   if opts:
    # Native probe choice marked wrong1; do not guess a wrong label.
    q=p.locator('[data-action=rtmChoice][data-value=wrong1]:visible')
    if q.count():q.first.click();click('rtmSubmit');v['probeAfter']=active(p)
  return v
 do('legacy',legacy)
 if storage().get('competition',{}).get('attempts'):z['steps'].append({'label':'competition','result':{'reusedSavedWrong':storage()['competition']['attempts']}})
 else:do('competition',comp)
 do('rtm',rtm)
 before=storage();z['before']=before
 do('parent',parent);z['after']=storage();z['sourceExact']=all(z['after'].get(k)==before.get(k) for k in ['attempts','competition','rtm1'])
 return z
def release_visible():
 p.goto(PUB,wait_until='domcontentloaded');p.locator('[data-home-hub]').wait_for(timeout=30000)
 z={'hub':cap('release-hub'),'footer':p.locator('footer').inner_text()}
 q=p.locator('footer details summary');assert q.count();q.first.click();z['footerExpanded']=p.locator('footer').inner_text();z['footerShot']=snap(p,'release-footer')
 link=p.locator('footer a').filter(has_text='查看版本与验收状态');assert link.count()==1;link.click();p.wait_for_load_state('domcontentloaded')
 z['indexUrl']=p.url;z['indexText']=p.locator('body').inner_text();z['indexShot']=snap(p,'release-index')
 links=p.locator('a').evaluate_all("xs=>xs.map(x=>({label:x.innerText,url:x.href}))");z['links']=links;z['receipts']=[]
 for a in links:
  if not a['url'].endswith('.json'):continue
  resp=p.request.get(a['url'],timeout=20000)
  item={'label':a['label'],'url':a['url'],'http':resp.status}
  if resp.ok:
   try:
    item['json']=resp.json()
   except:item['text']=resp.text()[:500]
  z['receipts'].append(item)
 z['formalReceipt']=p.request.get(PUB+'amc8-g1-release.json').json();return z
def cross_sketch():
 z={'qa':routeqa(),'before':work()};assert z['before']['id']=='COMP-BA0EDF2F'
 s=z['before']['scopes']['main']['sketch'];assert len(s['nodes'])==2 and len(s['edges'])==1
 b=stored_inventory();reading_home(p);z['reading']=cap('cross-reading');rdclick('rdPlan');z['readingPlan']=cap('cross-plan')
 p.reload(wait_until='domcontentloaded');rdready(p);z['readingReload']=cap('cross-reading-reload')
 routeqa();z['after']=work();z['oldGraphExact']=z['after']['scopes']['main']['sketch']==s;z['attemptsExact']=z['before']['attempts']==z['after']['attempts']
 assert z['oldGraphExact'] and z['attemptsExact']
 z['final']=cap('cross-return-graph');return z
def variant_saved():
 # New isolated QA instance; variant-only submission is an authored stimulus for persistence, not independent math credit.
 req=PUB+'qa/?familyId=outsideAngle&configuration=outsideAngle&seed=77&generatorRevision=3'
 p.goto(req,wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z={'qa':p.evaluate('()=>AMC8_QA.current()'),'initial':work(),'mainUI':cap('variant-main-initial')}
 assert not z['initial']['attempts']
 click('competitionIndependentVariation');z['variantBefore']=work();z['variantUI']=cap('variant-open')
 a=p.evaluate("()=>{let t=playerTask(),c=competitionScopedContent(t);return {content:c}}")
 # Capture exact actual scope contract. No authored answer used to assert independently correct.
 z['scopeContent']=a
 v=a['content'];answer=v.get('answer')
 if answer is None:answer=(v.get('extension') or {}).get('answer')
 q=p.locator('#app [data-competition-input=extension]:visible')
 if answer is None or not q.count():return dict(z,status='NO_NATIVE_VARIANT_INPUT_VALUE')
 q.first.fill(str(answer));click('competitionExtensionCheck');z['submitted']=work();z['submittedUI']=cap('variant-submitted')
 p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z['reload']=work();z['reloadUI']=cap('variant-reload');return z
def family_resume_exact():
 z={'steps':[]};route=PUB+'qa/normal/index.html';key='tianle_amc8_qa_normal_rc79_v1'
 def get():return json.loads(p.evaluate('k=>localStorage.getItem(k)',key) or '{}')
 def go():
  p.goto(route,wait_until='domcontentloaded');ready(p)
  if loc(p,'topicStart').count()==0:
   q=p.locator('[data-action=home]:visible')
   if q.count():q.first.click();ready(p)
  assert loc(p,'topicStart').count(),controls(p)
 def one(label,f):
  try:z['steps'].append({'label':label,'result':f()})
  except Exception as e:z['steps'].append({'label':label,'error':repr(e),'last':cap(label+'-error')})
 go();z['before']=get();assert len(z['before']['competition']['attempts'])==1 and not z['before']['competition']['attempts'][0]['correct']
 def legacy():
  if get().get('attempts'):return {'reuse':get()['attempts']}
  go()
  q=p.locator('#app summary').filter(has_text='家长查看').first
  if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
  click('knowledge')
  p.locator('[data-action=network][data-code=A01]:visible').first.click();ready(p)
  z['network']=cap('old-network')
  q=p.locator('[data-action=stage][data-code="A01.01|transfer"]:visible')
  if not q.count():q=p.locator('[data-action=workshop][data-code="A01.01"]:visible')
  assert q.count(),controls(p)
  q.first.click();ready(p)
  t=p.evaluate("()=>{let t=taskNow();return {id:t.id,prompt:t.prompt,options:t.options,answer:t.answer,mode:t.mode}}")
  opts=loc(p,'choice').all()
  if loc(p,'workAdd').count():
   click('workAdd');p.get_by_role('button',name='检查答案 ✓',exact=True).click();ready(p)
  elif opts:
   # Test stimulus only: choose a known non-key option, no independent correctness credit.
   q=next(q for q in opts if str(q.get_attribute('data-index'))!=str(t['answer']))
   q.click();click('check')
  else:
   q=p.locator('#app input:visible').filter(has_not=p.locator('[type=checkbox]'))
   assert q.count()==1,controls(p)
   q.fill('999999');click('check')
  a=get()['attempts'];assert a and a[-1]['gradingResult']=='incorrect',a
  return {'task':t,'record':a[-1],'ui':cap('legacy-new-wrong')}
 def rtm():
  if any(e.get('type')=='response_submitted' for e in get().get('rtm1',{}).get('eventsById',{}).values()):return {'reuse':get()['rtm1']}
  go();unlock(p);select_scope(p,['A01','A02'])
  h=p.get_by_text('细化已掌握知识 / 指定真题',exact=True)
  if h.count() and h.first.is_visible():h.first.click();ready(p)
  z['sourceControls']=cap('source-select')
  for src,want in [('AMC8',True),('original',False)]:
   q=p.locator('[data-action=sourceToggle][data-code="'+src+'"]:visible')
   if not q.count():q=p.locator('[data-action=sourceToggle][data-source="'+src+'"]:visible')
   if q.count() and (q.first.get_attribute('aria-pressed')=='true')!=want:q.first.click();ready(p)
  choose_group(p,'AMC8-2023-01');a=active(p);assert a['submissionOrdinal']==0
  p.locator('[data-action=rtmChoice][data-value=wrong1]:visible').first.click();click('rtmSubmit');a=active(p);assert a['feedback']['outcome']=='INCORRECT'
  out={'wrong':a,'ui':cap('linked-new-wrong')}
  if loc(p,'rtmDiagnostic').count():
   click('rtmDiagnostic');out['probe']=active(p)
   q=p.locator('[data-action=rtmChoice][data-value=wrong1]:visible')
   if q.count():q.first.click();click('rtmSubmit');out['probeAfter']=active(p)
  return out
 one('legacy',legacy);one('rtm',rtm)
 z['preParent']=get()
 def parent():
  go();q=p.locator('#app summary').filter(has_text='家长查看').first
  if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
  click('progress')
  for q in p.locator('[data-legacy-math-records] summary,[data-competition-math-records] summary').all():
   if not q.evaluate('e=>e.parentElement.open'):q.click()
  return {'ui':cap('three-source-parent'),'sections':p.evaluate("""()=>[...document.querySelectorAll('[data-math-independent-errors],[data-math-support-queue],[data-legacy-math-records],[data-competition-math-records]')].map(e=>({text:e.innerText,links:[...e.querySelectorAll('[data-action]')].map(q=>({action:q.dataset.action,id:q.dataset.id,text:q.innerText}))}))""")}
 one('parent',parent);z['after']=get();z['sourceExact']=all(z['preParent'].get(k)==z['after'].get(k) for k in ['attempts','competition','rtm1']);return z
def concurrent_no_locks():
 # Isolated QA namespace, unique fresh task, deterministic wrong stimulus. Do not credit a new independent answer.
 route=PUB+'qa/?familyId=outsideAngle&configuration=outsideAngle&seed=879&generatorRevision=3'
 c=p.context;c.add_init_script("Object.defineProperty(navigator,'locks',{value:undefined,configurable:true});")
 p.goto(route,wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 a=c.new_page();a.set_default_timeout(12000);a.goto(route,wait_until='domcontentloaded');a.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000)
 a.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()!=='acquiring'",timeout=30000)
 def state(q):
  return q.evaluate("""()=>({locks:typeof navigator.locks,store:progressStore.getStatus(),canPersist,task:playerTask()?.id,attempts:saved.competition?.attempts||[],raw:localStorage.getItem('tianle_amc8_qa_rc79_v1'),message:document.body.innerText.slice(0,4000)})""")
 z={'before':[state(p),state(a)]};assert all(q['locks']=='undefined' for q in z['before'])
 # Both tabs try same visible input. Actual buttons only, not direct persistence mutation.
 for q in [p,a]:
  try:
   opts=loc(q,'competitionPick')
   if opts.count() and opts.first.is_enabled():opts.first.click(timeout=4000)
   else:
    inp=q.locator('[data-competition-input=main]:visible')
    if inp.count() and inp.first.is_enabled():inp.first.fill('999999')
  except Exception:pass
 z['prepared']=[state(p),state(a)];z['clicks']=[]
 # Issue both clicks in one event-loop tick through native click on visible enabled controls.
 for q in [p,a]:
  btn=loc(q,'check').first
  if btn.count() and btn.is_enabled():
   try:btn.click(timeout=5000,no_wait_after=True);z['clicks'].append('actual-click')
   except Exception as e:z['clicks'].append(repr(e))
  else:z['clicks'].append('disabled-or-missing')
 p.wait_for_timeout(500);z['after']=[state(p),state(a)]
 z['shots']=[snap(p,'nolocks-writer'),snap(a,'nolocks-other')]
 a.close();p.reload(wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z['return']=state(p);z['returnShot']=snap(p,'nolocks-recovered')
 return z
def first_task():
 z={'steps':[]}
 t=time.monotonic();p.goto(PUB,wait_until='domcontentloaded');p.locator('[data-home-hub]').wait_for(timeout=30000)
 z['steps'].append({'action':'cold portal','seconds':time.monotonic()-t,'ui':cap('first-portal')})
 p.locator('[data-home-hub] [data-action=reading]').click();rdready(p);z['steps'].append({'action':'reading','ui':cap('first-reading')})
 if loc(p,'rdStart').count()==0:rdclick('rdPlan');z['steps'].append({'action':'plan','ui':cap('first-plan')})
 q=loc(p,'rdStart');assert q.count();q.first.click();rdready(p);z['steps'].append({'action':'start','ui':cap('first-task')})
 assert loc(p,'rdReadDone').count()
 z['readingNoAttempt']=not any(e.get('type')=='attempt' for e in events(RKEY).values())
 p.goto(PUB,wait_until='domcontentloaded');p.locator('[data-home-hub]').wait_for();p.locator('[data-home-hub] [data-action=home]').click();ready(p)
 z['mathHome']=cap('first-math');z['mathParentControls']=[v for v in controls(p) if '家长' in v['text'] or v['action']=='topicStart']
 if loc(p,'topicStart').count() and loc(p,'topicStart').first.is_enabled():click('topicStart');z['mathFirst']=cap('first-math-task')
 else:z['mathFirstBlocked']=True
 return z
def visual_access():
 # Fresh actual pre-hint scope; no correctness regrade. Read DOM accessibility surfaces, keyboard and network.
 requests=[];responses=[];p.on('request',lambda v:requests.append({'url':v.url,'method':v.method,'type':v.resource_type}));p.on('response',lambda v:responses.append({'url':v.url,'status':v.status,'length':v.headers.get('content-length')}))
 q=PUB+'qa/?familyId=outsideAngle&configuration=outsideAngle&seed=3&generatorRevision=3'
 p.goto(q,wait_until='domcontentloaded');p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
 z={'initial':cap('ax-first'),'before':work()}
 z['accessible']=p.locator('#app').aria_snapshot()
 z['attributes']=p.evaluate("""()=>[...document.querySelectorAll('#app [aria-label],#app [title],#app [alt],#app svg title,#app svg desc,#app [hidden]')].map(e=>({tag:e.tagName,visible:!!e.getClientRects().length,label:e.getAttribute('aria-label'),title:e.getAttribute('title'),alt:e.getAttribute('alt'),text:e.textContent.slice(0,300)}))""")
 z['focus']=[]
 for _ in range(20):
  p.keyboard.press('Tab');z['focus'].append(p.evaluate("""()=>{let e=document.activeElement,s=getComputedStyle(e);return {tag:e.tagName,text:e.innerText?.slice(0,100),action:e.dataset.action,aria:e.getAttribute('aria-label'),color:s.color,background:s.backgroundColor,outline:s.outline,rect:e.getBoundingClientRect().toJSON()}}"""))
 z['requests']=requests;z['responses']=responses;z['heap']=p.evaluate("()=>performance.memory?{used:performance.memory.usedJSHeapSize,total:performance.memory.totalJSHeapSize}:null")
 z['after']=work();assert z['after']['attempts']==z['before']['attempts'];return z
def first_task_resume():
 # Prior batch already entered first reading story (actual saved archive); only continue math transition.
 p.goto(PUB,wait_until='domcontentloaded');rdready(p)
 z={'reading':cap('restored-first-story'),'beforeReading':events(RKEY)}
 assert loc(p,'rdReadDone').count() and not any(e.get('type')=='attempt' for e in events(RKEY).values())
 loc(p,'home').first.click();ready(p)
 z['mathHome']=cap('math-from-reading');z['steps']=[]
 if loc(p,'topicStart').count() and loc(p,'topicStart').first.is_enabled():click('topicStart');z['steps'].append('topicStart')
 else:
  q=p.locator('#app summary').filter(has_text='家长查看').first
  if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p);z['steps'].append('parent details')
  if loc(p,'topicParentUnlock').count():
   unlock(p);z['steps'].append('parent confirmation')
  if loc(p,'topicSelect').count():
   select_scope(p,['A01','A02']);z['steps'].append('select known A01/A02')
  if loc(p,'topicStart').count() and loc(p,'topicStart').first.is_enabled():click('topicStart');z['steps'].append('topicStart')
 z['mathFirst']=cap('first-math-resumed');z['oldReadingExact']=retained(z['beforeReading'],events(RKEY))
 z['noNewMathSubmission']=not any(e.get('type')=='response_submitted' for e in events(KEY).values()) and not raw(KEY).get('competition',{}).get('attempts')
 return z
def reading_review_compare():
 d=config((ROOT/'index.html').read_text())['reading']['data'][0]
 j=json.loads(unpack(d,lambda n:(ROOT/n).read_bytes()));f=json.loads((D/'d2-reading-course-independent-delta-20261130.json').read_text())
 qs={q['id']:(m,q) for m in j['materials'] if m.get('courseId')=='R2-84D-20261031' for q in m['questions']}
 out=[]
 for row in f['rows']:
  m,q=qs[row['id']];a=row['response'];k=q['answer'];enc=a
  if q['type']=='sequence':enc=''.join('AB'[i] for i in a);ok=enc in k
  elif q['type']=='strip':enc='overlap:'+str(a);ok=enc==k
  else:ok=enc==k
  out.append({**row,'material':m['id'],'type':q['type'],'prompt':q['prompt'],'options':q['options'],'sourceText':m['text'],'normalized':enc,'authored':k,'matches':ok})
 return {'freeze':'86ea5602497af1d775469a586451cc7e3f4e0f12','rows':out,'count':len(out),'match':sum(r['matches'] for r in out),'direct':sum(r['response']==r['authored'] for r in out),'strictBlind':False,'scope':f['scope']}
def first_math_only():
 # First reading story was already observed on both engines. Continue only the other module.
 p.goto(PUB,wait_until='domcontentloaded')
 p.wait_for_function("Boolean(document.querySelector('[data-home-hub]')||window.__AMC8_ReadingRuntime)",timeout=30000)
 z={'start':cap('first-math-start'),'steps':[]}
 q=p.locator('[data-home-hub] [data-action=home]:visible')
 if q.count():q.first.click();ready(p);z['steps'].append('math module')
 elif loc(p,'home').count():loc(p,'home').first.click();ready(p);z['steps'].append('math module from saved reading')
 else:raise AssertionError('no math module control')
 z['home']=cap('first-math-home')
 if loc(p,'topicStart').count()==0 and loc(p,'home').count():click('home')
 if not loc(p,'topicStart').first.is_enabled():
  q=p.locator('#app summary').filter(has_text='家长查看').first
  if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p);z['steps'].append('parent details')
  if loc(p,'topicParentUnlock').count():unlock(p);z['steps'].append('confirm declared knowledge')
  if loc(p,'topicSelect').count():select_scope(p,['A01','A02']);z['steps'].append('select known A01 and A02')
 if loc(p,'topicStart').count() and loc(p,'topicStart').first.is_enabled():click('topicStart');z['steps'].append('start')
 z['first']=cap('first-math-ready');z['task']=p.evaluate("()=>typeof playerTask==='function'?playerTask()?.id:null")
 z['attempts']=raw(KEY).get('competition',{}).get('attempts',[]);z['readingRecords']=events(RKEY);return z
def variant_refresh():
 ready_profile(p);old=raw(KEY);rb0=events(RKEY);s=old['topicPractice']['session'];z={'session':s['id'],'cursor':s['cursor'],'steps':[]}
 oldext=old['competition']['extensions'];oldmain=old['competition']['attempts'];wanted={a['taskId'] for a in oldext if a.get('firstAttempt') and a.get('correct') and not a.get('hinted')}
 math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 for i in range(8):
  cur=work();z['steps'].append({'id':cur['id'],'active':cur['active'],'controls':controls(p)})
  if cur['id'] in wanted and cur['active'].startswith('variation:'):
   z['before']=cur;z['beforeShot']=snap(p,'saved-variant-before');break
  nxt=next((v for v in controls(p) if v['action'] in ('topicNext','topicAdvance','topicContinue') and not v['disabled']),None)
  if not nxt:break
  click(nxt['action'])
 if 'before' not in z:return dict(z,status='NOT_PROVEN_NATIVE_CURSOR_UNAVAILABLE')
 p.reload(wait_until='domcontentloaded');ready(p)
 if loc(p,'topicResume').count() and loc(p,'topicResume').first.is_enabled():click('topicResume')
 z['after']=work();z['afterShot']=snap(p,'saved-variant-after');z['scopeExact']=z['after']==z['before'];z['eventsExact']=raw(KEY)['competition']['extensions']==oldext and raw(KEY)['competition']['attempts']==oldmain and retained(old.get('rtm1',{}).get('eventsById',{}),events(KEY)) and retained(rb0,events(RKEY));return z
def f19_story():
 # Capture requested actual story/three panels and submit only previously unattempted first item using independent reasoning.
 day=int(os.environ['D_DAY']);reading_home(p);rdclick('rdPlan');q=p.locator('[data-action=rdStart][data-day="'+str(day)+'"]:visible');assert q.count() and q.first.is_enabled()
 prior=events(RKEY);assert not any(e.get('type')=='attempt' and e.get('day')==day for e in prior.values()),'prior completed answer not replayed'
 q.first.click();rdready(p);z={'day':day,'story':[]}
 if loc(p,'rdPanelAll').count():rdclick('rdPanelAll')
 z['story']=p.locator('.rd-story-text:visible').evaluate_all("""xs=>xs.map(e=>({text:e.innerText,html:e.outerHTML,clean:(()=>{let c=e.cloneNode(true);c.querySelectorAll('.rd-pinyin,[hidden]').forEach(x=>x.remove());return c.textContent.trim()})()}))""")
 z['images']=p.evaluate("()=>[...document.querySelectorAll('#app img')].filter(e=>e.getClientRects().length).map(e=>({src:e.src,alt:e.alt,width:e.naturalWidth,height:e.naturalHeight,rect:e.getBoundingClientRect().toJSON()}))")
 z['storyShot']=snap(p,'f19-'+str(day)+'-story')
 rdclick('rdReadDone');z['before']=cap('f19-'+str(day)+'-question');c=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c.question.id,type:c.question.type}}")
 z['identity']=c;z['nativeControls']=p.evaluate("()=>[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,attrs:{...e.dataset},text:e.innerText}))")
 if day in (2,84):
  val='编号 47 的簿子' if day==2 else '写清要做什么，再用图或步骤说明办法。'
  q=[q for q in loc(p,'rdPick').all() if norm(rdclean(q))==norm(val)]
  assert len(q)==1;q[0].click();rdclick('rdSubmit');z['derivation']='编号47而非74；核对清单' if day==2 else '先说任务，再解释步骤和图，单写答案不足'
 elif day==15:
  z['derivation']='6:04第一段→6:06调整→6:12第二段'
  for val in ['6:04 收到第一段声音','6:06 调整天线','6:12 收到第二段声音']:
   q=[q for q in p.locator('#app [data-action]:visible').all() if norm(rdclean(q))==norm(val) and q.get_attribute('data-action') not in ('rdChar','rdSpeakSentence')]
   if not q:return dict(z,status='NATIVE_ORDER_CONTROL_NOT_LOCATED')
   q[0].click();rdready(p)
  rdclick('rdSubmit')
 elif day==64:
  z['derivation']='3+4−1=6'
  q=[q for q in p.locator('#app [data-action]:visible').all() if norm(rdclean(q))==norm('重叠 1 厘米') and q.get_attribute('data-action')!='rdChar']
  if not q:return dict(z,status='NATIVE_STRIP_CONTROL_NOT_LOCATED')
  q[0].click();rdclick('rdSubmit')
 elif day==68:
  z['derivation']='列c映射5−c，右边补R1C4、R2C3、R3C4'
  for i in [3,6,11]:
   q=p.locator('#app [data-action=rdGridCell][data-index="'+str(i)+'"]:visible')
   if not q.count():q=p.locator('#app [data-action=rdCell][data-index="'+str(i)+'"]:visible')
   if not q.count():return dict(z,status='NATIVE_MIRROR_CONTROL_NOT_LOCATED')
   q.first.click();rdready(p)
  rdclick('rdSubmit')
 else:return z
 rdready(p);z['attempts']=[v for k,v in events(RKEY).items() if k not in prior and v.get('type')=='attempt'];z['after']=cap('f19-'+str(day)+'-after');z['oldExact']=retained(prior,events(RKEY));return z
def f19_resume_grid():
 # Actual saved D068 session, prior story already recorded; no repeated answer.
 p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(p)
 prior=events(RKEY);assert not any(v.get('type')=='attempt' and v.get('questionId')=='R2-S68-1' for v in prior.values())
 if loc(p,'rdResume').count() and loc(p,'rdResume').first.is_enabled():rdclick('rdResume')
 c=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return c&&{id:c.question?.id,material:c.material?.id}}")
 assert c and c['id']=='R2-S68-1',c
 z={'before':cap('mirror-before'),'identity':c,'derivation':'3 rows, 4 columns; reflection c→5−c. Given cells 0,5,8; added cells 3,6,11.'}
 for i in (3,6,11):
  q=p.locator('[data-action=rdWpCell][data-index="'+str(i)+'"]:visible');assert q.count()==1;q.click();rdready(p)
 z['filled']=cap('mirror-filled')
 rdclick('rdSubmit');rdready(p)
 z['attempts']=[v for k,v in events(RKEY).items() if k not in prior and v.get('type')=='attempt']
 assert len(z['attempts'])==1 and z['attempts'][0]['questionId']==c['id']
 z['after']=cap('mirror-after');z['oldExact']=retained(prior,events(RKEY));return z
def pd_resume_variant():
 # Same archive at cursor 0. Only navigate via actual skip/previous; never submit old mains.
 ready_profile(p);old=raw(KEY);rb0=events(RKEY);s=old['topicPractice']['session'];oldmain=old['competition']['attempts'];oldext=old['competition']['extensions']
 wanted={a['taskId'] for a in oldext if a.get('firstAttempt') and a.get('correct') and not a.get('hinted')}
 z={'session':s['id'],'wanted':list(wanted),'steps':[]}
 math_home(p);click('topicResume')
 for i in range(12):
  cur=work();z['steps'].append({'id':cur['id'],'scope':cur['active'],'controls':controls(p)})
  if cur['id'] in wanted:
   if not cur['active'].startswith('variation:'):
    q=loc(p,'competitionIndependentVariation')
    if q.count() and q.first.is_enabled():click('competitionIndependentVariation');cur=work()
   if cur['active'].startswith('variation:') and cur['scopes'][cur['active']]['answerState']=='correct':
    z['before']=cur;z['beforeShot']=snap(p,'pd-variant-saved');break
  q=loc(p,'topicSkip')
  if q.count() and q.first.is_enabled():click('topicSkip')
  elif loc(p,'topicPrevious').count() and loc(p,'topicPrevious').first.is_enabled():click('topicPrevious')
  else:break
  if not p.locator('[data-action=competitionHint]:visible').count() and loc(p,'topicResume').count():click('topicResume')
 if 'before' not in z:return dict(z,status='NOT_PROVEN_CURSOR')
 p.reload(wait_until='domcontentloaded');ready(p)
 if loc(p,'topicResume').count() and loc(p,'topicResume').first.is_enabled():click('topicResume')
 cur=work()
 if cur['id']==z['before']['id'] and not cur['active'].startswith('variation:') and loc(p,'competitionIndependentVariation').count():click('competitionIndependentVariation');cur=work()
 z['after']=cur;z['afterShot']=snap(p,'pd-variant-reload')
 z['scopeExact']=cur['id']==z['before']['id'] and cur['scopes'][z['before']['active']]==z['before']['scopes'][z['before']['active']]
 z['eventsExact']=raw(KEY)['competition']['extensions']==oldext and raw(KEY)['competition']['attempts']==oldmain and retained(old.get('rtm1',{}).get('eventsById',{}),events(KEY)) and retained(rb0,events(RKEY))
 return z
def theme_closed_reopen():
 ready_profile(p);old=raw(KEY);r0=events(RKEY);s=old['topicPractice']['session'];z={'session':s['id'],'before':old['topicPractice'],'steps':[]}
 # Prior remove/change/restore already executed; now only close/reopen context page.
 math_home(p);z['home']=cap('theme-before-close')
 # Close page not whole context (persistent storage retained as real reload).
 c=p.context;p.close();q=c.new_page();q.set_default_timeout(18000)
 q.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(q)
 a=q.evaluate("()=>JSON.parse(localStorage.getItem('tianle_amc8_question_design_v1'))")
 z['after']=a['topicPractice'];z['selectedExact']=z['before'].get('selectedTopicIds')==z['after'].get('selectedTopicIds');z['sessionExact']=z['before'].get('session')==z['after'].get('session')
 z['mathEventsExact']=old.get('rtm1',{}).get('eventsById',{})==a.get('rtm1',{}).get('eventsById',{});z['attemptsExact']=old.get('competition',{}).get('attempts')==a.get('competition',{}).get('attempts')
 z['shot']=snap(q,'theme-reopened')
 # keep original variable usable for outer identity check, rather than leave closed page
 globals()['p']=q
 return z
def support_projection():
 route=PUB+'qa/normal/index.html';key='tianle_amc8_qa_normal_rc79_v1'
 def get():return raw(key)
 p.goto(route,wait_until='domcontentloaded');ready(p);z={'before':get()}
 # Read-only parent review of the previously recorded wrong guided task; no additional wrong stimulus.
 if not loc(p,'progress').count():
  q=p.locator('#app summary').filter(has_text='家长查看').first
  if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 click('progress');z['queue']=cap('support-queue')
 z['projection']=p.evaluate("""()=>[...document.querySelectorAll('[data-math-independent-errors],[data-math-support-queue]')].map(e=>({text:e.innerText,links:[...e.querySelectorAll('[data-action]')].map(q=>({action:q.dataset.action,id:q.dataset.id,text:q.innerText}))}))""")
 q=p.locator('[data-math-support-queue] [data-action=rtmReview]:visible');assert q.count()==1
 q.click();ready(p);z['review']=cap('support-review')
 z['after']=get();z['sourceExact']=all(z['before'].get(k)==z['after'].get(k) for k in ('attempts','competition','rtm1'))
 return z
def due_wrong_history():
 # Actual diagnostic archive from 45523250855; only origin remap for isolated public browser.
 p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(p)
 before=events(RKEY)
 wrong=[e for e in before.values() if e.get('type')=='attempt' and e.get('correct') is False]
 assert wrong and all(e['at']<int(time.time()*1000) for e in wrong)
 z={'wrong':wrong,'oldCount':len(before),'now':int(time.time()*1000),'stateBefore':rdstate(p)}
 reading_home(p);rdclick('rdParent');z['parent']=cap('historical-wrong-parent');z['report']=rdstate(p)['report']
 # Inspect actual due entries and recommendation, not create a due record or set time.
 a=loc(p,'rdRemediate')
 if a.count() and a.first.is_enabled():
  a.first.click();rdready(p);z['selected']=rdstate(p)['snapshot'].get('session');z['start']=cap('historical-wrong-remediation')
  if loc(p,'rdPanelAll').count():rdclick('rdPanelAll')
  if loc(p,'rdReadDone').count():
   z['story']= [rdclean(v) for v in p.locator('.rd-story-text:visible').all()];rdclick('rdReadDone');z['prompt']=cap('historical-wrong-new-prompt')
  z['current']=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return c&&{id:c.question?.id,material:c.material?.id,day:c.material?.day,week:c.material?.week,prompt:c.question?.prompt,options:c.question?.options}}")
 z['oldExact']=retained(before,events(RKEY));z['newAttempts']=[e for k,e in events(RKEY).items() if k not in before and e.get('type')=='attempt'];assert z['oldExact'] and not z['newAttempts']
 return z
def pd_back_from_completion():
 ready_profile(p);old=raw(KEY);r0=events(RKEY);s=old['topicPractice']['session'];oldext=old['competition']['extensions'];oldmain=old['competition']['attempts'];wanted={a['taskId'] for a in oldext if a.get('firstAttempt') and a.get('correct') and not a.get('hinted')}
 z={'session':s['id'],'startCursor':s['cursor'],'steps':[]}
 math_home(p)
 if loc(p,'topicResume').count() and loc(p,'topicResume').first.is_enabled():click('topicResume')
 for i in range(12):
  cur=p.evaluate("()=>typeof playerTask==='function'&&playerTask()?playerTask().id:null")
  z['steps'].append({'id':cur,'controls':controls(p)})
  if cur in wanted:
   v=work()
   if not v['active'].startswith('variation:') and loc(p,'competitionIndependentVariation').count():click('competitionIndependentVariation');v=work()
   if v['active'].startswith('variation:') and v['scopes'][v['active']]['answerState']=='correct':
    z['before']=v;z['beforeShot']=snap(p,'pd-saved-variant');break
  q=loc(p,'topicPrevious')
  if q.count() and q.first.is_enabled():q.first.click();ready(p)
  else:break
 if 'before' not in z:return dict(z,status='NATIVE_CURSOR_NOT_REACHED')
 p.reload(wait_until='domcontentloaded');ready(p)
 if loc(p,'topicResume').count() and loc(p,'topicResume').first.is_enabled():click('topicResume')
 cur=work()
 if cur['id']==z['before']['id'] and not cur['active'].startswith('variation:') and loc(p,'competitionIndependentVariation').count():click('competitionIndependentVariation');cur=work()
 z['after']=cur;z['shot']=snap(p,'pd-variant-after-reload');z['scopeExact']=cur['id']==z['before']['id'] and cur['scopes'][z['before']['active']]==z['before']['scopes'][z['before']['active']]
 z['oldExact']=oldext==raw(KEY)['competition']['extensions'] and oldmain==raw(KEY)['competition']['attempts'] and retained(old.get('rtm1',{}).get('eventsById',{}),events(KEY)) and retained(r0,events(RKEY))
 return z
def due_wrong_independent():
 # Resume original W01 archive before unsubmitted D008, keep authentic historic error times and choose no pinyin before task.
 p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(p)
 prior=events(RKEY);wrong=[e for e in prior.values() if e.get('type')=='attempt' and e.get('correct') is False]
 assert wrong and all(e.get('week')==1 and e.get('errorType')=='information' for e in wrong)
 assert not any(e.get('questionId')=='R2-D008-SUP-Q1' and e.get('type')=='attempt' for e in prior.values())
 z={'wrong':wrong,'now':int(time.time()*1000),'beforeReport':rdstate(p)['report']}
 reading_home(p);rdclick('rdParent')
 q=loc(p,'rdSettingsUnlock')
 if q.count() and q.first.is_enabled():q.first.click();rdready(p)
 q=[v for v in p.locator('#app button:visible').all() if rdclean(v)=='无拼音'];assert len(q)==1 and q[0].is_enabled(),controls(p)
 q[0].click();rdready(p)
 z['settings']=rdstate(p)['snapshot']['settings'];z['settingsUI']=cap('no-pinyin-before-remediation')
 reading_home(p);rdclick('rdParent');z['recommendation']=rdstate(p)['report']['recommendation']
 assert z['recommendation']['materialId']=='R2-D008-SUP' and z['recommendation']['errorType']=='information'
 rdclick('rdRemediate')
 if loc(p,'rdPanelAll').count():rdclick('rdPanelAll')
 z['story']=cap('new-week2-story')
 if loc(p,'rdReadDone').count():rdclick('rdReadDone')
 c=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c.question?.id,material:c.material?.id,week:c.material?.week}}");assert c['id']=='R2-D008-SUP-Q1' and c['week']==2,c
 z['identity']=c;z['prompt']=cap('new-week2-question');z['derivation']='原文：用圆点标出饮水处，用方框标出教室。圆点表示饮水处；教室对应方框；未说走廊终点。'
 q=[a for a in loc(p,'rdPick').all() if rdclean(a)=='饮水处'];assert len(q)==1
 q[0].click();rdclick('rdSubmit');rdready(p)
 a=[e for k,e in events(RKEY).items() if k not in prior and e.get('type')=='attempt'];assert len(a)==1 and a[0]['correct'] and a[0]['questionId']==c['id'],a
 z['attempt']=a[0];z['after']=cap('new-week2-correct');z['oldExact']=retained(prior,events(RKEY));z['reportAfter']=rdstate(p)['report']
 return z
def pd_previous_exact():
 ready_profile(p);old=raw(KEY);r0=events(RKEY);s=old['topicPractice']['session'];oldext=old['competition']['extensions'];oldmain=old['competition']['attempts']
 z={'session':s['id'],'cursor':s['cursor'],'steps':[]};assert s['id']=='1796007506254-qo5vc3' and len(s['items'])==6
 wanted='COMP-A09CC160'
 def find_variant(label):
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  for i in range(6):
   cur=p.evaluate("()=>playerTask()?.id||null");z['steps'].append({'label':label,'id':cur})
   if cur==wanted:
    v=work()
    if not v['active'].startswith('variation:') and loc(p,'competitionIndependentVariation').count():click('competitionIndependentVariation');v=work()
    assert v['scopes']['variation:condition-transfer']['answerState']=='correct',v
    return v
   q=loc(p,'topicPrevious');assert q.count() and q.first.is_enabled(),controls(p)
   q.first.click();ready(p)
  raise AssertionError('saved variant not reached')
 z['before']=find_variant('before');z['beforeShot']=snap(p,'pd-before-refresh')
 p.reload(wait_until='domcontentloaded');ready(p)
 # Normal resume can return to first incomplete task; re-open the exact previously answered variant via visible previous only.
 v=p.evaluate("()=>typeof playerTask==='function'?playerTask()?.id:null")
 if v==wanted:
  z['after']=work()
  if not z['after']['active'].startswith('variation:') and loc(p,'competitionIndependentVariation').count():click('competitionIndependentVariation');z['after']=work()
 else:z['after']=find_variant('after')
 z['afterShot']=snap(p,'pd-after-refresh')
 z['scopeExact']=z['before']['id']==z['after']['id'] and z['before']['scopes']['variation:condition-transfer']==z['after']['scopes']['variation:condition-transfer']
 z['eventsExact']=oldext==raw(KEY)['competition']['extensions'] and oldmain==raw(KEY)['competition']['attempts'] and retained(old.get('rtm1',{}).get('eventsById',{}),events(KEY)) and retained(r0,events(RKEY))
 return z
def actual_read_retry():
 # Continue real W01 remediation archive; new course material, no previous answers replayed.
 p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(p)
 prior=events(RKEY);z={'beforeReport':rdstate(p)['report']}
 assert not any(e.get('questionId')=='R2-S08-1' and e.get('type')=='attempt' for e in prior.values())
 reading_home(p);rdclick('rdPlan')
 q=p.locator('[data-action=rdStart][data-day="8"]:visible');assert q.count() and q.first.is_enabled();q.first.click();rdready(p)
 if loc(p,'rdPanelAll').count():rdclick('rdPanelAll')
 z['story']=cap('retry-new-story')
 if loc(p,'rdReadDone').count():rdclick('rdReadDone')
 c=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c.question?.id,prompt:c.question?.prompt,options:c.question?.options}}")
 z['identity']=c;assert c['id']=='R2-S08-1' and not any(e.get('questionId')==c['id'] and e.get('type')=='attempt' for e in prior.values())
 z['before']=cap('retry-first-prompt')
 opts=loc(p,'rdPick').all();assert len(opts)==3
 # Intentional incorrect stimulus, not independent correctness credit. Answer derived from safe route/time/visibility conditions.
 txt=[rdclean(a) for a in opts];z['options']=txt
 good=[a for a in opts if '山坡' in rdclean(a)]
 assert len(good)==1,txt
 bad=[a for a in opts if '屋顶' in rdclean(a)];assert len(bad)==1,txt
 bad[0].click();rdclick('rdSubmit')
 z['wrong']=[e for k,e in events(RKEY).items() if k not in prior and e.get('type')=='attempt'];z['wrongUI']=cap('retry-first-wrong')
 assert len(z['wrong'])==1 and not z['wrong'][0]['correct'] and z['wrong'][0]['first']
 # Only native access support after first submission.
 z['support']=[]
 for action in ('rdSpeakAll','rdSpeakSentence'):
  a=loc(p,action)
  if a.count() and a.first.is_enabled():a.first.click();rdready(p);z['support'].append(action);break
 if not z['support']:
  q=loc(p,'rdChar')
  if q.count() and q.first.is_enabled():q.first.click();rdready(p);z['support'].append('rdChar')
 if not z['support']:
  q=p.get_by_text('显示拼音',exact=True)
  if q.count() and q.first.is_visible():q.first.click();rdready(p);z['support'].append('pinyin')
 z['helpUI']=cap('retry-access')
 good=[a for a in loc(p,'rdPick').all() if '山坡' in rdclean(a)];assert len(good)==1
 good[0].click();rdclick('rdSubmit')
 z['attempts']=[e for k,e in events(RKEY).items() if k not in prior and e.get('type')=='attempt'];z['after']=cap('retry-correct');z['oldExact']=retained(prior,events(RKEY))
 return z
def support_diagnostic_actual():
 # Already saved wrong original RTM task: no repeat first submission.
 key='tianle_amc8_qa_normal_rc79_v1';p.goto(PUB+'qa/normal/index.html',wait_until='domcontentloaded');ready(p)
 base=raw(key);z={'before':base}
 q=p.locator('#app summary').filter(has_text='家长查看').first
 if loc(p,'progress').count()==0 and q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 click('progress')
 q=p.locator('[data-math-support-queue] [data-action=rtmReview]:visible');assert q.count()==1;q.click();ready(p)
 click('rtmReturn')
 z['current']=cap('support-current');a=active(p);z['active']=a
 if loc(p,'rtmDiagnostic').count() and loc(p,'rtmDiagnostic').first.is_enabled():
  click('rtmDiagnostic');z['probe']=active(p);z['probeUI']=cap('diagnostic-probe')
  opts=loc(p,'rtmChoice')
  if opts.count():
   bad=p.locator('[data-action=rtmChoice][data-value=wrong1]:visible')
   if bad.count():bad.first.click();click('rtmSubmit');z['probeSubmitted']=active(p);z['probeFeedback']=cap('diagnostic-feedback')
  elif p.locator('[data-rtm-input]:visible').count():
   p.locator('[data-rtm-input]:visible').first.fill('99999');click('rtmSubmit');z['probeSubmitted']=active(p);z['probeFeedback']=cap('diagnostic-feedback')
 else:return dict(z,status='NATIVE_DIAGNOSTIC_NOT_AVAILABLE')
 z['afterProbe']=raw(key)
 if loc(p,'rtmBack').count():click('rtmBack')
 else:p.goto(PUB+'qa/normal/index.html',wait_until='domcontentloaded');ready(p)
 q=p.locator('#app summary').filter(has_text='家长查看').first
 if loc(p,'progress').count()==0 and q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 click('progress');z['parent']=cap('diagnostic-parent')
 z['projection']=p.evaluate("""()=>[...document.querySelectorAll('[data-math-independent-errors],[data-math-support-queue]')].map(e=>({text:e.innerText,links:[...e.querySelectorAll('[data-action]')].map(q=>({action:q.dataset.action,id:q.dataset.id,text:q.innerText}))}))""")
 z['after']=raw(key);return z
def current_version_boundary():
 # Current receipt and actual visible precedence; no change to public product.
 p.goto(PUB,wait_until='domcontentloaded');p.wait_for_function("Boolean(document.querySelector('[data-home-hub]'))",timeout=30000)
 z={'home':cap('current-release-home'),'footer':p.locator('footer').inner_text()}
 q=p.locator('footer details summary')
 if q.count():q.first.click()
 z['expanded']=p.locator('footer').inner_text();z['links']=p.locator('footer a').evaluate_all("xs=>xs.map(a=>({text:a.innerText,url:a.href}))")
 z['official']=p.request.get(PUB+'amc8-g1-release.json').json();z['w1']=p.request.get(PUB+'muse/rc79/manifest.json').json()
 return z
def legacy_role_exact():
 # Historical native evidence inherited. Only capture a currently reachable G role on actual normal entry and legal subsequent roles; no forced qualification.
 p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p)
 z={'home':cap('role-home'),'steps':[]}
 q=p.locator('#app summary').filter(has_text='家长查看').first
 if loc(p,'knowledge').count()==0 and q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 click('knowledge')
 p.locator('[data-action=network][data-code=S02]:visible').first.click();ready(p);z['network']=cap('role-network')
 z['roleControls']=p.evaluate("""()=>[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled}))""")
 return z
def invariant_proof_native():
 # Actual current normal S02.05 proof; independently derive reachable/minimal via BFS from visible task data.
 from collections import deque
 from itertools import combinations
 p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p)
 z={'roles':[]}
 def btn(a,**attrs):
  q=p.locator('#app [data-action='+a+']'+''.join('[data-'+k+'="'+str(v)+'"]' for k,v in attrs.items())+':visible')
  assert q.count()==1,(a,attrs,q.count());q.click();ready(p)
 def nav(role):
  if loc(p,'knowledge').count()==0:
   if loc(p,'next').count():click('next')
   elif loc(p,'home').count():loc(p,'home').first.click();ready(p)
  if loc(p,'knowledge').count()==0:
   q=p.locator('#app summary').filter(has_text='家长查看').first
   if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
  if loc(p,'knowledge').count():click('knowledge')
  q=p.locator('[data-action=network][data-code=S02]:visible')
  if q.count():q.first.click();ready(p)
  q=p.locator('[data-action=networkSkill][data-code="S02.05"]:visible')
  if q.count():q.first.click();ready(p)
  q=p.locator('[data-action=joint][data-code="J-S02-05-'+role+'"]:visible')
  if not q.count() or not q.first.is_enabled():return False
  q.first.click();ready(p);return True
 def moves(colors,rule):
  n=len(colors)
  for i,j in combinations(range(n),2):
   if rule in ('swapAdjacent','adjacentFlip') and j!=i+1:continue
   a=list(colors)
   if rule=='swapAdjacent':a[i],a[j]=a[j],a[i]
   else:
    for k in (i,j):a[k]='蓝' if a[k]=='红' else '红'
   yield (i,j),tuple(a)
  if rule=='flipOne':
   for i in range(n):
    a=list(colors);a[i]='蓝' if a[i]=='红' else '红';yield (i,),tuple(a)
 def proof(role):
  if not nav(role):return {'role':role,'status':'NOT_REACHABLE_NATIVE_ENTRY'}
  t=p.evaluate("()=>{let t=taskNow();return t&&{id:t.id,rule:t.rule,kind:t.kind,coins:t.coins,goal:t.goal,minOps:t.minOps,prompt:t.prompt,joint:{kind:t.joint.kind,params:{operator:t.joint.params.operator,unitPrice:t.joint.params.unitPrice,fee:t.joint.params.fee,capacity:t.joint.params.capacity,plans:t.joint.params.plans}}}}")
  if not t:return {'role':role,'status':'NATIVE_GATE','ui':cap('role-gate-'+role)}
  assert t['id']=='J-S02-05-'+role and t['kind']=='proof',t
  init=tuple(q['color'] for q in t['coins']);goal=tuple(t['goal']);rule=t['rule']
  assert rule in ('swapAdjacent','adjacentFlip','flipPair','flipOne')
  # BFS position/color state only, no product reachable or grading helpers.
  seen={init:[]};que=deque([init])
  while que:
   a=que.popleft()
   for ij,v in moves(a,rule):
    if v not in seen:seen[v]=seen[a]+[ij];que.append(v)
  reachable=goal in seen;path=seen.get(goal,[]);minimum=len(path) if reachable else None
  d={'role':role,'task':t,'reachable':reachable,'minimum':minimum,'reachableStates':len(seen),'path':path,'initial':cap('proof-'+role+'-start')}
  # Independent path for impossible case to demonstrate invariant, not infer failure from one try.
  if reachable:
   if len(path)<t['minOps']:return dict(d,status='MINIMUM_VS_REQUIRED_OPERATIONS_CONFLICT')
  else:
   state=init
   for _ in range(t['minOps']):
    ij,state=next(moves(state,rule));path.append(ij)
  states=[init];a=init
  for ij in path:
   q=p.locator('[data-action=invariantCoin]:visible').all()
   assert len(q)==len(a)
   ids=[q[i].get_attribute('data-id') for i in ij]
   for id in ids:btn('invariantCoin',id=id)
   btn('invariantRun')
   a=next(v for j,v in moves(a,rule) if j==tuple(ij));states.append(a)
  d['states']=states
  for i,a in enumerate(states):
   for k,n in [('total',len(a)),('red',a.count('红'))]:
    for _ in range(n):btn('invariantLedger',row=i,key=k,delta=1)
   btn('invariantLedgerParity',row=i,value='odd' if a.count('红')%2 else 'even')
  btn('invariantVerdict',value='reachable' if reachable else 'unreachable')
  if not reachable:
   for i,colors in enumerate([('红',),('蓝',)] if rule=='flipOne' else [('红','红'),('红','蓝'),('蓝','蓝')]):
    for q in p.locator('[data-action=invariantProbeCoin][data-row="'+str(i)+'"]:visible').all():
     btn('invariantProbeCoin',row=i,id=q.get_attribute('data-id'))
    btn('invariantProbeRun',row=i)
    delta=0 if rule=='swapAdjacent' else len(colors)-2*colors.count('红')
    btn('invariantProbeDelta',row=i,value=delta)
   for k in ['total']+(['red','redParity'] if rule=='swapAdjacent' else [] if rule=='flipOne' else ['redParity']):btn('invariantQuantity',value=k)
  qp=t['joint']['params'];qty=goal.count('红') if reachable else 0
  def cost(price,fee):return qty*price+fee if qty else 0
  op=qp['operator'];vals={'quantity':qty}
  if op=='extended-cover':
   packs=(qty+qp['capacity']-1)//qp['capacity'];vals.update(packages=packs,unused=packs*qp['capacity']-qty)
  elif op=='extended-offers':
   plan=min(qp['plans'],key=lambda x:cost(x['unitPrice'],x['fee']));vals.update(cost=cost(plan['unitPrice'],plan['fee']),plan=plan['id'])
  elif op=='extended-counter':vals.update(cost=cost(qp['unitPrice'],qp['fee']),reason='conditions')
  else:vals.update(cost=cost(qp['unitPrice'],qp['fee']))
  for k,v in vals.items():
   if k=='plan':btn('jointPlan',value=v)
   elif k=='reason':btn('jointExtendedReason',value=v)
   else:
    q=p.locator('[data-joint-field="'+k+'"]:visible');assert q.count()==1,(k,vals);q.fill(str(v));ready(p)
  # Only impossible G requires actual wrong rationale rejection then valid proof; this is behavior not independent answer credit.
  before=raw(KEY)
  if not reachable and role=='G':
   btn('invariantProof',value='failure');click('check');d['invalidProof']=cap('proof-wrong-rationale')
   d['invalidRecords']=raw(KEY).get('attempts',[])[len(before.get('attempts',[])):]
  btn('invariantProof',value='path' if reachable else 'count' if rule=='swapAdjacent' else 'parity')
  d['validProof']=cap('proof-ready-'+role);click('check')
  d['feedback']=cap('proof-feedback-'+role);d['records']=raw(KEY).get('attempts',[])[len(before.get('attempts',[])):]
  return d
 for role in ('G','I1','I2','C'):
  try:
   a=proof(role);z['roles'].append(a)
   if loc(p,'next').count() and loc(p,'next').first.is_enabled():click('next')
  except Exception as e:
   z['roles'].append({'role':role,'error':repr(e),'last':cap('proof-failure-'+role)});break
 # No time override, no D role qualification forced.
 return z
def f19_remaining():
 # No re-answer of already valid first attempts; inspect current actual story assets.
 day=int(os.environ['D_DAY']);p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(p)
 old=events(RKEY);z={'day':day,'beforeAttempts':[v for v in old.values() if v.get('type')=='attempt' and v.get('day')==day]}
 reading_home(p)
 if day==68:
  rdclick('rdParent')
  q=loc(p,'rdSettingsUnlock')
  if q.count() and q.first.is_enabled():q.first.click();rdready(p)
  q=[q for q in p.locator('#app button:visible').all() if rdclean(q)=='无拼音']
  if len(q)==1 and q[0].is_enabled():q[0].click();rdready(p)
  z['settings']=rdstate(p)['snapshot']['settings'];assert z['settings']['pinyin']=='none'
  reading_home(p)
 rdclick('rdPlan');q=p.locator('[data-action=rdStart][data-day="'+str(day)+'"]:visible');assert q.count() and q.first.is_enabled()
 q.first.click();rdready(p)
 if loc(p,'rdPanelAll').count():rdclick('rdPanelAll')
 # trigger actual lazy images by scrolling into viewport; wait for decode, not just src strings
 ims=p.locator('#app img:visible')
 for im in ims.all():
  im.scroll_into_view_if_needed(timeout=12000)
  try:im.evaluate("async e=>{await e.decode();return e.naturalWidth}")
  except Exception:pass
 z['images']=ims.evaluate_all("xs=>xs.map(e=>({src:e.src,alt:e.alt,width:e.naturalWidth,height:e.naturalHeight,complete:e.complete}))")
 z['story']=p.locator('.rd-story-text:visible').evaluate_all("""xs=>xs.map(e=>({text:e.innerText,html:e.outerHTML,clean:(()=>{let c=e.cloneNode(true);c.querySelectorAll('.rd-pinyin,[hidden]').forEach(x=>x.remove());return c.textContent.trim()})()}))""")
 z['storyShot']=snap(p,'f19-'+str(day)+'-decoded')
 if day==68:
  # Same assigned day, no prior exposure in this saved R-D archive. Earlier assisted probe used separate archive.
  assert not z['beforeAttempts']
  if loc(p,'rdReadDone').count():rdclick('rdReadDone')
  c=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c.question?.id,priorExposure:c.session.priorExposure[c.material.id],pinyinMode:c.session.pinyinMode}}")
  assert c['id']=='R2-S68-1' and not c['priorExposure'] and c['pinyinMode']=='none',c
  z['prompt']=cap('f19-mirror-before');z['derivation']='3×4方格，中轴在第二和第三列之间，列c映射5−c，补右上、第二行第三列、右下。'
  for i in (3,6,11):
   q=p.locator('[data-action=rdWpCell][data-index="'+str(i)+'"]:visible');assert q.count()==1;q.click();rdready(p)
  rdclick('rdSubmit')
  z['newAttempts']=[e for k,e in events(RKEY).items() if k not in old and e.get('type')=='attempt'];z['after']=cap('f19-mirror-result')
  assert len(z['newAttempts'])==1 and z['newAttempts'][0]['correct']
 else:z['newAttempts']=[e for k,e in events(RKEY).items() if k not in old and e.get('type')=='attempt'];assert not z['newAttempts']
 z['oldExact']=retained(old,events(RKEY));return z
def delayed_role_gate():
 # Real archive from G/I1/I2/C, no time or storage edits. Observe only actual D entry/eligibility.
 p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p)
 before=raw(KEY);records=before['jointProgress']['J-S02-05']['records']
 assert {a['jointFacts']['kind'] for a in records}=={'G','I1','I2','C'}
 z={'beforeRecords':records,'now':int(time.time()*1000),'I2At':max(a['submittedAt'] for a in records if a['jointFacts']['kind']=='I2')}
 q=p.locator('#app summary').filter(has_text='家长查看').first
 if loc(p,'knowledge').count()==0 and q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 click('knowledge')
 p.locator('[data-action=network][data-code=S02]:visible').first.click();ready(p)
 p.locator('[data-action=networkSkill][data-code="S02.05"]:visible').first.click();ready(p)
 z['network']=cap('delay-role-network')
 q=p.locator('[data-action=joint][data-code="J-S02-05-D"]:visible')
 z['gate']={'count':q.count(),'enabled':q.first.is_enabled() if q.count() else False,'text':q.first.inner_text() if q.count() else None}
 if q.count() and q.first.is_enabled():
  q.first.click();ready(p);z['entry']=cap('actual-D-entry')
  z['task']=p.evaluate("()=>{let t=taskNow();return t&&{id:t.id,rule:t.rule,kind:t.kind,coins:t.coins,goal:t.goal,minOps:t.minOps,prompt:t.prompt,joint:{kind:t.joint.kind,params:{operator:t.joint.params.operator,unitPrice:t.joint.params.unitPrice,fee:t.joint.params.fee,capacity:t.joint.params.capacity,plans:t.joint.params.plans}}}}")
 z['oldExact']=raw(KEY)['jointProgress']['J-S02-05']['records']==records
 return z
def pd_cross_parent():
 # Actual saved D profile. No prior answers replayed. Native parent exit -> reading -> math -> other page read-only return.
 ready_profile(p);old=raw(KEY);r0=events(RKEY);z={'oldSession':old['topicPractice']['session']['id'],'steps':[]}
 math_home(p)
 q=p.locator('#app summary').filter(has_text='家长查看').first
 if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 if loc(p,'progress').count():click('progress')
 z['parent']=cap('pd-cross-parent')
 q=loc(p,'home')
 if q.count():q.first.click();ready(p)
 else:math_home(p)
 z['childReturn']=cap('pd-cross-child')
 reading_home(p);rdclick('rdParent');z['readingParent']=cap('pd-cross-reading-parent')
 if loc(p,'rdRemediate').count() and loc(p,'rdRemediate').first.is_enabled():
  rdclick('rdRemediate');z['review']=cap('pd-cross-reading-review')
 else:
  reading_home(p);z['reviewControls']=controls(p)
 # Existing D math session, real other page navigates and reads then closes, same history.
 ready_profile(p);z['mathReturn']=cap('pd-cross-math-return')
 c=p.context;q=c.new_page();q.set_default_timeout(18000)
 q.goto(PUB+'index.html#reading',wait_until='domcontentloaded')
 try:
  rdready(q);z['second']=q.locator('#app').inner_text()[:5000];z['secondReading']=q.evaluate("()=>localStorage.getItem('tianle_amc8_question_design_v1_reading_r1')")
 finally:q.close()
 p.reload(wait_until='domcontentloaded');ready(p);z['after']=cap('pd-cross-final')
 now=raw(KEY);z['sessionExact']=now['topicPractice']['session']['id']==z['oldSession'];z['attemptsExact']=now['competition']['attempts']==old['competition']['attempts'] and now['competition']['extensions']==old['competition']['extensions'];z['oldMathExact']=retained(old.get('rtm1',{}).get('eventsById',{}),events(KEY));z['oldReadingExact']=retained(r0,events(RKEY));return z
def geometry_counter():
 # F09 original geometry skill. Independent folding-frame derivation from visible task geometry, no grading oracle or forced gates.
 from collections import deque
 p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p)
 z={'roles':[]}
 def btn(a,**attrs):
  sel='[data-action="'+a+'"]'+''.join('[data-'+k+'="'+str(v)+'"]' for k,v in attrs.items())
  q=p.locator('#app button'+sel+':visible')
  if not q.count():q=p.locator('#app '+sel+':visible')
  assert q.count(),(a,attrs);q.first.click();ready(p)
 def entry(role):
  if loc(p,'knowledge').count()==0:
   q=p.locator('#app summary').filter(has_text='家长查看').first
   if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
  if loc(p,'knowledge').count():click('knowledge')
  q=p.locator('[data-action=network][data-code=G07]:visible')
  if q.count():q.first.click();ready(p)
  q=p.locator('[data-action=networkSkill][data-code="G07.02"]:visible')
  if q.count():q.first.click();ready(p)
  btn('joint',code='J-G07-02-'+role)
 def frames(net):
  fr={0:((0,0,1),(1,0,0),(0,1,0))};order=[0]
  neg=lambda a:tuple(-x for x in a)
  for i in order:
   n,u,v=fr[i]
   for j,xy in enumerate(net):
    if j in fr:continue
    dx,dy=xy[0]-net[i][0],xy[1]-net[i][1]
    if abs(dx)+abs(dy)!=1:continue
    fr[j]=(u,neg(n),v) if dx==1 else (neg(u),n,v) if dx==-1 else (v,u,neg(n)) if dy==1 else (neg(v),u,n)
    order.append(j)
  assert len(fr)==6 and len(set(f[0] for f in fr.values()))==6,(net,fr)
  return fr,order
 for role in ('G','I1','I2','C'):
  d={'role':role};z['roles'].append(d)
  try:
   entry(role)
   t=p.evaluate("()=>{let t=taskNow();return t&&{id:t.id,kind:t.kind,mode:t.mode,nets:t.nets,asked:t.asked,prompt:t.prompt,joint:{kind:t.joint.kind,params:t.joint.params}}}")
   assert t and t['id']=='J-G07-02-'+role and t['mode']=='solidLab',t
   d['task']=t;d['before']=cap('geom-'+role+'-initial');letters='ABCDEF'
   frs=[];opposites=[];qty=0
   for net in t['nets']:
    fr,order=frames(net);frs.append((fr,order));pairs={}
    for i,f in fr.items():pairs[letters[i]]=letters[next(j for j,g in fr.items() if tuple(-x for x in f[0])==g[0])]
    opposites.append(pairs)
    if t['kind']=='opposite':qty+=sum(letters.index(pairs[k])+1 for k in t['asked'])
    elif t['kind']=='match':qty+=letters.index(pairs['A'])+1
    else:raise AssertionError(t['kind'])
   d['derivation']={'normals':[a for a,o in frs],'oppositeFaces':opposites,'quantity':qty}
   qp=t['joint']['params'];cost=lambda pp,ff:qty*pp+ff if qty else 0
   op=qp['operator'];vals={'quantity':qty}
   if op=='extended-cover':
    packs=(qty+qp['capacity']-1)//qp['capacity'];vals.update(packages=packs,unused=packs*qp['capacity']-qty)
   elif op=='extended-offers':
    plan=min(qp['plans'],key=lambda a:cost(a['unitPrice'],a['fee']));vals.update(plan=plan['id'],cost=cost(plan['unitPrice'],plan['fee']))
   elif op=='extended-counter':vals.update(cost=cost(qp['unitPrice'],qp['fee']),reason='conditions')
   else:vals.update(cost=cost(qp['unitPrice'],qp['fee']))
   d['derivation']['invoice']=vals
   # Save independent geometry and calculations before any native feedback.
   (OUT/'geometry-derivation.json').write_text(json.dumps(z,ensure_ascii=False,indent=2))
   for i,(fr,order) in enumerate(frs):
    for k in order[1:]:
     for _ in range(3):btn('solidFold',index=i,id=letters[k],delta=30)
   for _ in range(8):btn('solidTurn',delta=1)
   btn('solidFlip')
   for _ in range(8):btn('solidTurn',delta=1)
   for i,pairs in enumerate(opposites):
    if t['kind']=='match':
     for k in letters:btn('solidFace',index=i,side='net',id=k);btn('solidFace',index=i,side='solid',id=k)
    else:
     for k in t['asked']:btn('solidFace',index=i,side='solid',id=k);btn('solidFace',index=i,side='solid',id=pairs[k])
   for k,v in vals.items():
    if k=='plan':btn('jointPlan',value=v)
    elif k=='reason':continue
    else:
     q=p.locator('[data-joint-field="'+k+'"]:visible');assert q.count()==1,(k,vals);q.fill(str(v));ready(p)
   base=raw(KEY);n=len(base.get('attempts',[]))
   if role=='C':
    opts=loc(p,'jointExtendedReason').all();d['reasonOptions']=[{'value':q.get_attribute('data-value'),'text':q.inner_text()} for q in opts]
    bad=[q for q in opts if q.get_attribute('data-value')!='conditions'];assert bad
    bad[0].click();ready(p);click('check');d['badFeedback']=cap('geom-C-wrong-reason');d['badRecords']=raw(KEY).get('attempts',[])[n:]
    assert d['badRecords'] and d['badRecords'][-1]['gradingResult']=='incorrect',d['badRecords']
    btn('jointExtendedReason',value='conditions')
   d['ready']=cap('geom-'+role+'-ready');click('check')
   d['records']=raw(KEY).get('attempts',[])[n:];d['feedback']=cap('geom-'+role+'-feedback')
   assert d['records'] and d['records'][-1]['gradingResult']=='correct',d['records']
   if loc(p,'next').count():click('next')
  except Exception as e:
   d['error']=repr(e);d['last']=cap('geom-'+role+'-error');break
 return z
def pd_final_chain():
 # Same original P-D archive after parent/read-only cross-tab journey. Finish actual graphic variant return, no re-answer.
 ready_profile(p);base=raw(KEY);r0=events(RKEY);rstart=raw(RKEY)['session'];sid=base['topicPractice']['session']['id'];assert sid=='1796007506254-qo5vc3'
 wanted='COMP-1B5050FB'
 z={'session':sid,'readingSession':rstart['id'],'steps':[]}
 def reach(label):
  math_home(p);q=loc(p,'topicResume');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
  for _ in range(8):
   v=work();z['steps'].append({'label':label,'id':v['id'],'scope':v['active']})
   if v['id']==wanted:
    if not v['active'].startswith('variation:') and loc(p,'competitionIndependentVariation').count():click('competitionIndependentVariation');v=work()
    assert v['active'].startswith('variation:') and v['scopes'][v['active']]['answerState']=='correct',v
    return v
   q=loc(p,'topicPrevious');assert q.count() and q.first.is_enabled(),controls(p);q.first.click();ready(p)
  raise AssertionError('target not reached via native previous')
 def figure():
  return p.evaluate("""()=>[...document.querySelectorAll('#app svg')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,text:e.textContent,rect:e.getBoundingClientRect().toJSON()}))""")
 z['before']=reach('first');z['beforeFigure']=figure();z['beforeUI']=cap('pd-saved-graphic-before')
 click('topicExit')
 z['exit']=cap('pd-native-exit')
 # Child resumes the previously started remedial reading session, not a replay of completed items.
 reading_home(p);q=loc(p,'rdResume');assert q.count() and q.first.is_enabled();q.first.click();rdready(p)
 z['readingResume']=cap('pd-child-review-resumed');s=rdstate(p)['snapshot']['session'];assert s['id']==rstart['id'];z['readingRestored']=s
 q=loc(p,'home');assert q.count() and q.first.is_enabled();q.first.click();ready(p)
 z['mathReturn']=cap('pd-math-native-return')
 z['after']=reach('second');z['afterFigure']=figure();z['afterUI']=cap('pd-saved-graphic-after')
 # Refresh already answered state and re-open without new submission.
 p.reload(wait_until='domcontentloaded');ready(p);z['refresh']=reach('refresh')
 z['refreshFigure']=figure();z['refreshUI']=cap('pd-saved-graphic-refresh')
 scope=z['before']['active'];z['scopeExact']=z['before']['scopes'][scope]==z['after']['scopes'][scope]==z['refresh']['scopes'][scope]
 z['stable']=all(z['before']['scopes'][scope].get(k)==z['after']['scopes'][scope].get(k)==z['refresh']['scopes'][scope].get(k) for k in ('input','help','answerState','lastSubmissionKey','attemptIds'))
 z['oldMathExact']=retained(base.get('rtm1',{}).get('eventsById',{}),events(KEY));z['oldReadingExact']=retained(r0,events(RKEY));z['attemptsExact']=base['competition']['attempts']==raw(KEY)['competition']['attempts'] and base['competition']['extensions']==raw(KEY)['competition']['extensions']
 return z
def read_packet():
 d=config((ROOT/'index.html').read_text())['reading']['data'][0];j=json.loads(unpack(d,lambda n:(ROOT/n).read_bytes()))
 # Capture only current structural fields required by original reading count/coverage assertions.
 z={'keys':list(j),'packet':d,'collections':{}}
 for k,v in j.items():
  if isinstance(v,list):z['collections'][k]={'size':len(v),'sampleKeys':list(v[0]) if v and isinstance(v[0],dict) else None}
  elif isinstance(v,dict):z['collections'][k]={'size':len(v),'sampleKeys':list(v)[:8]}
 (OUT/'reading-packet-current.json').write_text(json.dumps(j,ensure_ascii=False))
 return z
try:
 with sync_playwright() as pw:
  browser=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  kw={'viewport':{'width':1024,'height':768},'has_touch':True,'accept_downloads':True}
  q=list(Path('/tmp/d-latest').rglob('*-storage.json'))
  if q:
   if CASE in ('duewrong','dueind'):
    q=[a for a in q if a.name==os.environ['D_ARCHIVE']+'-storage.json']
   assert len(q)==1,q;kw['storage_state']=json.loads(q[0].read_text())
   if CASE in ('duewrong','dueind'):
    for origin in kw['storage_state']['origins']:
     assert origin['origin'].startswith('http://127.0.0.1:');origin['origin']='https://dsp233.github.io'
  if CASE=='pdchain':kw.update(record_video_dir=str(OUT/'video'),record_video_size={'width':1024,'height':768})
  ctx=browser.new_context(**kw)
  if CASE=='gate':
   ctx.add_init_script("""(()=>{window.__d2speech=[];let s=window.speechSynthesis;if(!s)return;for(let k of ['speak','cancel','pause','resume']){let f=s[k].bind(s);s[k]=function(...a){window.__d2speech.push({action:k,text:a[0]?.text||null});return f(...a)}}})()""")
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)));p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '草稿' in d.message or '家长' in d.message else d.dismiss())
  x['identityBefore']=ident()
  if CASE in ('reading','parent','layout','pinyin','due','archiveparent','zoom','dx'):
   ready_profile(p);m=events(KEY);rb=events(RKEY)
  section(CASE,{'reading':reading_access,'sketch':sketch_download,'gate':gate,'viewport':viewport,'parent':parent,'packet':read_packet,'layout':reading_layout,'export':export_exact_sketch,'pinyin':pinyin_target,'due':review_due,'archiveparent':archive_parent,'oldapi':old_api,'identity':identity_footer,'zoom':zoom_pinyin,'isolation':qa_isolation,'dx':dx_and_remediation,'source':source_boundary,'markers':isolation_markers,'family':family_three,'release':release_visible,'crosssketch':cross_sketch,'variantstate':variant_saved,'familyresume':family_resume_exact,'nolocks':concurrent_no_locks,'firsttask':first_task,'ax':visual_access,'firstresume':first_task_resume,'coursecompare':reading_review_compare,'firstmath':first_math_only,'variantrefresh':variant_refresh,'f19':f19_story,'f19resume':f19_resume_grid,'pdresume':pd_resume_variant,'themeclose':theme_closed_reopen,'supportprojection':support_projection,'duewrong':due_wrong_history,'pdback':pd_back_from_completion,'dueind':due_wrong_independent,'pdprev':pd_previous_exact,'readretry':actual_read_retry,'supportdiag':support_diagnostic_actual,'rolepath':legacy_role_exact,'proofnative':invariant_proof_native,'f19remain':f19_remaining,'delaygate':delayed_role_gate,'pdcross':pd_cross_parent,'geometry':geometry_counter,'pdchain':pd_final_chain}[CASE])
  if CASE in ('reading','parent','layout','pinyin','due','archiveparent','zoom','dx'):
   ready_profile(p);x['oldMathExact']=retained(m,events(KEY));x['oldReadingExact']=retained(rb,events(RKEY))
  x['identityAfter']=ident();ctx.storage_state(path=str(OUT/'d2-final-internal-storage.json'));ctx.close();browser.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:
 srv.shutdown();(OUT/'d2-final-internal.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_FINAL_INTERNAL '+json.dumps({'case':CASE,'errors':x['errors'],'checks':list(x['checks'])},ensure_ascii=False),flush=True)
