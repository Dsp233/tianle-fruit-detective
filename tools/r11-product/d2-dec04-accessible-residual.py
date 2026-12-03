"""Q16/QA-13 residual: focus/AX/solid-color contrast on two untested interaction states.
No submitted answers, no previous five-viewports replay; no real screen-reader/device claim."""
from pathlib import Path
import os,json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'case':CASE,'errors':[],'states':[]}
def save(): (OUT/'d2-accessible-residual.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
# Native accessibility snapshot and solid-color compositing. Gradients/image/opacity
# are explicitly unmeasurable by this calculation; record rather than call PASS.
measure=r"""()=>{const rgb=s=>{let m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;
let q=m[1].split(/[,\s/]+/).filter(Boolean).map(Number);return q.length>=3?[q[0],q[1],q[2],q.length>3?q[3]:1]:null;};
const over=(a,b)=>{let k=a[3]+b[3]*(1-a[3]);return k?[...a.slice(0,3).map((v,i)=>(v*a[3]+b[i]*b[3]*(1-a[3]))/k),k]:[0,0,0,0]};
const L=a=>a.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4)).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
let rows=[];for(let e of document.querySelectorAll('#app *')){if(!e.getClientRects().length||getComputedStyle(e).visibility==='hidden'||e.closest('[hidden],[aria-hidden=true]'))continue;
let own=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent.trim()).join(' ').trim();if(!own&&!(e.matches('input,textarea,select')&&e.value))continue;
let s=getComputedStyle(e),a=rgb(s.color),chain=[],unknown=[];for(let n=e;n;n=n.parentElement){let b=getComputedStyle(n);if(b.backgroundImage!=='none')unknown.push(b.backgroundImage.slice(0,140));if(+b.opacity!==1)unknown.push('opacity='+b.opacity);let c=rgb(b.backgroundColor);if(c)chain.push(c);if(c&&c[3]===1)break}
let bg=chain.reverse().reduce((b,c)=>over(c,b),[255,255,255,1]),fg=a?over(a,bg):null;let contrast=fg&&!unknown.length?(Math.max(L(bg),L(fg))+.05)/(Math.min(L(bg),L(fg))+.05):null;
rows.push({tag:e.tagName,action:e.dataset.action||null,cls:e.className?.baseVal??e.className,text:(own||e.value).slice(0,120),font:s.fontSize,weight:s.fontWeight,disabled:!!e.closest(':disabled'),foreground:fg,background:bg,unknown,contrast,aria:e.getAttribute('aria-label')});
}return rows}"""
def capture(name):
 r={'name':name,'text':p.locator('#app').inner_text(),'aria':p.locator('#app').aria_snapshot(),'solidContrast':p.evaluate(measure),'tab':[]};x['states'].append(r);save()
 p.screenshot(path=str(OUT/(name+'.png')),full_page=True)
 # Sequential native Tab until focus cycle repeats. Capture actual browser focus,
 # accessible name attributes, outline and whether target is within viewport.
 p.locator('#app').evaluate("e=>{document.activeElement?.blur?.()}")
 seen=set()
 for i in range(800):
  p.keyboard.press('Tab')
  z=p.evaluate("""()=>{let e=document.activeElement,s=getComputedStyle(e),r=e.getBoundingClientRect();
  return {tag:e.tagName,action:e.dataset.action||null,code:e.dataset.code||null,index:e.dataset.index||null,key:e.dataset.key||null,role:e.getAttribute('role'),aria:e.getAttribute('aria-label'),text:(e.innerText||e.value||'').slice(0,100),tabindex:e.tabIndex,outline:s.outline,shadow:s.boxShadow,rect:r.toJSON(),visible:r.width>0&&r.height>0,within:r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth,identity:[...document.querySelectorAll('*')].indexOf(e)}}""")
  k=z['identity']
  if k in seen:r['cycleComplete']=True;break
  seen.add(k);r['tab'].append(z)
 else:r['cycleComplete']=False
 r['focusCount']=len(r['tab']);save();return r
def math_case():
 ready_profile(p);base=raw(KEY);rd=events(RKEY)
 math_home(p);click('topicResume');q=current();assert q['id']=='COMP-8262DBA3'
 capture('cold-math-question')
 click('reasoningOpen');capture('cold-reasoning-route-picker')
 # No answer submission; actual keyboard-activate selected legal route and observe focus/names.
 choice=p.locator('#app [data-action=reasoningRoute][data-code=replacement]:visible');assert choice.count()==1
 choice.focus();p.keyboard.press('Enter');ready(p);capture('native-reasoning-node')
 x['oldExact']=old_exact(base,rd);assert all(x['oldExact'].values())
def read_case():
 reading_home(p);base=raw(KEY);rd=events(RKEY)
 if not p.locator('#app [data-action=rdStart][data-day="60"]:visible').count():rdclick('rdPlan')
 btn=p.locator('#app [data-action=rdStart][data-day="60"]:visible');assert btn.count()==1 and btn.first.is_enabled();btn.first.click();rdready(p)
 c=p.evaluate("()=>{let t=window.__AMC8_ReadingRuntime.engine().current();return {id:t.material.id,q:t.question.id}}")
 assert c['id']=='R2-D060-CORE' and c['q']=='R2-S60-1',c
 rdclick('rdReadDone');capture('fresh-order-question')
 # Actual Tab focus and keyboard Enter on choice; undo and confirm no grade.
 first=p.locator('#app [data-action=rdPick]:visible').first;idx=first.get_attribute('data-index');first.focus();p.keyboard.press('Enter');rdready(p)
 x['keyboardSelection']=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return c.session.drafts[c.question.id]}")
 assert x['keyboardSelection']==[int(idx)];capture('ordered-choice-selected')
 rdclick('rdOrderUndo');x['afterUndo']=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return c.session.drafts[c.question.id]}")
 x['noGrade']=not any(e.get('type')=='attempt' and k not in rd for k,e in events(RKEY).items());assert x['noGrade'];x['oldExact']=old_exact(base,rd)
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  kwargs={'viewport':{'width':768,'height':1024}}
  if CASE=='math':
   a=next(Path('/tmp/d-latest').rglob('method-cold-storage.json'));kwargs['storage_state']=json.loads(a.read_text());x['archiveSha256']=hashlib.sha256(a.read_bytes()).hexdigest()
  ctx=b.new_context(**kwargs);p=ctx.new_page();x['identityBefore']=ident2();save()
  if CASE=='math':math_case()
  else:read_case()
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];ctx.storage_state(path=str(OUT/'access-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
