"""Relaxed relative-label histories for two class rows one transposition apart."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]


def frontier(left,right,n,origin):
    # Vectorize over every possible first transposition on ciphertext labels.
    pairs=list(itertools.combinations(range(n),2))
    perms=np.tile(np.arange(n),(len(pairs),1))
    x,y=np.array(pairs).T
    ii=np.arange(len(pairs))
    perms[ii,x]=y
    perms[ii,y]=x
    a=np.array(left)
    b=np.array(right)
    mismatch=a!=b
    z=perms[:,a]
    err=z!=b
    prefix=np.pad(err.cumsum(axis=1),((0,0),(1,0)))
    counts=np.r_[0,mismatch.cumsum()]
    length=len(a)
    result=[dict(cost=int(counts[-1]),moves=[]),None,None]

    def record(depth,cost,moves):
        if result[depth] is None or cost<result[depth]['cost']:
            result[depth]=dict(cost=int(cost),moves=moves)

    # At a class divergence the current read must already differ. The move
    # changes the label correspondence only for subsequent reads.
    first_options=np.where(mismatch)[0]
    for t in first_options:
        costs=counts[t+1]+prefix[:,-1]-prefix[:,t+1]
        i=int(costs.argmin())
        record(1,costs[i],[(int(t)+origin,*pairs[i])])

    # At each possible second divergence keep the cheapest eligible first time
    # per first transposition. Then optimize the second transposition exactly.
    for u in range(1,length):
        eligible=first_options[first_options<u]
        if not len(eligible):
            continue
        costs=counts[eligible+1]-prefix[:,eligible+1]
        times=eligible[costs.argmin(axis=1)]
        prior=costs.min(axis=1)+prefix[:,u+1]
        prior=np.where(err[:,u],prior,100000)
        choices=np.where(prior<100000)[0]
        for i in choices:
            if result[2] is not None and prior[i]>=result[2]['cost']:
                continue
            # Swapping outputs v,w gains off-diagonal pairs v->w or w->v
            # and loses equal pairs at v and w. Include untouched labels:
            # they allow a cost-neutral swap when exactly two are requested.
            tail=zip(z[i,u+1:].tolist(),b[u+1:].tolist())
            diag=[0]*n
            gain={}
            errors=0
            for v,w in tail:
                if v==w:
                    diag[v]+=1
                else:
                    p=(v,w) if v<w else (w,v)
                    gain[p]=gain.get(p,0)+1
                    errors+=1
            best=tuple(sorted(sorted(range(n),key=diag.__getitem__)[:2]))
            score=gain.get(best,0)-diag[best[0]]-diag[best[1]]
            for p,g in gain.items():
                value=g-diag[p[0]]-diag[p[1]]
                if value>score:
                    best,score=p,value
            record(2,prior[i]+errors-score,[(int(times[i])+origin,*pairs[i]),(u+origin,*best)])
    for r in result:
        if r is None:
            continue
        rel=list(range(n))
        edits=[]
        moves={t:(v,w) for t,v,w in r['moves']}
        for t,(v,w) in enumerate(zip(left,right),origin):
            if rel[v]!=w:
                edits.append(t)
            if t in moves:
                assert t in edits
                l,h=moves[t]
                rel=[h if c==l else l if c==h else c for c in rel]
        assert len(edits)==r['cost']
        r['example_input_differences']=edits
    return result


def calibrate():
    rng=random.Random(1371)
    for _ in range(60):
        n=4
        a=rng.choices(range(n),k=6)
        b=rng.choices(range(n),k=6)
        best=[1000]*3
        def brute(t,perm,moves,cost):
            if t==len(a):
                best[moves]=min(best[moves],cost)
                return
            diff=perm[a[t]]!=b[t]
            brute(t+1,perm,moves,cost+diff)
            if diff and moves<2:
                for i,j in itertools.combinations(range(n),2):
                    p=perm.copy()
                    p[i],p[j]=p[j],p[i]
                    brute(t+1,p,moves+1,cost+1)
        brute(0,list(range(n)),0,0)
        assert [r['cost'] if r else 1000 for r in frontier(a,b,n,0)]==best
    for changes in (0,1,2):
        for _ in range(12):
            n=12
            base=rng.sample(range(n),n)
            alt=base.copy()
            alt[2],alt[7]=alt[7],alt[2]
            moves=set(rng.sample(range(20),changes))
            letters=rng.choices(range(n),k=20)
            other=[rng.choice([v for v in range(n) if v%2==(x%2)^(t in moves)])
                   if t in moves or rng.random()<0.2 else x for t,x in enumerate(letters)]
            def encode(text):
                deck=list(range(n))
                out=[]
                for x in text:
                    out.append(deck[x])
                    deck=[deck[i] for i in (alt if x%2 else base)]
                return out
            r=frontier(encode(letters),encode(other),n,0)[changes]
            assert r and r['cost']<=sum(v!=w for v,w in zip(letters,other))


if __name__=='__main__':
    calibrate()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    rng=random.Random(1371)
    rename=rng.sample(range(83),83)
    reports={}
    for p,q,end in [('E1','W1',50),('E4','E5',43)]:
        for start in (0,1):
            a,b=rows[p][start:end],rows[q][start:end]
            actual=frontier(a,b,83,start)
            control=frontier([rename[c] for c in a],[rename[c] for c in b],83,start)
            assert [r['cost'] for r in actual]==[r['cost'] for r in control]
            reports[f'{p}/{q} [{start},{end})']=actual
    for scope,values in reports.items():
        print(scope,[r['cost'] for r in values])
    output=dict(reports=reports,coordinates='raw zero-based half-open; shared entry deck at named start',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
