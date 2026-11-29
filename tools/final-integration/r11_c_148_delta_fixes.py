"""C #148 remaining two history summaries: preserve static coverage and original metrics."""
import argparse,copy,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from g1_reading_packets import ENTRIES,config,pack,replace_config,unpack,sha
BASE="db908d35e5dd4bf05f29676d23ba4343fd8be334"
RTM="3b08aee58dafcfe8fdaf77ab12fbccc0437a79b656c70ce0eaed5363c5ee6ae8"
LOADER="assets/g1-runtime/0b1eda8940a5fcf5273925ba9f6b8489774360b2b20c7ef36c16eb5e7ab58221.js"
def once(s,a,b):
    assert s.count(a)==1,('anchor',a[:140],s.count(a))
    return s.replace(a,b,1)
def revise(raw):
    s=raw.decode()
    s=once(s,"references=JointReuseReview.readLegacy(oldRecords);","references=mathHistoryReadable?JointReuseReview.readLegacy(oldRecords):null;")
    a='<p>当前历史中有 \u0024{references.length} 条可供参考的局部准备记录。真题应用仍保留当前训练、首次作答与提示使用记录。</p>'
    b="\u0024{references===null?'<p data-rtm-legacy-unavailable role=\"status\">旧练习历史暂不可用，请恢复读取后刷新核对。</p>':\x60<p data-rtm-legacy-count>当前历史中有 \u0024{references.length} 条可供参考的局部准备记录。真题应用仍保留当前训练、首次作答与提示使用记录。</p>\x60}"
    s=once(s,a,b)
    s=once(s,"const s=readState(),stat=TransferEvidenceStore.statistics(s),c=ExamMapping.data.coverage,childCoverage=ConnectedLearning.coverage();","const r=restored(),stat=mathHistoryReadable&&!r.readOnly?TransferEvidenceStore.statistics(r.state):null,c=ExamMapping.data.coverage,childCoverage=ConnectedLearning.coverage();")
    a='<p>本入口展示\u0024{stat.shown}次，首答提交\u0024{stat.submitted}次，无方法提示首答正确\u0024{stat.firstUnassistedCorrect}次，跳过\u0024{stat.skipped}次，进行中\u0024{stat.inProgress}次。</p><p>未见真题检验首次提交\u0024{stat.holdoutSubmitted}次，无方法提示首答正确\u0024{stat.holdoutFirstUnassistedCorrect}次，主动求助转练习\u0024{stat.holdoutHelpConversions}次。</p>'
    b="\u0024{stat===null?'<p data-rtm-history-unavailable role=\"status\">本入口及未见真题检验的学习记录暂不可用，请恢复读取后刷新核对。</p>':\x60"+a.replace('<p>本入口','<p data-rtm-history-count>本入口').replace('<p>未见','<p data-rtm-holdout-count>未见')+"\x60}"
    s=once(s,a,b)
    return s.encode()
def apply(site,out):
    overlay=out/'overlay';overlay.mkdir(parents=True,exist_ok=False)
    files={};changes={}
    def put(path,body):
        if path.startswith('assets/') and (site/path).exists():assert (site/path).read_bytes()==body
        for dest in (site/path,overlay/path):
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body)
        files[path]=sha(body)
    old=(site/LOADER).read_bytes()
    assert sha(old)==Path(LOADER).stem
    # Preserve real absent-key zero. Invalid stored text must not become empty.
    loader=once(old.decode(),"mathSummary(read = () => JSON.parse(localStorage.getItem(store) || '{}')) {","mathSummary(read = () => { const raw=localStorage.getItem(store); return raw===null?{}:JSON.parse(raw); }) {").encode()
    subprocess.run(['node','--check','-'],input=loader,check=True)
    loader_path='assets/g1-runtime/'+sha(loader)+'.js';put(loader_path,loader)
    for name in ENTRIES:
        html=(site/name).read_text();c=config(html);before=copy.deepcopy(c)
        rows=c['math']['scripts'];assert sum(x['id']==RTM for x in rows)==1
        for i,row in enumerate(rows):
            if row['id']!=RTM:continue
            raw=unpack(row,lambda n:(site/n).read_bytes())
            revised=revise(raw);subprocess.run(['node','--check','-'],input=revised,check=True)
            new=pack(revised,'final-integration',put,kind='js')
            assert unpack(new,lambda n:(site/n).read_bytes())==revised
            if RTM in changes:assert changes[RTM]==new
            changes[RTM]=new;rows[i]=new
        expect=copy.deepcopy(before);expect['math']['scripts']=[changes.get(x['id'],x) for x in expect['math']['scripts']]
        assert c==expect
        put(name,replace_config(once(html,LOADER,loader_path),c).encode())
    report={'base':BASE,'scope':'two affected parent history summaries and cold invalid-vs-absent read; original counters, data, locks and recovery untouched','packetChanges':changes,'loader':loader_path,'files':files,'allOtherConfigurationUnchanged':True}
    (out/'candidate-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('C148_DELTA_CANDIDATE '+json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--site',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();apply(a.site,a.out)
