import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/rank_routed_physical/audit.py'
spec=importlib.util.spec_from_file_location('independent_physical_rank',HELPER); A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    assert not receipt['alphabet_restriction']; tiny=json.loads((HERE/'preflight.json').read_bytes()); keys=cells=0
    for c in tiny:
        assert c['cap']==2*c['n']; sat,tried=A.oracle(c['rows'],c['n'],c['cap'],c['words']); keys+=tried
        assert sat==c['expected']; cells+=A.check_fit(c['rows'],c['result'],c['n'],c['cap'],c['words'])
        assert ('keys' in c['result'])==sat
        if sat: assert c['result']['palette']==list(range(c['cap']))
    assert len(tiny)==6 and sum(c['expected'] for c in tiny)==4
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in A.NAMES]; assert sum(map(len,rows))==1036
    src=json.loads((HERE/'source.json').read_bytes()); assert (src['phase'],src['start'],src['index'],src['seed'])==(0,0,5,658005)
    source_cells=A.A.source_check(src,list(map(len,rows)))
    c=json.loads((HERE/'control.json').read_bytes()); result=c['result']; assert not c['original_key_recovery_claimed']
    physical_cells=A.check_fit(src['rows'],result,83,166,A.WORDS); gate='keys' in result
    assert gate==c['gate_pass']==receipt['gate_pass']==receipt['target_admitted']; assert result['status']!='INFEASIBLE'
    target=None
    if gate:
        assert result['palette']==list(range(166)); target=json.loads((HERE/'target.json').read_bytes())
        physical_cells+=A.check_fit(rows,target,83,166,A.WORDS)
        if 'keys' in target: assert target['palette']==list(range(166))
    report=dict(status='PASS',tiny_cases=6,tiny_positive=4,tiny_negative=2,independent_tiny_key_tuples=keys,
                tiny_physical_cells=cells,source_cells=source_cells,returned_large_physical_cells=physical_cells,
                control_status=result['status'],control_support=result.get('support'),gate_pass=gate,
                target_status=target['status'] if target else None,alphabet_bound_removed=True,
                native_large_infeasibility_independently_proved=False,original_key_recovery_claimed=False,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                independent_helper_sha256=hashlib.sha256(HELPER.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
