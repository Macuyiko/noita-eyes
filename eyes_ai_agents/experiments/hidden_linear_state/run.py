"""Cayley-Hamilton tests for hidden linear state on uninterrupted input ties."""
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from random import Random

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SCALAR=ROOT/"experiments/two_tap_feedback/run.py"
spec=spec_from_file_location("two_tap",SCALAR)
old=module_from_spec(spec)
spec.loader.exec_module(old)
P=83
CASES=(("registered",None,True),("gap11",11,False),("gap12",12,False),
       ("joint11",11,True),("joint12",12,True))


def components(ties):
    parent={a:a for g in ties for a in g}
    def find(x):
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for x,*rest in ties:
        for y in rest:
            parent[find(y)]=find(x)
    by={}
    for x in parent:
        by.setdefault(find(x),[]).append(x)
    return [sorted(x) for x in by.values()]


def triples(rows,ties):
    links={pair for group in components(ties) for pair in combinations(group,2)}
    eq=[]
    coordinates=[]
    for (a,i),(b,j) in sorted(links):
        if all(((a,i-k),(b,j-k)) in links for k in (1,2)):
            eq.append(tuple(v for k in range(3) for v in (rows[a][i-k],rows[b][j-k])))
            coordinates.append((a,i,b,j))
    return np.array(sorted(set(eq)),np.int64),coordinates


def plant(rows,ties,seed):
    rng=Random(seed)
    q=rng.sample(range(P),P)
    inv=np.argsort(q).tolist()
    inputs={}
    for group in sorted(components(ties)):
        u=rng.randrange(37)
        inputs.update((a,u) for a in group)
    a,b=17,29
    data={}
    for name,seq in rows.items():
        x,y=rng.sample(range(P),2)
        out=[]
        for t in range(len(seq)):
            u=inputs.get((name,t),rng.randrange(37))
            out.append(inv[(x+u*u)%P])
            x,y=(y+2*u)%P,(b*x+a*y+u*u*u)%P
        data[name]=out
    return data,q,a,b


def test(rows,ties,truth=None):
    eq,sites=triples(rows,ties)
    ranks,passed,proof=old.scan(eq)
    if truth:
        q,a,b=truth
        assert (a,b) in {(x,y) for x,y,n in passed}
        assert all((q[x]-q[y]-a*(q[u]-q[v])-b*(q[w]-q[z]))%P==0
                   for x,y,u,v,w,z in eq)
    return dict(eq=eq.tolist(),coordinates=sites,ranks=ranks.tolist(),survivors=passed,
                proof=proof.tolist())


def main():
    src=ROOT/"data/corpus.json"
    c=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(c.read_bytes())["maximal"]
    result={}
    for name,gap,reg in CASES:
        ties=old.groups(windows,gap,reg)
        r=test(rows,ties)
        result[name]=r
        print(name,len(r["eq"]),len(r["survivors"]),r["survivors"][:12],flush=True)
        if name.startswith("joint"):
            data,q,a,b=plant(rows,ties,51000+gap)
            r=test(data,ties,(q,a,b))
            r.update(data=data,q=q,taps=[a,b])
            result[name+"_plant"]=r
            print(name+"_plant",len(r["survivors"]),r["survivors"][:5],flush=True)
    paths=(src,c,SCALAR,HERE/"PLAN.md",Path(__file__))
    payload=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
