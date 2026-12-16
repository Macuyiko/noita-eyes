"""Classify two near-identical permutation rows after eliminating untouched cycles."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]
def cycles(p):
    left=set(range(len(p)))
    out=[]
    while left:
        i=min(left);g=[]
        while i in left:
            left.remove(i);g.append(i);i=p[i]
        out.append(g)
    return out

def compose(a,b):return tuple(a[i] for i in b)
def inverse(a):return tuple(a.index(i) for i in range(len(a)))
def rename(a,h):return compose(h,compose(a,inverse(h)))
def pair(a,b):return tuple(sorted((a,b)))
def relative(a,b):return tuple(sorted(len(c) for c in cycles(compose(b,inverse(a))) if len(c)>1))

def fixed_weights(n,h):
    dp=[1]+[0]*n
    for cyc in cycles(h):
        k=len(cyc)
        dp=[0]*k+dp[:n+1-k]
        for x in range(k,n+1):dp[x]+=dp[x-k]
    return dp[n]

def classes(n,kind):
    m=sum(kind);perms=list(itertools.permutations(range(m)))
    todo={pair(a,b) for a,b in itertools.combinations(perms,2) if relative(a,b)==kind}
    answers=[]
    while todo:
        a,b=min(todo);stabilizer=[]
        for h in perms:
            image=pair(rename(a,h),rename(b,h))
            todo.discard(image)
            if image==(a,b):stabilizer.append(h)
        total=sum(fixed_weights(n,h) for h in stabilizer)
        assert total%len(stabilizer)==0
        reached={0}
        for _ in range(m):reached.update({p[i] for i in reached for p in (a,b)})
        answers.append(dict(rows=(a,b),symmetries=len(stabilizer),count=total//len(stabilizer),connected=len(reached)==m))
    return answers

def allowed(a,b):
    # A cycle on which both moves agree is a deterministic common orbit.
    return all(any(a[i]!=b[i] for i in cyc) for cyc in cycles(a))

def oracle(n,kinds):
    perms=list(itertools.permutations(range(n)))
    todo={pair(a,b) for a,b in itertools.combinations(perms,2) if relative(a,b) in kinds and allowed(a,b)}
    counts=Counter()
    while todo:
        a,b=todo.pop()
        counts[relative(a,b)]+=1
        for h in perms:todo.discard(pair(rename(a,h),rename(b,h)))
    return counts

def compress(a,b):
    marked=sorted({a[i] for i in range(len(a)) if a[i]!=b[i]})
    assert set(marked)=={b[i] for i in range(len(b)) if a[i]!=b[i]}
    pa=[];pb=[];lengths=[];paths=[]
    for i in marked:
        path=[i]
        while a[i] not in marked:
            assert a[i]==b[i]
            i=a[i];path.append(i)
        pa.append(marked.index(a[i]));pb.append(marked.index(b[i]))
        lengths.append(len(path));paths.extend(path)
    assert sorted(paths)==list(range(len(a)))
    return pa,pb,lengths,paths

def expand(a,b,weights):
    starts=[];n=0
    for w in weights:starts.append(n);n+=w
    base=list(range(1,n+1));diff=base.copy()
    for i,(p,w) in enumerate(zip(starts,weights)):
        base[p+w-1]=starts[a[i]]
        diff[p+w-1]=starts[b[i]]
    return tuple(base),tuple(diff)

def main():
    source=ROOT/'data/corpus.json'
    rows=list(json.loads(source.read_text())['full'].values())
    # Independently re-evaluate N1641 for both coordinate frames.
    eligibility=[]
    for start in (0,1):
        times=[{t-start for row in rows for t in range(start,len(row)) if row[t]==c} for c in range(83)]
        counts=[sum(all((j+1)%n not in u for j in u) for ts in times for u in [{t%n for t in ts}]) for n in range(1,84)]
        assert all(v<n for n,v in enumerate(counts,1))
        eligibility.append(counts)
    kinds=[(2,),(3,),(2,2)]
    out={str(k):classes(83,k) for k in kinds}
    small={}
    for n in (4,5):
        exact=oracle(n,kinds)
        for k in kinds:assert exact[k]==sum(r['count'] for r in classes(n,k))
        small[n]={str(k):v for k,v in exact.items()}
    rng=random.Random(1918);plants=[]
    for kind in kinds:
        for j in range(16):
            p,q=rng.choice(out[str(kind)])['rows']
            cuts=[0]+sorted(rng.sample(range(1,83),len(p)-1))+[83]
            a,b=expand(p,q,[y-x for x,y in zip(cuts,cuts[1:])])
            gauge=tuple(rng.sample(range(83),83));a,b=rename(a,gauge),rename(b,gauge)
            ca,cb,w,order=compress(a,b)
            A,B=expand(ca,cb,w)
            assert a==rename(A,order) and b==rename(B,order)
            # Old-to-new card movement; read physical heads before update.
            deck=rng.sample(range(83),83);heads=rng.sample(range(83),32)
            flags=rng.choices(range(2),k=32);inv=inverse(order)
            new=[deck[i] for i in order]
            digest=hashlib.sha256(bytes(deck+heads+flags+list(a)+list(b))).hexdigest()
            for h in rng.choices(range(32),k=128):
                assert deck[heads[h]]==new[inv[heads[h]]]
                deck=[deck[x] for x in inverse((a,b)[flags[h]])]
                new=[new[x] for x in inverse((A,B)[flags[h]])]
            plants.append(digest)
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(classes=out,untouched_eligible=eligibility,small=small,plant_hashes=plants,frame='All nine panels raw0 and raw1 common reset, no plaintext ties, fixed injective heads, structural no doubles. Unnamed class rows.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path)})))
    print([(k,len(v),sum(x['count'] for x in v),sum(x['count'] for x in v if x['connected'])) for k,v in out.items()],small)
if __name__=='__main__':main()
