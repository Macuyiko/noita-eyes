import os
from unittest.mock import patch
from pysat.card import CardEnc
from pysat.formula import CNF
from pysat.solvers import Solver
from pathlib import Path
import hashlib,json,sys
keep=int(os.environ["EYES_SINGLE_SCORE"])
atmost=CardEnc.atmost
def selected(*a,**kw):
    return atmost(*a,**kw) if kw["bound"]==keep else CNF()
with patch.object(CardEnc,"atmost",side_effect=selected):
    import joint_guarded_arc as arc
clauses,root=arc.build()
with Solver(name="cadical195",bootstrap_with=clauses) as solver:
    solver.conf_budget(300000)
    ok=solver.solve_limited()
    res=dict(keep=keep,status=ok,stats=solver.accum_stats())
    if ok:
        model=set(solver.get_model());deck=[-1]*83
        for (x,i),p in root.items():
            if p in model:deck[i]=x
        assert sorted(deck)==list(range(83))
        heads={i for i,v in enumerate(arc.fit.h) if v in model}
        arc.m.special={i for i,v in enumerate(arc.fit.j.membership) if v in model}
        out=arc.m.decode(deck)
        assert all(i in heads for n,k in arc.m.training_lengths.items() for i in out[n][:k])
        assert all(((2 if i==0 else 0 if i==2 else i)-1)%83 not in heads if i in arc.m.special else (i-1)%83 not in heads for i in heads)
        res.update(deck=deck,heads=sorted(heads),special=sorted(arc.m.special))
print(keep,ok,res["stats"],flush=True)
(arc.m.here/f"joint_guarded_ablation_{keep}.json").write_text(json.dumps(dict(result=res,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),Path(arc.__file__),arc.m.src,arc.m.key)})))
