"""Targeted C #153 / #154 correction, preserving original data packets and history."""
import argparse,copy,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from g1_reading_packets import ENTRIES,config,pack,replace_config,unpack,sha
BASE="4f963c0a68472a074b9d9df67fb168b1bcba48a4"
LOADER="assets/g1-runtime/2626e65de92cb446e5e3feb09757861bd784711eda44fcd6b0d78ac88e89a326.js"
READING="472d686813aaaa6e4bd30491aaf94e3ea9adf2ac2f51218ffb6daaa2e80ccac4"
def once(s,a,b):
    assert s.count(a)==1,('anchor',a[:160],s.count(a))
    return s.replace(a,b,1)
def loader(s):
    s=once(s,"async function loadData(rows) {\n    let next = 0, done = 0;","async function loadData(name, rows) {\n    let next = 0, done = 0, stopped = false;")
    s=once(s,"while (next < rows.length) {\n        const row = rows[next++], data = await readPacket(row);","while (!stopped && next < rows.length) {\n        const row = rows[next++];\n        let data;\n        try { data = await readPacket(row); } catch (error) { stopped = true; throw error; }\n        if (stopped) return;")
    s=once(s,"if (!status.hidden) message('正在准备训练内容（' + done + '/' + rows.length + '）…');","if (!stopped && !retry && !status.hidden && root.querySelector('[data-loading-channel]')?.dataset.loadingChannel === name) message('正在准备训练内容（' + done + '/' + rows.length + '）…');")
    s=once(s,"await Promise.all(Array.from({ length: Math.min(3, rows.length) }, worker));","try { await Promise.all(Array.from({ length: Math.min(3, rows.length) }, worker)); }\n    catch (error) { stopped = true; throw error; }")
    s=once(s,"await loadData(data);","await loadData(name, data);")
    s=once(s,"function channel(name) {\n    const title","function channel(name) {\n    retry = null;\n    const title")
    return s
def reading(s):
    s=once(s,"function report(){const first=firstRows(),all=rows('attempt').filter(activeEvent),complete=rows('session_complete').filter(activeCompletion),history=allFirstRows().filter(e=>!activeMaterial(qs.get(e.questionId)?.m)),levels=","function report(){const first=firstRows(),coreFirst=first.filter(a=>a.purpose!=='optional-challenge'),optionalFirst=first.filter(a=>a.purpose==='optional-challenge'),all=rows('attempt').filter(activeEvent),complete=rows('session_complete').filter(activeCompletion),history=allFirstRows().filter(e=>!activeMaterial(qs.get(e.questionId)?.m)),levels=")
    s=once(s,"ratio(first.filter(a=>a.aidLevel===level&&!a.feedbackHintEver))","ratio(coreFirst.filter(a=>a.aidLevel===level&&!a.feedbackHintEver))")
    s=once(s,"const a=first.filter(x=>x.week===i+1);return {week:i+1","const a=coreFirst.filter(x=>x.week===i+1);return {week:i+1,optionalFirst:ratio(optionalFirst.filter(x=>x.week===i+1))")
    s=once(s,"hintedFirst:ratio(first.filter(a=>a.feedbackHintEver))","hintedFirst:ratio(coreFirst.filter(a=>a.feedbackHintEver))")
    s=once(s,"first:ratio(first),retries:","first:ratio(coreFirst),optionalFirst:ratio(optionalFirst),allFirst:ratio(first),retries:")
    s=once(s,"levels,explained:ratio(first.filter(a=>a.aidLevel===4))","levels,explained:ratio(coreFirst.filter(a=>a.aidLevel===4))")
    s=once(s,"<span>原始首答</span>","<span>核心首答（不含自愿挑战）</span></div><div><b>${percent(r.optionalFirst)}</b><span>自愿挑战首答</span></div><div><b>${percent(r.allFirst)}</b><span>全部练习原始首答</span>")
    s=once(s,"<span>再次练习次数</span>","<span>全部练习再次练习次数</span>")
    s=once(s,"<h2>首答辅助分层</h2>","<h2>核心首答辅助分层</h2>")
    s=once(s,"<th>完成天数</th><th>首答</th><th>L0</th>","<th>完成天数</th><th>核心首答</th><th>自愿挑战首答</th><th>L0</th>")
    s=once(s,"<td>${percent(w.first)}</td><td>${percent(w.L0)}</td>","<td>${percent(w.first)}</td><td>${percent(w.optionalFirst)}</td><td>${percent(w.L0)}</td>")
    return s
def apply(site,out):
    overlay=out/'overlay';overlay.mkdir(parents=True,exist_ok=False)
    files={};changes={}
    def put(path,body):
        if path.startswith('assets/') and (site/path).exists():assert (site/path).read_bytes()==body
        for dest in (site/path,overlay/path):
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body)
        files[path]=sha(body)
    raw=(site/LOADER).read_bytes();assert sha(raw)==Path(LOADER).stem
    revised=loader(raw.decode()).encode();subprocess.run(['node','--check','-'],input=revised,check=True)
    lp='assets/g1-runtime/'+sha(revised)+'.js';put(lp,revised)
    for name in ENTRIES:
        html=(site/name).read_text();c=config(html);before=copy.deepcopy(c)
        rows=c['reading']['scripts'];assert sum(x['id']==READING for x in rows)==1
        for i,row in enumerate(rows):
            if row['id']!=READING:continue
            raw=unpack(row,lambda n:(site/n).read_bytes())
            revised=reading(raw.decode()).encode();subprocess.run(['node','--check','-'],input=revised,check=True)
            new=pack(revised,'final-integration',put,kind='js')
            assert unpack(new,lambda n:(site/n).read_bytes())==revised
            if READING in changes:assert changes[READING]==new
            changes[READING]=new;rows[i]=new
        expect=copy.deepcopy(before);expect['reading']['scripts']=[changes.get(x['id'],x) for x in expect['reading']['scripts']]
        assert c==expect
        put(name,replace_config(once(html,LOADER,lp),c).encode())
    report={'base':BASE,'scope':'#153 failed worker generation and retry; #154 optional first-answer separation only','packetChanges':changes,'loader':lp,'files':files,'allOtherConfigurationUnchanged':True}
    (out/'candidate-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('C153154_CANDIDATE '+json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--site',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();apply(a.site,a.out)
