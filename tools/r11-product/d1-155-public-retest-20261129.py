"""Independent public #155 retest; only the changed fullwidth slash input domain."""
from pathlib import Path
src=Path(__file__).with_name('d1-normalization-voice-delta-20261129.py').read_text()
prefix=src.split('# Only previously missing input normalization and actual repeat/stop/navigate speech controls.')[0]
prefix=prefix.replace('4f963c0a68472a074b9d9df67fb168b1bcba48a4','332d77be9616b0905cc20d55faf38bd7cffecde2')
prefix=prefix.replace("URL=f'http://127.0.0.1:{srv.server_port}/index.html#math'","URL='https://dsp233.github.io/tianle-fruit-detective/index.html#math'")
exec(prefix)
FORMAL='332d77be9616b0905cc20d55faf38bd7cffecde2'
BASE='https://dsp233.github.io/tianle-fruit-detective/'
PACKET='assets/final-integration/2e50943360ea281d8c1e0f19d7ae465422d4394d1ed36cf7b6d8602263596551.json'
def identity(p):
 out={}
 for n in ('index.html',PACKET):
  resp=p.request.get(BASE+n+'?d1identity='+str(time.time_ns()),timeout=60000)
  actual=hashlib.sha256(resp.body()).hexdigest();expected=hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
  out[n]={'status':resp.status,'actual':actual,'expected':expected}
  assert resp.ok and actual==expected,out
 return out
r=next(x for x in rows if int(x['caseId'].split('I')[-1])==11)
report={'formal':FORMAL,'engine':ENGINE,'case':r['caseId'],'scope':'Affected fullwidth slash only, no regrading; independent synthetic browser contexts','rows':[]}
with sync_playwright() as pw:
 b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
 for i,(value,valid) in enumerate([('５０／３',True),('50／3',True),('５０／０',False)]):
  c=b.new_context(viewport={'width':1024,'height':768});p=c.new_page();p.set_default_timeout(15000)
  x={'input':value,'expectedValid':valid}
  try:
   if i==0:report['publicBefore']=identity(p)
   x['taskId']=start(p,r)['taskId'];assert x['taskId']=='COMP-71C8D483',x
   x['mainTransit']=submit_main(p,11)
   click(p,'#app [data-action=competitionIndependentVariation]')
   scope=p.evaluate("()=>topicSession()?.items?.[0]?.draft?.work?.activeScopeId");assert scope.startswith('variation:'),scope
   x['mainBefore']=state(p,'main')
   ext=p.locator('details.competition-extension:visible').first
   inp=ext.locator('[data-competition-input="extension"]:visible');assert inp.count()==1
   inp.fill(value);x['before']=state(p,scope)
   ext.locator('[data-action=competitionExtensionCheck]:visible').first.click();ready(p)
   x['after']=state(p,scope);x['mainAfter']=state(p,'main');x['text']=ext.inner_text()
   assert x['mainBefore']==x['mainAfter'],'main changed'
   if valid:assert x['after']['answerState']=='correct' and x['after']['key'],x
   else:assert x['after']['answerState']!='correct' and not x['after']['key'],x
   x['pass']=True
  except Exception as e:x['pass']=False;x['error']=repr(e)
  finally:
   try:p.screenshot(path=str(OUT/f'155-{ENGINE}-{i}.png'),full_page=True)
   except Exception:pass
   report['rows'].append(x);print('D1_155 '+json.dumps(x,ensure_ascii=False),flush=True);c.close()
 c=b.new_context();p=c.new_page()
 try:report['publicAfter']=identity(p)
 except Exception as e:report['identityError']=repr(e)
 c.close();b.close()
srv.shutdown()
(OUT/f'd1-155-{ENGINE}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
assert report.get('publicBefore') and report.get('publicAfter') and all(x.get('pass') for x in report['rows']),report
