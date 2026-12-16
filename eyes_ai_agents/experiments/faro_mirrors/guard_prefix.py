"""Unknown read alphabet: force reads before a card can reach the swap."""
import hashlib
import json
import random
from pathlib import Path
from guarded_wheel import ROOT, guarded, match


def mandatory(rows,d,n):
    times=[set() for _ in range(n)]
    for row in rows:
        for t,c in enumerate(row):
            times[c].add(t)
    dom=[]
    needs={}
    for c in range(n):
        mask=0
        for x in range(n):
            # Its slot is forced up to and including its first visit to 0 or d.
            last=min(x,(x-d)%n)
            heads={x-t for t in times[c] if t<=last}
            if guarded(heads,d,n):
                mask|=1<<x
                needs[c,x]=heads
        dom.append(mask)
    return dom,needs


def screen(rows,d,n,k=None,cap=3000):
    from pysat.solvers import Cadical195
    from pysat.card import CardEnc, EncType
    dom,needs=mandatory(rows,d,n)
    if not match(dom,n):
        return 'matching'
    # Each card chooses an initial slot; no slot may hold two cards.
    head=lambda x:x+1
    assign=lambda c,x:n+1+c*n+x
    top=n+n*n
    cnf=[]
    for x in range(n):
        before=(x-1)%n
        clause=[-head(x),-head(before)]
        if x in (0,d):
            clause.append(-head(((d if x==0 else 0)-1)%n))
        cnf.append(clause)
    for c in range(n):
        cnf.append([assign(c,x) for x in range(n) if (c,x) in needs])
    for x in range(n):
        ids=[assign(c,x) for c in range(n) if (c,x) in needs]
        enc=CardEnc.atmost(ids,1,top_id=top,encoding=EncType.seqcounter)
        top=max(top,enc.nv)
        cnf.extend(enc.clauses)
    for (c,x),hs in needs.items():
        cnf.extend([[-assign(c,x),head(h)] for h in hs])
    if k is not None:
        enc=CardEnc.atleast(list(range(1,n+1)),k,top_id=top,encoding=EncType.seqcounter)
        cnf.extend(enc.clauses)
    with Cadical195(bootstrap_with=cnf) as s:
        s.conf_budget(cap)
        sat=s.solve_limited()
        return {True:'survives',False:'unsat',None:'unknown'}[sat]


def plants():
    rng=random.Random(1373)
    for n in [9,83]:
        for _ in range(5):
            d=rng.randrange(1,n)
            h=set(range(0,n-1,2))
            h={x for x in h if rng.random()<0.85} or {0}
            assert guarded(h,d,n)
            special={x for x in h if rng.randrange(2) and
                     ((d if x==0 else 0)-1)%n not in h}
            init=rng.sample(range(n),n)
            rows=[]
            for p in range(5):
                state=init.copy()
                row=[]
                for _ in range(50):
                    x=rng.choice(sorted(h))
                    row.append(state[x])
                    if x in special:
                        state[0],state[d]=state[d],state[0]
                    state=state[1:]+state[:1]
                rows.append(row)
            dom,needs=mandatory(rows,d,n)
            assert all((dom[c]>>x)&1 and needs[c,x]<=h for x,c in enumerate(init))
            if n==9:
                assert screen(rows,d,n)=='survives'


if __name__=='__main__':
    plants()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    reports={}
    for start in (0,1):
        sliced=[r[start:] for r in rows.values()]
        by_d={d:screen(sliced,d,83) for d in range(1,42)}
        reports[start]=by_d
        print(start,{s:list(by_d.values()).count(s) for s in set(by_d.values())},flush=True)
    result=dict(reports=reports,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in
                [path,Path(__file__),Path(__file__).with_name('guarded_wheel.py')]},
                coordinates='shared initial deck at raw0 or raw1; arbitrary guardable head subset, D and 83-D equivalent by shifting origin')
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
