import os,re,json,hashlib,subprocess,time,traceback,zipfile,csv,io
from fractions import Fraction as F
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(os.environ['D_PRODUCT']);out=Path('r11-probe-output');out.mkdir(exist_ok=True)
formal='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc';assert subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()==formal
pub='https://dsp233.github.io/tianle-fruit-detective/';engine=os.environ['D_ENGINE'];lane=os.environ['D_LANE']
report={'formal':formal,'engine':engine,'lane':lane,'rows':[]}
f=out/'d1-representability-frontier.json'
def save():f.write_text(json.dumps(report,ensure_ascii=False,indent=2))
def loc(p,a):return p.locator('#app [data-action="'+a+'"]:visible')
def ready(p):p.wait_for_function("typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=30000)
def click(p,a):q=loc(p,a);assert q.count() and q.first.is_enabled(),a;q.first.click();ready(p)
def state(p):return p.evaluate("""()=>{let w=competitionState();let s=w?.scopes?.main;return {workId:w?.workId,help:s?.help,answerState:s?.answerState,feedback:s?.feedback,model:s?.model,attempts:saved.competition?.attempts||[],extensions:saved.competition?.extensions||saved.competition?.extensionAttempts||[]}}""")
def cap(p):
    return {'text':p.locator('#app').inner_text(),'ax':p.locator('#app').aria_snapshot(),'attributes':p.evaluate("""()=>[...document.querySelectorAll('#app [aria-label],#app [title],#app [alt],#app svg title,#app svg desc,#app [hidden],#app details:not([open])')].map(e=>({tag:e.tagName,visible:!!e.getClientRects().length,aria:e.getAttribute('aria-label'),title:e.getAttribute('title'),alt:e.getAttribute('alt'),text:e.textContent.slice(0,1500)}))"""),'figures':p.evaluate("""()=>[...document.querySelectorAll('#app svg,#app figure,#app [role=img],#app [class*=diagram]')].filter(e=>e.getClientRects().length).map(e=>({html:e.outerHTML,rect:e.getBoundingClientRect().toJSON()}))"""),'state':state(p)}
def identity(p):
    r=p.request.get(pub+'index.html?d1='+str(time.time_ns()),headers={'Cache-Control':'no-cache'});h=hashlib.sha256(r.body()).hexdigest();assert r.ok and h==hashlib.sha256((root/'index.html').read_bytes()).hexdigest();return h
def load(p,family,config,seed,revision):
    p.goto(pub+'qa/?familyId='+family+'&configuration='+config+'&seed='+str(seed)+'&generatorRevision='+str(revision),wait_until='domcontentloaded')
    p.wait_for_function('Boolean(window.AMC8_QA)',timeout=60000);ready(p)
    x=p.evaluate('()=>AMC8_QA.current()');assert (x['familyId'],x['configuration'],x['seed'],x['generatorRevision'])==(family,config,seed,revision),x;return x
def parse(v):
    try:return F(str(v).strip())
    except:return None
def speech(p,a):
    q=loc(p,a)
    if not q.count():return {'available':False}
    n=len(p.evaluate('window.__voice'));q.first.click()
    try:p.wait_for_function("n=>window.__voice.slice(n).some(x=>x.action==='speak')",arg=n,timeout=5000)
    except:pass
    calls=p.evaluate('window.__voice')[n:]
    if loc(p,'speechStop').count():loc(p,'speechStop').first.click();ready(p)
    return {'available':True,'calls':calls}
def derived(d,prompt):
    f=d['familyId'];path=int(d['pathNumber']);ns=[int(x) for x in re.findall(r'\d+',prompt)]
    if f=='natural-fractionWeighted':
        a,b,c,e=ns;right=F(a*c+b*e,a+b);wrong=F(c+e,2) if path==1 else F(b*c+a*e,a+b)
    elif f in ('natural-unionChance','natural-complementChance'):
        total,a,b,both=ns;union=a+b-both
        if f.endswith('unionChance'):right=F(union,total);wrong=F(a+b,total) if path==1 else F(union-both,total)
        else:right=F(total-union,total);wrong=F(total-a-b,total) if path==1 else F(union,total)
    elif f=='natural-angleRatio':
        a,b,c=ns;right=F(180*max(a,b,c),a+b+c);wrong=F(180,3) if path==1 else 2*right
    elif f=='natural-coordinateDistance':
        from math import isqrt
        coords=re.findall(r'[（(]\s*([−-]?\d+)\s*[,，]\s*([−-]?\d+)\s*[）)]',prompt);assert len(coords)>=2, prompt; (a,b),(c,e)=[tuple(int(v.replace('−','-')) for v in pair) for pair in coords[:2]];wrong=F((c-a)**2+(e-b)**2);right=F(isqrt(wrong.numerator));assert right*right==wrong
    elif f=='recurrenceRemainders':
        assert '前两项都是 1' in prompt
        m=re.search(r'前\s*(\d+)\s*项各自除以\s*(\d+)',prompt);assert m
        n,k=map(int,m.groups());a=b=1;vals=[]
        for i in range(n):vals.append(a%k);a,b=b,a+b
        right=F(sum(vals));a=b=1;period=[]
        while not period or (a%k,b%k)!=(1%k,1%k):
            period.append(a%k);a,b=b%k,(a+b)%k
            assert len(period)<=k*k+1
        wrong=F(sum(period)*(n//len(period))) if path==1 else right-vals[-1]
    elif f=='rule-weighted-score':
        m=re.search(r'之比是\s*(\d+):(\d+).*?得\s*(\d+)\s*分.*?平均分为\s*(\d+(?:/\d+|\.\d+)?)',prompt);assert m
        a,b,e,avg=map(F,m.groups());right=((a+b)*avg-b*e)/a;wrong=2*avg-e if path==1 else ((a+b)*avg-b*e)/(a+b)
    elif f=='rule-ratio-length':
        a,b,per=ns;right=F(per*b,2*(a+b));wrong=F(per*a,2*(a+b))
    else:raise ValueError(f)
    assert wrong!=right
    return str(right),str(wrong)
with zipfile.ZipFile(root/'muse/rc73/rc73-muse-acceptance-kit.zip') as z:
    designs=list(csv.DictReader(io.StringIO(z.read('ledgers/misconceptions-64.csv').decode('utf-8-sig'))))
    cases=[x for x in csv.DictReader(io.StringIO(z.read('ledgers/instance-environments.csv').decode('utf-8-sig'))) if x['environment']=='native_chrome' and int(x['seed'])==1]

# Only the six previously nonrepresentable cases. Source-only candidate search, no repeated UI submissions.
groups={'frontier-a':[4,17,18],'frontier-b':[24,52,54]}
report['scope']='Source-generated option representability for seed15..80 only; native UI run only first new candidate with designed error as actual option. No replay of seed1..14; no full HINT06 signoff.'
with sync_playwright() as pw:
 b=getattr(pw,engine).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if engine=='chromium' else {}))
 for i in groups[lane]:
  c=b.new_context(viewport={'width':1024,'height':768})
  p=c.new_page();p.set_default_timeout(15000)
  d=next(v for v in designs if v['caseId']==f'misconceptions-{i:04d}')
  row={'original':d['caseId'],'misconception':d['misconception'],'family':d['familyId'],'configuration':d['configurationId'],'candidates':[]}
  report['rows'].append(row);save()
  try:
   row['identityBefore']=identity(p)
   qa=load(p,d['familyId'],d['configurationId'],15,int(d['generatorRevision']))
   sample=p.evaluate("""()=>{const t=playerTask();return {recipe:t.competition.recipe,keys:Object.keys(t),competitionKeys:Object.keys(t.competition),prompt:t.prompt,options:t.options??t.choices??t.competition.options??t.competition.choices??null}}""")
   row['sample']=sample;save()
   def optionsOf(v):
    if not isinstance(v,list):return []
    return [str(x if isinstance(x,(str,int,float)) else x.get('text',x.get('label',x.get('value','')))) for x in v]
   # Source-generated prompt and visible option list only. No hidden answer read.
   if not optionsOf(sample['options']):
    row['status']='SOURCE_OPTION_SHAPE_UNRESOLVED';save();continue
   cs=p.evaluate("""({recipe})=>Array.from({length:66},(_,i)=>{const seed=i+15;try{const t=competitionCreate({...recipe,seed});return {seed,id:t.id,prompt:t.prompt,recipe:t.competition.recipe,signature:t.competition.signature,options:t.options??t.choices??t.competition.options??t.competition.choices??null}}catch(e){return {seed,error:String(e)}}})""",{'recipe':sample['recipe']})
   seen=set();candidate=None
   for v in cs:
    q={'seed':v['seed'],'id':v.get('id'),'prompt':v.get('prompt'),'options':optionsOf(v.get('options'))}
    row['candidates'].append(q)
    if v.get('error'):q['status']='GENERATION_ERROR';q['error']=v['error'];continue
    if not v.get('id') or v['recipe'].get('seed')!=v['seed']:q['status']='IDENTITY_MISMATCH';continue
    if v['id'] in seen:q['status']='DUPLICATE_TASK_ID';continue
    seen.add(v['id'])
    try:right,wrong=derived(d,v['prompt']);q['derived']={'right':right,'wrong':wrong}
    except Exception as e:q['status']='DERIVATION_UNRESOLVED';q['error']=repr(e);continue
    if len([v for v in q['options'] if parse(v)==parse(wrong)])==1 and any(parse(v)==parse(right) for v in q['options']):
     q['status']='REPRESENTABLE_CANDIDATE'
     if candidate is None:candidate=q
    else:q['status']='NOT_REPRESENTABLE_IN_SOURCE_OPTIONS'
   save()
   if candidate is None:row['status']='NO_REPRESENTABLE_CANDIDATE_IN_BOUNDED_SOURCE_SEARCH'
   else:
    row['native']={'candidate':candidate};n=row['native']
    n['identity']=load(p,d['familyId'],d['configurationId'],candidate['seed'],int(d['generatorRevision']))
    assert n['identity']['taskId']==candidate['id']
    n['before']=cap(p);assert not n['before']['state']['attempts'] and not n['before']['state']['extensions']
    choices=loc(p,'competitionPick');n['actualOptions']=choices.all_inner_texts()
    right,wrong=derived(d,p.evaluate('()=>playerTask().prompt'))
    assert right==candidate['derived']['right'] and wrong==candidate['derived']['wrong']
    hits=[e for e in choices.all() if parse(e.inner_text())==parse(wrong)]
    assert len(hits)==1 and any(parse(v)==parse(right) for v in n['actualOptions'])
    hits[0].click();click(p,'check');n['wrong']=cap(p);assert n['wrong']['state']['answerState']=='incorrect';save()
    for k,a in [('H1','competitionHint'),('H2','competitionHintMore')]:
     if loc(p,a).count() and loc(p,a).first.is_enabled():click(p,a);n[k]=cap(p);save()
    row['status']='OBSERVED_NATIVE_DESIGNED_ERROR'
   row['identityAfter']=identity(p);assert row['identityBefore']==row['identityAfter']
  except Exception as e:row['status']='NOT_PROVEN';row['error']=traceback.format_exc()
  finally:save();c.close()
 b.close()
