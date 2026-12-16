import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/naugam_swap_flow'))
from check import check_primal,replay,valid

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    begin=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes())
    for path,digest in result['hashes'].items(): assert sha(ROOT/path)==digest
    sources=json.loads((ROOT/'experiments/naugam_swap_flow/ramp13_controls.json').read_bytes()); reports=[]
    for rec,source in zip(result['outcomes'],sources):
        i=rec['case']; request=json.loads((HERE/f'case{i}_request.json').read_bytes())
        assert set(request)=={'case','rows','parameter'} and request['rows']==source['train'] and request['parameter']==[13,5,1,6]
        assert rec['exitcode']==0 and not rec['external_stop']
        native=rec['native']; assert native['status']==0 and native['key'] is not None
        archive=np.load(HERE/f'case{i}_primal.npz'); values=archive['primal']; integral=archive['integrality']
        assert list(integral[:169])==[1]*169 and not integral[169:].any()
        residual=check_primal(request['rows'],request['parameter'],values)
        root=values[:169].reshape(13,13)
        assert np.minimum(abs(root),abs(root-1)).max()<1e-6
        assert all(root[c,native['key'].index(c)]>1-1e-6 for c in range(13))
        assert valid(source['train'],native['key'],request['parameter'])
        forecast=replay(source['words'],native['key'],request['parameter'])
        matches=sum(a==b for row,truth in zip(forecast,source['full']) for a,b in zip(row[39:],truth[39:]))
        assert matches==39 and native['key']==source['key']
        log=(HERE/f'case{i}.log').read_text()
        assert 'Running HiGHS 1.8.0' in log and 'Presolve: Optimal' in log and native['mip_nodes']==0
        assert 'Using default.' in log and 'only True or False is allowed' in log
        reports.append(dict(case=i,exact_key=True,reserve=matches,primal_residual=residual,presolve_solved=True,
                            native_seconds=native['native_seconds'],parallel_option_fell_back=True))
    audit=dict(status='PASS_WITH_PARALLEL_OPTION_DEVIATION',cases=reports,seconds=time.monotonic()-begin,
               hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'check.py',HERE/'result.json',ROOT/'experiments/naugam_swap_flow/check.py']} )
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__': main()
