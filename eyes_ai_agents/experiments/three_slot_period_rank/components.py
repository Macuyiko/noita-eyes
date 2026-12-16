import json
from collections import defaultdict
from random import Random
from run import HERE, ROOT, replay


def lower_bound(trace, period):
    groups = [{i} for i in range(min(period,len(trace)))]
    for label in set(trace):
        indices = {i%period for i,c in enumerate(trace) if c==label}
        overlap = [g for g in groups if g & indices]
        groups = [g for g in groups if not g & indices]+[set.union(*overlap)]
    sizes = sorted(len({c for i,c in enumerate(trace) if i%period in g}) for g in groups)
    return sizes,sum(v//2 for v in sizes)


if __name__=='__main__':
    rng=Random(9971)
    for _ in range(2000):
        k=rng.randrange(1,20)
        chart=[rng.randrange(2*u+1) for u in range(k)]
        word=rng.choices(range(k),k=rng.randrange(3,36))
        trace=replay(chart,word+word[:rng.randrange(len(word)+1)])
        assert lower_bound(trace,len(word))[1]<=len(set(word))
    d=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    print(lower_bound(d['E2'][41:106],35))
