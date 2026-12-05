import json,os
from playwright.sync_api import sync_playwright

def ready(p):
    p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=60000)

def click(p,a,code=None):
    q=p.locator(f'#app [data-action="{a}"]'+(f'[data-code="{code}"]' if code else '')+':visible')
    assert q.count()==1,(a,code,q.count())
    q.click()
    ready(p)

out={}
with sync_playwright() as pw:
 for engine in ('chromium','webkit'):
  options={'executable_path':os.environ['AMC_CHROMIUM'],'args':['--no-sandbox','--disable-dev-shm-usage']} if engine=='chromium' else {}
  b=getattr(pw,engine).launch(**options)
  out[engine]={}
  for skill in ('N04.06','G03.04','C03.02'):
   ctx=b.new_context(viewport={'width':1024,'height':768});p=ctx.new_page();errors=[]
   p.on('pageerror',lambda e:errors.append(str(e)))
   p.goto('http://127.0.0.1:4187/index.html#math',wait_until='domcontentloaded');ready(p)
   q=p.locator('#app summary').filter(has_text='家长查看')
   if not p.locator('#app [data-action=knowledge]:visible').count() and q.count(): q.first.click();ready(p)
   click(p,'knowledge');click(p,'network',skill.split('.')[0]);click(p,'networkSkill',skill);click(p,'learn',skill);click(p,'demo',skill)
   sections=p.evaluate("()=>demoGroups(DEMO_TASKS[demoSkillId]).length")
   # Exercise the normal next-step UI. Click via DOM for speed after each rerender.
   for i in range(sections):
    p.locator('[data-action=demoNext]:enabled').evaluate('el=>el.click()')
    assert p.evaluate('()=>demoCursor')==i+1,(engine,skill,i)
   z=p.evaluate("()=>({task:DEMO_TASKS[demoSkillId],work:draft.work,grade:taskAdapter(DEMO_TASKS[demoSkillId]).grade(DEMO_TASKS[demoSkillId])})")
   t,w=z['task'],z['work'];assert z['grade']['ok'] and not errors,(engine,skill,z['grade'],errors)
   board=p.locator('#app').inner_text()
   if skill=='N04.06':
    assert w['steps']==12 and w['choice']==4 and '3整轮' in board and '余0' in board
    result={'steps':w['steps'],'position':w['choice'],'remainder':0}
   elif skill=='G03.04':
    assert w['removed']==['0,2'] and w['answer']==19 and '周长从18增加到20' in board
    cells={(x,y) for x in range(t['rows']) for y in range(t['cols'])}-{(0,2)}
    new=sum((r+dr,c+dc) not in cells for r,c in cells for dr,dc in [(0,1),(0,-1),(1,0),(-1,0)])
    assert new==20
    result={'cell':w['removed'][0],'area':w['answer'],'perimeter':new}
   else:
    rows=[item['tuple'] for item in w['models'][0]['records']]
    assert len(rows)==6 and all(len(set(x))==3 for x in rows) and not t['models'][0]['repeat']
    result={'orders':len(rows),'repetition':False}
   assert p.locator('[data-action=demoNext]').is_disabled()
   out[engine][skill]={'id':t['id'],'completedGroups':sections,'actual':result,'graderPassed':True}
   ctx.close()
  b.close()
print(json.dumps(out,ensure_ascii=False,indent=2))
