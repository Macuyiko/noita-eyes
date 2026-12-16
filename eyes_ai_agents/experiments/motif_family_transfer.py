"""Cross-panel-family test of motif-relative repeat predictions."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SIDES=[list(range(-8,0)),list(range(9,17))]


def read(data,sites):
    groups=[[],[]]
    for name,i in sites:
        if (name,i)==('W1',40):
            continue
        row=data[name]
        motif=list(dict.fromkeys(row[i:i+9]))
        assert len(motif)==6 and [motif.index(c) for c in row[i:i+9]]==[0,1,2,3,4,2,5,0,4]
        tags={d:motif.index(row[i+d]) if row[i+d] in motif else None for side in SIDES for d in side}
        groups[int(name=='E2')].append((name,i,tags,motif))
    return groups


def score(groups,shifts,detail=False):
    aligned=[]
    for group_id,group in enumerate(groups):
        block=[]
        for name,i,tags,motif in group:
            adjusted={}
            for offsets,shift in zip(SIDES,shifts):
                for j,d in enumerate(offsets):
                    adjusted[d]=tags[offsets[(j+group_id*shift)%len(offsets)]]
            block.append((name,i,adjusted,motif))
        aligned.append(block)
    calls=[]
    for train,test in (aligned,aligned[::-1]):
        for offsets in SIDES:
            for d in offsets:
                counts=Counter(p[2][d] for p in train)
                choices=[k for k,n in counts.items() if k is not None and n>=2]
                for k in choices:
                    for name,i,tags,motif in test:
                        calls.append(dict(panel=name,site=i,offset=d,raw=i+d,pred=motif[k],
                                          tag=k,correct=tags[d]==k))
    return calls if detail else sum(c['correct'] for c in calls)


def shared_pattern(rows,shifts=(0,0)):
    positions=list(range(-8,17))
    actual=[]
    for group_id,values in enumerate(rows):
        for row in values:
            mapping={d:d for d in positions}
            for offsets,shift in zip(SIDES,shifts):
                for i,d in enumerate(offsets):
                    mapping[d]=offsets[(i+group_id*shift)%8]
            actual.append({d:row[mapping[d]] for d in positions})
    conflicts=[]
    predictions=[]
    for i,j in itertools.combinations(positions,2):
        votes=sum(row[i]==row[j] for row in actual)
        if (i<0 or j>8) and all(row[i]==row[j] for row in actual[len(rows[0]):]):
            predictions.append(dict(pair=[i,j],hits=[row[i]==row[j] for row in actual[:len(rows[0])]]))
        if 0<votes<len(actual):
            conflicts.append((i,j))
    # Every mixed equality has to lose an endpoint for the patterns to agree.
    forced={j if 0<=i<9 else i for i,j in conflicts if 0<=i<9 or 0<=j<9}
    free=[(i,j) for i,j in conflicts if i not in forced and j not in forced]
    solutions=set()
    best=17
    def branch(remaining,deleted):
        nonlocal best
        if len(deleted)>best:return
        if not remaining:
            if len(deleted)<best:
                best=len(deleted)
                solutions.clear()
            solutions.add(tuple(sorted(deleted)))
            return
        for v in remaining[0]:
            branch([edge for edge in remaining if v not in edge],deleted|{v})
    branch(free,forced)
    assert all(all(i in cover or j in cover for i,j in conflicts) for cover in solutions)
    winners=sum(all(p["hits"][k] for p in predictions) for k in range(len(rows[0]))) if predictions else 0
    return dict(predictions=predictions,winners=winners,minimum=best,forced=sorted(forced),solutions=sorted(solutions),conflicts=conflicts)


def main():
    source=HERE.parent/'data/corpus.json'
    prev=HERE/'eye_distance_transfer.json'
    obj=json.loads(source.read_bytes())
    groups=read(obj['full'],json.loads(prev.read_bytes())['motif_sites'])
    calls=score(groups,(0,0),True)
    correct=sum(c['correct'] for c in calls)
    control=Counter(score(groups,x) for x in itertools.product(range(8),repeat=2))
    # Plant a named motif symbol in all contexts at the last left flank offset.
    fixture=[[ (n,i,{**tags,-1:2},motif) for n,i,tags,motif in group] for group in groups]
    expected=[c for c in score(fixture,(0,0),True) if c['offset']==-1]
    assert len(expected)==5 and all(c['correct'] for c in expected)
    for c in calls:
        observed=obj['full'][c['panel']][c['raw']]
        assert c['correct']==(observed==c['pred'])
        c['observed']=observed
    rows=[[{d:obj['full'][name][i+d] for d in range(-8,17)} for name,i,tags,motif in group]
          for group in groups]
    common=shared_pattern(rows)
    trials=[shared_pattern(rows,x) for x in itertools.product(range(8),repeat=2)]
    shifted=Counter(t['minimum'] for t in trials)
    exact=shared_pattern([[{d:2*d for d in range(-8,17)}],[{d:3*d for d in range(-8,17)}]])
    assert exact['minimum']==0
    extra={d:obj['full']['W1'][40+d] for d in range(-8,17)}
    extra_calls=[dict(offsets=[a,b],correct=extra[a]==extra[b],expected=extra[a],observed=extra[b])
                 for a,b in (x['pair'] for x in common['predictions'])]
    return dict(omitted_W1_early=extra_calls,all_calls_winner_control=sum(t["winners"]>0 for t in trials),common=common,shifted_minimum=shifted,calls=calls,correct=correct,control_hist=control,plant_checks=len(expected),
                metadata='raw0, full corpus; previously exposed. No W1 raw40 duplicate.',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        [source,prev,Path(__file__)]})


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
