import json,random,shutil
from core import HERE,ROOT,sha,save,physical,score,encrypt
from source_model import construct,PARAM,HORIZONS
def main():
    assert not(HERE/'preflight.json').exists()
    parent=ROOT/'experiments/naugam_tempering83'
    for name in ['core.py','anneal.c','anneal.dll','build.json','rng_oracle.py']:assert sha(HERE/name)==sha(parent/name)
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(map(len,raw['full'].values()))==1036
    sourcepath=ROOT/'experiments/naugam_nonce_resync_s8/source.json';shutil.copyfile(sourcepath,HERE/'source0.json');save('source1.json',construct(raw))
    srcs=[json.loads((HERE/('source'+str(i)+'.json')).read_bytes())for i in range(2)];rng=random.Random(912777);checks=0
    for src in srcs:
        assert src['parameter']==PARAM and physical(src['rows'],src['key'],PARAM)==(0,src['words'])and encrypt(src['words'],src['key'],PARAM)==src['rows']
        assert sum(map(len,src['rows']))==1036
        for L in HORIZONS:assert score([row[:L+1]for row in src['rows']],src['key'],PARAM)==0
        for _ in range(100):
            key=list(range(83));rng.shuffle(key);full=physical(src['rows'],key,PARAM)[0]
            for L in HORIZONS:
                rows=[row[:min(len(row),L+1)]for row in src['rows']];E=physical(rows,key,PARAM)[0];assert E==score(rows,key,PARAM)and E<=full;checks+=1
        assert [row[:145]for row in src['rows']]==src['rows']
    result=dict(status='PASS',independent_prefix_scores=checks,all_final1036_cells_retained=True,
                source_hashes=[sha(HERE/('source'+str(i)+'.json'))for i in range(2)],
                hashes={str(p.relative_to(ROOT)):sha(p)for p in list(HERE.glob('*.py'))+[HERE/'PLAN.md',HERE/'anneal.c',HERE/'anneal.dll',HERE/'build.json',ROOT/'data/corpus.json',sourcepath]})
    save('preflight.json',result);print(json.dumps({k:v for k,v in result.items()if k!='hashes'},indent=2))
if __name__=='__main__':main()
