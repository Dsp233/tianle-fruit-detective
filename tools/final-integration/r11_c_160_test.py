"""Actual UI-only two-group resume regression, using unchanged D2 saved archives."""
import argparse,copy,functools,json,threading,hashlib
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for k in ('base','candidate','out','fixture','fixture2'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--browser',required=True);a=p.parse_args()
KEY='tianle_amc8_question_design_v1';RKEY=KEY+'_reading_r1'
class H(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def serve(root):
    s=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)))
    threading.Thread(target=s.serve_forever,daemon=True).start()
    return s,'http://127.0.0.1:'+str(s.server_port)
def ready(p):
    p.wait_for_function("Boolean(window.__AMC8_MATH_NAV)&&typeof progressStore!=='undefined'&&progressStore.getStatus()==='ready'",timeout=45000)
def loc(p,action):return p.locator('#app [data-action="'+action+'"]:visible')
def click(p,action):
    q=loc(p,action);q.first.wait_for();assert q.first.is_enabled(),action;q.first.click();ready(p)
def home(p,url):
    p.goto(url+'/index.html#math',wait_until='domcontentloaded');ready(p)
    if not loc(p,'topicParentUnlock').count():
        if loc(p,'rtmBack').count():click(p,'rtmBack')
        elif loc(p,'topicExit').count():click(p,'topicExit')
        else:
            if loc(p,'hubHome').count():click(p,'hubHome')
            p.locator('[data-home-hub] [data-action=home]').click();ready(p)
    loc(p,'topicParentUnlock').first.wait_for()
def raw(p,k=KEY):
    return p.evaluate('k=>JSON.parse(localStorage.getItem(k)||"{}")',k)
def state(p):
    x=raw(p);return {'original':x['topicPractice']['session'],'connected':x['rtm1']['sessions']['connected'],'active':x['rtm1']['sessions']['active'],'events':x['rtm1']['eventsById'],'competition':x['competition'],'reading':raw(p,RKEY).get('events',[]),'declaration':{k:v for k,v in x['topicPractice'].items() if k not in ('session','legacySession')}}
def protect(old,new,original=True,connected=True):
    assert new['events']==old['events'],'RTM historical events changed'
    assert new['competition'].get('attempts')==old['competition'].get('attempts'),'competition attempts changed'
    assert new['reading']==old['reading'],'reading historical events changed'
    assert new['declaration']==old['declaration'],'scope declaration changed'
    if connected:
        assert new['connected']==old['connected'],'connected group changed'
        assert new['active']==old['active'],'connected draft or active attempt changed'
    if original:
        for k in ('id','cursor','total','topicIds','declaredSkillIds','excludedSkillIds','sourceIds','examIds','items','planSeed','exhausted'):
            assert new['original'].get(k)==old['original'].get(k),('original',k)
def original_visible(p):
    return p.evaluate("()=>({id:topicSession()?.id,cursor:topicSession()?.cursor,task:playerTask()?.id})")
def guard_dialogs(page,row):
    row['dialogs']=[]
    def handle(d):
        row['dialogs'].append({'type':d.type,'message':d.message})
        if d.type=='beforeunload' or (d.type=='confirm' and '草稿' in d.message):
            d.accept()
        else:
            d.dismiss()
    page.on('dialog',handle)
def original_id(s):
    v=s['original'];return {'id':v['id'],'cursor':v['cursor'],'task':v['items'][v['cursor']]['taskId']}
def math_from_return(p,label):
    # open('home') may return to the learning portal, not the math selection page.
    # Use only real navigation controls; never use a direct resume handler.
    if not loc(p,'topicParentUnlock').count():
        h=p.locator('[data-home-hub] [data-action=home]:visible')
        if h.count():h.first.click();ready(p)
        elif loc(p,'hubHome').count():
            click(p,'hubHome')
            p.locator('[data-home-hub] [data-action=home]:visible').first.click();ready(p)
    snapshot(p,label)
    assert loc(p,'topicParentUnlock').count(),('return-not-math',p.url,p.locator('#app').inner_text()[:1500])
def both(p):
    for action,word in [('topicResume','原创'),('rtmConnectedResume','真题')]:
        q=loc(p,action);q.first.wait_for(timeout=10000);assert q.count()==1 and q.first.is_enabled() and word in q.first.inner_text(),(action,p.url,p.locator('#app').inner_text()[:1500])
def snapshot(p,name):
    f=a.out/(a.browser+'-'+name+'.png');p.screenshot(path=str(f),full_page=True)
    return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def context(browser,fixture,url):
    st=json.loads(next(fixture.rglob('d2-pc-original-storage.json')).read_text())
    for origin in st['origins']:
        assert origin['origin']=='https://dsp233.github.io';origin['origin']=url
    return browser.new_context(storage_state=st,viewport={'width':1024,'height':768},has_touch=True)
report={'engine':a.browser,'rows':[],'errors':[]}
servers=[]
try:
    with sync_playwright() as pw:
        b=getattr(pw,a.browser).launch(headless=True,**({'args':['--no-sandbox','--disable-shm-usage']} if a.browser=='chromium' else {}))
        for label,fixture in [('fresh-draft',a.fixture),('prior-first-answer',a.fixture2)]:
            row={'fixture':label};report['rows'].append(row)
            bs,bu=serve(a.base);cs,cu=serve(a.candidate);servers.extend([bs,cs])
            oldctx=context(b,fixture,bu);oldp=oldctx.new_page();home(oldp,bu)
            assert loc(oldp,'rtmConnectedResume').count()==1 and loc(oldp,'topicResume').count()==0
            baseline=state(oldp);row['baseline']=snapshot(oldp,label+'-baseline');oldctx.close()
            ctx=context(b,fixture,cu);page=ctx.new_page();guard_dialogs(page,row);home(page,cu);both(page)
            before=state(page);protect(baseline,before)
            row['home']=snapshot(page,label+'-both')
            # Original group: actual visible entry, exit, refresh, repeat; no new answer.
            click(page,'topicResume');assert original_visible(page)==original_id(before)
            row['original']=snapshot(page,label+'-original')
            # Enter a non-empty draft using the actual UI (no submission).
            pick=loc(page,'competitionPick')
            if pick.count():pick.first.click()
            else:
                field=page.locator('#app [data-competition-input="main"]:visible')
                assert field.count()==1
                field.fill('123')
            ready(page)
            row['draftEntered']=snapshot(page,label+'-draft-entered')
            click(page,'topicExit');math_from_return(page,label+'-first-return');both(page);after=state(page)
            protect(before,after,original=False)
            assert original_id(after)==original_id(before)
            item=after['original']['items'][after['original']['cursor']]
            w=item['draft']['work']['scopes']['main']
            assert w['input']['selectedOptionId'] is not None or w['input']['raw']=='123', 'draft not persisted'
            row['draftInput']=w['input']
            # Resume same persisted draft after refresh, without touching the other group.
            page.reload(wait_until='domcontentloaded');ready(page)
            if not loc(page,'topicResume').count():home(page,cu)
            both(page);click(page,'topicResume');assert original_visible(page)==original_id(after)
            restored=page.evaluate("()=>JSON.parse(JSON.stringify(draft.work.scopes.main.input))")
            assert restored==w['input'],('draft restored',restored,w['input'])
            click(page,'topicExit');math_from_return(page,label+'-second-return');both(page);after2=state(page);protect(after,after2)
            # True-exam route may be scope-paused because original-only was declared by D2.
            # Existing scope/eligibility check must be preserved, never bypassed.
            click(page,'rtmConnectedResume')
            page.locator('[data-rtm-task], [data-action=rtmBack]:visible').first.wait_for(timeout=15000)
            during=state(page);protect(after2,during,connected=False)
            assert during['connected']['groupId']==before['connected']['groupId']
            assert during['active']['attemptId']==before['active']['attemptId']
            assert during['active']['id']==before['active']['id']
            row['connected']=snapshot(page,label+'-connected')
            click(page,'rtmBack');math_from_return(page,label+'-true-return');both(page);end=state(page)
            protect(after2,end,connected=False)
            assert end['connected']==after2['connected']
            assert end['active']==after2['active']
            page.reload(wait_until='domcontentloaded');ready(page)
            if not loc(page,'topicResume').count():home(page,cu)
            both(page);click(page,'rtmConnectedResume')
            page.locator('[data-rtm-task], [data-action=rtmBack]:visible').first.wait_for(timeout=15000)
            last=state(page);protect(end,last,connected=False)
            assert last['connected']==end['connected'] and last['active']==end['active']
            click(page,'rtmBack');math_from_return(page,label+'-true-second-return');both(page);final=state(page);protect(end,final)
            row.update(status='PASS',originalId=original_id(final),connectedId=final['connected']['groupId'],connectedAttempt=final['active']['attemptId'],historicalMath=len(final['events']),historicalReading=len(final['reading']))
            ctx.close()
        b.close()
except Exception as e:
    report['errors'].append(repr(e))
    raise
finally:
    for s in servers:s.shutdown()
    (a.out/(a.browser+'-c160.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('C160 '+json.dumps(report,ensure_ascii=False),flush=True)
