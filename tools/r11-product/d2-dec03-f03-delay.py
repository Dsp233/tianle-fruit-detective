"""F03 only: resume untouched G/I1/I2/C archive and complete real delayed D role.
No replay of prior roles, no simulated clock, no grading oracle."""
import os,json,time,hashlib,traceback
from pathlib import Path
D=Path('tools/r11-product')
OLD='167981868986a3ee8c63de294565c6055daa9b5e'
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'
src=(D/'d-r11-d2-residual-20261130.py').read_text().split('\ntry:\n with sync_playwright() as pw:')[0]
exec(src.replace(OLD,FORMAL))
src=(D/'d-r11-d2-final-internal-20261130.py').read_text().split('\ntry:\n with sync_playwright() as pw:')[0]
exec('\n'.join(src.splitlines()[3:]).replace("for role in ('G','I1','I2','C'):", "for role in ('D',):"))
x={'formal':FORMAL,'case':'F03-real-delay','engine':ENGINE,'checks':{},'errors':[]}
OUT=Path(os.environ.get('D_OUTPUT','r11-probe-output'));OUT.mkdir(parents=True,exist_ok=True)
archive=Path(os.environ['D_STORAGE'])
storage=json.loads(archive.read_text())
x['archiveSha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
assert any(o['origin']=='https://dsp233.github.io' for o in storage['origins']),storage['origins']
def verify():
 z={}
 for path in ('index.html','amc8/index.html','source/index.html','qa/index.html'):
  r=p.request.get(PUB+path+'?f03='+str(time.time_ns()),headers={'Cache-Control':'no-cache'})
  assert r.ok,(path,r.status)
  h=hashlib.sha256(r.body()).hexdigest()
  assert h==hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),path
  z[path]=h
 r=p.request.get(PUB+'amc8-g1-release.json?f03='+str(time.time_ns()))
 assert r.ok and r.json()['sourceSha']==FORMAL
 return z
try:
 with sync_playwright() as pw:
  kwargs={'headless':True}
  if ENGINE=='chromium':
   kwargs['args']=['--no-sandbox','--disable-dev-shm-usage']
   if os.getenv('D_CHROMIUM'):kwargs['executable_path']=os.environ['D_CHROMIUM']
  browser=getattr(pw,ENGINE).launch(**kwargs)
  ctx=browser.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=storage)
  p=ctx.new_page();p.set_default_timeout(18000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=verify()
  p.goto(PUB+'index.html#math',wait_until='domcontentloaded');ready(p)
  before=raw(KEY);records=before['jointProgress']['J-S02-05']['records']
  assert {a['jointFacts']['kind'] for a in records}=={'G','I1','I2','C'}
  i2=max(a['submittedAt'] for a in records if a['jointFacts']['kind']=='I2')
  now=int(time.time()*1000);browserNow=p.evaluate('Date.now()')
  x['timing']={'i2At':i2,'hostNow':now,'browserNow':browserNow,'elapsedMs':now-i2,'oldRecordCount':len(records)}
  assert now-i2>=86400000 and browserNow-i2>=86400000
  x['checks']['D']=invariant_proof_native()
  after=raw(KEY);allrec=after['jointProgress']['J-S02-05']['records']
  x['oldRecordsExact']=allrec[:len(records)]==records
  x['newRecords']=allrec[len(records):]
  x['beforeAttemptCount']=len(before.get('attempts',[]))
  x['newAttempts']=after.get('attempts',[])[x['beforeAttemptCount']:]
  x['identityAfter']=verify()
  ctx.storage_state(path=str(OUT/'f03-storage.json'))
  ctx.close();browser.close()
  assert x['oldRecordsExact'] and len(x['newRecords'])==1
  assert x['newRecords'][0]['jointFacts']['kind']=='D' and x['newRecords'][0]['gradingResult']=='correct'
except Exception:x['errors'].append(traceback.format_exc())
finally:
 srv.shutdown();(OUT/'f03.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
 print('F03 '+json.dumps({k:v for k,v in x.items() if k not in ('checks','newAttempts','newRecords')},ensure_ascii=False),flush=True)
