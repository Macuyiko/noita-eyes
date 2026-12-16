"""Count random shuffle rows embeddable in a frozen completion of the flank maps."""
import itertools,json,math,random
from collections import Counter,defaultdict
from decimal import Decimal,localcontext
from functools import lru_cache
from hashlib import sha256
from pathlib import Path


def path_decomposition(n,arcs):
    paths=[]
    for first in sorted(set(range(n))-set(arcs.values())):
        path=[first]
        while path[-1] in arcs:path.append(arcs[path[-1]])
        paths.append(path)
    assert sum(map(len,paths))==n
    return paths


def count(n,doubles,triples,marked=False):
    # For each possible number of packed triples, retain the maximum
    # number of packed doubles. -1 denotes no such packing.
    empty=(0,)+(-1,)*triples
    distributions=[Counter({empty:1})]
    @lru_cache(None)
    def extend(state,length):
        out=[]
        for t in range(triples+1):
            options=[state[t-i]+(length-3*i)//2 for i in range(min(t,length//3)+1) if state[t-i]>=0]
            out.append(min(doubles,max(options,default=-1)))
        return tuple(out)
    for size in range(1,n+1):
        ways=defaultdict(int)
        for length in range(1,size+1):
            # Choose and order other members of the cycle containing label 0.
            coeff=math.perm(size-1,length-1)
            for summary,previous in distributions[size-length].items():
                ways[extend(summary,length)]+=coeff*previous
        assert sum(ways.values())==math.factorial(size)
        distributions.append(ways)
    if marked:
        accepted=0
        for length in range(1,n+1):
            # One specified slot belongs to a cycle of length L. Reserve
            # just that slot for a fixed point, otherwise reserve it and its predecessor.
            usable=length-min(2,length)
            ways=sum(v for state,v in distributions[n-length].items()
                     if extend(state,usable)[triples]==doubles)
            accepted+=math.perm(n-1,length-1)*ways
        return accepted
    return sum(v for s,v in distributions[n].items() if s[triples]==doubles)


def cycles(perm):
    seen=set();out=[]
    for x in range(len(perm)):
        if x in seen:continue
        row=[]
        while x not in seen:
            row.append(x);seen.add(x);x=perm[x]
        out.append(row)
    return out


def pack(rings,paths):
    # Explicitly assign each named card a position in the proposed row's cycles.
    available=list(map(len,rings));assigned=[[] for _ in rings]
    blocks=sorted(paths,key=len,reverse=True)
    def recurse(i):
        if i==len(blocks) or len(blocks[i])==1:return True
        used=set();amount=len(blocks[i])
        for r,space in enumerate(available):
            if space<amount or space in used:continue
            used.add(space);available[r]-=amount;assigned[r].append(blocks[i])
            if recurse(i+1):return True
            available[r]+=amount;assigned[r].pop()
        return False
    if not recurse(0):return None
    singles=iter(p for p in blocks if len(p)==1)
    f={}
    for ring,placed,space in zip(rings,assigned,available):
        segments=placed+[next(singles) for _ in range(space)]
        f.update(zip(itertools.chain.from_iterable(segments),ring,strict=True))
    return f


def embed(perm,paths):
    f=pack(cycles(perm),paths)
    if f is None:return None
    assert len(set(f.values()))==len(perm)
    assert all(perm[f[x]]==f[y] for path in paths for x,y in zip(path,path[1:]))
    return [f[i] for i in range(len(perm))]


def oracle():
    checks=[]
    for n,d,t in [(4,2,0),(5,1,1),(6,0,2),(7,2,1),(8,1,2)]:
        sizes=[3]*t+[2]*d+[1]*(n-3*t-2*d)
        paths=[];start=0
        for k in sizes:
            paths.append(list(range(start,start+k)));start+=k
        # Independently enumerate which conjugacy types extend the literal
        # fixed arcs by permuting the unassigned images of their endpoints.
        fixed={x:y for p in paths for x,y in zip(p,p[1:])}
        types=set();free=sorted(set(range(n))-set(fixed));unused=sorted(set(range(n))-set(fixed.values()))
        for vals in itertools.permutations(unused):
            f={**fixed,**dict(zip(free,vals))}
            types.add(tuple(sorted(map(len,cycles([f[k] for k in range(n)])))))
        actual=sum(tuple(sorted(map(len,cycles(p)))) in types for p in itertools.permutations(range(n)))
        assert actual==count(n,d,t)
        checks.append((n,d,t,actual))
    return checks


def main():
    src=Path('data/corpus.json');panel=json.loads(src.read_bytes())['full']
    e,w=panel['E5'],panel['W4'];n=83
    pre=dict(zip(e[33:66],w[34:67]));post=dict(zip(e[66:99],w[68:101]))
    assert len(set(pre.values()))==len(pre) and len(set(post.values()))==len(post)
    assert all(pre[x]==y for x,y in zip(e[33:66],w[34:67])) and all(post[x]==y for x,y in zip(e[66:99],w[68:101]))
    unused=iter(sorted(set(range(n))-set(pre.values())-set(post.values())))
    for k in sorted(post.keys()-pre.keys()):pre[k]=next(unused)
    free=iter(sorted(set(range(n))-set(pre.values())))
    for k in sorted(set(range(n))-set(pre)):pre[k]=next(free)
    arcs={pre[k]:v for k,v in post.items()}
    paths=path_decomposition(n,arcs);sizes=Counter(map(len,paths))
    checks=oracle()
    assert sizes=={1:30,2:22,3:3}
    passing=count(n,sizes[2],sizes[3]);total=math.factorial(n)
    with localcontext() as ctx:
        ctx.prec=12
        fraction=str(Decimal(total-passing)/Decimal(total))
    rng=random.Random(2039);witnesses=[]
    for row in [list(range(1,n))+[0]]+[rng.sample(range(n),n) for _ in range(24)]:
        f=embed(row,paths)
        if f is None:continue
        inv={j:i for i,j in enumerate(f)}
        completed=[inv[row[f[pre[i]]]] for i in range(n)]
        assert all(completed[i]==j for i,j in post.items())
        witnesses.append(dict(row=row,positions=f,completed_post=completed))
    assert len(witnesses)==25
    out=dict(paths=paths,pre=pre,path_counts=sizes,total=str(total),passing=str(passing),failing=str(total-passing),
             upper_bound_rejected_fraction=fraction,witnesses=witnesses,checks=checks,seed=2039,
             scope='Conditional fixed-head read-before-update and 66 equal E5/W4 inputs with W4[67] extra. Raw0 E5[33:99), W4[34:67) and [68:101). Whole target exposed. Single inserted row up to arbitrary conjugacy, independent partial flank relabelings completed. Does not fit remaining dynamics or constrain the inserted read head.',
             hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
    print(sizes,fraction,'small',checks)

if __name__=='__main__':main()
