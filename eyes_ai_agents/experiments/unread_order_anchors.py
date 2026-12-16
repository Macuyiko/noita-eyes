"""Seed-independent, partial circular-order restrictions from putative shared inputs."""
from fractions import Fraction
from itertools import permutations,combinations
from math import comb,factorial
from pathlib import Path
import hashlib,json,random
import z3
HERE=Path(__file__).resolve().parent
CORES=[('H5','W1',30,'E2',35,22),('H3','E4',68,'W4',71,33),('H1','E2',39,'E2',74,24)]

def extract(a,i,b,j,n):
    mapping=dict(zip(a[i:i+n],b[j:j+n]))
    assert len(set(mapping.values()))==len(mapping) and all(mapping[x]==y for x,y in zip(a[i:i+n],b[j:j+n]))
    return [(x,y) for x,y in mapping.items() if x not in a[1:i] and y not in b[1:j]]

def rotate(order,start):
    k=order.index(start)
    return order[k:]+order[:k]

def accepts(order,pairs):
    if not pairs:return True
    mapping=dict(pairs)
    first=[mapping[x] for x in order if x in mapping]
    second=[x for x in order if x in mapping.values()]
    return first==rotate(second,first[0])

def probability(pairs):
    m=dict(pairs);n=len(m)
    if n<3:return Fraction(1)
    common=set(m)&set(m.values())
    if len(common)<=1:return Fraction(1,factorial(n-1))
    root=min(common);others=sorted(set(m)-{root});total=0
    for perm in permutations(others):
        a=(root,)+perm;b=rotate(tuple(m[x] for x in a),root)
        ca=[x for x in a if x in common];cb=[x for x in b if x in common]
        if ca!=cb:continue
        ia=[a.index(x) for x in ca]+[n];ib=[b.index(x) for x in cb]+[n]
        ways=1
        for j in range(len(ca)):
            l=ia[j+1]-ia[j]-1;r=ib[j+1]-ib[j]-1
            ways*=comb(l+r,l)
        total+=ways
    return Fraction(total,factorial(2*n-len(common)-1))

def joint_order(groups):
    labels=sorted({v for g in groups for p in g for v in p})
    pos={x:z3.Int(f'p{x}') for x in labels}
    S=z3.Solver();S.set(timeout=15000)
    S.add(z3.Distinct(list(pos.values())))
    def orient(a,b,c):
        x,y,z=pos[a],pos[b],pos[c]
        return z3.Or(z3.And(x<y,y<z),z3.And(y<z,z<x),z3.And(z<x,x<y))
    for g in groups:
        if len(g)<3:continue
        a,b=g[0]
        for (x,y),(u,v) in combinations(g[1:],2):
            S.add(orient(a,x,u)==orient(b,y,v))
    status=S.check()
    if status!=z3.sat:return dict(status=str(status))
    model=S.model();order=sorted(labels,key=lambda x:model[pos[x]].as_long())+sorted(set(range(83))-set(labels))
    assert all(accepts(order,g) for g in groups)
    return dict(status='sat',order=order)

def disjoint_bound(groups):
    # Maximize an exact independent-subset certificate over assignments of
    # every shared label to just one group. Within-group intersections allowed.
    import itertools
    labels=sorted({x for g in groups for pair in g for x in pair})
    owners={x:[i for i,g in enumerate(groups) if any(x in pair for pair in g)] for x in labels}
    shared=[x for x in labels if len(owners[x])>1]
    cache={};best=Fraction(1);witness=None
    for assignment in itertools.product(*(owners[x] for x in shared)):
        own=dict(zip(shared,assignment));p=Fraction(1);sub=[]
        for i,g in enumerate(groups):
            subg=tuple((a,b) for a,b in g if own.get(a,i)==i and own.get(b,i)==i)
            if subg not in cache:cache[subg]=probability(subg)
            p*=cache[subg];sub.append(subg)
        if p<best:best=p;witness=sub
    return dict(upper_bound=str(best),retained=witness)

def joint_probability(groups):
    # H5's entire source side is private and disjoint from its target side:
    # condition on all other ranks; its source order remains uniform.
    from collections import Counter
    first,left,right=groups
    private={x for x,_ in first}
    assert private.isdisjoint({y for _,y in first}|{v for g in (left,right) for p in g for v in p})
    sides=[{v for p in g for v in p} for g in (left,right)]
    common=set.intersection(*sides);root=min(common)
    def profile(g,labels):
        counts=Counter()
        for perm in permutations(sorted(labels-{root})):
            seq=(root,)+perm
            if not accepts(seq,g):continue
            marks=tuple(x for x in seq if x in common)
            cut=[seq.index(x) for x in marks]+[len(seq)]
            gaps=tuple(y-x-1 for x,y in zip(cut,cut[1:]))
            counts[marks,gaps]+=1
        return counts
    A,B=[profile(g,labels) for g,labels in zip((left,right),sides)]
    ways=0
    for (m,ga),na in A.items():
        for (n,gb),nb in B.items():
            if m!=n:continue
            term=na*nb
            for x,y in zip(ga,gb):term*=comb(x+y,x)
            ways+=term
    paired=Fraction(ways,factorial(len(set.union(*sides))-1))
    return dict(H3_H1=str(paired),all_three=str(paired*probability(first)))
def main():
    source=HERE.parent/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    groups=[extract(rows[a],i,rows[b],j,n) for _,a,i,b,j,n in CORES]
    rng=random.Random(1878)
    for _ in range(50):
        u=rng.sample(range(7),rng.randrange(3,7));v=rng.sample(range(7),len(u));g=list(zip(u,v))
        labels=sorted(set(u+v))
        exact=Fraction(sum(accepts([labels[0],*p],g) for p in permutations(labels[1:])),factorial(len(labels)-1))
        assert probability(g)==exact
    keys=[];gate_counts=[]
    for _ in range(48):
        deck=rng.sample(range(83),83);D=rng.randrange(1,83);S=rng.randrange(83)
        key=hashlib.sha256(bytes(deck+[D,S])).hexdigest();keys.append(key)
        shared=rng.choices(range(37),k=30)
        def panel(n):
            d=deck[:];out=[-1]
            for h in rng.choices(range(37),k=n)+shared:
                out.append(d[h]);p=(h+D)%83;d[h],d[p]=d[p],d[h];d=d[-S:]+d[:-S] if S else d
            return out
        g=extract(panel(5),6,panel(8),9,len(shared));gate_counts.append(len(g))
        assert accepts([deck[i*D%83] for i in range(83)],g)
    return dict(cores=CORES,pairs=groups,probabilities=[str(probability(g)) for g in groups],
                joint=joint_order(groups),exact_joint_probability=joint_probability(groups),independent_subset=disjoint_bound(groups),
                affine_orders=[[d for d in range(1,83) if accepts([t*d%83 for t in range(83)],g)] for g in groups],
                oracle='50 small exhaustive counts; 48 physical common-root plants',seed=1878,keys=keys,gate_counts=gate_counts,
                frame='raw1 common reset; raw0 half-open anchor coordinates; fitted candidate order read in D-steps',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))

