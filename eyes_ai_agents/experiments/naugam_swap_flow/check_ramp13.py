import json
import random
import time
import numpy as np
from run import HERE,ROOT,sha
from check import check_primal,replay,valid

def main():
    start=time.monotonic(); result=json.loads((HERE/'ramp13.json').read_bytes())
    for path,digest in result['hashes'].items(): assert sha(ROOT/path)==digest
    controls=json.loads((HERE/'ramp13_controls.json').read_bytes()); archive=np.load(HERE/'ramp13_primal.npz'); param=result['parameter']; checked=0; summary=[]
    for case,(source,rec) in enumerate(zip(controls,result['results'])):
        rng=random.Random(846200+case); key=rng.sample(range(13),13); words=[[rng.randrange(6) for _ in range(52)] for _ in range(3)]
        assert key==source['key'] and words==source['words'] and replay(words,key,param)==source['full']
        assert source['train']==[r[:39] for r in source['full']]
        check_primal(source['train'],param,archive[f'truth{case}']); checked+=1
        for call in rec['calls']:
            name=f"case{case}_{call['trial']}"
            if name in archive:
                value=archive[name]; check_primal(source['train'],param,value); checked+=1
                root=value[:169].reshape(13,13); fractional=int(((root>1e-6)&(root<1-1e-6)).sum())
                assert fractional==call['root_fractional_cells']
        if rec['key'] is not None:
            assert valid(source['train'],rec['key'],param)
            forecast=replay(words,rec['key'],param)
            matches=sum(a==b for r,s in zip(forecast,source['full']) for a,b in zip(r[39:],s[39:]))
            assert matches==rec['reserve_matches'] and rec['exact_source_key']==(key==rec['key'])
        else:
            assert rec['reserve_matches'] is None
            assert len(rec['calls'])==17 or rec['calls'][-1]['status']!=0 or rec['seconds']>=120
        summary.append(dict(case=case,key_recovered=rec['key'] is not None,exact=rec['exact_source_key'],reserve=rec['reserve_matches'],calls=len(rec['calls'])))
    audit=dict(status='PASS',cases=summary,primal_vectors_checked=checked,seconds=time.monotonic()-start,
               hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'ramp13.json',HERE/'ramp13_controls.json',HERE/'ramp13_primal.npz',HERE/'check.py',HERE/'check_ramp13.py',ROOT/'data/corpus.json']})
    (HERE/'ramp13_audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__': main()
