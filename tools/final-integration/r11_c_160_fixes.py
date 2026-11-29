"""C #160: display independent saved practice resume entries; no state changes."""
import argparse,copy,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from g1_reading_packets import ENTRIES,config,pack,replace_config,unpack,sha
BASE="332d77be9616b0905cc20d55faf38bd7cffecde2"
TARGET="fe2be8b50903b52f50366cfe699452a2edc21bd4b946a57632da731340029b39"
REPLACEMENTS=(
    ("${unfinished&&!resumeConnected?", "${unfinished?"),
    ('<b>上次的练习</b><p>本组当前目标：','<b>上次的真题训练组</b><p>本组当前目标：'),
    ('data-action="rtmConnectedResume">继续上次 →','data-action="rtmConnectedResume">继续真题组 →'),
    ('<b>上次的挑战</b><p>${esc(topicNames(session.topicIds))}','<b>上次的原创练习组</b><p>${esc(topicNames(session.topicIds))}'),
    ('data-action="topicResume">继续上次 →','data-action="topicResume">继续原创组 →'),
)
def revise(raw):
    s=raw.decode()
    for old,new in REPLACEMENTS:
        assert s.count(old)==1,(old,s.count(old))
        s=s.replace(old,new,1)
    return s.encode()
def apply(site,out):
    overlay=out/'overlay';overlay.mkdir(parents=True,exist_ok=False)
    files={};changes={}
    def put(path,body):
        if path.startswith('assets/') and (site/path).exists():assert (site/path).read_bytes()==body
        for dest in (site/path,overlay/path):
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body)
        files[path]=sha(body)
    for name in ENTRIES:
        html=(site/name).read_text();c=config(html);before=copy.deepcopy(c)
        rows=c['math']['scripts'];assert sum(x['id']==TARGET for x in rows)==1
        for i,row in enumerate(rows):
            if row['id']!=TARGET:continue
            raw=unpack(row,lambda n:(site/n).read_bytes());revised=revise(raw)
            subprocess.run(['node','--check','-'],input=revised,check=True)
            new=pack(revised,'final-integration',put,kind='js')
            assert unpack(new,lambda n:(site/n).read_bytes())==revised
            if TARGET in changes:assert changes[TARGET]==new
            changes[TARGET]=new;rows[i]=new
        expect=copy.deepcopy(before);expect['math']['scripts']=[changes.get(x['id'],x) for x in expect['math']['scripts']]
        assert c==expect
        put(name,replace_config(html,c).encode())
    report={'base':BASE,'scope':'#160 only: independent visibility and distinct labels for original and connected resume; no handler, eligibility, state, or persistence change','packetChanges':changes,'files':files,'allOtherConfigurationUnchanged':True}
    (out/'candidate-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('C160_CANDIDATE '+json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--site',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();apply(a.site,a.out)
