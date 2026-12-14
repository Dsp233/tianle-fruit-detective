"""Read-only on-wire verification. No learner/profile/browser action."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
import json, subprocess, sys, time

formal, tested_tree, candidate, manifest_path, output_path = sys.argv[1:]
root = 'https://dsp233.github.io/tianle-fruit-detective/'
m = json.loads(Path(manifest_path).read_bytes())
d = sha256
h = lambda b: d(b).hexdigest()
stamp = lambda: datetime.now(timezone.utc).isoformat()
def git(*args):
    return subprocess.check_output(['git','-C','run',*args], stderr=subprocess.PIPE)
assert git('show','-s','--format=%T',formal).decode().strip() == tested_tree
changed_from_candidate=git('diff','--name-only',candidate,formal).decode().splitlines()
assert sorted(changed_from_candidate) == ['code-review/G1/auto_release.py','code-review/G1/production_gate.py'],changed_from_candidate
expected=m['files']
native_paths=set(json.loads(Path('fix2-d2-native-exact-paths.json').read_bytes()))
assert len(native_paths)==m['verifiedD2NativePathCount'] and native_paths<=set(expected) and len(expected)==m['uniquePublicPathCount']
assert {'index.html','amc8/index.html','source/index.html','qa/index.html','qa/normal/index.html'}<=set(expected)
assert expected['index.html']=='9c84498c0149329d2f48fa1291ec309be0439fd0420131dcf963c4a087d2a18e'
assert expected['qa/index.html']=='970f982674ccac58fdcb6628efefe080ffaee69a9de1c9871f40f12749c0f738'
def fetch(name):
    assert not name.startswith('/') and not '..' in Path(name).parts and not urlsplit(name).scheme,name
    u=urljoin(root,name)
    assert u.startswith(root)
    with urlopen(Request(u,headers={'Accept-Encoding':'identity','Cache-Control':'no-cache'}),timeout=20) as f:
        b=f.read()
        assert f.status==200 and f.geturl()==u,(name,f.status,f.geturl()); dt=stamp()
        return b, {'url':u,'status':f.status,'date':f.headers.get('Date'),'etag':f.headers.get('ETag'),'cache':f.headers.get('X-Cache'),'observedAtUTC':dt}
def marker():
    raw,headers=fetch('amc8-g1-release.json')
    obj=json.loads(raw)
    assert obj=={'mode':'release','sourceSha':formal},('#not-yet-exact',obj)
    return {'body':obj,'sha256':h(raw),'http':headers}
before=marker()
def verify(name):
    expected_sha=expected[name]
    exact_formal=git('show',f'{formal}:{name}')
    exact_candidate=git('show',f'{candidate}:{name}')
    assert exact_formal==exact_candidate and h(exact_formal)==expected_sha,(name,h(exact_formal),expected_sha)
    if name.startswith('assets/final-integration/'):
        assert Path(name).stem==expected_sha,(name,expected_sha)
    errors=[]
    attempt=0
    for attempt in range(1,4):
        try:
            b,http=fetch(name)
            assert b==exact_formal,(name,h(b),expected_sha)
            return name,{'sha256':h(b),'bytes':len(b),'sameExactGitCandidateAndFormalBytes':True,'d2ActualSessionLoaded':name in native_paths,'http':http,'attempt':attempt,'readOnlyTransportRetries':errors}
        except (OSError,AssertionError) as e:
            errors.append(f'{type(e).__name__}: {e}')
            if attempt<3: time.sleep(attempt)
    raise ValueError((name,errors))
with ThreadPoolExecutor(max_workers=8) as pool:
    matches=dict(pool.map(verify,expected))
after=marker()
assert before['body']==after['body'] and before['sha256']==after['sha256']
raw={'type':'Actual exact immutable Git and public HTTP comparison; no learner action or repeat',
     'formal':formal,'githubTestedTree':tested_tree,'candidate':candidate,
     'registeredMetaOnlyDifferences':changed_from_candidate,'markerBefore':before,'markerAfter':after,
     'mergedCandidateBytesVerified':len(matches),'d2AlreadyTestedActualAssetBytesVerified':sum(row['d2ActualSessionLoaded'] for row in matches.values()),
     'normalEntrySHA256':matches['index.html']['sha256'],'unchangedDedicatedQAEntrySHA256':matches['qa/index.html']['sha256'],
     'sameReleaseScopeAsAlreadyPassedNativeCandidate':True,'learnerGrades':0,'fileBindings':matches}
b=(json.dumps(raw,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
Path(output_path).write_bytes(b)
print(json.dumps({'formal':formal,'tree':tested_tree,'publicPaths':len(matches),'nativePaths':len(native_paths),'root':raw['normalEntrySHA256'],'qa':raw['unchangedDedicatedQAEntrySHA256'],'rawSHA256':h(b)},ensure_ascii=False))
