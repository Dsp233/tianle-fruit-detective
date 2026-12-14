"""Author a finite, original (non-AMC) G02 bank. No code-based screening exemptions."""
import json
from pathlib import Path

def N(question,answer,unit,h1,h2,choices=None,error='认清这个量所代表的角、条件或数量，再试一次。'):
    return dict(question=question,answer=str(answer),unit=unit,hints=[h1,h2],error=error,**({'choices':choices} if choices else {}))

def table(title,rows,headers=('观察对象','题给信息')):
    return dict(kind='rule-table',title=title,headers=list(headers),rows=rows)

def V(conditions,question,answer,unit,h1,h2,solution,diagram=None):
    return dict(conditions=conditions,prompt=question,answer=str(answer),unit=unit,hints=[h1,h2],solution=solution,diagram=diagram)

def A(id, math, prompt, answer, unit, choices, nodes, steps, diagram, variant):
    return dict(authoredItemId=id,math=math,prompt=prompt,answer=str(answer),unit=unit,options=list(map(str,choices)),nodes=nodes,solution=steps,diagram=diagram,variation=variant)

families=[]
rows=[]
for id,o,x,y,old,new,turn in [('G02S-01','O','A','B',[3,7],[8,4],12),('G02S-02','P','X','Y',[9,3],[2,6],18)]:
    angle=43 if id.endswith('01') else 67
    label=f'∠{x}{o}{y}'
    prompt=f'{label}原为{angle}°。在同一顶点附近，只调整两条角边画出的长度（见表）；两条射线的方向都没变。现在这个角是多少度？'
    ask=N('题目只改变了什么？','画出的长度','','找到两条共顶点的射线。','对照调整前后是否改变了方向。',['画出的长度','一条射线的方向'])
    target=N('沿同样方向比较调整前后的张开程度。现在是多少度？',angle,'度','要比较的是张开程度，不是边长。','对照两条射线的方向，不用对画出的长度做运算。')
    steps=['角的大小由共顶点的两条射线的张开程度决定。',f'旧与新的两条方向完全不变，{label}仍为{angle}°。']
    d=table('同一对射线的画出长度（厘米）',[[f'{o}{x}',old[0],new[0]],[f'{o}{y}',old[1],new[1]]],('射线','调整前','调整后'))
    var=V({'oldOpening':angle,'outwardAngle':turn},
      f'改为保持射线{o}{x}的方向，从原来{angle}°的角出发，把{o}{y}朝角外转{turn}°，转后张角还小于180°。新张角是多少度？',
      angle+turn,'度','这次变的是方向还是画出的长度？','朝角外转让原来的张角增加；用原来张角和新添的一段转角。',f'朝角外旋转加大原来的张角，新的开口为{angle}°＋{turn}°＝{angle+turn}°。')
    opts=([31,43,55,86,0] if angle==43 else [49,67,85,0,134])
    rows.append(A(id,{'originalOpening':angle,'oldDrawnLengths':old,'newDrawnLengths':new,'directionsUnchanged':True},prompt,angle,'度',opts,{'changed':ask,'target':target},steps,d,var))
families.append(dict(id='originalG02RayOpening',title='角边画短或画长',reasoningKey='g02-ray-opening-invariant',primary='G02.01',
                     concept='角边长度变而射线方向不变时，对应角的张开程度不变。',variationSkills=['G02.01','G02.02'],rows=rows))

rows=[]
for id,extra in [('G02S-03',38),('G02S-04',64)]:
    prompt=f'指针从起始方向顺时针转了整整一周，接着沿同一方向再转{extra}°。从开始到停止，指针累计转了多少度？'
    ask=N('已经完成的整整一周是多少度？',360,'度','题目说的是完整一周，不是半周。','回到同方向也是经过了整整一周。')
    target=N('把确认的一周转量和余下的一段合计。全程累计多少度？',360+extra,'度','找出已经走过的两段转动。','一整周和后来同方向的转量都要计入所问的累计转量。')
    steps=['整整一周的实际转量为360°；回到原方向不代表转量为0。',f'接着同方向转{extra}°，累计为360°＋{extra}°＝{360+extra}°。']
    d=table('沿同一方向的两段转动',[['第一段','顺时针整整一周'],['第二段',f'顺时针再转{extra}°']])
    var=V({'fullTurns':1,'extra':extra,'asked':'ending-direction'},
      f'指针还是先顺时针转一整周、再顺时针转{extra}°。如果只比较方向，从起始方向顺时针最少转多少度，能到停止时的朝向？不求沿途累计的转角。',
      extra,'度','变化的是求累计转量，还是只比较停止时的方向？','整整一周回来时指向原来方向；只比较最后方向时不重复计这一周。',f'完整一周让指针回到原指向，最后只比起始方向顺时针偏{extra}°。')
    opts=([38,322,360,398,758] if extra==38 else [64,296,360,424,784])
    rows.append(A(id,{'direction':'clockwise','fullTurns':1,'extra':extra,'asked':'accumulated-turn'},prompt,360+extra,'度',opts,{'full-turn':ask,'target':target},steps,d,var))
families.append(dict(id='originalG02TurnPath',title='累计转量与停止方向',reasoningKey='g02-actual-turn-accumulation',primary='G02.02',
                     concept='把沿同一方向实际经过的完整周与余段计入累计转量，区分终点方向。',variationSkills=['G02.02'],rows=rows))

rows=[]
for id,p,q in [('G02S-05',53,62),('G02S-06',37,79)]:
    prompt=f'在平面三角形ABC中，内角∠A={p}°、∠B={q}°。不要按图的外形估测。第三个内角∠C是多少度？'
    ask=N('已明确给定的两个内角合计多少度？',p+q,'度','找出哪两个角已经标了大小。','把给定的两个内角合起来，暂不加入未知内角。')
    target=N('用整个三角形的内角和扣除两个已知内角。第三个内角是多少度？',180-p-q,'度','一个平面三角形的三个内角拼成一个平角。','先想整个平角的度数，再只扣除已确认的两个角。')
    steps=[f'题给两个内角合计{p}°＋{q}°＝{p+q}°。',f'平面三角形内角和180°，∠C＝180°－{p+q}°＝{180-p-q}°。']
    d=table('平面三角形的内角条件',[['∠A',f'{p}°'],['∠B',f'{q}°'],['∠C','未知']])
    var=V({'angleA':p,'angleBRightMark':True},
      f'仍是平面三角形，∠A还是{p}°。把原来∠B的数值标注改为明确的直角小方框。现在∠C是多少度？',
      90-p,'度','题干真的给了哪一个直角？','先把明确的直角标记换成角度，再跟另一个给定角一起用三角形内角和。',f'小方框明确∠B＝90°，所以∠C＝180°－90°－{p}°＝{90-p}°。')
    opts=([65,115,53,62,127] if p==53 else [64,116,37,79,143])
    rows.append(A(id,{'planar':True,'angleA':p,'angleB':q,'asked':'angleC'},prompt,180-p-q,'度',opts,{'known-interior-sum':ask,'target':target},steps,d,var))
families.append(dict(id='originalG02TriangleInterior',title='平面三角形的第三个内角',reasoningKey='g02-triangle-interior-sum',primary='G02.03',
                     concept='已知两个平面三角形内角，用内角总和确定第三角，不依外形估量。',variationSkills=['G02.03','G02.05'],rows=rows))

rows=[]
for id,n in [('G02S-07',8),('G02S-08',9)]:
    prompt=f'在一个凸{n}边形中，只从指定顶点A向每个不相邻顶点画一条对角线。全部画完，内部被分成几个互不重叠的三角形？'
    ask=N('从A到其余不相邻顶点能画几条有效的对角线？',n-3,'条','先找A和它左右相邻的两个顶点。','相邻顶点的连线已经是边；只把剩下能由A连到的顶点各计一次。')
    target=N('每条新画的不交叉对角线怎样改变区域数量？最后有几个三角形？',n-2,'个','原来的图形内部只有一个区域。','从同一个顶点作线，它们不会在内部相交；每加一条就把一个区域分成两个。')
    steps=[f'除A本身及与A相邻的两个顶点外，有{n-3}个可连的顶点，所以画出{n-3}条有效对角线。',f'凸多边形的这些对角线都在内部且不交叉；一个区域每画一条增加一个，得到{n-2}个三角形。']
    d={'kind':'scene-original-g02-fan-givens','n':n,'caption':f'凸{n}边形轮廓，指定顶点A；对角线留给你自己画。'}
    var=V({'convex':True,'sides':n,'omittedFanDiagonals':1},
      f'还是这个凸{n}边形和顶点A。所有从A出发的有效对角线中，恰好有一条没画，其余全画。现在内部共有几个区域？区域不一定都是三角形。',
      n-3,'个','与完整扇形分割相比，哪一条分界没有了？','少一条内部界线，会把它相邻的两块并成一块；这里数整个内部的区域。',f'完整分割有{n-2}个区域；漏掉一条内部对角线会把两块并成一块，剩{n-3}个区域。',d)
    rows.append(A(id,{'convex':True,'sides':n,'vertex':'A','drawAllFanDiagonals':True},prompt,n-2,'个',list(range(n-4,n+1)),{'fan-diagonals':ask,'target':target},steps,d,var))
families.append(dict(id='originalG02ConvexFan',title='从一个顶点划分凸多边形',reasoningKey='g02-convex-fan-partition',primary='G02.04',
                     concept='只画指定顶点发出的有效内部对角线，按互不重叠的区域计数。',variationSkills=['G02.04'],rows=rows))

rows=[]
picks=[
 {'id':'G02S-09','asked':'∠AOB是直角','answer':3,'newGoal':'∠BOC是直角','newAnswer':4,'conditions':['OA和OB画出的长度一样','∠AOB看起来像直角','∠AOB的角边之间有直角小方框','∠BOC的角边之间有直角小方框','只知道A、O、B是三个不同的点'],
  'substantiated':'∠AOB的角边之间明确标了直角小方框','newSubstantiated':'第4条标的是∠BOC，而不是∠AOB'},
 {'id':'G02S-10','asked':'∠ACB和∠BDC相等','answer':2,'newGoal':'∠ACB是直角','newAnswer':5,'conditions':['两个角看起来一样尖','这两个角标了同一组表示相等的弧线','两个角的角边画出的长短一样','只知道∠BDC是锐角','∠ACB的两条角边之间有直角小方框'],
  'substantiated':'两个指定角上画着同一组表示相等的弧线','newSubstantiated':'第5条的小方框明确标在∠ACB的角边之间'}
]
for rec in picks:
    id=rec['id'];goal=rec['asked'];ans=rec['answer'];a=rec['conditions'];newGoal=rec['newGoal'];newAns=rec['newAnswer']
    prompt=f'五条是各自独立的候选信息，不能合并使用。哪一条单独就能确定{goal}？只填表中的编号。'
    ask=N('结论应基于哪一类信息？','对应角上的明确标记','','先确认题目问的角或角对。','把同一角的明示标记和附近的标记分开。',['对应角上的明确标记','外形或画出的边长'])
    target=N('把标记与你要确定的角或角对一一对应。哪条候选条件单独足够？',ans,'','标记的位置要与目标一致。','外形和画出的长度不构成角度条件；只选真正给出所问关系的那一项。')
    steps=['每条候选信息独立判断；不要把一处的标记套用到另一个角。',f'只有编号{ans}中{rec["substantiated"]}，能单独确定所问关系。']
    d=table('候选条件：每条单独判断',[[str(i),line] for i,line in enumerate(a,1)],('编号','候选信息'))
    listing='；'.join(f'{i}、{line}' for i,line in enumerate(a,1))
    var=V({'goal':newGoal,'candidateFacts':a},f'候选信息原样保留，每条仍单独使用：{listing}。现在只问哪一条单独就能确定{newGoal}？填编号。',newAns,'',
          '这次要确定的是哪一个角的什么条件？','核对哪条记录的标记直接连接到新目标，不能沿用原来的编号。',rec['newSubstantiated']+f'；单独就足够，填{newAns}。',d)
    rows.append(A(id,{'goal':goal,'candidateFacts':a},prompt,ans,'',[1,2,3,4,5],{'use-given-mark':ask,'target':target},steps,d,var))
families.append(dict(id='originalG02MarkedEvidence',title='哪条标记足以作结论',reasoningKey='g02-declared-condition-sufficiency',primary='G02.05',
                     concept='辨别哪张候选条件卡能单独支持所问角关系，不合并未给条件或猜图。',variationSkills=['G02.05'],rows=rows))

bank=dict(schemaVersion=1,collectionId='original-g02-single-topic-20261214-v1',sourceId='original',originalArt=True,
          provenance='本站原创几何拓展。依据现有G02技能范围自行编题和制作示意；不是AMC8试题、改写真题或题库计数的一部分。',
          topicIds=['G02'],families=families,limits=dict(authoredCases=10,mathematicalStructures=5,noNewStructureFromNumbers=True),
          sourceCitations=[f'K-G02.0{i}-1' for i in range(1,6)])
assert len({r['authoredItemId'] for f in families for r in f['rows']})==10
for f in families:
    for r in f['rows']:
        assert len(set(r['options']))==5 and r['answer'] in r['options']
        assert r['nodes']['target']['answer']==r['answer']
        assert len(r['solution'])==2 and len(r['variation']['hints'])==2
Path('g02_original_bank_candidate.json').write_text(json.dumps(bank,ensure_ascii=False,indent=2)+'\n')
