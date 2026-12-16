from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import sys,json
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/r3_global_tracks'))
from track import Encoder,load_corpus

def certify(job):
    family,s,k=job
    rows=[r[1:29] for r in load_corpus().values()]
    _,_,_,*G=next(list(map(int,l.split())) for l in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:3]))==job)
    E=Encoder(rows,k,s,G)
    labels=[c for c,n in Counter(sum(rows,[])).most_common()]
    labels+=list(sorted(set(range(83))-set(labels)))
    history=[];used=0
    with Solver(name='cadical195',bootstrap_with=E.clauses,with_proof=True) as solver:
        total=E.clauses[:];E.clauses.clear()
        for count,budget in ((8,3000),(16,6000),(32,12000),(83,20000)):
            for c in labels[used:count]:E.track(c)
            total.extend(E.clauses);solver.append_formula(E.clauses);E.clauses.clear()
            used=count;solver.conf_budget(budget);status=solver.solve_limited()
            history.append(dict(tracks=count,status=status,stats=solver.accum_stats()))
            if status is False:
                proof=solver.get_proof();break
    name='proof_'+'_'.join(map(str,job))
    if status is False:
        (HERE/(name+'.inc.drat')).write_text('\n'.join(proof)+'\n')
        with (HERE/(name+'.cnf')).open('w') as f:
            f.write(f'p cnf {E.vars} {len(total)}\n')
            f.writelines(' '.join(map(str,c))+' 0\n' for c in total)
    (HERE/(name+'.json')).write_text(json.dumps(dict(job=job,labels=labels[:used],vars=E.vars,history=history),indent=2))
    print(job,status,used,flush=True)

def main():
    jobs=[]
    for p in HERE.glob('eyes*.json'):
        d=json.loads(p.read_text())
        if d['status']!='unsat':continue
        job=tuple(d[key] for key in ('family','stride','width'))
        name='proof_'+'_'.join(map(str,job))
        if not (HERE/(name+'.checked')).exists():jobs.append(job)
    if not jobs:return
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(certify,sorted(jobs)))
if __name__=='__main__':main()
