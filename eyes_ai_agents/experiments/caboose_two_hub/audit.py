"""Independent all-bank exclusion via an uncovered W1 card class."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def classes(eyes, kept=range(26)):
    groups=[{x} for x in eyes]
    # Work on sets rather than the producer's union-find.
    groups=list({frozenset(g) for g in groups})
    for i in kept:
        x,y=eyes[i],eyes[i+30]
        touched=[g for g in groups if x in g or y in g]
        groups=[g for g in groups if x not in g and y not in g]
        groups.append(frozenset().union(*touched))
    return sorted(groups,key=lambda g:tuple(sorted(g)))


def check(eyes, active, kept=range(26)):
    locs=[i for i,x in enumerate(eyes) if x in active]
    if not locs:
        return "valid"
    groups=[]
    for i in locs:
        if i in kept:
            assert i+30 in locs
            groups.append({i,i+30})
    last={}
    for i in range(len(locs)):
        j=locs[i]
        x=eyes[j]
        if x in last:
            successor=last[x]+1
            if successor==i:
                return "double"
            groups.append({locs[successor],j})
        last[x]=i
    parts=[]
    for g in groups:
        touched=[p for p in parts if p & g]
        parts=[p for p in parts if not p & g]
        parts.append(g.union(*touched))
    owner={j:min(g) for g in parts for j in g}
    head_slots={}
    origin_map={}
    value_map={}
    hidden=-1
    for j in locs:
        head=owner.get(j,j)
        origin=head_slots.get(head,head)
        head_slots[head],hidden=hidden,origin
        x=eyes[j]
        if origin_map.setdefault(origin,x)!=x or value_map.setdefault(x,origin)!=origin:
            return "origin"
    return "valid"


def main():
    source=ROOT/"data/corpus.json"
    all_rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,all_rows.values()))==1036
    eyes=all_rows["W1"][40:96]
    assert len(eyes)==56
    blocks=classes(eyes)
    assert len(blocks)==19
    labels=[tuple(sorted(g)) for g in blocks]
    active=[1<<next(i for i,g in enumerate(blocks) if x in g) for x in eyes]
    ever_valid=0
    valid=0
    counts=Counter()
    for mask in range(1,1<<len(blocks)):
        chosen={x for x,bit in zip(eyes,active,strict=True) if bit&mask}
        verdict=check(eyes,chosen)
        counts[verdict]+=1
        if verdict=="valid":
            ever_valid |= mask
            valid+=1
    never=[labels[i] for i in range(len(labels)) if not ever_valid>>i&1]
    assert never and valid==79
    # Independently test the smaller obstruction for each uncovered class.
    for g in never:
        assert check(eyes,set(g))!="valid"
    print("W1",valid,"valid banks;",counts,"never covered",never)
    paths=(source,Path(__file__))
    payload=dict(classes=labels,never=never,counts=counts,scope=["W1",40,96],
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
