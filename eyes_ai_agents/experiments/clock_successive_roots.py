"""Cycle-length constraints on successive starting decks in arbitrary panel order."""
from itertools import combinations, permutations
from hashlib import sha256
from pathlib import Path
import json
import numpy as np

source = Path(__file__).parent.parent/"data/corpus.json"
source_rows = json.loads(source.read_bytes())["full"]
names = list(source_rows)
groups = [(("E1","W1","E2"),24),(("E4","W4","E5"),20)]


def facts(rows):
    conflicts = {}
    ties = {}
    for a,b in combinations(names,2):
        for i in range(1,len(rows[a])):
            for j in (i-1,i+1):
                if 1<=j<len(rows[b]) and rows[a][i]==rows[b][j]:
                    conflicts.setdefault(rows[a][i],{}).setdefault((a,b),(i,j))
    for group,end in groups:
        for a,b in combinations(group,2):
            for i in range(1,end+1):
                if rows[a][i]==rows[b][i]:
                    ties.setdefault(rows[a][i],{}).setdefault((a,b),i)
    return ties,conflicts


def check(rows,orders):
    ties,conflicts = facts(rows)
    remaining = np.ones(len(orders),dtype=bool)
    trace = []
    for c in sorted(ties,key=lambda x:(-len(ties[x]),x)):
        allowed = np.zeros(len(orders),dtype=bool)
        for length in range(1,int(orders.max()-orders.min())+1):
            viable = np.ones(len(orders),dtype=bool)
            for a,b in ties[c]:
                viable &= orders[:,names.index(a)]%length==orders[:,names.index(b)]%length
            for a,b in conflicts.get(c,{}):
                viable &= orders[:,names.index(a)]%length!=orders[:,names.index(b)]%length
            allowed |= viable
        after = remaining & allowed
        if after.sum()<remaining.sum():
            trace.append(dict(eye=c,remaining=int(after.sum()),ties=[[a,b,t] for (a,b),t in ties[c].items()],collisions=[[a,b,*v] for (a,b),v in conflicts.get(c,{}).items()]))
        remaining = after
        if not remaining.any():
            break
    return remaining,trace


if __name__=="__main__":
    rng=np.random.default_rng(1990)
    # Common physical setup shuffle, disjoint 3-cycles plus fixed points;
    # panels in each opening group have the same exponent mod 3.
    exps=[0,3,6,2,5,8,1,4,7]
    perm=np.arange(83)
    for i in range(0,81,3):
        perm[i:i+3]=[i+1,i+2,i]
    decks={}
    for n,e in zip(names,exps):
        d=np.arange(83)
        for _ in range(e):
            d=d[perm]
        decks[n]=d
    data={n:[0] for n in names}
    last=[]
    for t in range(1,max(map(len,source_rows.values()))):
        palette=rng.choice(sorted(set(range(83))-set(last)),26,replace=False)
        shared=rng.choice(palette,size=2)
        for n,r in source_rows.items():
            if t>=len(r):
                continue
            h=rng.choice(palette)
            for j,(g,end) in enumerate(groups):
                if n in g and t<=end:
                    h=shared[j]
            data[n].append(int(decks[n][h]))
        last=palette
    assert check(data,np.array([exps]))[0][0]
    orders=np.array(list(permutations(range(9))),dtype=np.int8)
    mask,trace=check(source_rows,orders)
    print([(r["eye"],r["remaining"]) for r in trace],int(mask.sum()))
    out=dict(orders=len(orders),survivors=int(mask.sum()),example=orders[mask][:1].tolist(),trace=trace,plant_order=exps,plant_hash=sha256(json.dumps(data).encode()).hexdigest(),coordinates="Full nine raw bodies [1,end), previously exposed. Both copied opening groups. Only same-eye opening equalities and adjacent reads tested. No cycle packing or full key inferred.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    # Eye 5 ties both triples but has a collision between them. Thus the
    # gcds of their two internal difference sets share a factor >1, and
    # the two triples are distinct residues modulo that common gcd.
    from math import gcd
    from itertools import product
    ties,conflicts=facts(source_rows)
    constraints = [([(names.index(a),names.index(b)) for a,b in links],
                    [(names.index(a),names.index(b)) for a,b in conflicts.get(c,{})])
                   for c,links in ties.items()]
    def valid(exps):
        for same,different in constraints:
            g=0
            for a,b in same:
                g=gcd(g,exps[a]-exps[b])
            if any((exps[a]-exps[b])%g==0 for a,b in different):
                return False
        return True
    skips=[]
    for maximum in range(9,31):
        values=set(range(maximum+1))
        triples=[(t,gcd(t[1]-t[0],t[2]-t[0])) for t in combinations(sorted(values),3)]
        hits=[]
        for (u,m),(v,n) in product(triples,repeat=2):
            g=gcd(m,n)
            if (u[0]-v[0])%g==0:
                continue
            # Eye 42 is tied in the first triple; E4/E5 must differ for 42.
            if n%m==0:
                continue
            rest=values-set(u)-set(v)
            for x,y,z in permutations(rest,3):
                if min(*u,*v,x,y,z)!=0 or max(*u,*v,x,y,z)!=maximum:
                    continue
                # W2 and W3 both conflict with the first triple on eye 49,
                # E3 conflicts on eye 29. Both eyes tied in both triples.
                if any((w-u[0])%g==0 for w in (x,y,z)):
                    continue
                for aa,bb in product(permutations(u),permutations(v)):
                    exps=[*aa,x,y,z,*bb]
                    if valid(exps):
                        hits=[exps]
                        break
                if hits:break
            if hits:break
        skips.append(dict(maximum=maximum,example=hits))
        print(skips[-1],flush=True)
        if hits:
            assert check(source_rows,np.array(hits))[0][0]
            break
    out["skipped_counts"]=skips
    Path(__file__).with_suffix(".json").write_text(json.dumps(out,indent=2))
