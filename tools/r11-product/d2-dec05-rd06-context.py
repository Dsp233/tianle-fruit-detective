"""RD-06: exact current released data and pronunciation algorithm.
No regrading, no UI mutation, no broad browser replay. The 336 position expectation
was determined from each context before comparing the exact per-text pinyin array.
This is text/algorithm evidence, not audible or dictionary-certified review."""
import pathlib,json,re,base64,gzip,hashlib,subprocess
P=pathlib.Path('/tmp/d-product');O=pathlib.Path('r11-probe-output');O.mkdir(exist_ok=True)
FORMAL='1a4d0a9ececcc806b836d0e39dc3f003a2352dcc'
assert subprocess.check_output(['git','-C',str(P),'rev-parse','HEAD'],text=True).strip()==FORMAL
m=json.loads(re.search(r'<script id="learning-delivery" type="application/json">([\s\S]*?)</script>',(P/'index.html').read_text())[1])
def packet(d):
 b=gzip.decompress(b''.join(base64.b64decode(json.loads((P/x).read_text())['gz']) for x in d['parts']))
 assert len(b)==d['bytes'] and hashlib.sha256(b).hexdigest()==d['id'];return b
data=packet(m['reading']['data'][0]);assert hashlib.sha256(data).hexdigest()=='5b5b1a5865e6f344b0a41439c7d88b2fde457c09d9682d7fd3896630912e1077'
d=json.loads(data);js=b'\n'.join(packet(p) for p in m['reading']['scripts']).decode()
# Extract the actual shipped pronunciation function verbatim, not a reimplementation.
s=js.index('function pronounce(text)');e=js.index('\n }',s)+3
f=js[s:e].strip();assert f.startswith('function pronounce(text)') and f.endswith('}')
# Capture the exact UI-specific override dictionary, including its precedence over data.
pat=re.search(r'(?:const|let|var)\s+P_UI_PINYIN\s*=\s*',js)
assert pat, 'P_UI_PINYIN declaration not found'
tail=js[pat.end():];(O/'ui-declaration-prefix.txt').write_text(tail[:250])
off=0
if tail.startswith('Object.freeze('):off=len('Object.freeze(')
ui,end=json.JSONDecoder().raw_decode(tail[off:])
assert isinstance(ui,dict)
literal=tail[off:off+end];(O/'p-ui-pinyin-exact.json').write_text(literal)

(O/'pronounce-exact.js').write_text(f)
default={'干':'gān','长':'cháng','过':'guo','地':'de','种':'zhòng','得':'de','分':'fēn','数':'shǔ','只':'zhī','片':'piàn','转':'zhuàn','了':'le','着':'zhe','没':'méi','哪':'nǎ','儿':'er','还':'hái','看':'kàn','发':'fā','行':'xíng','当':'dàng','为':'wéi'}
exceptions={2:'dé',23:'zhǒng',84:'shù',178:'zhǐ',219:'dì',221:'zhǐ'}
rows=[]
for t,ii in d['contextReviewedPositions'].items():
 for j in ii:
  i=len(rows);c=t[j];rows.append({'i':i,'text':t,'position':j,'character':c,'expected':exceptions.get(i,default[c]),'note':'isolated lexical label, dry sense provisionally, needs source focus context' if i==184 else 'context-specific exception' if i in exceptions else 'contextual reading'})
assert len(rows)==336
frozen=json.dumps(rows,ensure_ascii=False,indent=2).encode();assert hashlib.sha256(frozen).hexdigest()=='6a302e9e3ac62c3a9d720461522ede31c5de289a172bc859c4d7f0ee16ecf45c'
(O/'frozen-336.json').write_bytes(frozen)
(O/'packet.json').write_bytes(data)
runner=r"""const fs=require('fs'),vm=require('vm'),crypto=require('crypto');const out='r11-probe-output/';
const d=JSON.parse(fs.readFileSync(out+'packet.json','utf8')),r=JSON.parse(fs.readFileSync(out+'frozen-336.json','utf8'));
const code=fs.readFileSync(out+'pronounce-exact.js','utf8');const ui=JSON.parse(fs.readFileSync(out+'p-ui-pinyin-exact.json','utf8'));const context=vm.createContext({window:{__AMC8_READING_DATA:d},P_UI_PINYIN:ui});
vm.runInContext('let phrases=null;\n'+code+'\n;globalThis.readPronunciation=pronounce;',context,{timeout:5000});
function occurrences(t){const hits=[];for(const m of d.materials){function scan(x,p){if(typeof x==='string'&&x===t)hits.push({id:m.id,course:m.courseId,field:p});else if(Array.isArray(x))x.forEach((v,i)=>scan(v,p+'['+i+']'));else if(x&&typeof x==='object')Object.entries(x).forEach(([k,v])=>scan(v,p+'.'+k));}scan(m,'');}return hits}
for(const row of r){let a=context.readPronunciation(row.text);row.actual=a[row.position];row.path=Array.isArray(ui[row.text])&&ui[row.text].length===Array.from(row.text).length?'UI_OVERRIDE':Array.isArray(d.pinyinTexts[row.text])&&d.pinyinTexts[row.text].length===Array.from(row.text).length?'EXACT_TEXT':'FALLBACK';
 row.status=row.actual===row.expected?'MATCH':row.character==='儿'&&row.actual==='r'?'ERHUA_NOTATION_REVIEW':'MISMATCH';if(row.status!=='MATCH')row.materialReferences=occurrences(row.text);}
const counts={};for(const x of r){let k=x.status+'_'+x.path;counts[k]=(counts[k]||0)+1}
fs.writeFileSync(out+'rd06-current-verdict.json',JSON.stringify({formal:'1a4d0a9ececcc806b836d0e39dc3f003a2352dcc',dataSHA256:crypto.createHash('sha256').update(fs.readFileSync(out+'packet.json')).digest('hex'),exactFunctionSHA256:crypto.createHash('sha256').update(code).digest('hex'),counts,rows:r,scope:'Exact shipped pronunciation algorithm called directly in isolated Node VM for 336 declared context positions. No browser rendering, acoustic, full all-text or real teacher claim. Erhua separately reviewed; no forced pass.'},null,2));console.log(counts);"""
(O/'runner.cjs').write_text(runner);subprocess.run(['node',str(O/'runner.cjs')],check=True)
# The source packet already exists in the formal release; no redundant large evidence file.
(O/'packet.json').unlink()
