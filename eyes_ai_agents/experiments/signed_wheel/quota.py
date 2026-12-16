import itertools
import json
import random
from pathlib import Path

from run import CORPUS, HERE, allowed, repeats, sha


def greedy(n,intervals):
    chosen = set()
    for a,b,amount in sorted(intervals,key=lambda t:(t[1],-t[0])):
        need = amount-sum(a<=h<b for h in chosen)
        if need>0:
            free = [h for h in range(b-1,a-1,-1) if h not in chosen]
            assert len(free)>=need
            chosen.update(free[:need])
    assert all(sum(a<=h<b for h in chosen)>=q for a,b,q in intervals)
    return sorted(chosen)


def independent(n,intervals):
    edges = [(i,i+1,0) for i in range(n)] + [(i+1,i,-1) for i in range(n)] + list(intervals)
    p = [0]*(n+1)
    for _ in range(n+1):
        changed = False
        for a,b,w in edges:
            if p[a]+w>p[b]:
                p[b] = p[a]+w
                changed = True
        if not changed:
            break
    else:
        raise AssertionError('nonconverged feasible intervals')
    assert p[0]==0 and all(p[b]-p[a]>=w for a,b,w in edges)
    return p[-1]


def turns(intervals):
    points = []
    for a,b,_ in sorted(intervals,key=lambda t:t[1]):
        if not points or a>=points[-1]:
            # Turn at b-1 is the rightmost turn internal to steps [a,b).
            points.append(b-1)
    return points


def oracle():
    rng = random.Random(1195)
    for _ in range(200):
        n = rng.randint(2,9)
        intervals = []
        for _ in range(rng.randint(1,8)):
            a,b = sorted(rng.sample(range(n+1),2))
            intervals.append((a,b,rng.randint(1,b-a)))
        expected = min(sum(bits) for bits in itertools.product((0,1),repeat=n)
                       if all(sum(bits[a:b])>=q for a,b,q in intervals))
        assert expected==len(greedy(n,intervals))==independent(n,intervals)
    return 200


def main():
    data = CORPUS.read_bytes()
    cases = json.loads(data)
    panels = [cases['full'][name] for name in cases['names']]
    summaries = []
    for raw in (0,1):
        rows = [r[raw:] for r in panels]
        returns = list(repeats(rows))
        for k in (27,37):
            for s in range(k,42):
                if any(not allowed(83,k,s,b-a) for _,a,b,_ in returns):
                    continue
                result = []
                for i,row in enumerate(rows):
                    quotas = [(a,b,min(allowed(83,k,s,b-a))) for col,a,b,_ in returns if col==i]
                    constrained = [q for q in quotas if q[-1]]
                    placed = greedy(len(row),constrained)
                    count = independent(len(row),constrained)
                    assert len(placed)==count
                    flip = turns(constrained)
                    assert all(any(a<h<b for h in flip) for a,b,_ in constrained)
                    result.append(dict(min_per_direction=count,min_turns=len(flip),
                                       quota_points_raw=[x+raw for x in placed],turn_points_raw=[x+raw for x in flip]))
                summaries.append(dict(raw=raw,k=k,s=s,panels=result))
                if raw==1:
                    print(k,s,sum(v['min_per_direction'] for v in result),sum(v['min_turns'] for v in result))
    output = dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
                  tiny=oracle(),summaries=summaries)
    (HERE/'quota.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
