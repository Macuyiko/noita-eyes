import hashlib
import itertools as it
import json
import random
import time
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from model import model,physical_value
from oracle import check_values,physical,encrypt

HERE=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    start=time.monotonic(); cases=[]; truthvectors={}; summaries=[]; calls=0; feasible=0; checked=0; bound_rejections=0
    for p,d,s,k,seed in [(5,2,1,2,851000),(7,3,1,3,851001)]:
        rng=random.Random(seed); key=rng.sample(range(p),p); words=[[rng.randrange(k) for _ in range(8 if p==5 else 10)] for _ in range(2)]
        rows=encrypt(words,key,(p,d,s,k)); cases.append(dict(parameter=(p,d,s,k),seed=seed,key=key,words=words,rows=rows))
    cases.insert(1,dict(parameter=(5,2,1,2),rows=[[0,0]],negative=True))
    for ci,case in enumerate(cases):
        p,d,s,k=case['parameter']; rows=case['rows']; mod=model(rows,case['parameter']); positives=[]
        if 'key' in case:
            value=physical_value(rows,case['key'],mod,case['parameter']); check_values(rows,case['parameter'],value); truthvectors[str(ci)]=value
            assert np.abs(mod['eq']@value-mod['b']).max()==0 and np.max(mod['ub']@value-mod['bub'])<=0
        for key in it.permutations(range(p)):
            if time.monotonic()-start>180: raise RuntimeError('Tiny complete-root gate exceeds180seconds')
            expected=physical(rows,key,case['parameter']) is not None
            bounds=mod['bounds'].copy()
            impossible=False
            for a in range(p):
                values=np.zeros(p); values[key.index(a)]=1
                ids=mod['x'][0][a]
                bounds[ids,0]=np.maximum(bounds[ids,0],values)
                bounds[ids,1]=np.minimum(bounds[ids,1],values)
                impossible|=bool(np.any(bounds[ids,0]>bounds[ids,1]))
            checked+=1
            if impossible:
                assert not expected
                bound_rejections+=1
                continue
            solved=linprog(np.zeros(mod['variables']),A_eq=mod['eq'],b_eq=mod['b'],A_ub=mod['ub'],b_ub=mod['bub'],
                           bounds=bounds,method='highs',options={'time_limit':2})
            calls+=1; assert solved.status in [0,2],solved.message
            assert (solved.status==0)==expected,(ci,key,expected,solved.message)
            if solved.status==0:
                check_values(rows,case['parameter'],solved.x)
                assert np.minimum(abs(solved.x),abs(solved.x-1)).max()<1e-6
                positives.append(list(key)); feasible+=1
        summaries.append(dict(case=ci,roots=120 if p==5 else 5040,valid_keys=positives,variables=mod['variables']))
        print('TINY',ci,'ROOTS',summaries[-1]['roots'],'VALID',len(positives),flush=True)
    assert checked==5280 and calls+bound_rejections==checked
    np.savez_compressed(HERE/'tiny_truth.npz',**truthvectors)
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=cases,summaries=summaries,calls=calls,root_checks=checked,bound_rejections=bound_rejections,feasible=feasible,
        seconds=time.monotonic()-start,hashes={p.name:sha(p) for p in [HERE/'model.py',HERE/'oracle.py',HERE/'preflight.py',HERE/'tiny_truth.npz']}),indent=2)+'\n')
    print('PASS',checked,'ROOTS',calls,'LP_CALLS',time.monotonic()-start,flush=True)

if __name__=='__main__': main()
