"""C #167-169: presentation-only changes to the frozen packets."""
import argparse, copy, json, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from g1_reading_packets import ENTRIES, config, pack, replace_config, unpack, sha
BASE="2cd04c699904ed252a774f4f2cb2dc211f6da4c3"
# Hints: use the existing reviewed variation semantics, not solution text or answer.
# Explicit exceptions for changed configurations and relations which would reveal
# the requested invariant or a critical decision if copied verbatim.
HINTS=r"""
 function variationHints(c){
  const s=c.extension, f=c.recipe.familyId,k=c.recipe.configurationId||f, spec=c.quality?.variationSpec||{};
  if(s.hints?.length)return s.hints;
  const pair={
   telescopingDifferences:['把变式中不再计入的括号圈出来。现在从哪个括号开始？','写出新起点附近的两个相邻差，观察正负项如何抵消；再自己找保留下来的两个端点。'],
   'natural-angleRatio':['先辨认这次图形有几条边、要求的是哪一个角；原来的比例份数还能直接用吗？','用新图形的内角总和除以四个比例数的和，得到每份角度；再选择所求角对应的份数。'],
   riverTravel:['水流条件变了，去程和回程各自受到什么影响？哪些路程没有改变？','没有水流时，两段都按静水速度行驶；分别用路程除以对应速度，再把往返时间合起来。'],
   mixedPacks:['变式允许超过需要的支数。原来因多买而被排除的方案，现在还能排除吗？','分别设4支装为a包、6支装为b包。筛选4a+6b不少于需求量的非负整数方案，再比较两类包的总费用。'],
   divisorPowers:['网格每格对应一个因数。现在只找平方因数，想一想平方数是怎样由一个整数得到的。','把一个因数写成两个质数的幂；如果它是某个整数的平方，两个指数与那个整数的指数有什么关系？自己在网格中挑选并计数。'],
   pairedSum:['这次只保留哪一类整数？先确定新的第一项、最后一项和项数。','把保留下来的数正反排列，观察对应两数之和；由你完成配对及求和。'],
   recurrenceRemainders:['初始项改变了，先写出新的两个余数。怎样确认循环真的回到起点？','连续按相邻两项规则取余，找到重复的有序余数对；把指定项数拆成完整周期和余段，分别计入。'],
   recurrenceBackwards:['标出改变的是哪一个初始项，另一项和递推规则是否仍相同？','沿项号追踪变化；用每项等于前两项之和的规则，分别更新所求位置之前的相邻两项。'],
   recurrenceForward:['交换初始项后，标清第1项和第2项；不能把项号当数值。','按相同的相邻两项递推关系逐项更新，到题目指定项号停止。'],
   recurrenceTotal:['找出本次累计的起止项号，和原题的范围有什么不同？','把新的累计区间按递推关系展开；观察消去后还剩哪些项，再完成求和。'],
   parityPermutations:k==='first-odd-transfer'?['首位新增了什么要求？先辨认哪类数字仍不能相邻。','先排奇数，再标出允许插入偶数的间隙；检查首位限制排除了哪个间隙，自己数合法排列。']:['辨认变式中哪类数字不能相邻，另一类数字先怎样安排？','先排列不受相邻限制的一类，再从间隙选位置放另一类；核对两类数字的内部顺序。'],
   'natural-weighted':s.key==='remove-high-to-target-v2'?['只让高分组成员离开，哪些量会同时变化？先标出原人数和原总分。','设离开x人，把剩余总分和人数分别写成含x的式子；比较合法整数x下的新均分与阈值。']:['交换人数后，每组个人得分是否变化？先把新人数放回正确组。','分别用人数乘个人得分得到各组总分，再用合计总分除以新总人数。'],
   'natural-fractionWeighted':['交换两组人数后，哪组得分应乘哪个人数？','分别还原两组总分，合并后再除以总人数，不能直接平均两个组的个人分数。'],
   jointWork:['变式中哪些人仍在工作？总工作量是否改变？','用实际参与者各自的工作速率建立新关系，再用总工作量求时间。'],
   shadowSimilarity:['新的光照条件下，两根杆的高度与影长各有哪些变化？','分别画出两组对应的高与影长；检验同一时刻的相似比例，再判断所求量。'],
   'natural-tiles':['地面尺寸改变后，重新找允许整铺的正方形砖边长。','用新地面两边的共同因数确定最大规格；分别计算两方向砖数，再合起来。'],
   unitConversion:['总容量与单杯容量，哪一个改变？先统一容量单位。','用总容量除以新的每杯容量，检查整杯数与剩余量，不沿用原杯数。'],
   machineOrder:['输入改变后，把同一个新输入分别放进两种机器顺序。','分别列出两条运算链并比较它们的输出差；看看含输入的部分是否抵消。'],
   rectangleDiagonalArea:['这次哪条边改变，另一边及对角线划分的关系是否保持？','先求新长方形面积，再考虑对角线分出的三角形占多少。'],
   lShapeArea:['缺口的位置改变了；本次问的是面积还是周长？','分别表示完整外形面积与挖去的面积，再比较变式所求。'],
   circleRingRatio:['新半径怎样对应原半径？先区分圆环面积与整个圆面积。','分别按新半径写分子和分母的面积表达式，再约分判断比例。'],
   coordinateHorizontal:['两点都移动后，先标出新坐标；题目问的是点的位置还是距离？','比较新旧两点的横坐标差，判断共同的平移量在相减时怎样作用。'],
   cubeSteps:['哪一个方向的厚度改变？每列的高度是否还按原规则排列？','按新的每层厚度和各列高度分别计数，再合计。'],
   medianSort:['把修改后的最大值放回排序表，看看中间位置是哪一个。','按人数奇偶确定中位数位置，从新的有序数据取值，而不是求平均数。'],
   neighborProducts:['这次左右偏移的距离改变了，中心数有没有变？','把左右两数写成中心数加减新偏移，展开乘积再与中心数的平方比较。'],
   rectanglePointAreas:['P移动后，分别找相对三角形的底和高。','把相对三角形的高相加，与长方形对应边比较，再判断所求面积。'],
   lightSwitchParity:['标出初始状态和新增的按键次数。','用每按一次翻转一次的规则比较总次数的奇偶，自己确定最终状态。'],
   ballReplacement:['标出新增的球；每种合法操作会改变白球数多少？','检查操作前后白球数的奇偶，再判断只剩一个球时与颜色的关系。'],
   ageDifference:['标出新年龄倍数对应的是过去、现在还是未来。','利用两人每年同时增加相同岁数的关系，列出新时刻的两人年龄并比较倍数。'],
   'integratedWeightedPlan':k==='mean-admission'?['先找新人数限制及达到目标均分的条件，再看购买要求。','用原总分、新增人数和新总人数比较均分阈值；对可行人数分别核对整包数量与费用。']:['本次优化的是费用还是人数？先标出预算与增分条件。','分别设个人班人数和三人班组数，比较人数互斥、组数上限、增分及预算的可行组合。'],
   integratedRatioPlan:k==='perimeter-fence'?['门洞条件改变后，哪些边要覆盖？已有板材是否仍可使用？','用新覆盖长度扣除可用板材，求不足的完整板数，再比较合法整包与单块购买方案。']:null
  }[f];
  if(pair)return pair;
  const model=c.quality?.modelId||c.modelId;
  const policy=typeof CompetitionDesign!=='undefined'?CompetitionDesign.variationScaffold?.(c):null;
  if(policy)return policy;
  // Integrated tasks do not use CompetitionDesign; use the actual authored
  // changed goal and quantities without reading solution or expectedAnswer.
  const goal=s.problemState?.goal?.quantityId||s.problemState?.goal?.object;
  const prompt=String(s.prompt||'').trim();
  const first='本次条件是“'+prompt+'”。先标出最终要找的量，以及不能沿用的原条件。';
  const integrated={
   'boundary-and-area':'按变式新的边界把外边、内部连接处或新增部分分别列出，再用对应长度建立所求关系。',
   'total-and-position':'把变式中新增、移除或重新分组的数量分别标出；先写总量和每组约束，再比较题目指定的目标。'
  };
  return [first,integrated[model]||('用变式实际给出的条件'+(goal?'和新的所求量':'')+'列出关系；逐一检查合法候选及所求单位。')];
 }
"""
DESIGN=r"""
 function variationScaffold(c){
  const f=c.recipe.familyId, spec=c.quality?.variationSpec||{}, v=variations[f];
  if(!v)return null;
  const category=spec.category||v.category;
  const relation=spec.decision||v.recheck;
  const model=configs[f]?.model;
  const h1={
   'goal':'先圈出变式最终所求的对象，哪些原条件仍然约束它？',
   'constraint':'先标出新增或取消的限制，想想原来的合法候选中哪些需要重新检查。',
   'whole':'先为变式中的每一个份量标出它对应的整体，原整体是否仍然适用？',
   'dependency':'沿着变式的运算或数量变化顺序标出改变的一步，找出它影响的下一个量。',
   'boundary':'先写出这次的起点、终点和允许的边界，哪些位置现在应计入？',
   'sampling':'先确定变式实际随机选取的对象，重新画出等可能的样本范围。',
   'invariant':'把改变的量和未声明改变的量分开，先比较同一关系在新条件下是否还成立。'
  }[category]||'先找出变式中改变的数量关系，标清仍然成立的原条件。';
  // Existing semantic definitions already describe the changed relationship.
  // Explicit exceptions above protect invariant outcomes and sensitive hints.
  const first=(hintPolicy[model]||h1)+' '+h1;
  return [first,relation+'。请按这个关系自己完成变式的判断或计算。'];
 }
"""
OLD="source.hints||['比较变式和主问题：已知条件、所求目标或整体发生了什么变化？','按照变式的新条件重新建立数量关系，再检查单位与边界。']"
def edit(s,a,b):
    assert s.count(a)==1,("anchor",a[:150],s.count(a))
    return s.replace(a,b,1)
def revise(raw):
    s=raw.decode("utf-8")
    if OLD in s:
        s=edit(s," function resolve(task,scopeId='main'){",HINTS+" function resolve(task,scopeId='main'){")
        s=edit(s,OLD,"variationHints(c)")
        s=edit(s," const targeted={\n  missingAverage:", """ const targeted={
  recurrenceRemainders:(c,v)=>v?'先确认变式的初始余数对及循环起点；把指定项数拆成完整周期和剩余项，核查最后一个项号有没有计入。':'请分别核对完整周期数、末段余数和最后一个项号：只统计完整周期够吗？最后一项是否已经包含在末段？用相邻余数对确认周期，再自己核对总和。',
  missingAverage:""")
    if "前一项 = 当前项−紧邻的前项。" in s:
        s=edit(s,"前一项 = 当前项−紧邻的前项。","已知相邻的第k−1项和第k项（k≥3），第k−2项 = 第k项−第k−1项。")
    if "4×包数+6×包数=" in s:
        s=edit(s,"4×包数+6×包数=","4×a+6×b（a为4支装包数，b为6支装包数）=")
    if "case 'divisorPowers':return {kind:'scene-exponentGrid'" in s:
        s=edit(s,"even:v,caption:v?'两个指数都须为偶数':'每个因数由两个指数唯一确定'","even:false,caption:v?'每格对应一个因数；由你判断哪些格对应平方因数':'每个因数由两个指数唯一确定'")
        s=edit(s," return {configs,family,revise,decorate,scene,load,comfort,familyLoads};",DESIGN+" return {configs,family,revise,decorate,scene,load,comfort,familyLoads,variationScaffold};")
        # The solution frame is disclosed only after explicit solution action.
        s=edit(s,"  const solvedVariation=copy(variation);","  const solvedVariation=copy(variation);\n  if(f.id==='divisorPowers'){solvedVariation.even=true;solvedVariation.caption='两个指数都须为偶数';}")
    return s.encode("utf-8")
def apply(site,out):
    overlay=out/"overlay"; overlay.mkdir(parents=True,exist_ok=False)
    files={};changes={}
    def put(path,body):
        if path.startswith("assets/") and (site/path).exists():assert (site/path).read_bytes()==body
        for dest in (site/path,overlay/path):
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body)
        files[path]=sha(body)
    for name in (*ENTRIES,"qa/index.html"):
        html=(site/name).read_text(encoding="utf-8");cfg=config(html);before=copy.deepcopy(cfg)
        rows=cfg["math"]["scripts"];changed=0
        for i,row in enumerate(rows):
            raw=unpack(row,lambda n:(site/n).read_bytes());revised=revise(raw)
            if revised==raw:continue
            subprocess.run(["node","--check","-"],input=revised,check=True)
            new=pack(revised,"final-integration",put,kind="js")
            assert unpack(new,lambda n:(site/n).read_bytes())==revised
            if row["id"] in changes:assert changes[row["id"]]==new
            changes[row["id"]]=new;rows[i]=new;changed+=1
        assert changed==3,(name,changed)
        expect=copy.deepcopy(before);expect["math"]["scripts"]=[changes.get(x["id"],x) for x in expect["math"]["scripts"]]
        assert cfg==expect
        put(name,replace_config(html,cfg).encode("utf-8"))
    report={"base":BASE,"scope":"C #167 #168 #169 presentation only","packetChanges":changes,"files":files,"allOtherConfigurationUnchanged":True}
    (out/"candidate-manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("C167_169_CANDIDATE "+json.dumps(report,ensure_ascii=False),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--site",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();apply(a.site,a.out)
