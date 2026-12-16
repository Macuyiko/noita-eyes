import os
os.environ["EYES_CLASS_MODE"]="free"
import joint_pattern_reclass as j
from pysat.solvers import Solver
from pathlib import Path
import hashlib,json
m=j.m
h=[m.pool.id() for _ in range(83)]
cnf=list(m.cnf)
for i in range(83):
    landing=((2 if i==0 else 0 if i==2 else i)-1)%83
    cnf.extend(([-h[i],j.membership[i],-h[(i-1)%83]],[-h[i],-j.membership[i],-h[landing]]))
def test(label,cells):
    clauses=cnf+[[h[p],-j.tr[n][t-1][p]] for n,t in cells for p in range(83)]
    with Solver(name="cadical195",bootstrap_with=clauses) as solver:
        solver.conf_budget(100000)
        ok=solver.solve_limited()
        result=dict(case=label,cells=cells,status=ok)
        if ok:
            model=set(solver.get_model())
            deck=[-1]*83
            for (x,i),v in m.root.items():
                if v in model:deck[i]=x
            left=iter(sorted(set(range(83))-set(deck)))
            deck=[next(left) if x==-1 else x for x in deck]
            m.special={i for i,v in enumerate(j.membership) if v in model}
            out=m.decode(deck)
            heads={out[n][t-1] for n,t in cells}
            assert all(((2 if i==0 else 0 if i==2 else i)-1)%83 not in heads if i in m.special else (i-1)%83 not in heads for i in heads)
            assert all(m.encrypt(deck,v)==m.rows[n][1:] for n,v in out.items())
            result.update(deck=deck,special=sorted(m.special),heads=sorted(heads))
        print(label,ok,flush=True)
        return result
if __name__=="__main__":
    result=[test("burst",[(n,t) for n in j.tr for t in range(25,29)]),test("all",[(n,t) for n,r in j.tr.items() for t in range(1,len(r)+1)])]
    (m.here/"joint_guarded_fit.json").write_text(json.dumps(dict(results=result,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (m.src,m.key,Path(__file__),Path(j.__file__),Path(m.__file__))}),separators=(",",":")))
