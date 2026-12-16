"""Private affine numeric charts and arbitrary shared guarded clock, body raw1 onward."""
import json
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import numpy as np

here = Path(__file__).parent
source = here.parent / "data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
names = list(rows)
inv = np.array([0]+[pow(i,-1,83) for i in range(1,83)])


def relations(data):
    allow, collisions = {}, {}
    for n,m in combinations(data,2):
        pairs = [(i,j) for i in range(1,len(data[n])) for j in (i-1,i+1) if 1<=j<len(data[m])]
        x = np.array([data[n][i] for i,j in pairs])
        y = np.array([data[m][j] for i,j in pairs])
        for a,b,left,right in [(n,m,x,y),(m,n,y,x)]:
            table = np.ones((83,83),dtype=bool)
            for s in range(1,83):
                table[s,(left-s*right)%83] = False
            allow[a,b] = table
        collisions[n+"/"+m] = next(([i,j,data[n][i]] for i,j in pairs if data[n][i]==data[m][j]),None)
    return allow,collisions


def solve(allow, panels, slopes):
    first,*other = panels
    candidates = np.array([(s,b) for s in slopes for b in range(83)])
    domains = {n:candidates[allow[first,n][tuple(candidates.T)]] for n in other}
    def visit(d,key):
        if not d:
            return key
        n = min(d,key=lambda k:len(d[k]))
        for s,b in d[n]:
            new = {}
            for m,vs in d.items():
                if m==n:
                    continue
                ratio = vs[:,0]*inv[s]%83
                shift = (vs[:,1]-b)*inv[s]%83
                ok = allow[n,m][ratio,shift]
                if not ok.any():
                    break
                new[m] = vs[ok]
            else:
                hit = visit(new,{**key,n:[int(s),int(b)]})
                if hit:
                    return hit
        return None
    return visit(domains,{first:[1,0]})


def check(data,key):
    used = [{(a*data[n][i]+b)%83 for n,(a,b) in key.items() if i<len(data[n])}
            for i in range(1,max(map(len,data.values())))]
    assert all(not x&y for x,y in zip(used,used[1:]))


if __name__=="__main__":
    allow,collisions = relations(rows)
    assert all(collisions.values())
    results = {}
    for label,slopes in [("cut",[1]),("dihedral",[1,82]),("affine",range(1,83))]:
        for k in range(2,10):
            key = solve(allow,names[:k],slopes)
            if key is None:
                break
            check(rows,key)
        results[label] = dict(first_failed_prefix=k if key is None else None,panels=names[:k])
        print(label,results[label],flush=True)
    rng = np.random.default_rng(1989)
    deck = {n:(int(rng.integers(1,83)),int(rng.integers(83))) for n in rows}
    plant = {n:[r[0]] for n,r in rows.items()}
    last = []
    for t in range(1,max(map(len,rows.values()))):
        palette = rng.choice(sorted(set(range(83))-set(last)),26,replace=False)
        for n,r in rows.items():
            if t<len(r):
                s,b = deck[n]
                plant[n].append(int((rng.choice(palette)-b)*inv[s]%83))
        last = palette
    allowed,_ = relations(plant)
    key = solve(allowed,names,range(1,83))
    assert key
    check(plant,key)
    out = dict(results=results,collisions=collisions,plant_key=key,
               plant_hash=sha256(json.dumps(plant).encode()).hexdigest(),
               coordinates="All raw[1,end), zero-based, exposed nine-panel corpus. Prefix here means initial subset of panels in corpus order, each full body. Common arbitrary tick readout, private numeric affine maps, universal guard. No PT assumptions.",
               hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out,indent=2))
