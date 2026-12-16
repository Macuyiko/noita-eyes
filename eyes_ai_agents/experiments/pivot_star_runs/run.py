import hashlib
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
PAIRS=list(itertools.combinations(range(13),2))


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def eligible(rows):
    changed=set()
    for a,s,b,t,l in WINDOWS:
        for c,d in zip(rows[a][s:s+l],rows[b][t:t+l]):
            if c!=d:changed.update((c,d))
    return sorted(set(range(83))-changed)


def double(rows,aux):
    aux=set(aux)
    for p,row in enumerate(rows):
        last=None
        for t,c in enumerate(row):
            if c in aux:continue
            if last is not None and last[1]==c:return [p,last[0],t,c]
            last=(t,c)
    return None


def star(rows,q,n=13):
    pairs=list(itertools.combinations(range(n),2));size=len(pairs)
    for p,row in enumerate(rows):
        seen=[0]*n;prev=0;blocked=0;lastnormal=None;starts=[None]*n;blockorigin={}
        for t,c in enumerate(row):
            if q[c]>=size:continue
            a,b=pairs[q[c]];mask=(1<<a)|(1<<b)
            if c==lastnormal:return dict(kind='normal_double',panel=p,end=t)
            if mask&blocked:
                x=(mask&blocked).bit_length()-1
                return dict(kind='star_repeat_continued',panel=p,start=starts[x],end=t,
                            common_card=x,repeated_at=blockorigin[x])
            newblocked=0;origins={}
            for x in (a,b):
                if not (prev>>x)&1:seen[x]=0;starts[x]=t
                if (seen[x]>>c)&1:newblocked|=1<<x;origins[x]=t
                seen[x]|=1<<c
            prev=mask;blocked=newblocked;blockorigin=origins;lastnormal=c
    return None


def tiny():
    counts={}
    for n in range(3,7):
        heads=list(itertools.combinations(range(1,n),2));pairs=list(itertools.combinations(range(n),2))
        q=list(range(len(pairs)));checked=0
        for word in itertools.product(heads,repeat=5):
            state=list(range(n));out=[]
            for i,j in word:
                out.append(pairs.index(tuple(sorted((state[i],state[j])))))
                state[0],state[i],state[j]=state[i],state[j],state[0]
            assert star([out],q,n) is None;checked+=1
        counts[n]=checked
    intersect=[PAIRS.index((0,1)),PAIRS.index((0,2))]*2
    disjoint=[PAIRS.index((0,1)),PAIRS.index((2,3))]*2
    assert star([intersect],list(range(78)))['kind']=='star_repeat_continued'
    assert star([disjoint],list(range(78))) is None
    return counts


def evaluate(name,rows,seed,truth=None):
    rng=random.Random(seed);candidates=eligible(rows);choices=list(itertools.combinations(candidates,5))
    surviving=[];failures=[]
    for aux in choices:
        bad=double(rows,aux)
        if bad is None:surviving.append(aux)
        else:failures.append(dict(auxiliary=aux,witness=bad))
    counts=Counter();first=None;bindings=[]
    for k in range(4096):
        aux=rng.choice(choices);q=[None]*83
        for s,c in enumerate(aux,78):q[c]=s
        assignment=rng.sample(range(78),78)
        for c in range(83):
            if q[c] is None:q[c]=assignment.pop()
        base=double(rows,aux)
        if base is not None:verdict='normal_double'
        else:
            bad=star(rows,q);verdict='star' if bad is not None else 'pass'
            if bad is not None and first is None:first=dict(chart=q,witness=bad)
        counts[verdict]+=1
        if k in (0,4095):bindings.append(digest(q))
    if truth is not None:
        assert star(rows,truth) is None
        assert tuple(c for c,v in enumerate(truth) if v>=78) in surviving
    return dict(name=name,input_sha256=digest(rows),eligible=candidates,
                auxiliary_choices=len(choices),normal_double_surviving_auxiliary=len(surviving),
                auxiliary_rejections=failures,seed=seed,probes=4096,counts=dict(counts),
                first_star_rejection=first,boundary_chart_hashes=bindings,
                supplied_key_sha256=digest(truth) if truth is not None else None)


def main():
    started=time.perf_counter();full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[p] for p in NAMES];assert sum(map(len,rows))==1036
    sources=json.loads((ROOT/'experiments/two_read_pivot/sources.json').read_bytes())
    small=tiny();results=[evaluate('actual',rows,736000)]
    for i,s in enumerate(sources):results.append(evaluate(f'source{i}',s['rows'],736001+i,s['chart']))
    out=dict(hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',ROOT/'experiments/two_read_pivot/sources.json',HERE/'PLAN.md',Path(__file__)]},
             tiny=small,results=results,seconds=time.perf_counter()-started,
             coordinates='zero-based header-inclusive half-open; witnesses store raw event coordinates')
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    for x in results:print(x['name'],x['eligible'],x['normal_double_surviving_auxiliary'],x['auxiliary_choices'],x['counts'],flush=True)
    print('seconds',out['seconds'])


if __name__=='__main__':main()
