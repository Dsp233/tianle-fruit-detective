import json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path.cwd()
sys.path.insert(0,str(root/'tools'))
from g1_reading_packets import config,unpack
c=config((root/'index.html').read_text())
row,=[r for r in c['math']['scripts'] if b'function invariantBoard(t)' in unpack(r,lambda x:(root/x).read_bytes())]
src=unpack(row,lambda x:(root/x).read_bytes()).decode()
i=src.index('function invariantBoard(t)')
src=src[i:src.index('\nfunction ',i+25)]
output={}
with sync_playwright() as pw:
 for name in ('chromium','webkit'):
  opts={'executable_path':os.environ['AMC_CHROMIUM'],'args':['--no-sandbox']} if name=='chromium' else {}
  b=getattr(pw,name).launch(**opts)
  p=b.new_page(viewport={'width':390,'height':844})
  p.goto('http://127.0.0.1:4186/')
  p.locator('[data-home-hub] [data-action=reading]').click()
  p.wait_for_function("window.__AMC8_ReadingRuntime?.engine()?.status().status==='ready'")
  proof=p.evaluate("""s=>{
   const state={log:[],slots:[null],records:[],failed:[],state:{order:['A','B','C'],colors:{A:'蓝',B:'蓝',C:'蓝'}},selection:[],history:[],verdict:'',proof:''};
   const invariantState=()=>state, esc=x=>String(x).replace(/</g,'&lt;'), invariantCoin=()=>'<button>原卡</button>', invariantRuleLabel=()=> '每次交换位置相邻的两张原卡，颜色不改', invariantLedger=()=>'<section>逐状态计数</section>';
   const fn=eval('('+s+')');
   const cases=[
    [{kind:'proof',rule:'swapAdjacent',goal:['红','蓝','蓝']},false],
    [{kind:'filter',items:['A'],conditions:[]},false],
    [{kind:'proof',rule:'swapAdjacent',goal:['红','蓝','蓝'],context:'已有正常标题'},true],
    [{kind:'filter',items:['A'],conditions:[],context:'  '},false],
    [{kind:'filter',items:['A'],conditions:[],context:'<真实标题>'},true],
   ];
   return cases.map(([task,expect])=>{const d=document.createElement('div');d.innerHTML=fn(task);return {kind:task.kind,hasHeading:!!d.querySelector('h3'),expect,undefinedVisible:d.textContent.includes('undefined'),originalControls:!!d.querySelector(task.kind==='proof'?'[data-action=invariantProof]':'[data-action=invariantRecord]'),safelyEscaped:task.context!=='<真实标题>'||d.querySelector('h3')?.textContent===task.context};});
  }""",src)
  assert all(x['hasHeading']==x['expect'] and not x['undefinedVisible'] and x['originalControls'] and x['safelyEscaped'] for x in proof),proof
  assert p.evaluate("""()=>{const r=__AMC8_ReadingRuntime;r.openMaterials(['DX-W01-F3-S']);r.handle('rdReadDone');return r.engine().current()?.question?.id;}""")=='DX-W01-F3-S-Q1'
  pick=p.locator('[data-action=rdPick][data-index="0"]')
  pick.click();p.locator('[data-action=rdSubmit]').click()
  p.locator('[data-action=rdNext]').first.click()
  state=p.evaluate("""()=>{const e=__AMC8_ReadingRuntime.engine().current();return {id:e.question.id,passage:e.material.text};}""")
  assert state['id']=='DX-W01-F3-S-Q2' and '先别碰电线' in state['passage'],state
  reading=p.locator('.rd-question').evaluate("el=>{const x=el.cloneNode(true);x.querySelectorAll('.rd-pinyin').forEach(n=>n.remove());return x.textContent;}")
  assert '有原文依据' in reading and '接好松出的线头' not in reading,reading
  p.locator('[data-action=rdPick][data-index="2"]').click();p.locator('[data-action=rdSubmit]').click()
  answer=p.evaluate("""()=>__AMC8_ReadingRuntime.engine().current().attempts.at(-1)""")
  assert answer['selected']==2 and answer['correct']
  output[name]={'issue177RendererCases':proof,'issue183':{'question':state['id'],'choiceIndex':2,'correct':True,'textSafetyBoundary':True}}
  b.close()
print(json.dumps(output,ensure_ascii=False,indent=2))
