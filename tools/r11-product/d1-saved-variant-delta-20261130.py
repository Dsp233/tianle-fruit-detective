"""Continue actual saved C profile through the normal original-only learner route.
No authored answer/solution fields used; unknown prompt stops with resumable evidence."""
from pathlib import Path
import math as M
from fractions import Fraction as F
exec(Path('tools/r11-product/d-v3-public-natural-only-20261128.py').read_text().split('# Only uncovered public widths')[0].replace('fcef9785308363379b028129871c92700e1f93d4','167981868986a3ee8c63de294565c6055daa9b5e'))
KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1';PUBFORMAL='167981868986a3ee8c63de294565c6055daa9b5e'
PROFILE=os.environ['D_PROFILE'];x={'formal':PUBFORMAL,'engine':ENGINE,'profile':PROFILE,'rows':[],'errors':[]}
def idhash(p):
 r=p.request.get(PUB+'index.html?d2pc='+str(__import__('time').time_ns()),timeout=40000);h=hashlib.sha256(r.body()).hexdigest()
 assert r.ok and h==hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest();return h
def raw(k):
 s=p.evaluate('k=>localStorage.getItem(k)',k);return json.loads(s) if s else {}
def me():return raw(KEY)['rtm1']['eventsById']
def revents():return {e['id']:e for e in raw(RKEY).get('events',[])}
def cs():return raw(KEY).get('competition',{})
def record():
 return p.evaluate("""()=>{let t=playerTask(),s=topicSession(),w=s?.items?.[s.cursor]?.draft?.work?.scopes?.main,c=t?.competition;return {id:t?.id,prompt:t?.prompt,options:t?.options,signature:c?.signature,recipe:c?.recipe,family:c?.family,math:c?.math,topicIds:c?.topicIds,structure:c?.structureKey,sessionId:s?.id,cursor:s?.cursor,help:w?.help,answerState:w?.answerState,visible:document.querySelector('#app')?.innerText,control:[...document.querySelectorAll('#app [data-action]')].filter(e=>e.getClientRects().length).map(e=>({action:e.dataset.action,code:e.dataset.code,text:e.innerText,disabled:e.disabled})),identity: t?CompetitionIdentity.key(t):null,exposure:t?CompetitionIdentity.exposure(saved.competition,t):null}}""")
def click(a):
 q=loc(p,a);assert q.count() and q.first.is_enabled(),a;q.first.click();ready(p)
def solve(q):
 # Only numbers/relationships explicitly given in the question; no hidden answer-bearing parameters.
 t=q['prompt'];ns=[F(v) for v in re.findall(r'\d+(?:\.\d+)?(?:/\d+)?',t)]
 def n(i):return int(ns[i])
 def ok(a,why):return str(F(a)),why
 if '柱状图记录所有人的得分' in t:
  pairs=re.findall(r'得\s*(\d+)\s*分的有\s*(\d+)\s*人',q['visible'])
  assert len(pairs)==3,pairs
  pairs=[(int(a),int(b)) for a,b in pairs]
  return ok(F(sum(a*b for a,b in pairs),sum(b for a,b in pairs)),'按图中实际人数求总分再除总人数：'+str(pairs))
 if '柱状图记录所有人的得分' in t:
  pairs=re.findall(r'得\s*(\d+)\s*分的有\s*(\d+)\s*人',q['visible'])
  assert len(pairs)>=2
  a=[(int(v),int(c)) for v,c in pairs];return ok(F(sum(v*c for v,c in a),sum(c for v,c in a)),'从实际可见人数条件读取'+str(a)+'，总得分除以总人数')
 if '人买票' in t and '成人票' in t and '儿童票' in t and '成人有多少人' in t:
  count,adult,child,total=ns;v=(total-count*child)/(adult-child);assert v.denominator==1 and 0<=v<=count
  return ok(v,'全按儿童票则45元；多6元，每成人多3元，成人2人；一般式(总价−人数×儿童票价)/(成人票价−儿童票价)')
 if '甲、乙两队人数之比' in t and '所有队员的平均分为' in t:
  a,b,y,mean=ns;return ok(((a+b)*mean-b*y)/a,'按人数比算总积分，再减乙队，除以甲队人数份数')
 if '长方形围栏的宽与长之比' in t and '围栏一周长' in t:
  a,b,w=ns;return ok(2*(w+w*b/a),'宽7米对应1份，长4份28米，周长2×(7+28)=70米。')
 if '插入数字' in t and '最大三位数' in t:
  s=str(n(0));d=str(n(1));return ok(max(int(s[:i]+d+s[i:]) for i in range(3)),'枚举三个插入位置，保留原顺序，取最大')
 if '十位数字比个位数字大' in t and '交换' in t:
  S,D=ns[-2:];a=(S+D/9)/2;b=S-a;return ok(10*a+b,'设十位a个位b，a+b为和、9(a-b)为差')
 if '末尾添上数字' in t and '比原数大' in t:
  d,g=ns[-2:];return ok((g-d)/9,'新数10n+d，与原数差9n+d')
 if '所有整数加起来' in t:return ok(ns[-1]*(ns[-1]+1)/2,'首尾配对平均数乘项数')
 if '省略部分保持同样的相邻两数相减' in t:return ok(ns[-1]-ns[1] if False else max(ns)-min(ns),'相邻差相消，仅保留最大末项减最小首项')
 if '第一张的结果比第二张大多少' in t:return ok(1,'n²-(n−1)(n+1)=1')
 if '每包' in t and '贴纸' in t and '送出' in t:
  a,b,c,d=ns;return ok(a*(b+c)-d,'总包数乘每包数量减送出量')
 if '外面加一圈宽' in t and '正方阵' in t:
  k=ns[0];return ok((k+2)**2-k*k,'外方阵减原方阵')
 if '盒中红球与蓝球' in t and '只加入' in t:
  a,b,d=ns;return ok(b*d/(b-a),'比差b−a份对应增加量，求蓝球')
 if '两盒积木原来的数量之比' in t and '乙盒拿出' in t:
  a,b,d=ns;return ok(a*2*d/(b-a),'内部转移改变差额2d，比例差b−a份')
 if '红积木与蓝积木之比' in t and '总共有' in t:
  a,b,total=ns;return ok(total*a/(a+b),'总量按份数分配')
 if '红与蓝积木之比' in t and '蓝与绿之比' in t:
  a,b,c,d,g=ns;blue=g*c/d;return ok(g+blue+blue*a/b,'从绿到蓝再到红')
 if '升饮料' in t and '每杯装' in t:return ok(ns[0]*1000//ns[1],'升换毫升后整除杯容量')
 if '单支' in t and '支装每包' in t and '最少花' in t:
  a,k,b,c=map(int,ns[:4]);cost=min(b*j+a*max(0,c-k*j) for j in range((c+k-1)//k+1) if '至少' in t or k*j<=c);return ok(cost,'枚举整包数量与必要单买，按恰好/至少限制取最低价')
 if '只有4支装和6支装' in t and '最少花' in t:
  a,b,c=map(int,ns[2:5]);v=[a*i+b*j for i in range(c//4+3) for j in range(c//6+3) if 4*i+6*j==c];return ok(min(v),'枚举满足4i+6j=需求的整数方案')
 if '十位是' in t and '非零个位数字整除' in t:return ok(sum((10*n(0)+d)%d==0 for d in range(1,10)),'枚举个位1至9')
 if '四位数' in t and '最大' in t and '□' in t:
  a,b,div1,div2=map(int,ns[:4]);v=[1000*a+100*i+10*b+j for i in range(10) for j in range(10) if (1000*a+100*i+10*b+j)%div1==0 and (1000*a+100*i+10*b+j)%div2==0];return ok(max(v),'枚举两空格及两个整除约束')
 if '恰好有三个正因数' in t:
  k=n(1) if len(ns)>1 else n(0);return ok(sum(sum(i%d==0 for d in range(1,i+1))==3 for i in range(1,k+1)),'逐数核因数个数')
 if '有多少个正因数' in t and '次方' in t:
  mm=re.search(r'2的\s*(\d+)次方×3的\s*(\d+)次方',t)
  if mm:return ok((int(mm[1])+1)*(int(mm[2])+1),'指数独立取0到各指数')
 if '两个正整数的乘积' in t and '和最小' in t:
  k=n(0);return ok(min(i+k//i for i in range(1,k+1) if k%i==0),'枚举整数因数对取最小和')
 if '至少两个连续正整数' in t:
  k=n(0);return ok(sum(1 for i in range(1,k) for j in range(i+1,k) if (i+j)*(j-i+1)==2*k),'枚举连续整数的首末项')
 if '画一条对角线' in t and '三角形面积' in t:return ok(ns[0]*ns[1]/2,'对角线等分长方形')
 if '长方形' in t and '中间挖去' in t and '新图形的周长' in t:
  w,h,a,d=ns;return ok(2*(w+h)+2*d,'缺口横边等长替换，加两条深边')
 if '长变成原来的' in t and '面积保持不变' in t and '原来的宽' in t:
  ratio,old=ns;return ok(old/ratio,'面积不变，长扩大ratio倍，宽缩为1/ratio；原宽除以题给倍数')
 if '长方形的长和宽都是正整数' in t and '面积最大' in t:
  h=n(0)//2;return ok((h//2)*(h-h//2),'固定半周长，两个整数尽量接近')
 if '等腰三角形的顶角' in t and '外角' in t:return ok(180-(180-ns[0])/2,'底角平分剩余角，外角与底角互补')
 if '等间隔射线' in t and '相隔' in t:return ok(360*ns[1]/ns[0],'整周360°均分')
 if '沿正' in t and '每次转向的角' in t:return ok(360/ns[0],'一周外角和360')
 if '右上角剪去' in t and '剩下的L形面积' in t:
  w,h,a,b=ns;return ok(w*h-a*b,'外矩形减去剪角')
 if '两条覆盖的面积' in t and '交叉处只算一次' in t:
  w,h,a,b=ns;return ok(a*h+b*w-a*b,'两条面积相加减交叠')
 if '两个边长都为' in t and '重叠部分只算一次' in t:
  k,dx,dy=ns;return ok(2*k*k-max(0,k-dx)*max(0,k-dy),'两方形面积相加减重叠')
 if '长方形内有一点P' in t and '下边三角形面积' in t:
  top,left,right=ns;return ok(left+right-top,'相对两个三角面积和均为矩形面积的一半')
 if '圆的半径' in t and '半圆的周长' in t:return ok(5*ns[0],'π取3，半圆弧3r加直径2r')
 if '两个同心圆半径' in t:
  a,b=sorted(ns[:2]);return ok((b*b-a*a)/(b*b),'大圆面积减小圆面积再除大圆面积')
 if '圆形跑道长' in t and '较短路线' in t:
  c,k,d=ns;return ok(c*min(d,k-d)/k,'等分周长，选择较少段数')
 if '柱状图的纵轴从' in t and '实际一共有' in t:
  a,b,c,d=ns;return ok(2*a+b*(c+d),'各柱从非零基线计算')
 if '累计人数' in t and '恰好2分或3分' in t:
  q=re.findall(r'≤\s*\d+分\s*(\d+)\s*人',t)
  if len(q)==4:return ok(int(q[2])-int(q[0]),'≤3累计减≤1累计')
 if '五次成绩' in t and '中位数' in t:return ok(sorted(ns)[2],'排序取第三项')
 if '前4个平均' in t and '后4个平均' in t:
  q=re.findall(r'平均\s*(\d+(?:/\d+|\.\d+)?)',t)
  if len(q)==3:return ok(4*F(q[0])+4*F(q[1])-7*F(q[2]),'两组和相加减全体和即重复第四项')
 if '个数的平均数' in t and '删去' in t:
  k,a,l,b=ns;return ok(k*a-l*b,'原总和减剩余总和')
 if '人数比为' in t and '每人得' in t and '平均分' in t:
  a,b,c,d=ns;return ok((a*c+b*d)/(a+b),'按人数比例加权')
 if '下面的柱状图从 0 起' in t and '乙、丙两组' in t:
  z=re.findall(r'(\d+)\s*(?:格|人)',t)
  if len(z)==4:
   a,b,c,d=map(int,z);return ok(F(b,a)*(c+d),'甲柱确定单位，乙丙格数相加乘单位')
 if '箭头最初向' in t and '顺时针旋转90°' in t:
  m=re.search(r'最初向([上下左右]).*连续旋转\s*(\d+)',t)
  if m:return ok(('上右下左'.index(m[1])+int(m[2]))%4,'每次顺时针加1 mod4')
 if '最初是' in t and '镜像' in t and '箭头方向' in t:
  m=re.search(r'最初是\s*(\d+).*转\s*(\d+)',t)
  if m:return ok(-(int(m[1])+int(m[2]))%4,'旋转后水平镜像交换左右')
 if '一盏灯最初' in t and '每组' in t:
  a,b,c=ns[:3];return ok((('最初亮' in t)+a*b+c)%2,'每次开关翻转，取奇偶')
 if '白球' in t and '同色放回一个黑球' in t:return ok(ns[0]%2,'白球个数奇偶不变')
 if '剪出' in t and '折痕' in t and '完全展开后' in t:
  m=re.search(r'剪出\s*(\d+)\s*个.*?、\s*(\d+)\s*个',t)
  if m:return ok(4*int(m[1])+2*int(m[2])+('交点剪一个孔' in t),'内部四份、折边两份、交点一份')
 raise ValueError('No independent rule for exact actual prompt: '+t)
def enter(val):
 q=loc(p,'competitionPick')
 if q.count():
  def asnum(t):
   try:return F(norm(t))
   except:return None
  hits=[v for v in q.all() if asnum(v.inner_text())==F(val)]
  assert len(hits)==1,(val,q.all_inner_texts());hits[0].click()
 else:
  q=p.locator('#app [data-competition-input="main"]:visible')
  assert q.count()==1;q.fill(val)
def original_home():
 math_home(p);unlock(p)
 for code,want in [('AMC8',False),('original',True)]:
  q=p.locator('[data-action=sourceToggle][data-code="'+code+'"]:visible')
  if not q.count():
   t=p.get_by_text('细化已掌握知识 / 指定真题',exact=True)
   if t.count():t.click();ready(p)
   q=p.locator('[data-action=sourceToggle][data-code="'+code+'"]:visible')
  assert q.count()
  if (q.first.get_attribute('aria-pressed')=='true')!=want:q.first.click();ready(p)
 # Remove the old single AMC8 exam filter through its actual parent control.
 if raw(KEY)['topicPractice'].get('examIds'):
  q=loc(p,'sourceExamClear')
  if not q.count():
   more=p.get_by_text('细化已掌握知识 / 指定真题',exact=True)
   if more.count():more.click();ready(p)
   q=loc(p,'sourceExamClear')
  assert q.count() and q.first.is_enabled(),controls(p)
  q.first.click();ready(p)
 assert not raw(KEY)['topicPractice'].get('examIds'),controls(p)
def save():
 (OUT/'d1-persona-variant-delta.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def visible_variant():
 d=p.locator('details.competition-extension:visible').first
 return {'text':d.inner_text(),'html':d.evaluate('e=>e.outerHTML'),'scope':p.evaluate("""()=>{let w=competitionState();return {active:w.activeScopeId,scopes:Object.entries(w.scopes).filter(([k,v])=>k!=='main').map(([k,v])=>({id:k,help:v.help,answerState:v.answerState,input:v.input,feedback:v.feedback,model:v.model,sketch:v.sketch}))}}""")}
def solve_var(text):
 t=text.strip()
 ns=[F(v) for v in re.findall(r'\d+(?:\.\d+)?(?:/\d+)?',t)]
 # Explicit fresh changed conditions only, not answer-bearing product fields.
 if '两个正整数的乘积' in t and '和最小' in t:
  n=int(ns[0]);pairs=[(i,n//i) for i in range(1,n+1) if n%i==0];best=min(sum(v) for v in pairs);return str(best),f'因数对{pairs}；最小和{best}'
 if '两个正整数的和' in t and '乘积最大' in t:
  n=int(ns[0]);return str((n//2)*(n-n//2)),'固定和，两个整数尽量接近'
 if '等腰三角形' in t and '外角' in t:
  if '顶角' in t and '底角' in t and '外角是多少' in t:return str(180-(180-ns[0])/2),'两底角平分180−顶角；外角与底角互补'
 if '沿正' in t and '每次转向' in t:return str(360/ns[0]),'一周外角360°均分'
 return solve({'prompt':t,'visible':t})
def record_state():
 return p.evaluate("""()=>{let w=competitionState(),t=playerTask();return {task:t.id,workId:w.workId,active:w.activeScopeId,scopes:Object.fromEntries(Object.entries(w.scopes).map(([k,s])=>[k,{help:s.help,answerState:s.answerState,input:s.input,feedback:s.feedback,model:s.model,sketch:s.sketch}])),cursor:topicSession()?.cursor,sessionId:topicSession()?.id}}""")
def prompt_from(d):
 # Capture only actual visible prompt, never extension.answer/acceptedAnswers.
 q=d.locator('[data-variation-prompt],.extension-prompt,.competition-extension-prompt,.task-title')
 if q.count():return q.first.inner_text()
 return d.evaluate("""e=>{let q=[...e.querySelectorAll('p,h2,h3,h4')].find(x=>x.getClientRects().length&&x.textContent.includes('？'));return q?.innerText||''}""")
try:
 with sync_playwright() as pw:
  b=getattr(pw,ENGINE).launch(headless=True,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if ENGINE=='chromium' else {}))
  st=json.loads(next(Path('/tmp/d-latest').rglob('*-storage.json')).read_text());ctx=b.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True)
  p=ctx.new_page();p.set_default_timeout(20000);p.on('dialog',lambda d:d.accept() if d.type=='beforeunload' or '家长' in d.message or '草稿' in d.message else d.dismiss())
  x['identityBefore']=idhash(p);ready_profile(p);old=me();rb=revents();oldcomp=cs();s0=raw(KEY)['topicPractice']['session'];x['sessionId']=s0['id'];x['oldAttemptCount']=len(oldcomp.get('attempts',[]))
  math_home(p);q=loc(p,'topicResume')
  if q.count() and q.first.is_enabled():q.first.click();ready(p)
  elif loc(p,'topicPrevious').count():pass
  else:raise ValueError('native existing session resume unavailable')
  assert record()['sessionId']==s0['id']
  for i in range(10):
   q=record();row={'index':q['cursor'],'task':q['id'],'before':q,'oldState':record_state()};x['rows'].append(row);save()
   if loc(p,'competitionIndependentVariation').count():
    row['mainBefore']=snap(p,'existing-main-'+str(i));before=record_state();click('competitionIndependentVariation')
    row['variantInitial']=visible_variant();row['variantBeforeShot']=snap(p,'variant-before-'+str(i))
    d=p.locator('details.competition-extension:visible').first;prompt=prompt_from(d);row['prompt']=prompt
    try:
     assert prompt and '？' in prompt
     v=record_state();assert v['active'].startswith('variation:') and not v['scopes'][v['active']]['help'].get('revealedHintIds') and not v['scopes'][v['active']]['help'].get('solutionSeen')
     val,why=solve_var(prompt);row['independentValue']=val;row['derivation']=why
     # Real variant scope input only, never repeat main response.
     inp=d.locator('[data-competition-input="extension"]:visible');assert inp.count()==1
     inp.fill(val);d.locator('[data-action=competitionExtensionCheck]:visible').first.click();ready(p)
     row['variantAfter']=visible_variant();row['variantAfterShot']=snap(p,'variant-after-'+str(i))
     row['newExtensionRecords']=cs().get('extensions',[])[len(oldcomp.get('extensions',[])):]
     row['mainHelpPreserved']=before['scopes']['main']['help']==record_state()['scopes']['main']['help']
    except Exception as e:row['variantGap']=repr(e)
    # One fresh extension per saved profile; no main replay.
    save();break
   prev=loc(p,'topicPrevious')
   if not prev.count() or not prev.first.is_enabled():break
   prev.first.click();ready(p)
  x['oldAttemptsExact']=cs().get('attempts',[])==oldcomp.get('attempts',[]);x['oldMathExact']=retained(old,me());x['oldReadingExact']=retained(rb,revents());assert x['oldAttemptsExact'] and x['oldMathExact'] and x['oldReadingExact']
  x['identityAfter']=idhash(p);ctx.storage_state(path=str(OUT/'d1-persona-variant-storage.json'));ctx.close();b.close()
except Exception as e:x['errors'].append(repr(e))
finally:srv.shutdown();save();print('D1_VARIANT '+json.dumps({'profile':PROFILE,'rows':[(r['task'],r.get('prompt'),r.get('variantGap'),r.get('newExtensionRecords')) for r in x['rows']],'errors':x['errors']},ensure_ascii=False),flush=True)
