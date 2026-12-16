from concurrent.futures import ThreadPoolExecutor,as_completed
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import sys
import threading
import time
import checker
import numba
import numpy as np
import llvmlite
import python_rup
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREVIOUS=ROOT/'experiments/triple_action_cnf'
sys.path.insert(0,str(PREVIOUS))
spec=importlib.util.spec_from_file_location('independent_cnf_regenerator',PREVIOUS/'proof_audit.py')
cnf=importlib.util.module_from_spec(spec); spec.loader.exec_module(cnf)


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def calibrate():
    rng=random.Random(728); records=[]
    for j in range(256):
        n=j%6+1; clauses=[]
        for _ in range(rng.randint(1,35)):
            variables=rng.sample(range(1,n+1),rng.randint(1,min(n,3)))
            clauses.append([v if rng.randrange(2) else -v for v in variables])
        truth=any(all(any(bool(bits>>(abs(l)-1)&1)==(l>0) for l in clause) for clause in clauses) for bits in range(1<<n))
        with Solver(name='g4',bootstrap_with=clauses,with_proof=True) as s:
            got=s.solve(); assert got==truth; proof=s.get_proof() if not got else ['0']
        compiled=checker.verify(n,clauses,proof)
        if truth:
            assert compiled['status']=='INVALID_OR_INCOMPLETE_PROOF'
            try: python_rup.verify(n,clauses,proof)
            except AssertionError: pass
            else: raise AssertionError('Python checker accepted false empty clause')
        else:
            assert python_rup.verify(n,clauses,proof)['status']==compiled['status']=='CHECKED_RUP_UNSAT'
        records.append({'variables':n,'clauses':clauses,'satisfiable':truth,'proof':proof,'compiled':compiled})
    # Non-unit UNSAT fixture with a meaningful learned clause, and a bad first line.
    clauses=[[1,2],[-1,2],[1,-2],[-1,-2]]
    assert checker.verify(2,clauses,['2 0','0'])['status']=='CHECKED_RUP_UNSAT'
    assert checker.verify(3,clauses,['3 0','0'])['status']=='INVALID_OR_INCOMPLETE_PROOF'
    assert checker.verify(1,[[1],[-1]],[])['status']=='CHECKED_RUP_UNSAT'
    return records


def check_case(task):
    maps,r=task; started=time.monotonic(); prefix=f"actual_{r['index']:03}"; flag=np.zeros(1,np.int8)
    timer=threading.Timer(300,lambda:flag.__setitem__(0,1)); timer.daemon=True; timer.start()
    try:
        raw=gzip.open(PREVIOUS/f'{prefix}.cnf.gz','rb').read(); assert hashlib.sha256(raw).hexdigest()==r['cnf_sha256']
        top,clauses=cnf.parse(raw); count,expected,_=cnf.regenerate(9,maps,r['last']); assert top==count and clauses==expected
        proofpath=PREVIOUS/f'{prefix}.drup.gz'; assert sha(proofpath)==r['proof_sha256']
        proof=gzip.open(proofpath,'rt',encoding='ascii').read().splitlines(); assert len(proof)==r['proof_lines']
        verdict=checker.verify(top,clauses,proof,flag) if len(proof)<=500000 else {'status':'UNKNOWN_PROOF_BUDGET'}
        out={'index':r['index'],'cnf_sha256':r['cnf_sha256'],'proof_sha256':r['proof_sha256'],
             'verification':verdict,'seconds':time.monotonic()-started,'budget_seconds':300,'max_lines':500000}
        oldpath=PREVIOUS/f'{prefix}.checked.json'
        if oldpath.exists():
            old=json.loads(oldpath.read_text()); out['previous_verdict']=old['verification']['status']
            if old['verification']['status']=='CHECKED_RUP_UNSAT': assert verdict['status']=='CHECKED_RUP_UNSAT'
        (HERE/f'{prefix}.checked.json').write_text(json.dumps(out,indent=2)+'\n'); return out
    finally: timer.cancel()


def main():
    started=time.monotonic(); small=calibrate(); (HERE/'calibration.json').write_text(json.dumps(small,indent=2)+'\n')
    prior=json.loads((PREVIOUS/'result.json').read_text()); assert prior['complete']
    phase=prior['phases'][0]; assert phase['status']=='ALL_CASES_UNSAT' and len(phase['terminal'])==9
    paths=[PREVIOUS/'result.json',PREVIOUS/'proof_audit.py',HERE/'PLAN.md',HERE/'checker.py',HERE/'run.py',HERE/'python_rup.py',HERE/'calibration.json']
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}
    maps=[{int(k):v for k,v in m.items()} for m in phase['maps']]; results=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs=[pool.submit(check_case,(maps,phase['terminal'][str(i)])) for i in range(9)]
        for job in as_completed(jobs):
            out=job.result(); results.append(out); print('proof',out['index'],out['verification']['status'],'seconds',round(out['seconds'],3),flush=True)
    assert all(sha(ROOT/path)==digest for path,digest in hashes.items())
    cache={str(p.relative_to(HERE)).replace('\\','/'):sha(p) for p in (HERE/'__pycache__').glob('*.nbc')}
    out={'status':'ALL_NINE_CHECKED' if all(r['verification']['status']=='CHECKED_RUP_UNSAT' for r in results) else 'INCOMPLETE_CERTIFICATION',
         'cases':sorted(results,key=lambda r:r['index']),'hashes':hashes,'seconds':time.monotonic()-started,
         'numba':numba.__version__,'numpy':np.__version__,'llvmlite':llvmlite.__version__,'jit_cache_hashes':cache,'workers':4,
         'calibration_satisfiable':sum(c['satisfiable'] for c in small),'calibration_unsatisfiable':sum(not c['satisfiable'] for c in small)}
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n'); print(out['status'],'seconds',out['seconds'],flush=True)


if __name__=='__main__': main()
