"""FIX2-FAMILY-04 remaining malformed source isolation.
Use the original three-source QA-normal browser archive, no new submissions.
Each test fork adds a single synthetic malformed record/attempt; existing source records stay untouched."""
import copy,hashlib,json,os,time,traceback
from pathlib import Path
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
KEYQ='tianle_amc8_qa_normal_rc79_v1'
route=PUB+'qa/normal/index.html'
x={'formal':FORMAL,'engine':ENGINE,'cases':[],'errors':[]}
def save(): (OUT/'d2-family-malformed.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def getstate(st):
 return next(v for o in st['origins'] for v in o['localStorage'] if v['name']==KEYQ)
def mutate(base,kind):
 d=copy.deepcopy(base); mark='D2-MALFORMED-'+kind
 if kind=='legacy':
  row=copy.deepcopy(d['attempts'][0]);row.update(id=mark,taskInstanceId=mark,skillIds='javascript:void(0)')
  d['attempts'].append(row)
 elif kind=='competition':
  row=copy.deepcopy(d['competition']['attempts'][0]);row.update(taskId=mark,workId=mark,submissionKey=mark,recipe={'familyId':mark,'seed':'invalid','engine':3,'generatorRevision':3},signature='javascript:void(0)')
  row['order']=max(a.get('order',0) for a in d['competition']['attempts'])+1
  d['competition']['attempts'].append(row)
 else:
  rows=copy.deepcopy(list(d['rtm1']['eventsById'].values()));aid=mark
  for row in rows:
   row.update(eventId=aid+':'+str(row['sequence']),attemptId=aid,taskId=mark,taskEvidenceKey='javascript:void(0)')
   d['rtm1']['eventsById'][row['eventId']]=row
 return d,mark
def readraw():
 return p.evaluate("()=>Object.fromEntries(Array.from({length:localStorage.length},(_,i)=>localStorage.key(i)).map(k=>[k,localStorage.getItem(k)]))")
def parent():
 p.goto(route,wait_until='domcontentloaded');ready(p)
 if not loc(p,'topicStart').count():
  q=p.locator('[data-action=home]:visible')
  if q.count():q.first.click();ready(p)
 q=p.locator('#app summary').filter(has_text='家长查看').first
 if q.count() and not q.evaluate('e=>e.parentElement.open'):q.click();ready(p)
 click('progress')
 for q in p.locator('[data-legacy-math-records] summary,[data-competition-math-records] summary').all():
  if not q.evaluate('e=>e.parentElement.open'):q.click()
 return p.evaluate("""()=>({sections:[...document.querySelectorAll('[data-math-independent-errors],[data-math-support-queue],[data-legacy-math-records],[data-competition-math-records]')].map(e=>({text:e.innerText,html:e.outerHTML,links:[...e.querySelectorAll('[data-action],a')].map(q=>({action:q.dataset.action||null,id:q.dataset.id||null,text:q.innerText,href:q.getAttribute('href')}))})),text:document.querySelector('#app').innerText,unsafe:[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>/^\\s*(javascript|data):/i.test(h))})""")
def exact(base,after):
 return {'legacy':all(v in after.get('attempts',[]) for v in base['attempts']),'competition':all(v in after.get('competition',{}).get('attempts',[]) for v in base['competition']['attempts']),'rtm':all(after.get('rtm1',{}).get('eventsById',{}).get(k)==v for k,v in base['rtm1']['eventsById'].items())}
try:
 a=next(Path('/tmp/d-latest').rglob('d2-final-internal-storage.json'));st=json.loads(a.read_text());x['archiveSHA256']=hashlib.sha256(a.read_bytes()).hexdigest();base=json.loads(getstate(st)['value'])
 assert len(base['attempts'])==1 and len(base['competition']['attempts'])==1 and len(base['rtm1']['eventsById'])==3
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  for kind in ('baseline','legacy','competition','rtm'):
   z={'kind':kind,'errors':[],'console':[]};x['cases'].append(z);save()
   fixture=copy.deepcopy(st)
   d,mark=mutate(base,kind) if kind!='baseline' else (base,None)
   getstate(fixture)['value']=json.dumps(d,ensure_ascii=False,separators=(',',':'))
   ctx=b.new_context(viewport={'width':1024,'height':768},storage_state=fixture)
   p=ctx.new_page();p.set_default_timeout(15000);p.on('pageerror',lambda e:z['errors'].append(str(e)));p.on('console',lambda e:z['console'].append({'type':e.type,'text':e.text[:1500]}) if e.type in ('warning','error') else None)
   try:
    z['identityBefore']=ident2();z['fixtureMarker']=mark
    z['ui']=parent();z['screen']=cap('family-'+kind)
    after=readraw();z['oldExact']=exact(base,json.loads(after.get(KEYQ,'{}')));z['malformedPreservedKeys']=[k for k,v in after.items() if mark and mark in v];z['malformedInMain']=bool(mark and mark in after.get(KEYQ,''))
    z['sourceCounts']={'legacy':len(json.loads(after.get(KEYQ,'{}')).get('attempts',[])),'competition':len(json.loads(after.get(KEYQ,'{}')).get('competition',{}).get('attempts',[])),'rtm':len(json.loads(after.get(KEYQ,'{}')).get('rtm1',{}).get('eventsById',{}))}
    z['identityAfter']=ident2();ctx.storage_state(path=str(OUT/('family-'+kind+'-storage.json')))
   except Exception:z['errors'].append(traceback.format_exc())
   finally:
    try:
     z['failureSnapshot']=readraw() if z['errors'] else None
     if z['errors']:snap(p,'family-'+kind+'-error')
    except:pass
    ctx.close();save()
  b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
