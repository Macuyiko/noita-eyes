"""Summarize retained N500 results; does not rerun its parameter screen."""
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    source=ROOT/'experiments/naugam_offsets/reset_result.json'
    stored=json.loads(source.read_bytes())
    for path,value in stored['hashes'].items():assert sha(ROOT/path)==value,path
    cases={}
    for name in ('raw0_gap0','raw1_gap0'):
        rows=[r for r in stored['results'][name]if r['status']=='open']
        for r in rows:
            delta=(r['d']+r['s'])%83;assert r['k']==min(delta,83-delta)
        full={(r['d'],r['s'])for r in rows if r['k']==41}
        assert all(((-d)%83,(-s)%83)in full for d,s in full)
        classes={min((d,s),((-d)%83,(-s)%83))for d,s in full}
        assert len(full)==148 and len(classes)==74
        tested={min((d,s),((-d)%83,(-s)%83))for d,s in [(33,8),(30,11)]}
        assert tested<=classes and len(tested)==2
        cases[name]=dict(prior_relaxation_open_pairs=len(rows),maximum_window_counts=dict(sorted(Counter(r['k']for r in rows).items())),
            k41_pairs=148,k41_reflection_classes=74,predeclared_actual_classes_tested=2,
            k41_classes_not_in_four_case_matrix=len(classes-tested))
    report=dict(status='PASS',scope_inventory_only=True,no_new_parameter_search=True,
        caveat='N500 necessary-screen survivors are not physical keys; this count is only Kmax41, not all alphabets/offsets or a probability.',
        cases=cases,hashes={str(p.relative_to(ROOT)):sha(p)for p in [source,HERE/'scope_census.py']})
    (HERE/'scope_census.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Prior Kmax41 screen: 74 reflection classes/framing; four-case matrix tests2, leaves72 classes/framing untested.')

if __name__=='__main__':main()
