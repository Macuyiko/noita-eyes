from hashlib import sha256
import json
from pathlib import Path
import subprocess
from threading import Timer
from time import monotonic

from pysat.formula import IDPool
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
TRIM=HERE.parent/'ordered_unsat_proof'/'drat-trim.exe'
N=6


def digest(b):
    return sha256(b).hexdigest()


def create(rows,private):
    ids=IDPool()
    cnf=[]
    E=lambda c,s,d:ids.id(('edge',c,s,d))
    D=lambda c,s:ids.id(('departure',c,s))
    R=lambda c,s:ids.id(('arrival',c,s))
    W=lambda a,b,t:ids.id(('join',a,b,t))
    P=lambda j:ids.id(('parity',j))
    for c in range(83):
        for s in range(N):
            allowed,left,right=D(c,s),E(c,s,-1),E(c,s,1)
            cnf.extend(([-left,-right],[-left,allowed],[-right,allowed],[-allowed,left,right]))
            cnf.extend(([-left,-D(c,(s-1)%N)],[-right,-D(c,(s+1)%N)]))
            arriving=R(c,s)
            from_left,from_right=E(c,(s-1)%N,1),E(c,(s+1)%N,-1)
            cnf.extend(([-from_left,arriving],[-from_right,arriving],[-arriving,from_left,from_right]))
    grouped=set()
    for row_index,row in enumerate(rows):
        for i,(a,b) in enumerate(zip(row,row[1:])):
            grouped.add((row_index if private else 0,i%2,a,b))
    alts=set()
    for panel,p,a,b in sorted(grouped):
        for parity in range(2) if private else (0,):
            choices=[]
            for s in range(1-(p^parity),N,2):
                edge=W(a,b,s)
                choices.append(edge)
                alts.add((a,b,s))
            if private:
                choices.append(P(panel) if parity==0 else -P(panel))
            cnf.append(choices)
    for a,b,s in sorted(alts):
        co=W(a,b,s)
        cnf.extend(([-co,R(a,s)],[-co,D(b,s)]))
    if private:
        cnf.append([-P(0)])
    return ids,cnf,len(grouped)


def try_proof(rows,case,private,control=False):
    ids,clauses,pairs=create(rows,private)
    start=monotonic()
    if not control:
        cnf=HERE/f'{case}.cnf'
        proof=HERE/f'{case}.drup'
        cnf.write_text(f'p cnf {ids.top} {len(clauses)}\n'+
                       ''.join(' '.join(map(str,c))+' 0\n' for c in clauses),
                       encoding='ascii')
        command=['docker','run','--rm','--cpus=1','--mount',
                 f'type=bind,source={HERE},target=/w','-w','/w',
                 '--entrypoint','/opt/kissat-proof/build/kissat','eyes-kissat-proof-n859:latest',
                 '--time=65','--no-binary','-f',cnf.name,proof.name]
        tool=subprocess.run(command,capture_output=True,text=True,timeout=83)
        assert tool.returncode in (0,10,20),tool.stdout+tool.stderr
        status={0:None,10:True,20:False}[tool.returncode]
        result=dict(case=case,private=private,status=status,pairs=pairs,clauses=len(clauses),
                    variables=ids.top,cnf_sha256=digest(cnf.read_bytes()),seconds=monotonic()-start,
                    solver_exit=tool.returncode)
        if status is False:
            proc=subprocess.run([str(TRIM),str(cnf),str(proof)],capture_output=True,text=True,timeout=100)
            assert proc.returncode==0 and 's VERIFIED' in proc.stdout,proc.stdout+proc.stderr
            result['proof_sha256']=digest(proof.read_bytes())
            result['proof_lines']=proof.read_bytes().count(b'\n')
            result['verify_log']=proc.stdout
        elif status is True:
            witness={int(x) for line in tool.stdout.splitlines() if line.startswith('v ')
                     for x in line.split()[1:] if int(x)>0}
            assert all(any((v>0)==(abs(v) in witness) for v in row) for row in clauses)
            result['model']=sorted(witness)
        print(case,{k:v for k,v in result.items() if k not in ('model','verify_log')},flush=True)
        return result
    with Solver(name='g4',bootstrap_with=clauses,with_proof=True) as solver:
        timer=Timer(65,solver.interrupt)
        timer.start()
        try:
            status=solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        trace=solver.get_proof() if status is False else []
        found=solver.get_model() if status is True else []
        stats=solver.accum_stats()
    result=dict(case=case,private=private,status=status,pairs=pairs,clauses=len(clauses),
                variables=ids.top,lines=len(trace),stats=stats,seconds=monotonic()-start)
    if status is True:
        witness=set(x for x in found if x>0)
        assert all(any((v>0)==(abs(v) in witness) for v in row) for row in clauses)
        result['model']=sorted(witness)
    print(case,{k:v for k,v in result.items() if k not in ('model','verify_log')},flush=True)
    return result


def main():
    corpus=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    raw=json.loads(corpus)['full']
    assert sum(map(len,raw.values()))==1036
    previous=(HERE/'cap_free.json').read_bytes()
    receipt=json.loads(previous)
    assert receipt['corpus_sha256']==digest(corpus)
    assert [r['status'] for r in receipt['trials'] if r['scope']=='pairs']==['INFEASIBLE']*2
    original=json.loads((HERE/'result.json').read_bytes())
    plant=try_proof(original['plant']['rows'],'plant',False,True)
    assert plant['status'] is True
    rows=[row[1:] for row in raw.values()]
    observations=[try_proof(rows,'common',False),try_proof(rows,'private',True)]
    record=dict(corpus_sha256=digest(corpus),prior_sha256=digest(previous),
                 driver_sha256=digest(Path(__file__).read_bytes()),
                 proof_checker_sha256=digest(TRIM.read_bytes()),
                 incomplete_glucose_proof_sha256=digest((HERE/'common_glucose_incomplete.drup').read_bytes()),
                 control=plant,trials=observations)
    (HERE/'proof.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
