import itertools as it
import json
import time
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from model import HERE,ROOT,dense,oracle,model,check_products,sha

def main():
    start=time.monotonic(); truth=[]
    for h,r,z in it.product([0,1],repeat=3):
        admitted=z<=h and z<=r and h+r-z<=1
        assert admitted==(z==h*r); truth.append([h,r,z,bool(admitted)])
    sourcepath=ROOT/'experiments/naugam_swap_flow/controls.json'; sources=json.loads(sourcepath.read_bytes()); records=[]; archive={}
    for i,source in enumerate(sources):
        for negative in [False,True]:
            rows=source['negative'] if negative else source['train']; param=(7,3,1,3)
            keys=[list(key) for key in it.permutations(range(7)) if oracle.valid(rows,key,param)]
            assert not keys if negative else keys==[source['key']]
            mod=model(rows,param)
            if not negative:
                known=dense.physical_vector(rows,source['key'],mod,param); oracle.check_primal(rows,param,known); check_products(rows,param,known)
            result=milp(np.zeros(mod['variables']),integrality=np.ones(mod['variables'],dtype=np.uint8),bounds=Bounds(mod['bounds'][:,0],mod['bounds'][:,1]),
                constraints=[LinearConstraint(mod['eq'],mod['b'],mod['b']),LinearConstraint(mod['ub'],-np.inf,mod['bub'])],
                options={'time_limit':10,'disp':True,'threads':16,'parallel':True})
            assert result.status==(2 if negative else 0),result.message
            rec=dict(source=i,negative=negative,status=int(result.status),and_rows=mod['and_rows'],physical_keys=len(keys))
            if result.x is not None:
                oracle.check_primal(rows,param,result.x); check_products(rows,param,result.x)
                assert np.minimum(abs(result.x),abs(result.x-1)).max()<1e-6
                archive[str(len(records))]=result.x
            records.append(rec)
    np.savez_compressed(HERE/'preflight_primal.npz',**archive)
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',truth_table=truth,cases=records,seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p) for p in [sourcepath,HERE/'PLAN.md',HERE/'model.py',HERE/'preflight.py',HERE/'preflight_primal.npz']}),indent=2)+'\n')
    print('ALL PREFLIGHTS PASS',time.monotonic()-start,flush=True)

if __name__=='__main__':main()
