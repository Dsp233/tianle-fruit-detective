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
   assert len(q)==1,q;kw['storage_state']=json.loads(q[0].read_text())
  ctx=browser.new_context(**kw)
  if CASE=='gate':
   ctx.add_init_script("""(()=>{window.__d2speech=[];let s=window.speechSynthesis;if(!s)return;for(let k of ['speak','cancel','pause','resume']){let f=s[k].bind(s);s[k]=function(...a){window.__d2speech.push({action:k,text:a[0]?.text||null});return f(...a)}}})()""")
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)));p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '草稿' in d.message or '家长' in d.message else d.dismiss())
  x['identityBefore']=ident()
  if CASE in ('reading','parent','layout','pinyin','due','archiveparent','zoom'):
   ready_profile(p);m=events(KEY);rb=events(RKEY)
  section(CASE,{'reading':reading_access,'sketch':sketch_download,'gate':gate,'viewport':viewport,'parent':parent,'packet':read_packet,'layout':reading_layout,'export':export_exact_sketch,'pinyin':pinyin_target,'due':review_due,'archiveparent':archive_parent,'oldapi':old_api,'identity':identity_footer,'zoom':zoom_pinyin,'isolation':qa_isolation}[CASE])
  if CASE in ('reading','parent','layout','pinyin','due','archiveparent','zoom'):
   ready_profile(p);x['oldMathExact']=retained(m,events(KEY));x['oldReadingExact']=retained(rb,events(RKEY))
  x['identityAfter']=ident();ctx.storage_state(path=str(OUT/'d2-final-internal-storage.json'));ctx.close();browser.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:
 srv.shutdown();(OUT/'d2-final-internal.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_FINAL_INTERNAL '+json.dumps({'case':CASE,'errors':x['errors'],'checks':list(x['checks'])},ensure_ascii=False),flush=True)
