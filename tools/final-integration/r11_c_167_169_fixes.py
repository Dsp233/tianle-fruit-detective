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
   lShapeArea:k==='amc2000-06-full'?['这次尺寸不变，但求的是阴影L形的周长；先沿真正外边界描一圈。','按水平和竖直方向分段，利用已知长宽推回缺失边长，再把外露边长逐段相加。']:['缺口的位置改变了；本次问的是面积还是周长？','分别表示完整外形面积与挖去的面积，再比较变式所求。'],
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
   integratedRatioPlan:k==='perimeter-fence'?['门洞条件改变后，哪些边要覆盖？已有板材是否仍可使用？','用新覆盖长度扣除可用板材，求不足的完整板数，再比较合法整包与单块购买方案。']:k==='length-border'?['新目标是在预算内求边框宽度；先标清边框面积和中央留下的长宽限制。','设边框宽度为正整数，分别比较各宽度下中央尺寸、需用砖数及费用，筛选合法宽度再找最大值。']:null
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

 const variationGuidance={};
 function guidance(ids,h1,h2){for(const id of ids.split(' '))variationGuidance[id]=[h1,h2]}
 guidance('reverseDigits','先把交换前后的两位数与它们的十位、个位分别对应。变式保留的是哪一个和？','设两个数字为a、b。交换前后的数可写成10a+b和10b+a；用两数的和确定数字和，再用新数字差判断较小两位数。');
 guidance('fractionBackwards','给每次取走的分数圈出它对应的整体；后一次还以剩余量为整体吗？','把最初总数看作一整个量，两次取出的量都按题目指定的整体表示；用原量减去两次用量。');
 guidance('fractionSharedRemainder','给每次取走的分数圈出它对应的整体；后一次还以剩余量为整体吗？','把最初总数看作一整个量，两次取出的量都按题目指定的整体表示；从原量减去第一次取出量，加上中间放回的量，再减去第二次取出量。');
 guidance('percentRoundTrip percentRestore','要恢复到原价，先找出第一次变价后与原价之间的差额。百分比以哪个价格为整体？','把恢复时需要增加或减少的金额作为分子，变价后的价格作为分母；再换算成百分比。');
 guidance('squareBorder','沿新边框的左侧和上侧描线；看看相接的角属于哪几条边。','把两条新增边分别计数，再核对左上相接处是否被重复计入。');
 guidance('ratioEqualize','变式只改变蓝球数，红球的原来数量如何保持？','用原来的比和两种球的数量差还原各组数量；只从蓝球中扣掉题给数量，再求新的合计。');
 guidance('packPrice rule-packs-exact','变式允许多买后，哪些整包购买方案需要重新考虑？','分别比较整包数和需要的单买数。筛选总件数至少达到需求的方案，再比较费用，包括刚超过需求的整包方案。');
 guidance('equalDistanceSpeed','这次两个方向相同的是时间还是路程？分别标出两段速度。','用各段速度乘相同的时间得到两段路程，再用总路程除以总时间。');
 guidance('oppositeScale','这次长和宽都改变；先确定两个方向的长度倍率。','把长方形面积写成新长乘新宽，与原来的长乘宽比较，自己化简面积倍率。');
 guidance('balanceCancel','右边少了什么？先从原来平衡的两边比较变化。','把拿走的盒子的重量作为右边减少的量，再检查在右侧补上多少才能恢复等式。');
 guidance('tickets','总票价保留，但总人数不再固定；两种票各能取哪些整数人数？','分别设成人、儿童人数为非负整数，固定一个人数，用剩余总价检验另一个是否合法；不要漏掉一种票为零的情形。');
 guidance('linearTable repeatedMachine','把新操作顺序画成箭头，标明原来的固定加数和乘数。','先加再乘时，加上的量也会被乘；每次按新顺序更新输出，若要重复就把该输出送入下一次。');
 guidance('divisibleDigits','这次末位条件变了，但数字和的整除条件仍在；两个空格各有哪些可能？','从较大的合法数字开始，逐个核查末位奇偶和全部数字之和是否为9的倍数。');
 guidance('factorBalance','目标从和最小改成和最大，原来的乘积与正整数条件是否仍有效？','把给定乘积的合法正因数成对列出，再逐对比较两个因数的和，核查最大候选。');
 guidance('bells','把起点和终点标在新的时间线上，题目允许数到哪些时刻？','先找两铃共同响的时间间隔，再从实际起点数到允许的终点；检查两端是否都计入。');
 guidance('lastDigit','分别标出题目所给的两个幂的指数，观察个位数字是否有循环。','用完整循环定位两个幂各自的个位；将这两个个位相加，再判断和的个位。');
 guidance('fixedPerimeter','周长不变，但两边有新的最小长度；面积目标也改了。','用半周长确定两边之和，列满足边长限制的整数对，再比较这些面积。');
 guidance('outsideAngle','标出同一个外角和两个不与它相邻的内角，变式问的是哪一个？','利用外角与相邻内角互补、外角与两个远端内角的关系；结合原来的等腰或已知角条件确定所求角。');
 guidance('overlapSquares','先把两张纸分成只在第一张、只在第二张、两张重叠三类区域。','两张纸的面积相加会重复数重叠区域；这次目标只保留恰好覆盖一次的区域，想想应怎样扣除。');
 guidance('circleRoute','把A、B之间的两段互补弧标出来；去回路线必须覆盖哪些部分？','比较去程和回程的方向及弧段长度，检查每段至少覆盖一次并尽量避免重复走。');
 guidance('similarAreaPerimeter','周长倍率与相似图形的哪一种长度倍率相对应？','先由相似图形的周长确定对应边倍率，再看面积包含两个长度方向，写出面积倍率。');
 guidance('ladderShift','把梯子、墙和地面画成直角三角形，标出不变的边和新已知边。','用固定的梯长作为斜边，将新高度和未知底距放入直角三角形的平方关系中。');
 guidance('paintedCube','这次实际涂色的是哪些面？两个涂色面是否相邻？','按与涂色面的接触情况给小块分类，分别数顶层和底层中满足条件的小块；检查有无重复。');
 guidance('exactlyOneSet','把只在棋组、只在球组和两组都在的人分开。这个人从哪一类移到哪一类？','原人数不变，按照这一次成员移动更新三类人数，再合计恰好在一组的两类。');
 guidance('gridDetour','新规则固定了第一步，原来避开P的限制还存在吗？','从第一步之后的位置开始，数到终点还需要多少向上和向右的步数，再排列这些剩余步。');
 guidance('adjacentLine','新的相邻要求与原来相反；完整排列集合中哪些不合格？','把相邻的两人暂时视为一个整体并考虑内部顺序，比较全部排列与这一不合格类别。');
 guidance('restrictedTeam','两个人现在必须同时被选中，剩余位置需要从哪些人中选择？','把固定入选者与可选者分开，只数第三人的合法选择；不分职位时不要把顺序重复计入。');
 guidance('digitComplement','标出唯一允许出现9的位置；其他位置还能使用9吗？','按9所在位置分成互斥情况，再数各情况下其他位置的合法选择，最后合并。');
 guidance('chartScale','先用原图的一组柱高与人数找每格代表多少人；新柱高改变了几格？','每组增加的实际人数由新增格数与每格人数决定，再合计各组的增量。');
 guidance('missingAverage','取出的那个数还需要先确定；放回两次会同时改变哪些量？','用前后平均数与个数还原两个总和，比较得到取出的数；按新总和和新个数求平均。');
 guidance('diceSum','先圈出两枚骰子点数不同的有序结果；哪些原样本现在被排除？','只在新允许的有序点数对中数总数和目标点数和的结果数，再用后者除以前者。');
 guidance('foldHoles','比较孔在单条折痕上与在折纸内部时，展开后会怎样复制。','分别画出原位置和新位置在两次展开中的对应孔，核对其他孔的数量不变后求新总数。');
 guidance('checkerDomino','给被去掉的两个角分别标颜色，检查每块骨牌覆盖的颜色。','先由剩余两种颜色的格数限制可铺块数，再尝试构造达到该限制的合法摆法。');
 guidance('natural-catch','追上时两人在同一位置。之后谁停下，谁仍运动？','从追上这一时刻重新计时，用仍运动者的速度和题给的继续时长求新的间距。');
 guidance('natural-pairChance','第一次取球后放回，第二次袋中红球数和总数怎样变化？','分别写出两次取到红球的概率，按放回后的实际样本范围计算连续两次都红的概率。');
 guidance('natural-unionChance natural-complementChance','已知至少参加一组后，组外的人是否仍在本次抽样范围？','把只参加一组与同时参加两组分开，合并成新的样本总数；用两组交集作为有利对象。');
 guidance('natural-offers','两店费用各有固定项和随购买件数改变的项；变式问的是哪一个临界量？','分别写出购买x件时两店的整单费用，比较甲店不高于乙店的条件，并检查临界整数件数。');
 guidance('natural-digitCount natural-distinctDigitCount','重新标出十位与个位各可用的数字，看看新的重复规则改变了哪些组合。','按十位分组列个位候选，使用本题的新重复条件和仍有效的整除条件筛选，合并各组。');
 guidance('natural-coordinateDistance','只许水平和竖直走时，需要分别改变哪个坐标？','用两点横坐标差的绝对值与纵坐标差的绝对值表示两方向距离，再合计最短网格路线。');
 guidance('routeProbability','原来的P点限制取消，现在关注第一步向上的路线。','把全部最短路线作为样本空间；再固定第一步，数剩余步的合法安排，形成所求概率。');
 guidance('cubeProbability','条件变为已经取到涂色小块，未涂色的是否仍属样本？','按接触涂色面的个数分类，分母只包括至少一面涂色者；分子只包括恰好两面者。');
 guidance('overlapProbability','等可能选点的范围从两张纸覆盖的范围改成哪里？','用第一张正方形的面积作为新样本总面积；由两方向的实际重叠长度求有利面积。');
 guidance('ratioUnion','同一人新增球组身份时，棋组、球组、两组交集分别怎样变化？','用原题条件还原各组人数，按新增成员更新组计数，再比较新棋组人数与球组人数。');
 guidance('chartAverage','新增一个得6分的人，会改变人数、总分还是两者？','用各档分数乘实际人数求原总分，再同时更新总分和人数后求新均分。');
 guidance('digitInsert','变式仍需保留原数字的先后顺序，只改变哪个比较目标？','按每个合法插入位置形成三位数，比较各位的大小，自己选出符合新目标的一个。');
 guidance('numberAppend','这次添的数字放在原数前面；先标出它占的数位。','把新数与原数按位对齐，检查原来的十位和个位是否移动；用新数减去原数。');
 guidance('fractionDifferentWholes','两盒糖果的分数分别以哪个盒子的糖果为整体？变式改求剩下还是取出？','逐盒用各自总数和取出分数求余量，再合计两盒剩余糖果，不把两个整体混在一起。');
 guidance('discountOrder','把折扣与固定减价按变式顺序排列，找出折扣实际作用的价格。','先从原价扣除固定金额，再按题给折扣作用于新的价格；核对最后的金额。');
 guidance('squareBounds','把根号内的数放在两个相邻整数的平方之间，题目现在要求哪一侧？','比较候选整数的平方与根号内的数，找到满足“不小于”的最小整数；检查恰好平方的边界。');
 guidance('ratioTotal','新加入的积木只属于红色组，蓝色组如何变化？','按原总数和红蓝比例还原两组数量，再给红组加上题给数量，比较新的数量差。');
 guidance('linkedRatios','本次只调整蓝积木到与绿积木一样多，先找原来蓝、绿的对应关系。','用蓝绿比例和已知绿量确定原蓝量；比较两者，判断应加入还是取走并求差。');
 guidance('mapScale','新的缩放作用于乙地图还是实际路程？先把各阶段的对应长度标清。','先确定乙地图上原来的路线长度，再乘本次乙地图的长度倍率；不要把不同地图的比例混在一起。');
 guidance('scaleAreaReverse','这次只保留第一次放大；找出第一次的长度倍率。','面积由两个长度方向共同决定，按第一次长度倍率的平方更新面积，不再应用第二次缩放。');
 guidance('twoCoins','取走的是两枚不同面额的硬币，不是相同金额；原总金额是什么？','把两种面额各减少一枚所对应的金额从原总金额扣除，核对单位是元。');
 guidance('stampConstraint','新规则允许某种邮票完全不用，原总面值是否仍保持？','分别设两类邮票数为非负整数；用原总面值筛选合法组合，检查数量为零的边界。');
 guidance('machineMeeting','只有甲的输出新增一个单位，乙的输出规则是否改变？','写出相同输入经过两台机器后的输出表达式，给甲加上新增量，再令两边相等。');
 guidance('digitDivisor','这次允许个位为0。先写出原来需要检查的整除运算中，谁是被除数、谁是除数。','把新允许的个位代入整除条件，检查该除法在整数中是否有定义，再按题给规则判断。');
 guidance('divisibleEleven','目标从找一个极值改成计数；哪些数字空格和整除限制仍保留？','按各空格的合法取值列候选，使用原来的整除关系筛选；每个合法四位数只计一次。');
 guidance('threeDivisors','变式不再问符合条件的数有几个，而是找哪个最大的数。','用恰有三个正因数的条件筛选合法候选，检查题给上限，再比较这些候选的大小。');
 guidance('equalBags','原来的两种物品总量不变；每种物品平均分给同样袋数时有什么要求？','找出能同时整除两种物品总量的正整数袋数，逐一计数，不只保留最大的一种。');
 guidance('offsetBells','从第一次实际共同响的时刻出发，不要重新把0当成共同起点。','找两铃响声间隔的共同周期，并在第一次共同响的时刻基础上定位下一次。');
 guidance('cyclicPosition','从原来的起点按新的方向走，标清编号的排列顺序。','把总步数分成完整圈和余下步数；沿逆向从同一起点数余步，核对起点的计数。');
 guidance('repeatedOnes','原来的数末尾又添一位1，看看原数中的每一位怎样移动。','用原数乘10再加1表示新数；可把原数替换为它的余数来计算新的余数，再按除数取余。');
 guidance('boundaryNotch','缺口移到内部后，外边界有没有被切开？新的洞口边界需要怎样描一圈？','分别计算保留的外周和内部洞口的一周长度，再按题目要求合计；不要沿用外侧凹口的扣加方式。');
 guidance('angleMarks','这次要找的是同两条射线之间的另一个方向角，先标清两个方向。','把两个方向角放在同一完整圆周中，用一整圈的角量与原方向角的关系求新角。');
 guidance('polygonTurn','本次只经过题目指定数量的顶点。先根据奇偶规则确定实际经过的个数。','每个顶点的转角仍按原正多边形确定；用每次转角与实际经过的顶点数建立累计角关系。');
 guidance('crossArea','这次只给两条带的交叉部分上色；先圈出真正共同覆盖的区域。','找出两条带交叉区域的两条对应边长，再用它们建立所求面积，不计只被一条带覆盖的部分。');
 guidance('semicircleBoundary','拼合后描一圈真正露在外面的边界，原来的两条直径处在什么位置？','区分拼合后的外部弧线和内部接触边，按题给圆周率及半径计算实际外周。');
 guidance('parallelTriangle','小三角形的对应边现在为原来的一半。题目问的是小三角形还是剩余梯形？','先用对应边倍率建立小三角形面积与原面积的比例，再从完整原面积中扣除相应部分。');
 guidance('hypotenuseMidpoint','M现在位于哪条边？直角顶点与M是否在同一条线段上？','用所在线段的长度和中点的定义建立距离关系，不沿用斜边中点到三个顶点等距的结论。');
 guidance('openBox','本次剪角长度已经固定，不再需要找体积最大。先标出盒底四边如何变化。','原纸每条边的两端各剪去一个指定长度；用剩余两方向的长度计算盒底面积。');
 guidance('setOutside','新加入两个组的是同一个原来组外的人；他在总人数中应计几次？','把原来的组外、只参加一组和两组都参加分开，追踪这个人的类别变化，再数仍在组外的人。');
 guidance('threeSetExactlyTwo','变式把“恰好两组”改成“至少两组”；三组都参加的人属于哪种情况？','分别数恰好两组与三组都参加的互斥类别，再按新目标合并，避免交集重复。');
 guidance('menuBranches','先列原来的两种互斥午餐分支，新增饮料与哪一份午餐搭配？','分别计算每个合法午餐分支与饮料组合的数量，再把互斥分支合并。');
 guidance('binaryNoNeighbors','第一盏必须亮，看看与它相邻的第二盏还允许哪些状态。','固定第一盏后按不相邻条件逐格列出其余位置；每次只延伸合法前缀并合计。');
 guidance('unorderedPairs','现在两人担任不同职位，交换两个职位后还是同一安排吗？','先数选队长的合法人选，再数选定队长后记录员的合法人选；检查是否需要合并交换顺序的情况。');
 guidance('circularSeating','去掉相邻限制后，旋转整个圆桌是否仍算同一种坐法？','固定一个人作为旋转参照，再安排剩余不同的人；不要因取消相邻条件而重复数旋转等价的坐法。');
 guidance('differentDigits','交换两位现在也算同一密码；原来的不同数字限制是否仍在？','按一对合法数字分组，检查两种顺序是否应归入同一组，再数不同的组。');
 guidance('allThreeColors','变式只使用恰好两种颜色。先区分选颜色种类和安排位置两个步骤。','对每个两色组合列安排，扣掉没有同时用到两色的情况；不同颜色组合互不重叠。');
 guidance('truncatedBars','两柱都从同一个非零刻度开始，所求的是两组人数差。','把每柱高度换成实际人数表达式，再相减，观察共同的起始人数在差中如何处理。');
 guidance('cumulativeChart','累计“不超过4分”的人数还包含哪些较低档？恰好4分对应哪一段？','把截至4分和截至3分的累计人数放在同一数轴，比较它们的差来定位第4档。');
 guidance('overlapAverages','把9个数的前5个、后5个标成两段，找它们的共同位置。','用每段平均数乘5得到各段总和，用全部平均数乘9得到总和；比较两段之和与全体之和。');
 guidance('spinnerLabels','已经知道没转到C，先确定剩余哪些扇区还在本次样本中。','只在没有C的区域中比较A所占的份额，分母使用这些允许区域的总量。');
 guidance('conditionalBalls','这次已经知道两个球颜色相同，先分出允许出现的同色组合。','按实际不放回取球规则数同色组合总数和其中红红组合数，用这两个量形成条件概率。');
 guidance('quarterTurn','标出初始方向和逆时针的转动方向，旋转次数不变。','把旋转次数分成完整四次循环和剩余次数，按新的逆时针方向定位，最后按题给编码填写。');
 guidance('transformOrder','把镜像和旋转按新的先后顺序标成两步，先处理哪一个？','从原箭头出发逐步更新方向：先按题给镜像轴变换，再按指定旋转变换，最后读取编码。');
 guidance('transferBetweenBoxes','本次是从外部只给甲增加物品，不是从乙转移给甲。','恢复原来的两盒数量关系，只更新甲的数量，乙保持原量，再计算两盒的差。');
 guidance('worstCaseColors','目标提高到保证4个同色。先想还没有达到目标时每种颜色最多能取多少。','按每种颜色的库存限制构造仍然失败的最大取法，再检查再取一个是否必然达到目标。');
 guidance('stagedClimb','变式不在白天到达时停止；要比较的是每晚完整回退之后的位置。','每个完整昼夜都按上升量和回退量更新净位置，从起点逐天比较夜晚结束时是否达到标记。');
 guidance('consecutiveRepresentations','现在首项可以是0，哪些原来的连续正整数写法仍然合法？','先保留原来的合法写法，再检查以0开始且至少两项的连续整数列是否达到指定总和。');
 guidance('remainderProbability','加入写0的卡后，总卡数与符合目标余数的卡数分别怎样变化？','检查0除以题给除数的余数是否符合目标；据此更新有利卡数，并用新总卡数计算概率。');
 guidance('rotatingColors','新增固定星标后，每个位置有确定编号；旋转后红色位置集合是否仍合并？','从编号位置中选择指定数量的红色位置，按新规则计不同集合，避免把同一集合的选取顺序当成不同。');
 guidance('stepwiseRoute','本次等可能的是完整路线还是每个路口的一步？','数所有合法完整路线，再数经过P的完整路线；用新的等可能样本空间形成概率，不沿用逐路口权重。');
 guidance('rule-join-open rule-join-closed rule-join-piece','标出新连接方式是闭环还是长条，沿材料数实际连接处。','先用段数乘单段长度求未重叠总长，再按实际连接处数扣每处重叠长度；核对首尾是否相接。');
 guidance('rule-posts-both rule-posts-neither','把两端画在步道上，再画出等距的间隔。这次两个端点放不放标记？','由总长度除以间距确定间隔数，再根据本题端点规则把间隔数换成实际标记数。');
 guidance('rule-weighted-mean rule-weighted-score','把甲乙人数比标成份数，明确这次已知的是个人得分还是整体均分。','用各组人数份数乘各自个人得分表示总分；利用总份数与整体均分的关系，按新目标求未知量。');
 guidance('rule-ratio-length rule-ratio-perimeter','画长和宽的比例份数，标出本次给的是一条边还是一整周。','用两条长与两条宽组成周长，连接比例份数与已知长度，再求本次指定的量。');
 guidance('rule-fraction-reverse','第二次用量的整体改成第一次用掉的量，先画出这个量在原量中的位置。','先求第一次的用量，再把第二次分数乘这个用量，最后从最初总数中扣两次实际用量。');
 guidance('rule-fraction-original','标出第一次后剩下的水量，第二次分数作用于哪个整体？','沿着两次使用前后的剩余比例建立关系，从最后的剩余水量逐步逆推最初水量。');
 guidance('rule-packs-enough','现在禁止单买，且数量必须恰好；先检查整包方案能否满足数量。','用每包件数与需求量的整除关系检查是否存在非负整数包数；有合法方案才按题意计算费用。');
 guidance('threeGroupBalance','把三个组的差额、倍数关系画成线段，找出共同参照的那一组。','设共同参照组人数为x，按变式的实际差额方向及倍数写另外两组人数；三组相加等于总人数，再求目标组。');
 function variationScaffold(c){
  const f=c.recipe.familyId, spec=c.quality?.variationSpec||{}, v=variations[f];
  if(!v)return null;
  const config=c.recipe.configurationId||f;
  if(f==='digitDivisor'&&config==='amc2000-11-full')return ['范围与整除条件保留，只新增偶数限制。先标出哪些个位可能合法。','按新偶数条件筛选原候选，再逐个检查题给整除规则，数出同时满足两项条件的数。'];
  if(variationGuidance[f])return variationGuidance[f];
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
        s=edit(s," const targeted={\n", """ const targeted={
  recurrenceRemainders:(c,v)=>v?'先确认变式的初始余数对及循环起点；把指定项数拆成完整周期和剩余项，核查最后一个项号有没有计入。':'请分别核对完整周期数、末段余数和最后一个项号：只统计完整周期够吗？最后一项是否已经包含在末段？用相邻余数对确认周期，再自己核对总和。',
""")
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
