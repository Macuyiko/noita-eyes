import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
MODEL=ROOT/'experiments/naugam_swap_flow'
sys.path.insert(0,str(MODEL))
from run import model,decode,sha

def main():
    case=int(sys.argv[1]); request=json.loads((HERE/f'case{case}_request.json').read_bytes())
    assert set(request)=={'case','rows','parameter'}
    assert sha(MODEL/'run.py')=='2e29205a3ee6b751c652ae828a6fd8b8ae56db9f50d66d1b585928ec1613966c'
    print('BUILDING_FULL83_FLOW', {'case':case,'parameter':request['parameter'],'training_cells':sum(map(len,request['rows']))},flush=True)
    started=time.monotonic(); param=request['parameter']; p=param[0]; mod=model(request['rows'],param)
    integral=np.ones(mod['variables'],dtype=np.uint8)
    objective=np.zeros(mod['variables'])
    options={'time_limit':600,'disp':True,'presolve':True,'threads':16,'parallel':True}
    summary=dict(case=case,variables=mod['variables'],binary_root=p*p,binary_total=int(integral.sum()),equalities=mod['eq'].shape[0],
                 inequalities=mod['ub'].shape[0],build_seconds=time.monotonic()-started,options=options,truth_pins=False)
    (HERE/f'case{case}_model.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('MODEL',summary,flush=True); begin=time.monotonic()
    result=milp(objective,integrality=integral,bounds=Bounds(mod['bounds'][:,0],mod['bounds'][:,1]),
                constraints=[LinearConstraint(mod['eq'],mod['b'],mod['b']),LinearConstraint(mod['ub'],-np.inf,mod['bub'])],options=options)
    answer=dict(case=case,status=int(result.status),message=result.message,native_seconds=time.monotonic()-begin,
                mip_nodes=None if getattr(result,'mip_node_count',None) is None else int(result.mip_node_count),
                gap=None if getattr(result,'mip_gap',None) is None else float(result.mip_gap),key=None)
    if result.x is not None:
        value=result.x; np.savez_compressed(HERE/f'case{case}_primal.npz',primal=value,integrality=integral)
        errors=[float(np.abs(mod['eq']@value-mod['b']).max()),float(max(0,np.max(mod['ub']@value-mod['bub']))),
                float(max(0,np.max(mod['bounds'][:,0]-value),np.max(value-mod['bounds'][:,1])))]
        root=value[:p*p].reshape(p,p); positions=np.argmax(root,axis=1)
        assert max(errors)<1e-6 and len(set(map(int,positions)))==p
        assert float(np.minimum(abs(root),abs(root-1)).max())<1e-6
        key=[None]*p
        for c,q in enumerate(positions): key[int(q)]=c
        assert decode(request['rows'],key,param); answer.update(key=key,errors=errors)
    (HERE/f'case{case}_result.json').write_text(json.dumps(answer,indent=2)+'\n'); print('TERMINAL',answer,flush=True)

if __name__=='__main__': main()
