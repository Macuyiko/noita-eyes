"""Free one trigger membership exchange while keeping the two N1379 score bounds."""
from multiprocessing import Pool
from math import comb
from itertools import combinations
import joint_key_free_reserve as m
from pysat.card import CardEnc
from pysat.solvers import Solver
from pathlib import Path
import hashlib,json,os
mode=os.environ.get("EYES_CLASS_MODE","exchange")
budget=int(os.environ.get("EYES_CLASS_BUDGET","30000"))
assert m.args.shape and not m.pinned
original=set(m.special)
# Reuse the root permutation clauses and the gate constructors, without either
# of the archived circuit's fitted score constraints.
root_count=1+len(m.seen)*(1+comb(83,2))+83*comb(len(m.seen),2)
clauses=m.cnf[:root_count]
assert max(abs(i) for c in clauses for i in c)==max(m.root.values())
m.cnf=clauses;m.cache.clear()
membership=[m.pool.id() for _ in range(83)]
def exactly_one(xs):
    m.cnf.append(xs)
    m.cnf.extend([-u,-v] for u,v in combinations(xs,2))
if mode=="exchange":
    exactly_one([-membership[h] for h in sorted(original)])
    exactly_one([membership[h] for h in range(83) if h not in original])
def symbolic(n,length):
    cols={x:[m.root[x,i] for i in range(83)] for x in m.seen}
    reads=[]
    for c in m.rows[n][1:length+1]:
        v=cols[c].copy();reads.append(v)
        trigger=m.either(-m.either([-slot,-flag]) for slot,flag in zip(v,membership))
        for col in cols.values():
            a,b=col[0],col[2]
            col[0]=m.mux(trigger,b,a);col[2]=m.mux(trigger,a,b)
            col.append(col.pop(0))
    return reads
tr={n:symbolic(n,k) for n,k in m.training_lengths.items()}
for pairs,bound in (([(tr["E1"][i],tr["W1"][i]) for i in range(49)],4),
    ([(tr[n][i],tr[o][i]) for n,o in combinations(tr,2) for i in range(24,28)],8)):
    proxies=[]
    for a,b in pairs:
        v=m.mismatch(a,b);z=m.pool.id();proxies.append(z);m.cnf.extend(([-z,v],[z,-v]))
    if mode!="free_nofit":m.cnf.extend(CardEnc.atmost(proxies,bound=bound,vpool=m.pool).clauses)
A=symbolic("E4",28);B=symbolic("E5",28)
bits=[m.mismatch(A[i],B[i]) for i in range(21,28)]
def test(word):
    with Solver(name="cadical195",bootstrap_with=m.cnf) as solver:
        solver.set_phases([v if m.initial[i]==x else -v for (x,i),v in m.root.items()]+[v if i in original else -v for i,v in enumerate(membership)])
        solver.conf_budget(budget)
        ok=solver.solve_limited(assumptions=[v if b=="1" else -v for v,b in zip(bits,word) if b!="?"])
        if not ok:return dict(word=word,ok=ok,conflicts=solver.accum_stats()["conflicts"])
        pos=set(solver.get_model())
        cl={i for i,v in enumerate(membership) if v in pos}
        assert mode!="exchange" or (len(cl)==6 and len(cl^original)==2)
        deck=[-1]*83
        for (x,i),v in m.root.items():
            if v in pos:deck[i]=x
        rest=iter(sorted(set(range(83))-set(deck)))
        deck=[next(rest) if x==-1 else x for x in deck]
        m.special=cl;text=m.decode(deck)
        assert all(m.encrypt(deck,h)==m.rows[n][1:] for n,h in text.items())
        score=[sum(a!=b for a,b in zip(text["E1"][:49],text["W1"][:49])),
               sum(text[n][i]!=text[o][i] for n,o in combinations(tr,2) for i in range(24,28))]
        assert mode=="free_nofit" or score==[4,8]
        actual="".join(str(int(a!=b)) for a,b in zip(text["E4"][21:28],text["E5"][21:28]))
        assert all(w=="?" or w==v for w,v in zip(word,actual))
        return dict(word=word,ok=True,remove=sorted(original-cl),add=sorted(cl-original),deck=deck,score=score)
if __name__=="__main__":
    prior=m.here/"joint_pattern_attribution.json"
    words=sorted({w for _,w,_,_ in json.loads(prior.read_bytes())["results"]})
    if os.environ.get("EYES_WORDS"):words=os.environ["EYES_WORDS"].split(",")
    with Pool(8) as pool:results=pool.map(test,words)
    print([(r["word"],r["ok"],r.get("remove"),r.get("add")) for r in results],flush=True)
    (m.here/f"joint_pattern_reclass_{mode}_{budget}.json").write_text(json.dumps(dict(results=results,budget=budget,mode=mode,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,m.src,m.key,Path(__file__),Path(m.__file__))}),separators=(",",":")))
