"""Grouped out-of-sample recency likelihood versus within-panel suffix Euler trails."""
from hashlib import sha256
from pathlib import Path
from random import Random
import json
import numpy as np

source=Path(__file__).parent.parent/"data/corpus.json"
rows=json.loads(source.read_bytes())["full"]
groups=[("E1","W1","E2"),("W2","E3","W3"),("E4","W4","E5")]
limits=[8,12,16,24,32]
short_weights=[0.125,0.25,0.5,0.75,1.]
middle_weights=[1.,0.25,0.5,0.75,1.5,2.]
grid=[(s,d,w) for s in short_weights for w in middle_weights for d in (limits[:1] if w==1 else limits)]
baseline=[i for i,(_,d,w) in enumerate(grid) if w==1]


def scores(row):
    last=np.full(83,-10000)
    features=[]
    for t,c in enumerate(row):
        if t==0:continue
        if t>=51:
            ages=t-last
            assert ages[c]!=1 and np.sum(ages==1)==1
            features.append(([np.sum((ages>=5)&(ages<=d)) for d in limits],
                             np.sum((ages>=2)&(ages<=4)),ages[c]))
        last[c]=t
    middle=np.array([v[0] for v in features])
    short=np.array([v[1] for v in features])
    actual=np.array([v[2] for v in features])
    # Relative to uniform over all 82 eyes other than the preceding eye.
    return np.array([(((actual>=2)&(actual<=4)).sum()*np.log2(s)
                    +((actual>=5)&(actual<=d)).sum()*np.log2(w)
                    -np.log2(1+(short*(s-1)+middle[:,limits.index(d)]*(w-1))/82).sum())
                    for s,d,w in grid])


def evaluate(data):
    all_scores={n:scores(r) for n,r in data.items()}
    result=[]
    for group in groups:
        train=sum(v for n,v in all_scores.items() if n not in group)
        test=sum(all_scores[n] for n in group)
        b=max(baseline,key=train.__getitem__)
        m=int(train.argmax())
        result.append(dict(group=group,short=grid[b],both=grid[m],short_bits=float(test[b]),
                           extra_bits=float(test[m]-test[b])))
    return result


def trail(row,rng):
    # Raw50 is the common join; raw51 is the first scored eye.
    suffix=row[50:]
    exits={}
    for a,b in zip(suffix,suffix[1:]):exits.setdefault(a,[]).append(b)
    for v in exits.values():rng.shuffle(v)
    stack=[suffix[0]];reverse=[]
    while stack:
        nxt=exits.get(stack[-1])
        if nxt:stack.append(nxt.pop())
        else:reverse.append(stack.pop())
    out=row[:50]+reverse[::-1]
    assert out[:51]==row[:51] and sorted(zip(out,out[1:]))==sorted(zip(row,row[1:]))
    return out


def plant(rng):
    data={}
    for n,r in rows.items():
        made=r[:51]
        for t in range(51,len(r)):
            weights=[1.]*83
            for age,c in reversed(list(enumerate(reversed(made[1:]),1))):
                weights[c]=0 if age==1 else 0.25 if age<=4 else 0.25 if age<=16 else 1.
            made.append(rng.choices(range(83),weights=weights,k=1)[0])
        data[n]=made
    return data


if __name__=="__main__":
    reports={}
    for label,data in [("eyes",rows),("plant",plant(Random(1995)))]:
        rng=Random(1995001)
        actual=evaluate(data)
        controls=[]
        for i in range(199):
            surrogate={n:trail(r,rng) for n,r in data.items()}
            fit=evaluate(surrogate)
            controls.append([sum(f[k] for f in fit) for k in ("short_bits","extra_bits")])
        total=np.sum([[f["short_bits"],f["extra_bits"]] for f in actual],axis=0)
        changes=[sum(x!=y for x,y in zip(surrogate[n],r)) for n,r in data.items()]
        reports[label]=dict(folds=actual,total_bits=total.tolist(),controls=controls,
                            changed_cells_last_control=changes,
                            at_least=np.sum(np.array(controls)>=total,axis=0).tolist(),
                            control_medians=np.median(controls,axis=0).tolist())
        print(label,total,reports[label]["at_least"],reports[label]["control_medians"],actual,flush=True)
    out=dict(results=reports,scored=sum(len(r)-51 for r in rows.values()),coordinates="All bodies supply history. Score raw[51,end). Whole group excluded during parameter fit. Prefix through raw50 and every within-panel directed pair preserved in Euler controls. Suffix longer motifs not fixed. Previous exposure retrospective; no language or actual plaintext.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
