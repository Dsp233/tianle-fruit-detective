"""RD05 residual line spacing/punctuation only; verify pre-frozen replacement against formal packet."""
from pathlib import Path
import json,hashlib,re,traceback,collections
P=Path('tools/r11-product')
s=(P/'d2-dec05-rd05-field-geometry.py').read_text()
exec(s[:s.index('JS=r"""')])
x['contract']='RD-05; V12-READ-02 supplementary identity'
x['scope']='Additional interline clearance and punctuation placement only; original geometry inherited. Exact release renderer fixture, not all native page layouts.'
def save(): (OUT/'rd05-line-punctuation.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def replacement():
 m=json.loads(re.search(r'<script id="learning-delivery" type="application/json">([\s\S]*?)</script>',(ROOT/'index.html').read_text())[1])
 d=json.loads(packet(m['reading']['data'][0]))
 f=json.loads((P/'d2-dec05-blind-replacement-freeze.json').read_text())
 z=next(v for v in d['materials'] if v['id']==f['row']['materialId'])
 q=next(v for v in z['questions'] if v['id']==f['row']['id'])
 masked={'id':q['id'],'materialId':z['id'],'passage':z['text'],'prompt':q['prompt'],'options':f['row']['options']}
 h=hashlib.sha256(json.dumps(masked,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 assert sorted(q['options'])==sorted(masked['options']) and h==f['maskedSHA256']
 answer=q['options'][q['answer']];assert answer==f['row']['answer']
 return {'id':q['id'],'materialId':z['id'],'maskedSHA256':h,'answer':answer,'explanation':q.get('explanation'),'officialEvidence':q.get('evidence'),'sourceIdentityExact':True,'matchesFrozen':True}
JS=r"""(rows)=>{
 const R=window.__AMC8_ReadingRuntime,fixture=document.getElementById('rd05-audit-fixture');
 const close=/[，。！？；：、）》】”’」』]/u,open=/[（《【“‘「『]/u;
 const sameLine=(a,b)=>Math.abs((a.top+a.bottom-b.top-b.bottom)/2)<Math.max(a.height,b.height)*0.65;
 return rows.map(f=>{
  fixture.innerHTML=R.rt(f.text,{mode:'all',reference:f.reference,offset:f.offset});
  let map=new Map(), errors=[], punct=0, candidates=[];
  for(const a of fixture.querySelectorAll('.rd-char')){
   const b=a.querySelector('.rd-base').getBoundingClientRect(),p=a.querySelector('.rd-pinyin').getBoundingClientRect(),key=Math.round(b.top);
   const v=map.get(key)||{top:Infinity,bottom:-Infinity};
   v.top=Math.min(v.top,p.top,b.top);v.bottom=Math.max(v.bottom,p.bottom,b.bottom);map.set(key,v);
  }
  let line=[...map.entries()].sort((a,b)=>a[0]-b[0]);let minGap=null,minPitch=null;
  for(let i=1;i<line.length;i++){
   const gap=line[i][1].top-line[i-1][1].bottom,pitch=line[i][0]-line[i-1][0];
   minGap=minGap===null?gap:Math.min(gap,minGap);minPitch=minPitch===null?pitch:Math.min(pitch,minPitch);
   if(gap<-1)errors.push({kind:'line_overlap',gap,pitch});
  }
  let glyphs=[],walker=document.createTreeWalker(fixture,NodeFilter.SHOW_TEXT),node;
  while(node=walker.nextNode()){
   if(node.parentElement?.closest('.rd-pinyin'))continue;
   for(let i=0;i<node.length;i++){
    const c=node.textContent[i];if(/\s/u.test(c)){glyphs.push({c,space:true});continue;}
    const rg=document.createRange();rg.setStart(node,i);rg.setEnd(node,i+1);const rect=rg.getBoundingClientRect();
    glyphs.push({c,r:{top:rect.top,bottom:rect.bottom,left:rect.left,right:rect.right,height:rect.height,width:rect.width}});
   }
  }
  const box=fixture.getBoundingClientRect();
  for(let i=0;i<glyphs.length;i++){
   const g=glyphs[i];if(!g.r||(!close.test(g.c)&&!open.test(g.c)))continue;punct++;
   if(g.r.width<=0||g.r.height<=0||g.r.left<box.left-1||g.r.right>box.right+1)errors.push({kind:'punctuation_geometry',index:i,c:g.c,r:g.r});
   if(close.test(g.c)&&i>0&&glyphs[i-1].r&&!sameLine(g.r,glyphs[i-1].r))candidates.push({kind:'closing_new_line',i,c:g.c,previous:glyphs[i-1].c,rect:g.r,other:glyphs[i-1].r});
   if(open.test(g.c)&&i+1<glyphs.length&&glyphs[i+1].r&&!sameLine(g.r,glyphs[i+1].r))candidates.push({kind:'opening_previous_line',i,c:g.c,next:glyphs[i+1].c,rect:g.r,other:glyphs[i+1].r});
  }
  return {id:f.id,lines:line.length,minGap,minPitch,punctuation:punct,errors,candidates};
 })
}"""
try:
 x['replacement']=replacement();save()
 rows=build();assert len(rows)==11720
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True)
  p=ctx.new_page();p.set_default_timeout(30000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2()
  p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(p)
  p.wait_for_function("()=>typeof window.__AMC8_ReadingRuntime?.rt==='function'",timeout=60000)
  x['beforeStorage']=hashlib.sha256(json.dumps(p.evaluate("()=>Object.entries(localStorage).sort()"),ensure_ascii=False).encode()).hexdigest()
  p.evaluate("""()=>{const host=document.querySelector('.rd-app')||document.querySelector('#app');const f=document.createElement('div');f.id='rd05-audit-fixture';f.style.cssText='display:block;box-sizing:border-box;padding:0;margin:0;position:relative;white-space:normal;overflow:visible';host.appendChild(f)}""")
  for width in (288,968):
   p.set_viewport_size({'width':width+32,'height':768});p.evaluate("(w)=>{document.getElementById('rd05-audit-fixture').style.width=w+'px'}",width)
   out=[];x['widths'][str(width)]={'rows':0};save()
   for i in range(0,len(rows),24):
    out.extend(p.evaluate(JS,rows[i:i+24]))
    if i%240==0:x['widths'][str(width)]['rows']=len(out);save()
   (OUT/f'rd05-line-punctuation-{width}.json').write_text(json.dumps(out,ensure_ascii=False))
   x['widths'][str(width)]={'rows':len(out),'wrappedFields':sum(v['lines']>1 for v in out),'punctuation':sum(v['punctuation'] for v in out),'errors':sum(len(v['errors']) for v in out),'wrapCandidates':sum(len(v['candidates']) for v in out),'minGap':min((v['minGap'] for v in out if v['minGap'] is not None),default=None),'minPitch':min((v['minPitch'] for v in out if v['minPitch'] is not None),default=None)}
   sample=next((r for r in rows if r['role']=='body' and len(r['text'])>80),rows[0])
   p.evaluate("(f)=>{document.getElementById('rd05-audit-fixture').innerHTML=window.__AMC8_ReadingRuntime.rt(f.text,{mode:'all',reference:f.reference,offset:f.offset})}",sample)
   p.locator('#rd05-audit-fixture').screenshot(path=str(OUT/f'rd05-line-sample-{width}.png'));save()
  p.evaluate("()=>document.getElementById('rd05-audit-fixture').remove()")
  x['afterStorage']=hashlib.sha256(json.dumps(p.evaluate("()=>Object.entries(localStorage).sort()"),ensure_ascii=False).encode()).hexdigest()
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  x['status']='MEASURED_REVIEW_REQUIRED';save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc());save()
finally:save();srv.shutdown()
