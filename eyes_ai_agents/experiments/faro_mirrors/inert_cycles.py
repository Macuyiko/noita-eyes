"""A class-independent clock cycle must contain enough individually eligible cards."""
import hashlib
import itertools
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[2]


def eligibility(rows,n):
    times=[set() for _ in range(n)]
    for row in rows:
        for t,c in enumerate(row):
            times[c].add(t)
    result={}
    for m in range(1,n+1):
        allowed=[]
        for c,ts in enumerate(times):
            phases={t%m for t in ts}
            ok=all((t+1)%m not in phases for t in phases)
            # Independently test raw time differences (including one visit on a fixed point).
            assert ok==all((u-t-1)%m for t in ts for u in ts)
            if ok:
                allowed.append(c)
        result[m]=allowed
    return result


def cycles(perm):
    unseen=set(range(len(perm)))
    result=[]
    while unseen:
        x=min(unseen)
        cycle=set()
        while x in unseen:
            cycle.add(x)
            unseen.remove(x)
            x=perm[x]
        result.append(cycle)
    return result


def check():
    tests=0
    for n in range(2,8):
        for p in itertools.permutations(range(n)):
            parts=cycles(p)
            for a,b in itertools.combinations(range(n),2):
                if any(not group.intersection((a,b)) for group in parts):
                    continue
                q=list(p)
                q[a],q[b]=q[b],q[a]
                assert (len(parts)==1) != (len(cycles(q))==1)
                tests+=1
    rng=random.Random(1389)
    for m in range(2,18):
        n=m+8
        deck=rng.sample(range(n),n)
        clock=set(deck[:m])
        heads=list(range(0,m-1,2))+[m,m+2,m+4]
        rows=[]
        for _ in range(5):
            state=deck.copy()
            row=[]
            for _ in range(60):
                h=rng.choice(heads)
                row.append(state[h])
                if h==m+2:
                    state[m],state[m+2]=state[m+2],state[m]
                state=state[1:m]+state[:1]+state[m+1:]+state[m:m+1]
            assert all(x!=y for x,y in zip(row,row[1:]))
            rows.append(row)
        assert clock<=set(eligibility(rows,n)[m])
    return tests


if __name__=='__main__':
    tests=check()
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_text())['full']
    results={}
    for start in (0,1):
        counts=eligibility([row[start:] for row in rows.values()],83)
        results[start]={m:dict(eligible=cs,deficit=m-len(cs)) for m,cs in counts.items()}
        print(start, [(m,len(counts[m])) for m in (1,2,3,10,20,30,40,50,60,70,83)],
              'viable',[m for m,cs in counts.items() if len(cs)>=m])
    files=[corpus,Path(__file__),Path(__file__).with_name('fork_guard.json'),
           Path(__file__).with_name('wheel_41.json')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,algebra_checks=tests,
        planted_cycles=16,coordinates='zero-based header-inclusive; all nine complete panels from shared raw0/raw1 reset',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
