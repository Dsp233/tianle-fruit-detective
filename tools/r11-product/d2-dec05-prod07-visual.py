"""V12-PROD-07 current double-door visual and original-asset provenance only.
No grades, no prior storage/viewport suite replay. IP boundaries are observations,
not legal trademark clearance or proof that every generated pixel is original."""
from pathlib import Path
import json,hashlib,re,os,traceback,time,subprocess,io
from PIL import Image,ImageChops,ImageStat
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ['D_PRODUCT']);OUT=Path('r11-probe-output');OUT.mkdir(exist_ok=True)
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc';PUB='https://dsp233.github.io/tianle-fruit-detective/'
ENGINE=os.environ['D_ENGINE'];x={'formal':FORMAL,'engine':ENGINE,'contract':'V12-PROD-07','rows':[],'errors':[]}
assert subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()==FORMAL
def sha(b):return hashlib.sha256(b).hexdigest()
def save():(OUT/'v12-prod07.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def capture(p,label):
 f=OUT/(label+'.png');p.screenshot(path=str(f),full_page=True)
 z={'label':label,'text':p.locator('#app').inner_text(),'ax':p.locator('#app').aria_snapshot(),'shot':f.name,'sha256':sha(f.read_bytes()),'data':p.evaluate("""()=>({width:innerWidth,height:innerHeight,scrollWidth:document.documentElement.scrollWidth,images:[...document.querySelectorAll('#app img')].filter(e=>e.getClientRects().length).map(e=>({src:e.currentSrc,alt:e.alt,complete:e.complete,w:e.naturalWidth,h:e.naturalHeight,rect:e.getBoundingClientRect().toJSON()})),doors:[...document.querySelectorAll('#app .dojo-path')].map(e=>({name:e.getAttribute('aria-label'),action:e.dataset.action,disabled:e.disabled,text:e.innerText,rect:e.getBoundingClientRect().toJSON(),visible:!!e.getClientRects().length})),links:[...document.querySelectorAll('a[href]')].map(e=>({text:e.innerText,href:e.href})),view:document.querySelector('#app').firstElementChild?.className})""")}
 x['rows'].append(z);save();return z
def identity(p):
 paths=['index.html','amc8-g1-release.json']
 a={}
 for path in paths:
  r=p.request.get(PUB+path+'?v12prod07='+str(time.time_ns()),headers={'Cache-Control':'no-cache'},timeout=30000);assert r.ok
  b=r.body()
  if path.endswith('.json'):assert r.json()['sourceSha']==FORMAL; a['sourceSha']=r.json()['sourceSha']
  else:assert sha(b)==sha((ROOT/path).read_bytes()),path; a[path]=sha(b)
 return a
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if ENGINE=='chromium' else {}))
  c=b.new_context(viewport={'width':390,'height':844},has_touch=True,record_video_dir=str(OUT/'video'));p=c.new_page();p.set_default_timeout(25000)
  p.on('pageerror',lambda e:x['errors'].append(str(e)));x['identityBefore']=identity(p)
  p.goto(PUB+'index.html',wait_until='domcontentloaded');p.wait_for_function("document.querySelector('[data-home-hub]')&&document.querySelector('.dojo-art')?.complete&&document.querySelector('.dojo-art')?.naturalWidth>0")
  home=capture(p,'home-390');assert len(home['data']['doors'])==2 and {a['action'] for a in home['data']['doors']}=={'reading','home'}
  assert all(a['visible'] and not a['disabled'] and a['rect']['width']>=44 and a['rect']['height']>=44 for a in home['data']['doors'])
  assert home['data']['scrollWidth']<=390
  p.set_viewport_size({'width':1024,'height':768});desk=capture(p,'home-1024');assert len(desk['data']['doors'])==2 and desk['data']['scrollWidth']<=1024
  # Verify actual hero bytes, old generated asset and reproducible visual identity.
  image=desk['data']['images'][0];url=image['src'];prefix=PUB;assert url.startswith(prefix)
  rel=url[len(prefix):].split('?')[0];current=(ROOT/rel).read_bytes();r=p.request.get(url);assert r.ok and sha(r.body())==sha(current)
  orig=(ROOT/'github-upload/home-r1/assets/home-panda.webp').read_bytes()
  a=Image.open(io.BytesIO(orig)).convert('RGB');z=Image.open(io.BytesIO(current)).convert('RGB')
  aa=a.resize((240,160),Image.Resampling.LANCZOS);zz=z.resize((240,160),Image.Resampling.LANCZOS)
  err=ImageStat.Stat(ImageChops.difference(aa,zz)).mean
  def dh(i):
   i=i.convert('L').resize((17,16),Image.Resampling.LANCZOS);v=list(i.getdata());return [v[y*17+k]>v[y*17+k+1] for y in range(16) for k in range(16)]
  diff=sum(v!=w for v,w in zip(dh(a),dh(z)))
  aa.save(OUT/'original-hero.png');zz.save(OUT/'released-hero.png')
  readme=(ROOT/'github-upload/home-r1/README.md').read_text();assert '图片是原创角色' in readme and 'No words, no letters, no numerals, no logo, no watermark, no UI' in readme
  x['assetProvenance']={'publicPath':rel,'publicSHA256':sha(current),'originalSHA256':sha(orig),'originalSize':a.size,'releasedSize':z.size,'meanRGBDifference':err,'dHashDistance256':diff,'originalReadmeSHA256':sha(readme.encode()),'originalPrompt':readme.split('Final image prompt:')[-1].split('![Published')[0].strip(),'alt':image['alt'],'sourceEvidence':'Original project README declares built-in generated original panda; similarity/hash does not certify legal clearance.'};save()
  # Record actual current two native entries, no test answers or knowledge changes.
  p.locator('#app .dojo-path.reading').click()
  p.wait_for_function("window.__AMC8_ReadingRuntime&&document.querySelector('#app')&&!document.querySelector('[data-home-hub]')",timeout=60000)
  p.wait_for_timeout(400);r=capture(p,'reading-entry');assert '阅读' in r['text']
  p.locator('header [data-action=hubHome]').click();p.wait_for_selector('#app [data-home-hub]',timeout=60000);capture(p,'home-after-reading')
  p.locator('#app .dojo-path.math').click();p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'&&!document.querySelector('[data-home-hub]')",timeout=60000)
  r=capture(p,'math-entry');assert '数学' in r['text'] or '知识' in r['text']
  p.locator('header [data-action=hubHome]').click();p.wait_for_selector('#app [data-home-hub]',timeout=60000);capture(p,'home-after-math')
  x['identityAfter']=identity(p);assert x['identityBefore']==x['identityAfter']
  x['noGrade']=p.evaluate("""()=>Object.entries(localStorage).filter(([k])=>k.startsWith('tianle_amc8_question_design_v1')).map(([k,v])=>{try{let d=JSON.parse(v);return {k,legacy:d.attempts?.length||0,competition:d.competition?.attempts?.length||0,rtm:Object.values(d.rtm1?.eventsById||{}).filter(e=>e.type==='attempt').length,reading:(d.events||[]).filter(e=>e.type==='attempt').length}}catch{return {k,notJSON:true}}})""")
  x['status']='ACTUAL_DUAL_ENTRY_AND_SOURCE_VISUAL_EVIDENCE';save();c.close();b.close()
except Exception:
 x['errors'].append(traceback.format_exc());save()
 try:capture(p,'error');c.close();b.close()
 except:pass
finally:save()
