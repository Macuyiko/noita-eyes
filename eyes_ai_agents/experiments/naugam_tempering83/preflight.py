import json,random,shutil
from core import HERE,ROOT,sha,save,physical,score,native_batch,encrypt
from rng_oracle import python_batch
def main():
    assert not(HERE/'preflight.json').exists()and not(HERE/'source.json').exists()
    parent=ROOT/'experiments/naugam_tempering'
    for name in ['anneal.c','anneal.dll','build.json','core.py']:assert sha(HERE/name)==sha(parent/name)
    assert sha(HERE/'rng_oracle.py')==sha(parent/'preflight.py')
    srcpath=ROOT/'experiments/naugam_nonce_resync_s8/source.json';assert sha(srcpath)=='f6d4d640fc1120005a0817d1df02b13695d8ba2be67c4edeb7ba95321df66d37'
    shutil.copyfile(srcpath,HERE/'source.json');src=json.loads((HERE/'source.json').read_bytes());param=[83,33,8,41]
    assert src['parameter']==param and src['seed']==899000 and sum(map(len,src['rows']))==1036
    assert physical(src['rows'],src['key'],param)==(0,src['words'])and score(src['rows'],src['key'],param)==0
    assert encrypt(src['words'],src['key'],param)==src['rows']
    assert len({c for row in src['rows']for c in row[1:]})==83 and len({h for word in src['words']for h in word[1:]})==41
    rng=random.Random(911777)
    for _ in range(1000):
        key=list(range(83));rng.shuffle(key);assert physical(src['rows'],key,param)[0]==score(src['rows'],key,param)
    initial=list(range(83));random.Random(911778).shuffle(initial)
    request=([[0,1,1,2,3,2,0,4]],param,initial,1.3,911888,1000)
    expected=python_batch(*request);observed=native_batch(request);assert expected==observed and observed['stats'][0]==1000
    rawpath=ROOT/'data/corpus.json';raw=json.loads(rawpath.read_bytes());assert sum(map(len,raw['full'].values()))==1036
    result=dict(status='PASS',native_literal83_scores=1001,metropolis83_proposals_exactly_replayed=1000,source_sha256=sha(HERE/'source.json'),
                hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'preflight.py',HERE/'core.py',HERE/'anneal.c',HERE/'anneal.dll',HERE/'rng_oracle.py',srcpath,rawpath]})
    save('preflight.json',result);print(json.dumps({k:v for k,v in result.items()if k!='hashes'},indent=2))
if __name__=='__main__':main()
