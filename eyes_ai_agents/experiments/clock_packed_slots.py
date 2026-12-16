"""Whole-panel slot/phase propagation for the maximally occupied guarded +1/+2 clock."""
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
ALL=(1<<83)-1
ORD=sum(1<<p for p in range(2,83,2))

def rotate(mask,n):
    n%=83
    return ((mask<<n)&ALL)|(mask>>(83-n))

def slots(rows):
    # For a proposed slot p of eye c, the marked head can emit c iff phase=p.
    # An untracked eye cannot use the slot p, including via its marked head.
    domains=[]
    for c in range(83):
        domain=0
        for p in range(83):
            mark=1<<p
            ordinary=rotate(sum(1<<(-h%83) for h in range(2,83,2)),p)
            for row in rows:
                phases=1
                for eye in row:
                    if eye==c:
                        phases=rotate(phases&ordinary,1)|rotate(phases&mark,2)
                    else:
                        phases=rotate(phases,1)|rotate(phases&~mark,2)
                    if not phases:
                        break
                if not phases:
                    break
            else:
                domain|=mark
        domains.append(domain)
    return domains

def maximum(domains):
    owner={}
    def assign(c,seen):
        for p in range(83):
            if domains[c]>>p&1 and p not in seen:
                seen.add(p)
                if p not in owner or assign(owner[p],seen):
                    owner[p]=c
                    return True
        return False
    return sum(assign(c,set()) for c in sorted(range(83),key=lambda c:domains[c].bit_count()))

def case(rows,truth=None):
    domains=slots(rows)
    if truth is not None:
        assert all(domains[c]>>p&1 for p,c in enumerate(truth))
    return dict(matching=maximum(domains),empty=[i for i,d in enumerate(domains) if not d],
                remaining=sum(d.bit_count() for d in domains),domains=[hex(d) for d in domains])

def first_pair(rows):
    a,b=rows[0][:2]
    allowed=[rotate(sum(1<<(-h%83) for h in range(2,83,2)),p) for p in range(83)]
    starts=survivors=0
    for p in range(0,83,2):
        second=1+int(p==0)
        for h in range(0,83,2):
            q=(second+h)%83
            if q==p:
                continue
            starts+=1

            exceptional=(1<<p)|(1<<q)
            for row in rows:
                phases=1
                for c in row:
                    if c==a or c==b:
                        slot=p if c==a else q
                        phases=rotate(phases&allowed[slot],1)|rotate(phases&(1<<slot),2)
                    else:
                        phases=rotate(phases,1)|rotate(phases&~exceptional,2)
                    if not phases:
                        break
                if not phases:
                    break
            else:
                survivors+=1
    return dict(first_two_only=starts,whole_corpus=survivors,eyes=[a,b])
def main():
    source=HERE.parent/'data/corpus.json'
    rows=[r[1:] for r in json.loads(source.read_bytes())['full'].values()]
    rng=random.Random(1862)
    deck=rng.sample(range(83),83)
    plant=[]
    for row in rows:
        phase=0; panel=[]
        for _ in row:
            h=0 if rng.randrange(7)==0 else rng.randrange(2,83,2)
            panel.append(deck[(h+phase)%83])
            phase+=1+(h==0)
        plant.append(panel)
    control=[]
    for row in rows:
        mapping=rng.sample(range(83),83)
        control.append([mapping[c] for c in row])
    return dict(target=case(rows),pair={name:first_pair(group) for name,group in (("target",rows),("plant",plant),("control",control))},plant=case(plant,deck),control=case(control),
                frame='raw [1,end), common phase zero',seed=1862,
                plant_key=hashlib.sha256(bytes(deck)).hexdigest(),
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})

if __name__=='__main__':
    print(json.dumps(main()))

