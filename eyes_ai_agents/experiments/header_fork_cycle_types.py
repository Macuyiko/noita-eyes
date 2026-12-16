"""Cycle-type oracle for the optimal single binary class fork with hard openings."""
from collections import Counter
import hashlib
import itertools
import json
from math import factorial
from pathlib import Path
import random

from header_class_one_fork import partials


def accommodates(cycles,traces):
    # Lay each directed path in consecutive positions on a single cycle.
    if not traces:return True
    k,*rest=traces
    tried=set()
    for i,room in enumerate(cycles):
        if room>=k and room not in tried:
            tried.add(room)
            if accommodates(cycles[:i]+[room-k]+cycles[i+1:],rest):return True
    return False


def path_sizes(m):
    moved={x:y for x,y in m.items() if x!=y}
    sizes=[]
    for x in set(moved)-set(moved.values()):
        n=1
        while x in moved:x=moved[x];n+=1
        sizes.append(n)
    assert sum(n-1 for n in sizes)==len(moved)
    return sorted(sizes,reverse=True)


def partitions(n,low=2):
    if n==0:yield ()
    for k in range(low,n+1):
        for rest in partitions(n-k,k):yield (k,*rest)


def fits(cycles):
    # Two 3-cell paths and five 2-cell paths. Try two 3-path placements;
    # all remaining demands are dominoes.
    bins=[x for x in cycles if x>=3]
    if not bins:return False
    if sum(x//3 for x in bins)<2:return False
    dominoes=sum(x//2 for x in cycles)
    if dominoes>=9:return True
    if dominoes<7:return False
    for i,x in enumerate(bins):
        if x>=6 and dominoes-3>=5:return True
        for y in bins[i+1:]:
            if dominoes-(2-x%2)-(2-y%2)>=5:return True
    return False


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    policies=[]
    for a,b,ran,k,lock in [('E1','W1',range(1,50),2,range(1,25)),('E4','E5',range(22,43),1,[])]:
        options=[]
        for d,m,ban,_ in partials(rows[a],rows[b],ran,k,lock):
            assert all((x in m and m[x]!=y) or any(t!=x and v==y for t,v in m.items()) for x,y in ban)
            options.append(dict(errors=d,fixed=sum(x==y for x,y in m.items()),paths=path_sizes(m)))
        policies.append(options)
    assert all(r['fixed']==25 and r['paths']==[3,2,2,2,2] for r in policies[0])
    assert all(r['fixed']==10 and r['paths']==[3,3,2,2,2,2,2] for r in policies[1])
    fact=[factorial(i) for i in range(84)]
    hits=0;types=0;numer=0;minimal=[];probes=0
    for s in range(59):
        for p in partitions(s):
            types+=1
            keep=fits(p)
            if s<=26:
                assert keep==accommodates(list(p),[3,3,2,2,2,2,2])
                probes+=1
            if not keep:continue
            hits+=1
            if s==16:minimal.append(p)
            divisor=fact[83-s]
            for k,v in Counter(p).items():divisor*=k**v*fact[v]
            numer+=fact[83]//divisor
    # Compare generic path packing to brute-force embedding on 80 tiny physical permutations.
    rng=random.Random(1635)
    for _ in range(80):
        p=rng.sample(range(7),7);unused=set(range(7));lengths=[]
        while unused:
            x=min(unused);n=0
            while x in unused:unused.remove(x);n+=1;x=p[x]
            lengths.append(n)
        sizes=rng.choice(([2,2],[3,2],[3,3],[2,2,2],[4,2]))
        direct=any(all(p[labels[i]]==labels[i+1] for j,k in enumerate(sizes)
                         for i in range(sum(sizes[:j]),sum(sizes[:j])+k-1))
                   for labels in itertools.permutations(range(7),sum(sizes)))
        assert direct==accommodates(lengths,sizes)
    # At K heads, at least 2K-n shared landing slots are needed. A shared
    # landing pairs two distinct heads joined by an edge of the relative
    # permutation. Conversely choose such disjoint edges first and map all
    # selected landings into reserve slots with the free common row.
    def max_heads(n,cycles):
        return min(2*n//3,(n+sum(k//2 for k in cycles))//2)
    for n in range(3,8):
        for _ in range(4):
            p=rng.sample(range(n),n);unused=set(range(n));lengths=[]
            while unused:
                x=min(unused);k=0
                while x in unused:unused.remove(x);k+=1;x=p[x]
                lengths.append(k)
            best=0
            for tags in itertools.product(range(3),repeat=n):
                K=n-tags.count(0)
                image={x if tags[x]==1 else p[x] for x in range(n) if tags[x]}
                if len(image)<=n-K:best=max(best,K)
            assert best==max_heads(n,lengths)
    bound=sorted(set(max_heads(83,p) for p in minimal))
    print('minimal support guarded head maxima',bound)
    print(policies,'type counts',hits,types,'minimum types',len(minimal),'probability',numer/fact[83])
    files=[Path(__file__),corpus,here/'header_class_one_fork.py',here/'header_class_one_fork.json']
    here.joinpath('header_fork_cycle_types.json').write_text(json.dumps(dict(policies=policies,types_with_25_or_more_fixed=types,passing_types=hits,
        minimum_support_types=minimal,min_support_guard_head_maxima=bound,uniform_permutation_count=str(numer),uniform_denominator=str(fact[83]),generic_checks=probes,
        coordinates='N1634 raw1 windows, hard openings, all previously exposed',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))

if __name__=='__main__':main()

