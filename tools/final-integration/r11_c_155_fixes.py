"""C #155: exact fullwidth fraction separator equivalence only."""
import argparse,copy,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from g1_reading_packets import ENTRIES,config,pack,replace_config,unpack,sha
BASE="220330d43d642361212d62585aa9781f790aa54b"
TARGET="a8c011551721d0afba7ec14044c92aa788ef3544cc197e399b2ab39cd0b8cb2f"
OLD=".replace(/．/g,'.').replace(/＋/g,'+').replace(/－/g,'-').replace(/％/g,'%');"
NEW=".replace(/．/g,'.').replace(/＋/g,'+').replace(/－/g,'-').replace(/％/g,'%').replace(/／/g,'/');"
def revise(raw):
    s=raw.decode()
    assert s.count(OLD)==1 and s.count('function normalizeNumerals(text)')==1
    a=s.index('function normalizeNumerals(text)')
    assert OLD in s[a:a+400]
    return s.replace(OLD,NEW,1).encode()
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
    report={'base':BASE,'scope':'one character mapping in ProblemState.normalizeNumerals; all parser, unit, grading and persistence logic unchanged','packetChanges':changes,'files':files,'allOtherConfigurationUnchanged':True}
    (out/'candidate-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('C155_CANDIDATE '+json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--site',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();apply(a.site,a.out)
