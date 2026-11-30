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
  if CASE in ('reading','parent','layout'):
   ready_profile(p);m=events(KEY);rb=events(RKEY)
  section(CASE,{'reading':reading_access,'sketch':sketch_download,'gate':gate,'viewport':viewport,'parent':parent,'packet':read_packet,'layout':reading_layout}[CASE])
  if CASE in ('reading','parent','layout'):
   ready_profile(p);x['oldMathExact']=retained(m,events(KEY));x['oldReadingExact']=retained(rb,events(RKEY))
  x['identityAfter']=ident();ctx.storage_state(path=str(OUT/'d2-final-internal-storage.json'));ctx.close();browser.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:
 srv.shutdown();(OUT/'d2-final-internal.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('D2_FINAL_INTERNAL '+json.dumps({'case':CASE,'errors':x['errors'],'checks':list(x['checks'])},ensure_ascii=False),flush=True)
