"""Record the failed mechanical gate; does not run/restart any solver."""
import itertools,json,random
from pathlib import Path
import preflight,worker
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def main():
    corpus=json.loads((ROOT/'data/corpus.json').read_text());assert sum(map(len,corpus['full'].values()))==1036
    rng=random.Random(333000);oracles=[]
    for index in range(32):
        key=[rng.randrange(1,6) for _ in range(2)];support=sorted(rng.sample(range(5),rng.randrange(1,6)))
        plain=[[rng.choice(support) for _ in range(6)] for _ in range(2)]
        raw=[preflight.transform(row,key,5,False) for row in plain]
        if index%2:raw[0][-1]=rng.randrange(5)
        expected=[list(k) for k in itertools.product(range(1,6),repeat=2) if all(all(c in support for c in preflight.transform(row,k,5,True)) for row in raw)]
        oracles.append({'raw':raw,'support':support,'compatible_keys':expected})
    deps=[ROOT/'data/corpus.json',ROOT/'experiments/transpose_circle/source/hutton.js']+[HERE/name for name in [
        'PLAN.md','ENCODING_REPAIR.md','worker.py','worker.lambda_initial.py','worker.finite_initial.py',
        'preflight.py','preflight.fixed_initial.py','run.py','check.py','check.recovery_planned.py','finalize.py',
        'fixed_initial_failure.json','fixed_finite_failure.json','fixed_dual.job.json','fixed_dual.freeze.json','fixed_dual.freeze.smt2']]
    report={'stage':'mechanical_gate','status':'FAILED_RUNTIME_GATE','unknown_key_jobs':0,'actual_jobs':0,'control_jobs':0,
        'source':'Only n5 and fixed-key n83 mechanics executed; planned prose plants never generated.',
        'hashes':{str(p.relative_to(ROOT)):worker.digest(p.read_bytes()) for p in deps},
        'tiny_oracles':oracles,'tiny_scope':'Reconstructed exhaustive physical oracles; per-query native logs of earlier preflights not retained. All three preflight runs reached the final fixed83 assertion, after all32 native-enumeration assertions passed.',
        'fixed_plaintext':[[0,78,35,1,2,3,78,26,13,22,9,0,35,78]],
        'diagnostic_scope':'Each identity-array representation fails the 5000ms supplied-key runtime gate. Final dual diagnostic is a post-failure repeat solely to retain native status/statistics/formula, not a new recovery attempt or enlarged budget.'}
    (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
