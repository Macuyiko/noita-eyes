import itertools
import json
from pathlib import Path
from multiprocessing import Pool
from unittest.mock import patch
import sys
from pysat.card import CardEnc
from pysat.formula import CNF
from pysat.solvers import Solver
here=Path(__file__).resolve().parent
def read(n):return json.loads((here/n).read_bytes())
def passing(n):return {s for s,ok,_ in read(f"joint_pattern_{n}.json")["records"] if ok}
original=CardEnc.atmost
def test(arg):
    keep,word=arg
    def bound(*args,**kwargs):
        return original(*args,**kwargs) if kwargs["bound"]==keep else CNF()
    import importlib.util
    spec=importlib.util.spec_from_file_location("partial_stutter",here/"joint_key_free_reserve.py")
    m=importlib.util.module_from_spec(spec)
    with patch.object(CardEnc,"atmost",side_effect=bound):
        spec.loader.exec_module(m)
    with Solver(name="cadical195",bootstrap_with=m.cnf) as solver:
        solver.set_phases([z if m.initial[i]==x else -z for (x,i),z in m.root.items()])
        ok=solver.solve(assumptions=[h if b=="1" else -h for h,b in zip(m.different[21:28],word)])
        deck=None
        if ok:
            model=set(solver.get_model())
            deck=[-1]*83
            for (x,i),v in m.root.items():
                if v in model:deck[i]=x
            other=iter(sorted(set(range(83))-set(deck)))
            deck=[next(other) if x==-1 else x for x in deck]
            out=m.decode(deck)
            assert all(m.encrypt(deck,hh)==m.rows[n][1:] for n,hh in out.items())
            assert word=="".join(str(int(a!=b)) for a,b in zip(out["E4"][21:28],out["E5"][21:28]))
            value=sum(a!=b for a,b in zip(out["E1"][:49],out["W1"][:49])) if keep==4 else sum(out[n][i]!=out[o][i] for n,o in itertools.combinations(m.training_lengths,2) for i in range(24,28))
            assert value<=keep
        return keep,word,ok,deck
if __name__=="__main__":
    assert "--shape" in sys.argv
    a=passing("untrained");b=passing("shape")
    last=read("joint_pattern_last.json")
    if last["outcome"]:b.add(last["pattern"])
    assert b<=a
    shortest=[]
    for k in range(1,8):
        for ix in itertools.combinations(range(7),k):
            def project(words):return {tuple(w[i] for i in ix) for w in words}
            shortest.extend(list(zip([22+i for i in ix],pat)) for pat in sorted(project(a)-project(b)))
        if shortest:break
    with Pool(8) as pool:
        result=pool.map(test,itertools.product((4,8),sorted(a-b)))
    print([(k,w,ok) for k,w,ok,_ in result])
    import hashlib
    files=[Path(__file__),*(here/n for n in ("joint_key_free_reserve.py","joint_pattern_last.json","joint_pattern_untrained.json","joint_pattern_shape.json"))]
    (here/"joint_pattern_attribution.json").write_text(json.dumps(dict(results=result,minimal_size=len(shortest[0]),shortest=shortest,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),separators=(",",":")))
