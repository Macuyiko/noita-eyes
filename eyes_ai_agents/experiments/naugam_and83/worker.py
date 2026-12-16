import json
import sys
import time
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from pathlib import Path
import importlib.util
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
MODEL_ROOT=ROOT/'experiments/naugam_explicit_and'
spec=importlib.util.spec_from_file_location('frozen_N853_model',MODEL_ROOT/'model.py')
M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
model,dense,oracle,check_products,sha=M.model,M.dense,M.oracle,M.check_products,M.sha

def main():
    case=int(sys.argv[1]); request=json.loads((HERE/f'case{case}_request.json').read_bytes())
    assert set(request)=={'case','rows','parameter'}
    pre=json.loads((MODEL_ROOT/'preflight.json').read_bytes()); assert pre['status']=='PASS'
    assert pre['hashes'][str((MODEL_ROOT/'model.py').relative_to(ROOT))]==sha(MODEL_ROOT/'model.py')
    begin=time.monotonic(); param=request['parameter']; p=param[0]; mod=model(request['rows'],param)
    options={'time_limit':600,'presolve':True,'disp':True,'threads':16,'parallel':True}
    summary=dict(case=case,variables=mod['variables'],binary=mod['variables'],equalities=mod['eq'].shape[0],
                 inequalities=mod['ub'].shape[0],base_inequalities=mod['base_inequalities'],and_rows=mod['and_rows'],
                 build_seconds=time.monotonic()-begin,options=options)
    (HERE/f'case{case}_model.json').write_text(json.dumps(summary,indent=2)+'\n'); print('MODEL',summary,flush=True)
    begin=time.monotonic()
    solved=milp(np.zeros(mod['variables']),integrality=np.ones(mod['variables'],dtype=np.uint8),
        bounds=Bounds(mod['bounds'][:,0],mod['bounds'][:,1]),
        constraints=[LinearConstraint(mod['eq'],mod['b'],mod['b']),LinearConstraint(mod['ub'],-np.inf,mod['bub'])],options=options)
    rec=dict(case=case,status=int(solved.status),message=solved.message,native_seconds=time.monotonic()-begin,key=None,
             mip_nodes=None if getattr(solved,'mip_node_count',None) is None else int(solved.mip_node_count))
    if solved.x is not None:
        value=solved.x; np.savez_compressed(HERE/f'case{case}_primal.npz',primal=value)
        oracle.check_primal(request['rows'],param,value); check_products(request['rows'],param,value)
        assert np.minimum(abs(value),abs(value-1)).max()<1e-6
        positions=np.argmax(value[:p*p].reshape(p,p),axis=1); assert len(set(map(int,positions)))==p; key=[None]*p
        for c,q in enumerate(positions): key[int(q)]=c
        assert dense.decode(request['rows'],key,param); rec['key']=key
    (HERE/f'case{case}_result.json').write_text(json.dumps(rec,indent=2)+'\n'); print('TERMINAL',rec,flush=True)

if __name__=='__main__': main()
