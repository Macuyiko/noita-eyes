"""Randomize labels across the raw-25 cut subject to exact per-panel counts."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json

import numpy as np
from scipy.optimize import linear_sum_assignment

source = Path(__file__).parent.parent / "data/corpus.json"
rows = {n:np.array(r) for n,r in json.loads(source.read_bytes())["full"].items()}
cut = 25
groups = defaultdict(list)
for c in range(83):
    profile = tuple(int(np.count_nonzero(r[1:cut]==c)) for r in rows.values())
    groups[profile].append(c)
shuffle_groups = [g for profile,g in groups.items() if any(profile) and len(g)>1]
pair_specs = [("E1","W1",24,50),("E4","E5",20,43)]
identity = np.eye(83,dtype=bool)


def score(a,b,k,end):
    fixed = np.zeros(83,dtype=bool)
    fixed[a[1:k+1]] = True
    assert np.array_equal(a[1:k+1],b[1:k+1])
    blocked = (fixed[:,None] | fixed[None,:]) & ~identity
    for i,j in [(1,2),(2,1)]:
        length = min(len(a)-i,len(b)-j)
        blocked[a[i:i+length],b[j:j+length]] = True
    cost = np.zeros((83,83),dtype=int)
    np.add.at(cost,(a[cut:end],b[cut:end]),-1)
    cost[blocked] = 10000
    ii,jj = linear_sum_assignment(cost)
    if np.any(cost[ii,jj]>0):
        return None
    return end-cut+int(cost[ii,jj].sum())


def measure(data):
    return [score(data[n],data[m],k,end) for n,m,k,end in pair_specs]


target = measure(rows)
assert target==[2,3]
def calibrate(mode, shuffle_groups, seed):
    rng = np.random.default_rng(seed)
    counts = Counter()
    rejected = Counter()
    movement = Counter()
    for trial in range(10000):
        perm = np.arange(83)
        for g in shuffle_groups:
            perm[g] = rng.permutation(g)
        data = {n:np.r_[r[0],perm[r[1:cut]],r[cut:]] for n,r in rows.items()}
        if any(r[cut-1]==r[cut] for r in data.values()):
            rejected["seam double"]+=1
            continue
        if mode=="panel" and trial<100:
            assert all(np.array_equal(np.sort(r),np.sort(rows[n])) for n,r in data.items())
        vals = measure(data)
        if None in vals:
            rejected["no pairwise assignment"]+=1
            continue
        counts[tuple(vals)]+=1
        movement[int(np.count_nonzero(perm!=np.arange(83)))]+=1
    
    return dict(observed=target,budget=10000,seed=seed,eligible=sum(counts.values()),
                 joint_at_or_below=sum(v for (a,b),v in counts.items() if a<=2 and b<=3),
                 marginal_at_or_below=[sum(v for ab,v in counts.items() if ab[i]<=target[i]) for i in range(2)],
                 histogram={str(k):v for k,v in sorted(counts.items())},rejected=rejected,
                 moved_labels=movement,exchangeable_groups=shuffle_groups,
                 coordinates="All nine full panels. Raw[1,25) relabeled jointly under named strata. Raw[25,end) and raw0 untouched. Selection of windows retrospective. Pairwise assignment bounds only, without global witness search in either scoring arm.",
                 hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})

pooled = defaultdict(list)
for profile,g in groups.items():
    pooled[sum(profile)].extend(g)
arms = {"panel":shuffle_groups,"pooled":[g for k,g in pooled.items() if k and len(g)>1],"unrestricted":[list(range(83))]}
reports = {}
for i,(mode,strata) in enumerate(arms.items()):
    result = calibrate(mode,strata,1988+i)
    reports[mode] = result
    print(mode,{k:result[k] for k in ("eligible","joint_at_or_below","marginal_at_or_below","rejected","histogram")},flush=True)
Path(__file__).with_suffix(".json").write_text(json.dumps(reports,indent=2))
