import hashlib
import json
import random
import sys
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/naugam_swap_flow'))
from check import check_primal,replay,valid

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    begin=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes()); param=result['parameter']
    for name,digest in result['hashes'].items(): assert sha(ROOT/name)==digest
    sources=json.loads((HERE/'controls.json').read_bytes()); reports=[]
    assert sha(HERE/'controls.json')==sha(ROOT/'experiments/naugam_flow29/controls.json')
    frozen=(ROOT/'experiments/naugam_flow29/worker.py').read_text()
    expected=frozen.replace("integral=np.zeros(mod['variables'],dtype=np.uint8); integral[:p*p]=1","integral=np.ones(mod['variables'],dtype=np.uint8)").replace("binary_root=int(integral.sum())","binary_root=p*p,binary_total=int(integral.sum())")
    assert (HERE/'worker.py').read_text()==expected
    for i,source in enumerate(sources):
        rng=random.Random(848000+i); key=rng.sample(range(29),29); words=[[rng.randrange(14) for _ in range(116)] for _ in range(3)]
        assert key==source['key'] and words==source['words'] and replay(words,key,param)==source['full']
        assert source['train']==[r[:87] for r in source['full']]
    for rec in result['outcomes']:
        i=rec['case']; source=sources[i]; request=json.loads((HERE/f'case{i}_request.json').read_bytes())
        assert set(request)=={'case','rows','parameter'} and request['rows']==source['train'] and request['parameter']==param
        truth=np.load(HERE/f'case{i}_truth.npz')['primal']; truth_error=check_primal(source['train'],param,truth)
        log=(HERE/f'case{i}.log').read_text()
        assert 'only True or False is allowed' not in log and 'Using default.' not in log
        assert 'Running HiGHS 1.8.0' in log and 'Presolving model' in log
        report=dict(case=i,truth_residual=truth_error,accepted_parallel_boolean=True,external_stop=rec['external_stop'])
        if rec.get('native',{}).get('key') is not None:
            native=rec['native']; key=native['key']; archive=np.load(HERE/f'case{i}_primal.npz'); value=archive['primal']; mask=archive['integrality']
            assert int(mask.sum())==len(value) and mask.all()
            error=check_primal(source['train'],param,value)
            assert np.minimum(abs(value),abs(value-1)).max()<1e-6
            assert valid(source['train'],key,param)
            forecast=replay(source['words'],key,param); reserve=sum(a==b for r,s in zip(forecast,source['full']) for a,b in zip(r[87:],s[87:]))
            assert reserve==rec['reserve_matches'] and rec['exact_key']==(key==source['key'])
            report.update(key_returned=True,exact=rec['exact_key'],reserve=reserve,primal_residual=error)
        else:
            assert rec['reserve_matches'] is None and not rec['exact_key']
            report.update(key_returned=False)
        reports.append(report)
    audit=dict(status='PASS',cases=reports,pre_generated_sources=len(sources),attempted_sources=len(result['outcomes']),seconds=time.monotonic()-begin,
               hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'check.py',HERE/'result.json',ROOT/'experiments/naugam_swap_flow/check.py']} )
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__': main()
