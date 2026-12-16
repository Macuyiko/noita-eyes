from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'r3_schedule_learning'))
from learn import Schedule,verify,load_corpus
from pysat.solvers import Solver

def main():
    rows=[r[1:] for r in load_corpus().values()]
    cfg={tuple(map(int,l.split()[:3])):tuple(map(int,l.split()[3:])) for l in (HERE.parent/'r3_local_schedule/eyes.jobs').read_text().splitlines()}
    for p in HERE.glob('eyes*.json'):
        a=json.loads(p.read_text())
        if a['status']!='physical_key':continue
        case=tuple(a[k] for k in ('family','stride','width'));_,stride,k=case
        G=cfg[case]
        key=a['deck']
        # Use the verified prefix as a search phase preference. The later
        # search can change every bit, including these early decisions.
        words=verify(key,[r[:28] for r in rows],k,stride,G)
        E=Schedule([r[:40] for r in rows],k,stride,G)
        phases={t if h==0 else -t for path,w in zip(E.paths,words) for t,h in zip(path,w)}
        clauses=set(E.local())
        with Solver(name='cadical195',bootstrap_with=clauses) as solve:
            solve.set_phases(sorted(phases))
            for n in range(3500):
                solve.conf_budget(5000)
                state=solve.solve_limited()
                if state is not True:
                    end='unsat' if state is False else 'conflict_cap';break
                candidate={x for x in solve.get_model() if x>0}
                deck,cuts=E.clauses(candidate,True)
                if deck is not None:
                    end='physical_key';assert verify(deck,E.rows,k,stride,G) is not None;break
                new=set(cuts)-clauses
                assert new
                clauses.update(new);solve.append_formula(new)
            else:end='schedule_cap'
        (HERE/(p.stem.replace('eyes','extend')+'.json')).write_text(json.dumps(dict(case=case,status=end,iterations=n+1,deck=deck if end=='physical_key' else None),indent=2))
        print(case,end,n+1,flush=True)
if __name__=='__main__':main()
