import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from model import model,replay_valid

HERE=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    case=int(sys.argv[1]); request=json.loads((HERE/f'case{case}_request.json').read_bytes())
    assert set(request)=={'case','rows','parameter'}
    pre=json.loads((HERE/'preflight.json').read_bytes()); assert pre['status']=='PASS' and pre['root_checks']==5280
    assert pre['hashes']['model.py']==sha(HERE/'model.py')
    begin=time.monotonic(); param=request['parameter']; p=param[0]; mod=model(request['rows'],param)
    integer=np.ones(mod['variables'],dtype=np.uint8); options={'time_limit':120,'presolve':True,'disp':True,'threads':16,'parallel':True}
    summary=dict(case=case,variables=mod['variables'],binary=int(integer.sum()),nodes=mod['nodes'],
                 occupancy_variables=mod['xcount'],flow_variables=mod['variables']-mod['xcount'],equalities=mod['eq'].shape[0],
                 inequalities=mod['ub'].shape[0],live_counts=list(map(len,mod['live'])),build_seconds=time.monotonic()-begin,options=options)
    (HERE/f'case{case}_model.json').write_text(json.dumps(summary,indent=2)+'\n'); print('MODEL',summary,flush=True)
    begin=time.monotonic()
    result=milp(np.zeros(mod['variables']),integrality=integer,bounds=Bounds(mod['bounds'][:,0],mod['bounds'][:,1]),
                constraints=[LinearConstraint(mod['eq'],mod['b'],mod['b']),LinearConstraint(mod['ub'],-np.inf,mod['bub'])],options=options)
    rec=dict(case=case,status=int(result.status),message=result.message,native_seconds=time.monotonic()-begin,key=None,
             mip_nodes=None if getattr(result,'mip_node_count',None) is None else int(result.mip_node_count))
    if result.x is not None:
        value=result.x; np.savez_compressed(HERE/f'case{case}_primal.npz',primal=value)
        assert np.minimum(abs(value),abs(value-1)).max()<1e-6
        positions=[int(np.argmax(value[mod['x'][0][c]])) for c in range(p)]; assert len(set(positions))==p
        key=[None]*p
        for c,q in enumerate(positions): key[q]=c
        assert replay_valid(request['rows'],key,param); rec['key']=key
    (HERE/f'case{case}_result.json').write_text(json.dumps(rec,indent=2)+'\n'); print('TERMINAL',rec,flush=True)

if __name__=='__main__': main()
