import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result

def main():
    cp=module('turnover_cp',HERE/'run.py')
    sat=module('turnover_sat',HERE/'sat.py')
    records=[]
    for k in range(1,6):
        rows={f'P{i}':[6,0,i,6,6,6] for i in range(1,k+1)}
        expected=k<=3
        words=[list(rest[:1])+[0]+list(rest[1:]) for rest in itertools.permutations(range(1,6))]
        kept=[]
        for word in words:
            if all(i in word[::2] for i in range(1,k+1)):
                kept.append(word)
        assert bool(kept)==expected
        fits=[cp.solve(rows,3,6),sat.solve(rows,3,6)]
        for fit in fits:
            assert fit['status'] in ('COMPATIBLE','INFEASIBLE','UNKNOWN')
            if fit['status']=='COMPATIBLE':
                assert expected
            if fit['status']=='INFEASIBLE':
                assert not expected
        for fit in fits:
            if expected:
                assert all(i in fit['word'][::2] for i in range(1,k+1))
        records.append(dict(distinct_first_faces=k,rows=rows,expected=expected,
                            brute_keys=len(kept),fits=fits))
        print(k,[f['status'] for f in fits],len(kept),flush=True)
    paths=[HERE/'CALIBRATION_PLAN.md',Path(__file__),HERE/'run.py',HERE/'sat.py']
    output=dict(hashes={str(p.relative_to(cp.ROOT)):cp.digest(p) for p in paths},results=records)
    (HERE/'calibration.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
