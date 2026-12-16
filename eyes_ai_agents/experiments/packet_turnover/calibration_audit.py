import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('turnover_audit',HERE/'audit.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)

def main():
    source=HERE/'calibration.json';record=json.loads(source.read_bytes())
    assert all(base.digest(base.ROOT/p)==h for p,h in record['hashes'].items())
    results=[]
    for r in record['results']:
        k=r['distinct_first_faces']
        words=[list(rest[:1])+[0]+list(rest[1:]) for rest in itertools.permutations(range(1,6))]
        valid=[word for word in words if base.encode_trace(r['rows'],word,6)]
        assert len(valid)==r['brute_keys'] and bool(valid)==r['expected']==(k<=3)
        for fit in r['fits']:
            assert fit['status'] in ('UNKNOWN','COMPATIBLE','INFEASIBLE')
            if fit['status']=='COMPATIBLE':
                assert valid and base.encode_trace(r['rows'],fit['word'],6)
            if fit['status']=='INFEASIBLE':
                assert not valid
            base.inspect(r['rows'],3,6,fit,valid[0] if valid else None)
        results.append(dict(first_faces=k,keys=len(valid),statuses=[f['status'] for f in r['fits']]))
    paths=[source,HERE/'CALIBRATION_PLAN.md',HERE/'calibration_initial.py',HERE/'calibration.py',HERE/'audit.py',Path(__file__)]
    output=dict(hashes={str(p.relative_to(base.ROOT)):base.digest(p) for p in paths},results=results,
                original_unknown_assertion_preserved=True)
    (HERE/'calibration_audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(results))

if __name__=='__main__':
    main()
