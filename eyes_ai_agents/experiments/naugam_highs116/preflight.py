import itertools as it
import json
import time
from pathlib import Path
import numpy as np
import highspy
from adapter import HERE,ROOT,dense,oracle,transfer,sha

def main():
    started=time.monotonic(); path=ROOT/'experiments/naugam_swap_flow/controls.json'; sources=json.loads(path.read_bytes()); records=[]; archive={}
    for i,source in enumerate(sources):
        for negative in [False,True]:
            name=('negative' if negative else 'positive')+str(i); rows=source['negative'] if negative else source['train']; param=(7,3,1,3)
            keys=[list(key) for key in it.permutations(range(7)) if oracle.valid(rows,key,param)]
            assert (not keys) if negative else keys==[source['key']]
            mod=dense.model(rows,param); h,metadata=transfer(mod,10); begin=time.monotonic(); runstatus=h.run(); status=h.getModelStatus()
            assert status==(highspy.HighsModelStatus.kInfeasible if negative else highspy.HighsModelStatus.kOptimal),h.modelStatusToString(status)
            result=dict(name=name,model_status=h.modelStatusToString(status),metadata=metadata,seconds=time.monotonic()-begin,valid_physical_keys=len(keys))
            if not negative:
                solution=h.getSolution(); assert solution.value_valid; value=np.asarray(solution.col_value)
                oracle.check_primal(rows,param,value); assert np.minimum(abs(value),abs(value-1)).max()<1e-6
                positions=np.argmax(value[:49].reshape(7,7),axis=1); key=[None]*7
                for c,q in enumerate(positions):key[int(q)]=c
                assert key==source['key']; archive[name]=value; result['key']=key
            records.append(result); print('PREFLIGHT',name,result['model_status'],result['seconds'],flush=True)
    np.savez_compressed(HERE/'preflight_primal.npz',**archive)
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=records,seconds=time.monotonic()-started,
        hashes={str(p.relative_to(ROOT)):sha(p) for p in [path,HERE/'PLAN.md',HERE/'adapter.py',HERE/'preflight.py',HERE/'preflight_primal.npz']}),indent=2)+'\n')

if __name__=='__main__':main()
