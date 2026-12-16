"""Audit shared predecessor positions and necessary copy deviations."""
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
ANCHORS=[('W1',50),('W1',80),('E2',55),('E2',90)]
def conflicts(traces,pre):
    demands=[]
    for a,b in itertools.combinations(range(len(traces)),2):
        x,y=traces[a],traces[b]
        for j in range(len(x)):
            for i in range(j):
                if (x[i]==x[j])!=(y[i]==y[j]):
                    demands.append((a,b,i-pre,j-pre))
    return demands

def hit(demands,mode):
    constraints=[]
    for a,b,i,j in demands:
        candidates={(c,k) for c in (a,b) for k in range(max(0,i),j+1)}
        if mode=='columns':candidates={k for c,k in candidates}
        constraints.append(frozenset(candidates))
    if any(not x for x in constraints):return None
    small=[]
    for s in sorted(set(constraints),key=lambda q:(len(q),sorted(q))):
        if not any(t<=s for t in small):small.append(s)
    options={x:sum(1<<j for j,s in enumerate(small) if x in s) for s in small for x in s}
    @lru_cache(None)
    def cover(mask):
        if not mask:return (0,())
        j=(mask&-mask).bit_length()-1
        return min((v+1,(x,)+tail) for x in sorted(small[j])
                   for v,tail in [cover(mask & ~options[x])])
    cost,certificate=cover((1<<len(small))-1)
    assert all(any(x in s for x in certificate) for s in constraints)
    return dict(bound=cost,example=certificate)
def class_budget(d,classes):
    # At editable columns allow four distinct input letters. Each mismatch
    # requires different endpoint letters or a different intervening update.
    groups=set()
    for x in itertools.product(range(classes),repeat=4):
        groups.add(tuple(x[a]!=x[b] for a,b in itertools.combinations(range(4),2)))
    pair_index={v:k for k,v in enumerate(itertools.combinations(range(4),2))}
    masks=[]
    for t in range(16):
        masks.append({sum(1<<j for j,(a,b,i,k) in enumerate(d)
                          if t in (i,k) or (i<t<k and g[pair_index[a,b]])) for g in groups})
    full=(1<<len(d))-1
    for n in range(17):
        outcomes=[]
        for dates in itertools.combinations(range(16),n):
            live={0}
            for t in dates:live={a|b for a in live for b in masks[t]}
            if full in live:outcomes.append(dates)
        if outcomes:return dict(columns=n,schedules=outcomes)
    raise AssertionError
def analyze(trace,pre):
    d=conflicts(trace,pre)
    groups={}
    for key in itertools.combinations(range(4),2):
        pair=[x for x in d if x[:2]==key]
        groups[str(key)]=min(pair,key=lambda v:v[3]) if pair else None
    return dict(first=groups,conflict_count=len(d),class_bounds={c:class_budget(d,c) for c in range(1,5)},from2to7=hit([v for v in d if 2<=v[2]<=v[3]<=7],'cells'),
                cells=hit(d,'cells'),columns=hit(d,'columns'))
def main():
    source=HERE.parent/'data/corpus.json';r=json.loads(source.read_bytes())['full']
    pre=18;trace=[r[n][t-pre:t+16] for n,t in ANCHORS]
    predecessor=[[j-pre for j in range(pre) if all(x[j]==x[pre+k] for x in trace)] for k in (0,1)]
    # Independent random physical deck traces, shared template and four altered cells.
    rng=random.Random(1894);plants=[]
    for rep in range(32):
        rows=[];roots=[];moves=[rng.sample(range(83),83) for _ in range(6)]
        word=rng.choices(range(6),k=pre+16)
        for c in range(4):
            w=word[:];at=pre+rng.randrange(16);w[at]=(w[at]+1)%6
            deck=rng.sample(range(83),83);roots.extend(deck);ct=[]
            for h in w:
                ct.append(deck[h]);deck=[deck[j] for j in moves[h]]
            rows.append(ct)
        check=hit(conflicts(rows,pre),'cells')
        assert check is not None and check['bound']<=4
        plants.append(hashlib.sha256(bytes(roots+sum(moves,[]))).hexdigest())
    return dict(target=analyze(trace,pre),anchors=ANCHORS,predecessor=predecessor,traces=trace,
                frame='raw header-inclusive anchor+relative offset. Retrospective N1893 successes; training offsets [-18,0); follow-up [0,16). Error lower bounds conditional on a common PT template on training.',
                plants=plants,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
if __name__=='__main__':print(json.dumps(main()))
