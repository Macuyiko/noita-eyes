import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];HELPER=HERE/'audit.py'
spec=importlib.util.spec_from_file_location('independent_physical_decoder',HELPER)
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)


def main():
    p=json.loads((HERE/'parallel_result.json').read_bytes())
    for name,h in p['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    one=json.loads((HERE/'result.json').read_bytes())
    p_hashes={name.replace('\\','/'):h for name,h in p['hashes'].items()}
    one_hashes={name.replace('\\','/'):h for name,h in one['hashes'].items()}
    assert p_hashes['experiments/pivot_unknown_chart/run.py']==one_hashes['experiments/pivot_unknown_chart/run.py']
    assert p['workers']==16 and p['seed']==650 and p['time_cap']==600 and p['key_cap']==128
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[n]) for n in A.NAMES]
    src=A.regenerate(650000,13,5,37,lengths)
    assert src==json.loads((HERE/'source.json').read_bytes())
    train=[src['rows'][i] for i in A.TRAIN]
    assert A.digest(train)==p['train_sha256'] and A.digest(p['keys'])==p['freeze_sha256']
    assert len({tuple(x) for x in p['keys']})==len(p['keys'])
    assert p['complete']==bool(p['solves'] and p['solves'][-1]['status']=='INFEASIBLE')
    assert len(p['keys'])==sum(s['status'] in ('OPTIMAL','FEASIBLE') for s in p['solves'])
    assert len(p['decodes'])==len(p['keys']);valid=[]
    for key,d in zip(p['keys'],p['decodes']):
        assert A.decode(train,key,13,5,37) is not None
        decoded=A.decode(src['rows'],key,13,5,37)
        assert decoded==d['all_decoded'] and A.digest(key)==d['key_sha256']
        if decoded is not None:
            valid.append(decoded)
    gate=p['complete'] and bool(valid) and all(x==src['canonical_inputs'] for x in valid)
    assert bool(gate)==p['gate_pass'] and p['actual_fits']==0
    assert p['prior_single_worker_status']==[s['status'] for s in one['result']['solves']]
    pin=None
    if (HERE/'pin_check.json').exists():
        pin=json.loads((HERE/'pin_check.json').read_bytes())
        for name,h in pin['hashes'].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
        assert pin['workers']==16 and pin['known_key_validation_only'] and pin['blind_gate_unchanged']
        assert pin['supplied_chart_sha256']==A.digest(src['canonical_chart'])
        assert pin['train_sha256']==A.digest(train)
        if pin['status'] in ('OPTIMAL','FEASIBLE'):
            assert pin['returned_chart_sha256']==pin['supplied_chart_sha256']
    report=dict(status='PASS',workers=16,independently_regenerated_source_cells=1036,
                physically_replayed_keys=len(p['keys']),gate_pass=p['gate_pass'],actual_fits=0,
                same_instance_performance_comparison=True,large_completeness_independently_proved=False,
                one_worker_status=[s['status'] for s in one['result']['solves']],
                parallel_status=[s['status'] for s in p['solves']],
                supplied_key_validation_status=pin['status'] if pin else None,
                supplied_key_validation_seconds=pin['seconds'] if pin else None,
                independent_decoder_sha256=hashlib.sha256(HELPER.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'parallel_result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'parallel_audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
