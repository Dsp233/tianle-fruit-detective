"""Target only unsigned V3 current visual/leave semantics. Prior grade evidence is not rerun."""
from pathlib import Path
exec(Path('tools/r11-product/d-v3-public-natural-only-20261128.py').read_text().split('# Only uncovered public widths')[0].replace('fcef9785308363379b028129871c92700e1f93d4','4f963c0a68472a074b9d9df67fb168b1bcba48a4'))
import time
from urllib.request import urlopen
F=['J-G03-02','J-G03-03','J-G03-04','J-G05-01','J-S02-05','J-G07-02','J-A03-01']
rows=[]
def capture(p,tag):
 return {'text':p.locator('#app').inner_text()[:24000],'controls':controls(p),'html':p.locator('#app').inner_html()[:140000],'shot':snap(p,tag)}
def route(p,f):
 p.goto(URL,wait_until='domcontentloaded');ready(p)
 k=loc(p,'knowledge')
 if not k.count():
  s=p.locator('details.topic-parent > summary:visible')
  if s.count():s.first.click()
 k.first.click();ready(p)
 p.locator(f'[data-action=network][data-code="{f["regionId"]}"]:visible').first.click();ready(p)
 p.locator(f'[data-action=networkSkill][data-code="{f["primarySkillId"]}"]:visible').first.click();ready(p)
def ident(p):
 return {'url':p.url,'root':p.evaluate("()=>({title:document.title})"),'localEntrySha256':hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest(),'publicEntrySha256':hashlib.sha256(urlopen(PUB+'index.html?d2identity='+str(time.time_ns()),timeout=25).read()).hexdigest()}
def save():
 (OUT/'d2-native-residual.json').write_text(json.dumps({'engine':ENGINE,'rows':rows},ensure_ascii=False,indent=2))
with sync_playwright() as pw:
 browser=getattr(pw,ENGINE).launch()
 for fid in F:
  c=browser.new_context(locale='zh-CN',viewport={'width':1180,'height':900})
  p=c.new_page();p.set_default_timeout(10000)
  rec={'id':fid}
  try:
   p.goto(URL,wait_until='domcontentloaded');ready(p)
   f=p.evaluate("(id)=>window.__AMC8_JOINT.families.find(x=>x.id===id)",fid)
   rec['family']={'id':f['id'],'regionId':f['regionId'],'primarySkillId':f['primarySkillId'],'instances':[(i['id'],i.get('kind')) for i in f['instances']]}
   route(p,f)
   rec['menu']=capture(p,fid+'-menu')
   role='C' if fid in ['J-G07-02','J-A03-01'] else 'G'
   t=p.locator(f'[data-action=joint][data-code="{fid}-{role}"]:visible')
   t.first.click();ready(p)
   rec['observedId']=p.evaluate("()=>typeof taskNow==='function'?taskNow()?.id:null")
   rec['task']=capture(p,fid+'-'+role)
   rec['identity']=ident(p)
   rec['status']='OBSERVED' if rec['observedId']==fid+'-'+role and rec['identity']['localEntrySha256']==rec['identity']['publicEntrySha256'] else 'PARTIAL'
  except Exception as e:
   rec['status']='PARTIAL';rec['error']=str(e)
   try:rec['last']=capture(p,fid+'-last')
   except:pass
  finally:
   rows.append(rec);save();c.close()
 c=browser.new_context(locale='zh-CN',viewport={'width':1180,'height':900})
 p=c.new_page();p.set_default_timeout(10000)
 rec={'id':'M02'}
 try:
  math_home(p);select_scope(p,TARGETS['C'])
  g=get_new_group(p,{})
  choose_group(p,g)
  t=p.locator('[data-rtm-task]');o=t.locator('[data-action=rtmChoice]:visible')
  if o.count():o.first.click()
  else:t.locator('[data-rtm-input]:visible').fill('17')
  ready(p);rec['before']=active(p);rec['beforeUI']=capture(p,'m02-before');rec['eventsBefore']=state_report(p)['eventsById']
  dialogs=[]
  def reject(d):dialogs.append({'type':d.type,'message':d.message});d.dismiss()
  p.on('dialog',reject)
  back=loc(p,'rtmNext')
  if not back.count():back=loc(p,'rtmBack')
  if not back.count():raise RuntimeError('No actual leave control')
  rec['leaveControl']=back.first.inner_text();back.first.click(timeout=10000);ready(p)
  rec['dialogs']=dialogs;rec['leaveUI']=capture(p,'m02-leave')
  cancel=p.get_by_role('button',name=re.compile('取消|继续本题|留在本题|继续作答'))
  if cancel.count():cancel.first.click();ready(p);rec['clickedCancel']=True
  rec['after']=active(p);rec['afterUI']=capture(p,'m02-after');rec['eventsAfter']=state_report(p)['eventsById']
  rec['status']='OBSERVED'
 except Exception as e:
  rec['status']='PARTIAL';rec['error']=str(e)
  try:rec['last']=capture(p,'m02-last')
  except:pass
 finally:rows.append(rec);save();c.close();browser.close()
print('D2_RESIDUAL',[(r['id'],r.get('status'),r.get('observedId'),r.get('error','')[:120]) for r in rows],flush=True)
