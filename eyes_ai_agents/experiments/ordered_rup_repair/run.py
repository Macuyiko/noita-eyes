import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import threading
import time
import sys
from pysat.solvers import Solver
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
OLD=ROOT/'experiments/ordered_unsat_proof';CHECKER=ROOT/'experiments/triple_action_rup/checker.py'


def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
A=module('frozen_semantic_auditor',OLD/'audit.py')
sys.path.insert(0,str(CHECKER.parent));import checker as C
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name,obj):(HERE/name).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')


def verify(n,clauses,proof):
    flag=np.zeros(1,np.int8);timer=threading.Timer(300,lambda:flag.__setitem__(0,1));timer.daemon=True;timer.start();start=time.monotonic()
    try:out=C.verify(n,clauses,proof,flag)
    finally:timer.cancel()
    out['seconds']=time.monotonic()-start;return out


def solve(name,limit,proof_mode):
    start=time.monotonic();meta,maps,left,right,actions,kinds,clauses=A.clause_audit(name)
    header=(OLD/(name+'.cnf')).read_text().splitlines()[0].split();top=int(header[2]);assert len(clauses)==int(header[3])
    receipt=dict(name=name,variables=top,clauses=len(clauses),cnf_sha256=sha(OLD/(name+'.cnf')),meta_sha256=sha(OLD/(name+'.meta.json')),
                 limit=limit,solver='g4',proof_mode=proof_mode,complete=False)
    boot=time.monotonic()
    with Solver(name='g4',bootstrap_with=clauses,with_proof=proof_mode) as solver:
        receipt['bootstrap_seconds']=time.monotonic()-boot
        timer=threading.Timer(limit,solver.interrupt);timer.daemon=True;timer.start();native=time.monotonic()
        try:answer=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        receipt.update(status='SAT' if answer is True else 'UNSAT' if answer is False else 'UNKNOWN',native_seconds=time.monotonic()-native,stats=solver.accum_stats())
        if answer:
            model=solver.get_model();truth={v for v in model if v>0};assert A.satisfies(clauses,truth)
            chart={x:[next(i for i,v in enumerate(left[x]) if v in truth),next(i for i,v in enumerate(right[x]) if v in truth)] for x in left}
            permutations=[[next(i for i,v in enumerate(row) if v in truth) for row in action] for action in actions]
            chosen=next(i for i,v in enumerate(kinds) if v in truth);permutations.append(meta['stutters'][chosen]);A.replay(maps,chart,permutations)
            save(name+'.model.json',dict(values=model,chart=chart,actions=permutations));receipt['model_sha256']=sha(HERE/(name+'.model.json'))
        elif answer is False and proof_mode:
            proof=solver.get_proof();receipt['proof_lines']=len(proof)
            with gzip.open(HERE/(name+'.drup.gz'),'wt',encoding='ascii') as f:f.write('\n'.join(proof)+'\n')
            receipt['proof_sha256']=sha(HERE/(name+'.drup.gz'));save(name+'.native.json',receipt)
    # Evidence is saved before independent checking; abnormal native shutdown
    # is not silently converted into successful calibration.
    if receipt['status']=='UNSAT' and proof_mode:
        receipt['verification']=verify(top,clauses,proof) if len(proof)<=2000000 else dict(status='UNKNOWN_PROOF_LINE_BUDGET')
    receipt.update(complete=True,seconds=time.monotonic()-start);save(name+'.json',receipt)
    print(name,receipt['status'],round(receipt['native_seconds'],3),receipt.get('verification',{}).get('status',''),flush=True);return receipt


def main():
    assert not (HERE/'result.json').exists(),'frozen result exists'
    paths=[ROOT/'data/corpus.json',OLD/'audit.py',OLD/'run.py',OLD/'result.json',CHECKER,HERE/'PLAN.md',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):sha(p) for p in paths};calibration=[]
    assert verify(1,[[1]],['0'])['status']=='INVALID_OR_INCOMPLETE_PROOF'
    for i in range(8):
        name=f'tiny_{i}';r=solve(name,15,i>=4)
        assert r['status']==('SAT' if i<4 else 'UNSAT')
        if i>=4:assert r['verification']['status']=='CHECKED_RUP_UNSAT'
        calibration.append(r)
    for i in range(2):
        r=solve(f'source_{i}',15,False);assert r['status']=='SAT';calibration.append(r)
    # Regenerate the frozen actual clauses before the prospective proof run.
    A.clause_audit('actual')
    save('preflight.json',dict(hashes=hashes,calibration=calibration,status='PASS'))
    actual=solve('actual',180,True)
    out=dict(hashes=hashes,calibration=calibration,actual=actual,complete=True,
             certified=actual.get('verification',{}).get('status')=='CHECKED_RUP_UNSAT')
    save('result.json',out)


if __name__=='__main__':main()
