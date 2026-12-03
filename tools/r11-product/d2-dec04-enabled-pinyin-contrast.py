"""Q16/QA13 exact enabled-reading-submit pinyin contrast residual; no grade."""
from pathlib import Path
import os,json,hashlib,traceback
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'errors':[]}
def save(): (OUT/'d2-enabled-pinyin-contrast.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  a=next(Path('/tmp/d-latest').rglob('access-storage.json'));x['archiveSha256']=hashlib.sha256(a.read_bytes()).hexdigest()
  ctx=b.new_context(viewport={'width':768,'height':1024},storage_state=json.loads(a.read_text()));p=ctx.new_page()
  x['identityBefore']=ident2();reading_home(p);base=raw(KEY);rd0=events(RKEY)
  q=loc(p,'rdResume');assert q.count()==1;q.first.click();rdready(p)
  c=p.evaluate("()=>{let c=window.__AMC8_ReadingRuntime.engine().current();return {id:c.question.id,draft:c.session.drafts[c.question.id],session:c.session.id}}")
  assert c['id']=='R2-S60-1',c;x['before']=c;x['beforeUI']=cap('disabled-submit')
  # Only enable the control by filling the ordering choices, without submitting.
  if not loc(p,'rdPick').count() and loc(p,'rdReadDone').count():rdclick('rdReadDone')
  for idx in [0,1,2]:
   q=p.locator('#app [data-action=rdPick][data-index="'+str(idx)+'"]:visible');assert q.count()==1
   q.focus();p.keyboard.press('Enter');rdready(p)
  btn=loc(p,'rdSubmit');assert btn.count()==1 and btn.first.is_enabled()
  z=btn.first.evaluate("""e=>{const b=getComputedStyle(e),rgb=s=>s.match(/rgba?\(([^)]+)\)/)[1].split(/[,\s]+/).map(Number),L=a=>a.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
  return {buttonHTML:e.outerHTML,disabled:e.disabled,background:b.backgroundColor,backgroundImage:b.backgroundImage,opacity:b.opacity,rows:[...e.querySelectorAll('.rd-pinyin,.rd-base')].filter(n=>n.getClientRects().length&&n.textContent).map(n=>{let c=getComputedStyle(n),a=rgb(c.color),bb=rgb(b.backgroundColor),f=L(a),g=L(bb);return {cls:n.className,text:n.textContent,foreground:c.color,background:b.backgroundColor,contrast:(Math.max(f,g)+.05)/(Math.min(f,g)+.05),font:c.fontSize,rect:n.getBoundingClientRect().toJSON(),opacity:c.opacity}})} }""")
  x['enabled']=z;btn.first.scroll_into_view_if_needed();x['enabledUI']=cap('enabled-submit');btn.first.screenshot(path=str(OUT/'enabled-submit-close.png'))
  x['noGrade']=not any(v.get('type')=='attempt' and k not in rd0 for k,v in events(RKEY).items());assert x['noGrade'];x['oldExact']=old_exact(base,rd0);assert all(x['oldExact'].values())
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter'];ctx.storage_state(path=str(OUT/'contrast-storage.json'));ctx.close();b.close()
except Exception:x['errors'].append(traceback.format_exc())
finally:save();srv.shutdown()
