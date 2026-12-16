"""Audit motif ties for a constant label permutation with universal no-doubles."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random


def index(data):
    events=defaultdict(list)
    for name,row in data.items():
        for i in range(1,len(row)):
            for j in range(i+1,len(row)):
                events[row[i],row[j],j-i].append([name,i,j])
    return events


def screen(data):
    events=index(data)
    cases=[]
    for panel,left,right in [('E1',40,68),('W1',40,70),('E2',45,80)]:
        row=data[panel]
        for offset in range(9):
            i,j=left+offset,right+offset
            a,b=row[i],row[j]
            witnesses=[entry for gap in (j-i-1,j-i+1) for entry in events.get((a,b,gap),())]
            cases.append(dict(panel=panel,offset=offset,i=i,j=j,labels=[a,b],witnesses=witnesses))
    return cases


def main():
    source=Path(__file__).resolve().parents[1]/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    data=obj['full']
    cases=screen(data)
    assert data['E1'][46]==data['W1'][74]==13 and data['E1'][74]==data['W1'][44]==19
    rng=random.Random(1852)
    order=rng.sample(range(83),83)
    cycles=[order[:29],order[29:70],order[70:]]
    perm={c:cycle[(i+1)%len(cycle)] for cycle in cycles for i,c in enumerate(cycle)}
    sites={c:(cycle,i) for cycle in cycles for i,c in enumerate(cycle)}
    enc={}
    heads={}
    for name,row in data.items():
        init=rng.randrange(83)
        legal=[c for cycle in cycles for c in cycle[:len(cycle)-1:2]]
        assert not set(legal)&{perm[c] for c in legal}
        word=rng.choices(legal,k=len(row))
        heads[name]=word
        enc[name]=[sites[c][0][(sites[c][1]+init+t)%len(sites[c][0])] for t,c in enumerate(word)]
    idx=index(enc)
    checked=0
    for name,row in enc.items():
        for i in range(1,len(row)):
            for j in range(i+1,len(row)):
                if heads[name][i]==heads[name][j]:
                    assert all((row[i],row[j],d) not in idx for d in [j-i-1,j-i+1])
                    checked+=1
    return dict(cases=cases,period_if_both=[n for n in range(1,84) if 58%n==0 and 28%n!=0],
                positive_checks=checked,plant_seed=1852,key_sha256=sha256(bytes(perm[i] for i in range(83))).hexdigest(),
                coordinates=obj['coordinates'],hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
