"""Necessary one-card paths for rotation with an optional swap before rotation."""
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def guarded(h,d,n):
    return all((x-1)%n not in h or
               (x in (0,d) and ((d if x==0 else 0)-1)%n not in h) for x in h)


def maximal_size_sets(n,d):
    # An odd cycle with (n+1)/2 heads must contain a consecutive pair.
    # At most one such pair is legal: its upper endpoint must be 0 or d,
    # and if both predecessors are active, neither swap choice can save them.
    for upper in [0,d]:
        heads={(upper+2*i)%n for i in range((n+1)//2)}
        if guarded(heads,d,n):
            yield heads


def domain(times,mask,d,n):
    full=(1<<n)-1
    ends=1 | (1<<d)
    available=full
    # Pull back the possible positions just before each read. At an observed
    # read the emitted card must leave the head set on its next step.
    for t in range(max(times),-1,-1):
        allowed=available
        if t in times:
            allowed &= full ^ mask
        base=((allowed<<1)&full) | (allowed>>(n-1))
        available=base|ends if base&ends else base
        if t in times:
            available &= mask
        if not available:
            return 0
    return available


def match(dom,n):
    assigned={}
    def add(c,seen):
        bits=dom[c]
        while bits:
            b=bits & -bits
            bits ^= b
            if b in seen:
                continue
            seen.add(b)
            if b not in assigned or add(assigned[b],seen):
                assigned[b]=c
                return True
        return False
    return all(add(c,set()) for c in sorted(range(n),key=lambda c:dom[c].bit_count()))


def observations(rows,n):
    return [[{i for i,x in enumerate(row) if x==c} for row in rows] for c in range(n)]


def test(obs,h,d,n):
    mask=sum(1<<x for x in h)
    domains=[(1<<n)-1]*n
    for c in sorted(range(n),key=lambda c:-sum(map(len,obs[c]))):
        for times in obs[c]:
            if times:
                domains[c]&=domain(times,mask,d,n)
            if not domains[c]:
                return 'empty'
    return 'possible' if match(domains,n) else 'matching'


def check():
    rng=random.Random(1373)
    for n in [5,7,9]:
        for d in range(1,n):
            exact={frozenset(x) for x in itertools.combinations(range(n),(n+1)//2)
                   if guarded(set(x),d,n)}
            assert exact==set(map(frozenset,maximal_size_sets(n,d)))
    for _ in range(80):
        n=7
        d=rng.randrange(1,n)
        h={rng.randrange(n)}
        while not guarded(h,d,n):
            h={rng.randrange(n)}
        times={0,2,5}
        actual=domain(times,sum(1<<x for x in h),d,n)
        for initial in range(n):
            curs={initial}
            for t in range(6):
                after=set()
                for x in curs:
                    if t in times and x not in h:
                        continue
                    for y in ({x} if x not in (0,d) else {0,d}):
                        pos=(y-1)%n
                        if t not in times or pos not in h:
                            after.add(pos)
                curs=after
            assert bool(actual>>initial&1)==bool(curs)
    for _ in range(15):
        n=83
        d=rng.randrange(1,n)
        hs=list(maximal_size_sets(n,d))
        h=rng.choice(hs)
        classes={x:rng.choice([b for b in (0,1) if
                 (((d if x==0 else 0) if b and x in (0,d) else x)-1)%n not in h]) for x in h}
        deck=rng.sample(range(n),n)
        rows=[]
        for length in (99,103,118):
            state=deck.copy()
            row=[]
            for t in range(length):
                x=rng.choice(sorted(h))
                row.append(state[x])
                if classes[x]:
                    state[0],state[d]=state[d],state[0]
                state=state[1:]+state[:1]
            rows.append(row)
        assert test(observations(rows,n),h,d,n)=='possible'


if __name__=='__main__':
    check()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    reports={}
    for start in (0,1):
        obs=observations([r[start:] for r in rows.values()],83)
        out=[]
        for d in range(1,83):
            for h in maximal_size_sets(83,d):
                out.append([d,sorted(h),test(obs,h,d,83)])
        reports[start]=out
        print(start,{s:sum(v[2]==s for v in out) for s in ('empty','matching','possible')})
    result=dict(reports=reports,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [path,Path(__file__)]},
                coordinates='raw0/end or raw1/end, common arbitrary initial deck. All panels preexposed.')
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
