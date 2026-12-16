"""Necessary orbit packing for a universal no-double label clock, no plaintext ties."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random


def available(data):
    # Signed time differences observed between card pairs, within each panel only.
    gaps=defaultdict(set)
    for row in data.values():
        for i in range(1,len(row)):
            for j in range(i+1,len(row)):
                gaps[row[i],row[j]].add(j-i)
                gaps[row[j],row[i]].add(i-j)
    live=[[] for _ in range(83)]
    for length in range(2,84):
        if any(len({v for v in row[1:]})>83 for row in data.values()):
            raise ValueError('invalid card')
        eligible=[c for c in range(83) if not any(t%length in (1,length-1) for t in gaps[c,c])]
        if len(eligible)<length:continue
        for anchor in eligible:
            masks=[[] for _ in range(length)]
            for c in eligible:
                if c==anchor:continue
                blocked={(t+sign)%length for t in gaps[anchor,c] for sign in (-1,1)}
                for s in range(1,length):
                    if s not in blocked:masks[s].append(c)
            owner={}
            def place(s,seen):
                for c in masks[s]:
                    if c in seen:continue
                    seen.add(c)
                    if c not in owner or place(owner[c],seen):
                        owner[c]=s
                        return True
                return False
            if all(place(s,set()) for s in sorted(range(1,length),key=lambda s:len(masks[s]))):
                live[anchor].append(length)
    return live


def main():
    source=Path(__file__).resolve().parents[1]/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    data=obj['full']
    rng=random.Random(1852)
    order=rng.sample(range(83),83)
    cycles=[order[:29],order[29:70],order[70:]]
    ct={}
    for name,p in data.items():
        phase=rng.randrange(83)
        legal=[(cycle,i) for cycle in cycles for i in range(0,len(cycle)-1,2)]
        ct[name]=[cycle[(phase+t+i)%len(cycle)] for t,(cycle,i) in enumerate(rng.choices(legal,k=len(p)))]
    plant=available(ct)
    assert all(len(cycle) in plant[c] for cycle in cycles for c in cycle)
    live=available(data)
    # Exact partitions respecting sizes and per-label orbit-length domains only.
    domains={k:sum(1<<i for i,v in enumerate(live) if k in v) for k in range(2,84)}
    from collections import Counter
    counts=Counter()
    examples={}
    def pack(remaining,lo,parts,subset_caps,union):
        if not remaining:
            key=max(parts)
            counts[key]+=1
            examples.setdefault(key,parts)
            return
        for k in range(lo,remaining+1):
            labels=domains[k]
            if labels.bit_count()<k:continue
            updated=dict(subset_caps)
            for mask,capacity in subset_caps.items():
                m=mask|labels
                needed=capacity+k
                if m.bit_count()<needed:break
                updated[m]=max(updated.get(m,0),needed)
            else:
                entire=union|labels
                if remaining==k and entire.bit_count()<83:continue
                pack(remaining-k,k,parts+[k],updated,entire)
    pack(83,2,[],{0:0},0)
    return dict(domains=live,cycle_type_count=sum(counts.values()),by_largest=counts,examples=examples,
                plant_true_lengths_kept=83,seed=1852,
                plant_key_sha256=sha256(bytes(order)).hexdigest(),coordinates=obj['coordinates'],
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
