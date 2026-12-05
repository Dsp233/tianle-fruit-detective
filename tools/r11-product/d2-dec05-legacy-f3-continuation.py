"""Continue exact legacy W01 saved form to flagged F3 through normal controls only.
No claim of real learner diagnostic validity, no synthetic adult or sound, no clock manipulation."""
import json,re,hashlib,traceback
from pathlib import Path
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'rows':[]}
def save(): (OUT/'d2-dec05-legacy-f3-continuation.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def checkpoint(label):
 ctx.storage_state(path=str(OUT/(label+'-storage.json')));ctx.storage_state(path=str(OUT/'legacy-f3-continuation-latest-storage.json'));save()
def question():
 return p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c?.question?.id||null,prompt:c?.question?.prompt||null,options:c?.question?.options||[],material:c?.material?.id||null,text:c?.material?.text||null}}")
def snapshot(label):
 q=question();v={'label':label,'current':q,'session':rdstate(p)['snapshot'].get('session'),'controls':p.locator('#app [data-action]:visible').evaluate_all('es=>es.map(e=>({a:e.dataset.action,d:{...e.dataset},t:e.innerText,disabled:e.disabled}))'),'visible':p.locator('#app').inner_text(),'ax':p.locator('#app').aria_snapshot(),'ui':cap(label),'oldExact':old_exact(base,rd)}
 x['rows'].append(v);save();assert all(v['oldExact'].values());return v
# Independent derivations made from the original visible text/options, not answer keys.
rules={
 'DX-W01-F1-S-Q1':('绕过鞋印','天乐先绕过鞋印，再画下来。'),
 'DX-W01-F1-S-Q2':('保留原来的鞋印','不想让自己的鞋盖住原来的印子。'),
 'DX-W01-F1-M-Q1':('先装的5本和后补的2本','装进5本、补进2本，中途没有取书。'),
 'DX-W01-F1-M-Q2':('7本','5+2=7。'),
 'DX-W01-F2-S-Q1':('读书','他看见同学在读书。'),
 'DX-W01-F2-S-Q2':('少打扰读书的人','声音轻，旁边的人没有抬头。'),
 'DX-W01-F2-M-Q1':('在原有数量上增加','又找到6片，夹入同一本记录册。'),
 'DX-W01-F2-M-Q2':('9片','3+6=9。'),
 'DX-W01-F3-S-Q1':('连着灯的线','题文说先查看连着灯的线；仅理解文字，不进行现实电器操作。'),
 'DX-W01-F4-S-Q1':('团团','团团指着叶片背面的小虫。'),
 'DX-W01-F4-S-Q2':('让小虫留在草边','把有小虫的叶片放回草边。'),
 'DX-W01-F4-M-Q1':('放上后桌上增加3支','从笔袋拿出3支放到桌上。'),
 'DX-W01-F4-M-Q2':('9支','6+3=9。')
}
def visible_choice(value):
 hits=[q for q in p.locator('#app [data-action]:visible').all() if norm(rdclean(q))==norm(value) and q.get_attribute('data-action')!='rdChar' and q.is_enabled()]
 assert len(hits)==1,(value,len(hits));hits[0].click();rdready(p)
def start_next():
 # Only real parent-visible set selection and enabled start. No engine calls to assign a form.
 reading_home(p);rdclick('rdParent')
 q=p.locator('[data-action=rdDxSet][data-set="W01"]:visible')
 if q.count()!=1:return False
 q.click();rdready(p);x.setdefault('parentSelections',[]).append(p.locator('#app').inner_text());save()
 q=loc(p,'rdKnowledgeConfirm');go=loc(p,'rdDiagnostic')
 if q.count() and go.count() and go.first.is_disabled():q.first.click();rdready(p)
 go=loc(p,'rdDiagnostic')
 if go.count()!=1 or go.first.is_disabled():return False
 go.first.click();rdready(p);return True
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  archive=next(Path('/tmp/d-latest').rglob('legacy-f3-latest-storage.json'))
  x['archiveSHA256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True,storage_state=json.loads(archive.read_text()))
  p=ctx.new_page();p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=ident2();ready_profile(p)
  base=raw(KEY);rd=events(RKEY);assert raw(RKEY)['session'] is None
  assert {a.get('questionId') for a in rd.values() if a.get('type')=='attempt'} >= {'DX-W01-F1-S-Q1','DX-W01-F1-S-Q2','DX-W01-F1-M-Q1','DX-W01-F1-M-Q2'}
  assert start_next(), 'no native next form after completed F1'
  rdready(p)
  x['newAttempts']=[];seen={a.get('questionId') for a in rd.values() if a.get('type')=='attempt'}
  last=None;starts=0
  for k in range(32):
   row=snapshot('legacy-step-'+str(k));q=row['current'];sid=q['id'];ss=row['session'];state=(sid,ss.get('id') if ss else None,tuple((a['a'],a['disabled']) for a in row['controls']))
   if sid=='DX-W01-F3-S-Q2':
    x['riskExact']={'material':q['material'],'prompt':q['prompt'],'options':q['options'],'text':q['text'],'diagnostic':ss['diagnostic'],'visible':row['visible'],'risk':'Toy car electrical activity; question promotes reconnecting an unspecified lead. No explicit low-voltage/adult/power-isolation boundary in passage or answer options. Do not perform physical action.'};x['stop']='EXACT_F3_RISK_QUESTION_VISIBLE';checkpoint('risk-exact');break
   if q['material']=='DX-W01-F3-S':
    x['f3MaterialReached']=True;checkpoint('f3-material')
   if state==last:
    x['stop']='NO_NATIVE_PROGRESS';break
   last=state
   if loc(p,'rdNext').count() and loc(p,'rdNext').first.is_enabled():
    rdclick('rdNext');checkpoint('advanced-'+str(k));continue
   if loc(p,'rdReadDone').count() and loc(p,'rdReadDone').first.is_enabled():
    rdclick('rdReadDone');checkpoint('read-'+str(k));continue
   if sid and sid in rules and sid not in seen and loc(p,'rdSubmit').count():
    val,why=rules[sid];assert val in q['options'];row['answer']=val;row['derivation']=why;save()
    visible_choice(val);assert loc(p,'rdSubmit').first.is_enabled();rdclick('rdSubmit')
    a=[a for key,a in events(RKEY).items() if key not in rd and a.get('type')=='attempt' and a.get('questionId')==sid];assert len(a)==1 and a[0].get('correct')==True
    x['newAttempts'].append(a[0]);seen.add(sid);checkpoint('submitted-'+str(k));continue
   # Diagnostic summary or parent return; use normal enabled navigation. Do not simulate human-assisted condition or override scheduling.
   if not sid or (ss and ss.get('completed')):
    if starts>=3 or not start_next():x['stop']='NO_NATIVE_NEXT_FORM';break
    starts+=1;checkpoint('next-form-'+str(starts));continue
   x['stop']='NATIVE_GATE_OR_UNKNOWN_QUESTION';break
  else:x['stop']='BOUNDARY'
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
  x['status']='SOFTWARE_ACCESS_ONLY';checkpoint('final');ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc())
 try:x['last']=cap('error');checkpoint('error')
 except:pass
finally:save();srv.shutdown()
