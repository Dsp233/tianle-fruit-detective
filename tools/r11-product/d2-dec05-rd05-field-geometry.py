"""RD-05 exact released reading renderer field coverage, no learner submissions.
Fixture width is explicit; not a replacement for native navigation or acoustic review."""
from pathlib import Path
import json,hashlib,re,base64,gzip,traceback,collections
P=Path('tools/r11-product')
s=(P/'d-r11-d2-dec01-continuation-20261201.py').read_text()
exec(s[:s.index('\ndef main():')].replace('2cd04c699904ed252a774f4f2cb2dc211f6da4c3','1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'))
x={'formal':FORMAL,'engine':ENGINE,'contract':'RD-05','status':'NOT_STARTED','errors':[],'widths':{},'scope':'Direct exact released rt renderer + shipped stylesheet in isolated browser fixture. No ordinary grade replay. Geometry and index correspondence, not independent pronunciation or native all-route certification.'}
def save(): (OUT/'rd05-field-geometry.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def packet(d):
 b=gzip.decompress(b''.join(base64.b64decode(json.loads((ROOT/f).read_text())['gz']) for f in d['parts']))
 assert len(b)==d['bytes'] and hashlib.sha256(b).hexdigest()==d['id'];return b
def build():
 m=json.loads(re.search(r'<script id="learning-delivery" type="application/json">([\s\S]*?)</script>',(ROOT/'index.html').read_text())[1])
 data=packet(m['reading']['data'][0]);d=json.loads(data)
 x['packetSHA256']=hashlib.sha256(data).hexdigest()
 rows={};counts=collections.Counter();unknown=collections.Counter()
 def add(mid,path,v,role,ref=None,offset=0):
  if not isinstance(v,str) or not re.search(r'[\u3400-\u9fff]',v):return
  ref=ref if ref is not None else v
  if ref[offset:offset+len(v)]!=v:unknown['referenceMismatch']+=1;ref=v;offset=0
  key=json.dumps([role,v,ref,offset],ensure_ascii=False,separators=(',',':'))
  row=rows.setdefault(key,{'id':hashlib.sha256(key.encode()).hexdigest()[:24],'role':role,'text':v,'reference':ref,'offset':offset,'refs':[]})
  row['refs'].append([mid,path]);counts[role]+=1
 def walk(mid,q,path):
  if isinstance(q,list):
   for i,a in enumerate(q):walk(mid,a,f'{path}[{i}]')
  elif isinstance(q,dict):
   for k,a in q.items():
    if k in ('id','key','correct','answerId','type','courseId','skillId','tag','tags','level','mode','kind','source','image','imageUrl','audio','audioUrl','answerKey'):continue
    walk(mid,a,path+'.'+k)
  elif isinstance(q,str):add(mid,path,q,'question-field')
 for mat in d['materials']:
  mid=mat['id']
  for k in ('title','text','intro','summary','instruction','caption'):
   add(mid,k,mat.get(k),'body' if k=='text' else 'heading')
  full=mat.get('text','');cursor=0
  for i,pan in enumerate(mat.get('panels',[]) or []):
   if isinstance(pan,str):pan={'text':pan}
   if not isinstance(pan,dict):unknown['panelShape']+=1;continue
   t=pan.get('text','');pos=full.find(t,cursor) if isinstance(full,str) and isinstance(t,str) and t else -1
   if pos>=0:cursor=pos+len(t)
   add(mid,f'panels[{i}].text',t,'panel',full if pos>=0 else None,max(0,pos))
   for k in ('title','caption','label','alt'):add(mid,f'panels[{i}].{k}',pan.get(k),'heading')
  for k in ('questions','question','exercises','items','diagnosticQuestions','focusWords','words','glossary','vocabulary'):
   if k in mat:walk(mid,mat[k],k)
 for k in ('questions','diagnosticQuestions','diagnostics'):
  if k in d:walk('packet-root',d[k],k)
 x['materialCount']=len(d['materials']);x['materialKeys']=sorted(set(k for m in d['materials'] for k in m))
 x['rootKeys']=sorted(d);x['fieldOccurrences']=dict(counts);x['uniqueFields']=len(rows);x['enumerationNotes']=dict(unknown)
 return list(rows.values())
JS=r"""(rows)=>{
 const R=window.__AMC8_ReadingRuntime;
 const fixture=document.getElementById('rd05-audit-fixture');
 const han=c=>/[\u3400-\u9fff]/u.test(c);
 let results=[];
 for(const f of rows){
  fixture.innerHTML=R.rt(f.text,{mode:'all',clickable:false,reference:f.reference,offset:f.offset});
  const expected=[...f.text].map((c,i)=>({c,index:i+f.offset})).filter(v=>han(v.c));
  const spans=[...fixture.querySelectorAll('.rd-char')], pronunciation=R.pronounce(f.reference);
  const err={}, examples=[];function bad(k,detail){err[k]=(err[k]||0)+1;if(examples.length<8)examples.push({kind:k,...detail})}
  if(spans.length!==expected.length)bad('han_count',{actual:spans.length,expected:expected.length});
  const box=fixture.getBoundingClientRect(), lines=new Set();
  let maxCenter=0,maxVerticalOverlap=0,prev=null;
  for(let i=0;i<spans.length;i++){
   const a=spans[i], b=a.querySelector('.rd-base'), p=a.querySelector('.rd-pinyin'), e=expected[i];
   if(!e||!b||!p){bad('missing_node',{i});continue}
   const idx=Number(a.dataset.rdIndex),br=b.getBoundingClientRect(),pr=p.getBoundingClientRect(),ar=a.getBoundingClientRect();
   if(idx!==e.index||b.textContent!==e.c)bad('index_base',{i,idx,expected:e,base:b.textContent});
   if(p.textContent!==String(pronunciation[e.index]??''))bad('pronunciation_index',{i,idx,pin:p.textContent,expected:pronunciation[e.index]});
   if(!p.textContent.trim())bad('missing_annotation',{i,idx,base:e.c});
   if(br.width<=0||br.height<=0||pr.width<=0||pr.height<=0)bad('invisible_geometry',{i,idx});
   const center=Math.abs((br.left+br.right-pr.left-pr.right)/2);
   maxCenter=Math.max(maxCenter,center);if(center>2)bad('center_alignment',{i,idx,center});
   const overlap=pr.bottom-br.top;maxVerticalOverlap=Math.max(maxVerticalOverlap,overlap);
   if(overlap>2)bad('vertical_overlap',{i,idx,overlap});
   if(ar.left<box.left-1||ar.right>box.right+1)bad('horizontal_bounds',{i,idx,left:ar.left,right:ar.right,width:box.width});
   lines.add(Math.round(br.top));
   if(prev&&Math.abs(prev.top-br.top)<1&&prev.right>br.left+1)bad('adjacent_base_overlap',{i,idx});
   prev=br;
  }
  const words=[...fixture.querySelectorAll('.rd-word')];
  for(const w of words){const r=w.getBoundingClientRect();if(r.width>box.width+1)bad('word_overflow',{text:w.textContent.slice(0,100),width:r.width});}
  const copy=fixture.cloneNode(true);copy.querySelectorAll('.rd-pinyin').forEach(n=>n.remove());
  if(copy.textContent!==f.text)bad('text_roundtrip',{actual:copy.textContent.slice(0,100),expected:f.text.slice(0,100)});
  if(fixture.scrollWidth>fixture.clientWidth+1)bad('container_overflow',{scroll:fixture.scrollWidth,client:fixture.clientWidth});
  results.push({id:f.id,role:f.role,expectedHan:expected.length,renderedHan:spans.length,lines:lines.size,maxCenter,maxVerticalOverlap,errors:err,examples});
 }
 fixture.innerHTML='';
 return results
}"""
try:
 rows=build();assert rows
 (OUT/'rd05-field-index.json').write_text(json.dumps(rows,ensure_ascii=False))
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  ctx=b.new_context(viewport={'width':1024,'height':768},has_touch=True)
  p=ctx.new_page();p.set_default_timeout(30000);p.on('pageerror',lambda e:x['errors'].append(str(e)))
  x['identityBefore']=ident2()
  p.goto(PUB+'index.html#reading',wait_until='domcontentloaded');rdready(p)
  p.wait_for_function("()=>typeof window.__AMC8_ReadingRuntime?.rt==='function'&&typeof window.__AMC8_ReadingRuntime?.pronounce==='function'",timeout=60000)
  x['rtSource']=p.evaluate("()=>window.__AMC8_ReadingRuntime.rt.toString()")
  x['beforeStorage']=hashlib.sha256(json.dumps(p.evaluate("()=>Object.entries(localStorage).sort()"),ensure_ascii=False).encode()).hexdigest()
  p.evaluate("""()=>{const host=document.querySelector('.rd-app')||document.querySelector('#app');const f=document.createElement('div');f.id='rd05-audit-fixture';f.style.cssText='display:block;box-sizing:border-box;padding:0;margin:0;position:relative;white-space:normal;overflow:visible';host.appendChild(f)}""")
  for width in (288, 968):
   p.set_viewport_size({'width':width+32,'height':768})
   p.evaluate("(w)=>{document.getElementById('rd05-audit-fixture').style.width=w+'px'}",width)
   sample=rows[0]
   p.evaluate("(f)=>{document.getElementById('rd05-audit-fixture').innerHTML=window.__AMC8_ReadingRuntime.rt(f.text,{mode:'all',reference:f.reference,offset:f.offset})}",sample)
   p.screenshot(path=str(OUT/f'rd05-sample-{width}.png'),full_page=False)
   out=[];key=str(width);x['widths'][key]={'rows':0,'han':0,'errors':{},'failedFields':0};save()
   for i in range(0,len(rows),24):
    a=p.evaluate(JS,rows[i:i+24]);out.extend(a)
    c=collections.Counter()
    for v in a:c.update(v['errors'])
    stats=x['widths'][key];stats['rows']+=len(a);stats['han']+=sum(v['renderedHan'] for v in a);stats['failedFields']+=sum(bool(v['errors']) for v in a)
    stats['errors']=dict(collections.Counter(stats['errors'])+c)
    if i%240==0:save()
   (OUT/f'rd05-geometry-{width}.json').write_text(json.dumps(out,ensure_ascii=False))
   save()
  p.evaluate("()=>document.getElementById('rd05-audit-fixture').remove()")
  x['afterStorage']=hashlib.sha256(json.dumps(p.evaluate("()=>Object.entries(localStorage).sort()"),ensure_ascii=False).encode()).hexdigest()
  x['identityAfter']=ident2();assert x['identityBefore']==x['identityAfter']
  x['status']='MEASURED_REVIEW_REQUIRED'
  save();ctx.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc());save()
finally:save();srv.shutdown()
