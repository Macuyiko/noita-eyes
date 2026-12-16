"""Conditional label randomization for the three-block passage result."""
from collections import Counter, defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import random

from three_block_split import WINDOWS, solve


def count_fits(rows):
    maps=[list(zip(rows[a][s:e],rows[b][t:t+e-s])) for a,s,e,b,t in WINDOWS[:3]]
    counts=[int(solve(maps) is not None),0,0]
    for j,pairs in enumerate(maps):
        for t in range(len(pairs)):
            trial=maps.copy();trial[j:j+1]=[pairs[:t],pairs[t+1:]]
            counts[1]+=solve(trial) is not None
    for j,k in itertools.combinations(range(3),2):
        for x,y in itertools.product((.5,.25,.75),repeat=2):
            cuts={j:int(len(maps[j])*x),k:int(len(maps[k])*y)}
            trial=[]
            for h,pairs in enumerate(maps):
                if h in cuts:
                    t=cuts[h];trial.extend([pairs[:t],pairs[t+1:]])
                else:trial.append(pairs)
            counts[2]+=solve(trial) is not None
    return counts


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    row=rows['E2']
    others={tuple(r[i:i+4]) for name,r in rows.items() if name!='E2' for i in range(len(r)-3)}
    fixed={c for i in range(len(row)-3) if tuple(row[i:i+4]) in others for c in row[i:i+4]}
    groups=defaultdict(list)
    for c,f in sorted(Counter(row).items()):
        if c not in fixed:groups[f].append(c)
    actual=count_fits(rows)
    print('actual',actual,'fixed',len(fixed),'pool sizes',list(map(len,groups.values())),flush=True)
    # A global rename must preserve every fit count, including multiplicity.
    renamed={name:[(7*c+3)%83 for c in r] for name,r in rows.items()}
    assert count_fits(renamed)==actual
    # Reproduce the earlier physical positive at its named two cut points.
    prior=here/'three_block_split.json'
    earlier=json.loads(prior.read_bytes())
    assert actual[:2]==[0,0] and actual[2]>=sum(x['witness'] is not None for x in earlier['two'])
    controls=[]
    for seed in range(163100,163139):
        rng=random.Random(seed)
        perm=list(range(83))
        for pool in groups.values():
            for a,b in zip(pool,rng.sample(pool,len(pool))):perm[a]=b
        candidate=[perm[c] for c in row]
        assert Counter(candidate)==Counter(row) and all(perm[c]==c for c in fixed)
        controls.append(dict(seed=seed,fits=count_fits({**rows,'E2':candidate}),key_sha256=hashlib.sha256(bytes(perm)).hexdigest()))
    print('control hits', [sum(r['fits'][i]>0 for r in controls) for i in range(3)],'two histogram',Counter(r['fits'][2] for r in controls),flush=True)
    left=set(row[40:71]);right=set(row[75:106])
    strata=defaultdict(list)
    for f,pool in groups.items():
        for c in pool:strata[(f,c in left,c in right)].append(c)
    matched=[]
    for seed in range(163200,163239):
        rng=random.Random(seed)
        perm=list(range(83))
        for pool in strata.values():
            for a,b in zip(pool,rng.sample(pool,len(pool))):perm[a]=b
        candidate=[perm[c] for c in row]
        assert set(candidate[40:71])==left and set(candidate[75:106])==right
        matched.append(dict(seed=seed,fits=count_fits({**rows,"E2":candidate}),key_sha256=hashlib.sha256(bytes(perm)).hexdigest()))
    blocks=next(x["witness"]["blocks"] for x in earlier["two"] if x["witness"])
    pairs=list(zip(rows["E1"][34:50],rows["W1"][34:50]))
    transfer=[sum((q+(3,))[blocks[x]]==blocks[y] for x,y in pairs) for q in itertools.permutations(range(3))]
    print("stratified",Counter(x["fits"][2] for x in matched),"transfer",transfer,flush=True)
    winner=next(x for x in earlier["two"] if x["witness"])
    joint=[]
    for j,(a,s,e,b,t) in enumerate(WINDOWS):
        aligned=list(zip(rows[a][s:e],rows[b][t:t+e-s]))
        cut=winner["cuts"].get(str(j))
        joint.extend([aligned] if cut is None else [aligned[:cut],aligned[cut+1:]])
    joint_feasible=solve(joint) is not None
    files=[Path(__file__),here/'three_block_split.py',prior,corpus]
    here.joinpath('three_block_calibration.json').write_text(json.dumps(dict(actual=actual,controls=controls,matched=matched,transfer=transfer,joint_feasible=joint_feasible,fixed=sorted(fixed),groups=groups,
        coordinates='N1631 first three raw0 half-open windows, retrospective',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))

if __name__=='__main__':main()


