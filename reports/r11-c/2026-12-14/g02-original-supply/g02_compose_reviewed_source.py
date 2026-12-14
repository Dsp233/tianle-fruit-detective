from pathlib import Path
from copy import deepcopy
import base64,hashlib,gzip,json,re,subprocess,sys
sys.path.insert(0,'run/tools')
from g1_reading_packets import config,replace_config,pack,unpack
DEFAULT='741aa03541cc1813bfd752b82da52bd34a021fd0'
formal=sys.argv[1] if len(sys.argv)>1 else DEFAULT
assert re.fullmatch('[0-9a-f]{40}',formal)
git=lambda *a:subprocess.check_output(['git','-C','run',*a])
get=lambda p:git('show',formal+':'+p)
sha=lambda b:hashlib.sha256(b).hexdigest()
D=Path('g02-single-topic-candidate'); D.mkdir(exist_ok=True)
out=D/'product'; vm=D/'normal-decoded'
out.mkdir(exist_ok=True);vm.mkdir(exist_ok=True)
rawPath=Path('g02_original_bank_candidate.json');raw=rawPath.read_bytes()
bank=json.loads(raw)
authorModule=Path('g02_original_task_runtime.js').read_text()
assert bank['topicIds']==['G02'] and len(bank['families'])==5
assert bank['sourceId']=='original'
assert all(len(x['rows'])==2 for x in bank['families'])

files={}
def put(p,b):
    f=out/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b);files[p]=sha(b)
dataKey='__AMC8_ORIGINAL_G02_SUPPLY'
body=json.dumps(bank,ensure_ascii=False,separators=(',',':')).encode()
stock=pack(body,'final-integration',put,kind='json',key=dataKey)
configDiff={}
entries=('index.html','amc8/index.html','source/index.html','qa/normal/index.html')
skills_before=None
styles={}
def bind(s,anchor,patch):
    assert s.count(anchor)==1, (anchor,s.count(anchor))
    return s.replace(anchor,patch+anchor,1)
contractAppend=""" // Add only exact reviewed original geometry skill uses; SourceCatalog below remains unchanged.
 const originalG02Contracts=window.__AMC8_ORIGINAL_G02_SUPPLY;
 for(const f of originalG02Contracts.families){
  if(Object.hasOwn(catalog,f.id))throw Error('Original geometry contract identity already registered');
  const ids=Object.keys(f.rows[0].nodes),skillUses=[use(f.primary,f.concept)];
  if(f.rows.some(r=>Object.keys(r.nodes).join(',')!==ids.join(',')))throw Error('Original geometry route identity not stable');
  catalog[f.id]={revision:2,reviewStatus:'SCOPED_ORIGINAL_G02_GEOMETRY_V1',routes:{'geometry-conditions':{nodes:Object.fromEntries(ids.map(id=>[id,skillUses]))}},
   methods:[{routeId:'geometry-conditions',extras:[],useRouteFrames:false}],
   variations:[{id:'condition-transfer',uses:f.variationSkills.map(id=>use(id,'只用本变式明确声明的几何条件或目标'))}]};
 }
"""
renderer=r""" if(d.kind==='scene-original-g02-fan-givens'){
  if(![8,9].includes(d.n))throw Error('Unregistered authored polygon figure');
  const pts=Array.from({length:d.n},(_,i)=>{
   const a=-Math.PI/2+i*2*Math.PI/d.n;
   return [240+83*Math.cos(a),119+83*Math.sin(a)];
  });
  const outline='<polygon points="'+pts.map(p=>p.map(v=>v.toFixed(2)).join(',')).join(' ')+'" class="scene-shape" data-given-vertices="'+d.n+'"/>';
  const [x,y]=pts[0];
  return wrap(svg(outline+\`<circle cx="\${x}" cy="\${y}" r="5" class="scene-mark"/>\`+text(x,y-12,'A'),caption));
 }
""".replace('\\`','`').replace('\\${','${')
tree=git('show','-s','--format=%T',formal).decode().strip()
for entry in entries:
    A=get(entry);x=config(A.decode());orig=deepcopy(x);m=x['math'];a8=unpack(m['scripts'][8],get);a9=unpack(m['scripts'][9],get)
    assert sum(d.get('key')==dataKey for d in m['data'])==0
    before8=a8.decode();before9=a9.decode()
    next8=bind(before8,' function key(id){return catalog[id]?id+\'@\'+catalog[id].revision:undefined}',contractAppend)
    p='const {COMPETITION_REVIEWED,competitionReviewedEligible,competitionReviewedCreate,competitionReviewedRecipe}=((base,extra,helpers,fresh,rules,design,structured,sources)=>{'
    next9=bind(before9,p,authorModule+'\n')
    next9=bind(next9," const integrated=typeof module!=='undefined'?require('./competition_integrated'):CompetitionIntegrated;",' COMPETITION_REVIEWED.push(...OriginalG02ReviewedSupply.families);\n')
    next9=bind(next9,'  if(integrated.catalog.some(f=>f.id===recipe?.familyId))return integrated.create(recipe);','  if(OriginalG02ReviewedSupply.families.some(f=>f.id===recipe?.familyId))return OriginalG02ReviewedSupply.create(recipe);\n')
    next9=bind(next9," if(d.kind==='scene-quantities'){",renderer)
    before_selector=before8[before8.index('const SourceCatalog='):]
    after_selector=next8[next8.index('const SourceCatalog='):]
    assert before_selector==after_selector
    original_schema_unchanged=sha(before_selector.encode())
    replacements={8:pack(next8.encode(),'final-integration',put,kind='js'),9:pack(next9.encode(),'final-integration',put,kind='js')}
    for i,descriptor in replacements.items():m['scripts'][i]=descriptor
    m['data'].append(stock)
    candidate=replace_config(A.decode(),x).encode()
    check=config(candidate.decode())
    assert check==x
    inv=deepcopy(check)
    inv['math']['data'].pop()
    for i in replacements:inv['math']['scripts'][i]=orig['math']['scripts'][i]
    assert inv==orig
    assert replace_config(candidate.decode(),inv)==A.decode()
    put(entry,candidate)
    configDiff[entry]={'baseSHA256':sha(A),'candidateSHA256':sha(candidate),'priorMathRolesPreservedExcept':[8,9],'newDataSlot':len(m['data'])-1,'oldScripts':{k:orig['math']['scripts'][k]['id'] for k in replacements},'newScripts':{k:y['id'] for k,y in replacements.items()},'selectorRuntimeLiteralSHA256':original_schema_unchanged}
    if entry=='index.html':
        read=lambda p:(out/p).read_bytes() if (out/p).is_file() else get(p)
        record={}
        for family in ('data','scripts','optionalData'):
            for i,descriptor in enumerate(m[family]):
                try: bs=unpack(descriptor,read)
                except ValueError:
                    assert family=='scripts' and i==11
                    bs=gzip.decompress(b''.join(base64.b64decode(json.loads(read(p))['gz']) for p in descriptor['parts']))
                    assert b'const ExamMappingUI=' in bs
                name=f"{family}-{i}."+('json' if descriptor['kind']=='json' else 'js')
                (vm/name).write_bytes(bs)
                record[name]={'key':descriptor.get('key'),'id':sha(bs),'bytes':len(bs),'wirePackets':descriptor['parts']}
        settings=re.findall(r'window\.__AMC8_RELEASE=(\{[^\n]+?\});',candidate.decode())
        assert len(settings)==1
        env={'formal':formal,'entrySHA256':sha(candidate),'entrySurface':'index.html','entryDeclaredStoreKey':x['store'],'declaredReleaseSettings':json.loads(settings[0]),'roles':record,'scope':'local exact unregistered candidate'}
        (vm/'exact-wire-source.json').write_text(json.dumps(env,ensure_ascii=False,indent=2)+'\n')
prior=get('qa/index.html')
r={'status':'local_candidate_only','formalBase':formal,'formalBaseTree':tree,'newContentBankSourceSHA256':sha(raw),'emittedBankRuntimeSHA256':sha(body),'productFiles':files,'entryChanges':configDiff,'unchangedPlainQAEntrySHA256':sha(prior),'newOriginalCases':10,'distinctStrategyModels':5,'noUnchangedEntryBytesBroughtIntoProduct':True,'noSourceCatalogOrTopicSessionRuleChanges':True,'unchangedLegacyStructureAndProtectedBanks':True,'scopeOnly':'G02 original source; not an AMC8 record or accepted standalone FIX2'}
(D/'manifest.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'baseline':formal,'changedFiles':len(files),'normalSHA256':files['index.html'],'dataSHA256':stock['id'],'proof':sha((D/'manifest.json').read_bytes())}))
