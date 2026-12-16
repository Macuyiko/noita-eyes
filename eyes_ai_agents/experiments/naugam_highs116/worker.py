import json
import sys
import time
import numpy as np
import highspy
from adapter import HERE,ROOT,dense,oracle,transfer,sha

def main():
    case=int(sys.argv[1]); request=json.loads((HERE/f'case{case}_request.json').read_bytes())
    assert set(request)=={'case','rows','parameter'}
    pre=json.loads((HERE/'preflight.json').read_bytes()); assert pre['status']=='PASS'
    assert pre['hashes'][str((HERE/'adapter.py').relative_to(ROOT))]==sha(HERE/'adapter.py')
    begin=time.monotonic(); param=request['parameter']; p=param[0]; mod=dense.model(request['rows'],param)
    h,metadata=transfer(mod,120)
    summary=dict(case=case,variables=mod['variables'],metadata=metadata,build_transfer_seconds=time.monotonic()-begin)
    (HERE/f'case{case}_model.json').write_text(json.dumps(summary,indent=2)+'\n'); print('MODEL',summary,flush=True)
    begin=time.monotonic(); runstatus=h.run(); native_seconds=time.monotonic()-begin
    status=h.getModelStatus(); info=h.getInfo(); solution=h.getSolution()
    rec=dict(case=case,model_status=h.modelStatusToString(status),run_status=str(runstatus),native_seconds=native_seconds,
             mip_nodes=int(info.mip_node_count),simplex_iterations=int(info.simplex_iteration_count),ipm_iterations=int(info.ipm_iteration_count),
             solution_value_valid=bool(solution.value_valid),key=None)
    if solution.value_valid:
        value=np.asarray(solution.col_value); np.savez_compressed(HERE/f'case{case}_primal.npz',primal=value)
        error=oracle.check_primal(request['rows'],param,value); rec['flow_residual']=error
        integral=float(np.minimum(abs(value),abs(value-1)).max()); rec['integrality_error']=integral
        if integral<1e-6:
            positions=np.argmax(value[:p*p].reshape(p,p),axis=1); assert len(set(map(int,positions)))==p
            key=[None]*p
            for c,q in enumerate(positions): key[int(q)]=c
            assert dense.decode(request['rows'],key,param); rec['key']=key
    (HERE/f'case{case}_result.json').write_text(json.dumps(rec,indent=2)+'\n'); print('TERMINAL',rec,flush=True)

if __name__=='__main__':main()
