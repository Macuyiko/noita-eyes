"""Does signed cyclic difference transfer to new directed edges in a new panel group?"""
from collections import Counter, defaultdict
from hashlib import sha256
import itertools
import json
from pathlib import Path
import random


def splits(panels):
    edges = [set((x,y) for row in panels[i:i+3] for x,y in zip(row[1:],row[2:]))
             for i in range(0,9,3)]
    result = []
    rng = random.Random(1848)
    for i,test in enumerate(edges):
        train = set.union(*(part for j,part in enumerate(edges) if i!=j))
        seen = {tuple(sorted(e)) for e in train}
        fresh = sorted(e for e in test if tuple(sorted(e)) not in seen)
        comparisons = []
        for (a,b),(c,d) in itertools.combinations(fresh,2):
            if len({a,b,c,d})<4:
                continue
            if tuple(sorted((a,d))) in seen or tuple(sorted((c,b))) in seen:
                continue
            comparisons.append((a,b,c,d))
        result.append((sorted(train),rng.sample(comparisons,min(1024,len(comparisons))),len(fresh)))
    return result


def score(folds,order):
    wins=[]
    for train,pairs,_ in folds:
        weight=[1]*83
        for a,b in train:
            weight[(order[b]-order[a])%83]+=1
        points=0
        for a,b,c,d in pairs:
            a,b,c,d=order[a],order[b],order[c],order[d]
            real=weight[(b-a)%83]*weight[(d-c)%83]
            cross=weight[(d-a)%83]*weight[(b-c)%83]
            points+=(real>cross)*2+(real==cross)
        wins.append(points)
    return wins


def assess(panels,number,seed):
    folds=splits(panels)
    identity=list(range(83))
    base=score(folds,identity)
    hist=Counter(v for p in panels for v in p[1:])
    buckets=defaultdict(list)
    for v in identity:buckets[hist[v]].append(v)
    edges=set((a,b) for row in panels for a,b in zip(row[1:],row[2:]))
    def peak(perm):
        counts=Counter((perm[b]-perm[a])%83 for a,b in edges)
        best=max(counts.values())
        return best,sorted(k for k,v in counts.items() if v==best)
    high,steps=peak(identity)
    controls={}
    for mode in ('global','same_count'):
        rng=random.Random(seed)
        dist=[]
        peaks=[]
        for _ in range(number):
            perm=identity[:]
            for group in ([identity] if mode=='global' else buckets.values()):
                for v,mapped in zip(group,rng.sample(group,len(group))):
                    perm[v]=mapped
            dist.append(sum(score(folds,perm)))
            peaks.append(peak(perm)[0])
        controls[mode]=dict(peak_ge=sum(v>=high for v in peaks),ge=sum(x>=sum(base) for x in dist),draws=number,
                            quantiles=[sorted(dist)[int((number-1)*f)] for f in (.025,.5,.975)])
    return dict(peak=high,steps=steps,points=base,comparisons=[len(p) for _,p,_ in folds],
                fresh_edges=[n for _,_,n in folds],controls=controls)


def main():
    source=Path(__file__).resolve().parents[1]/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    panels=[obj['full'][s] for s in obj['names']]
    def plant(broad):
        rng=random.Random(1848)
        tree={}
        plants=[]
        for p in panels:
            node=tree
            prev=31
            row=[p[0]]
            for x in p[1:]:
                if x not in node:
                    taken={v for v,_ in node.values()}|{prev}
                    legal=sorted(set(range(83))-taken)
                    step=(prev+(rng.randint(1,8) if broad else 7))%83
                    v=step if step in legal and rng.random()<(.5 if broad else .25) else rng.choice(legal)
                    node[x]=(v,{})
                prev,node=node[x]
                row.append(prev)
            plants.append(row)
        return plants
    narrow=plant(False)
    plants=plant(True)
    positive=assess(plants,999,1849)
    assert all(c['ge']<=9 for c in positive['controls'].values())
    return dict(target=assess(panels,999,1849),broad_plant=positive,narrow_plant=assess(narrow,999,1849),seed=1848,control_seed=1849,
                metric='two points per win; one per tie; body raw[1:end), folds consecutive triples',
                narrow_sha256=sha256(bytes(v for row in narrow for v in row)).hexdigest(),
                plant_sha256=sha256(bytes(v for row in plants for v in row)).hexdigest(),
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
