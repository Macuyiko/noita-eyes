import os
from unittest.mock import patch
from pysat.card import CardEnc
from pysat.solvers import Solver
from pathlib import Path
import hashlib,json
limits={4:int(os.environ["EYES_PAIR_BOUND"]),8:int(os.environ["EYES_TRIO_BOUND"])}
original=CardEnc.atmost
def relaxed(*args,**kwargs):
    kwargs["bound"]=limits[kwargs["bound"]]
    return original(*args,**kwargs)
with patch.object(CardEnc,"atmost",side_effect=relaxed):
    import joint_guarded_arc as arc
cnf,root=arc.build()
with Solver(name="cadical195",bootstrap_with=cnf) as solver:
    solver.conf_budget(300000)
    ok=solver.solve_limited();result=dict(status=ok,limits=limits)
    if ok:
        model=set(solver.get_model());deck=[-1]*83
        for (x,i),p in root.items():
            if p in model:deck[i]=x
        assert sorted(deck)==list(range(83))
        heads={i for i,v in enumerate(arc.fit.h) if v in model}
        arc.m.special={i for i,v in enumerate(arc.fit.j.membership) if v in model}
        out=arc.m.decode(deck)
        scores=[sum(x!=y for x,y in zip(out["E1"][:49],out["W1"][:49])),sum(out[n][t]!=out[m][t] for n,m in arc.combinations(arc.m.training_lengths,2) for t in range(24,28))]
        assert all(v<=b for v,b in zip(scores,limits.values()))
        assert all(s in heads for n,k in arc.m.training_lengths.items() for s in out[n][:k])
        for n,r in arc.m.rows.items():
            for t,x in enumerate(r[1:]):
                i=deck.index(x)
                if t<=min(i,(i-2)%83):assert out[n][t] in heads
        assert all(((2-i if i in arc.m.special and i in (0,2) else i)-1)%83 not in heads for i in heads)
        result.update(deck=deck,special=sorted(arc.m.special),heads=sorted(heads),scores=scores)
    print(limits,ok,result.get("scores"),flush=True)
(arc.m.here/f"joint_guarded_relax_{limits[4]}_{limits[8]}.json").write_text(json.dumps(dict(result=result,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),Path(arc.__file__),arc.m.src,arc.m.key)})))
