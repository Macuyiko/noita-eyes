"""Transfer of N1849's frozen distance profiles to disjoint 26-cell alignments."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
from eye_distance_predictions import HERE,exam


def choose(data,used):
    size=26
    segments=[]
    for name,p in data.items():
        for i in range(1,len(p)-size+1):
            cells={(name,t) for t in range(i,i+size)}
            if cells & used:
                continue
            row=p[i:i+size]
            ids={}
            signature=tuple(ids.setdefault(v,len(ids)) for v in row)
            if sum(n>=2 for n in Counter(row).values())>=3:
                segments.append((signature,name,i,row))
    groups={}
    for sig,name,i,row in segments:
        groups.setdefault(sig,[]).append((name,i,row))
    options=[]
    for group in groups.values():
        for index,(a,i,u) in enumerate(group):
            for b,j,v in group[index+1:]:
                if a==b and abs(i-j)<size or any(x==y for x,y in zip(u,v)):
                    continue
                count=Counter(u)
                if sum(n==1 for n in count.values())<4:continue
                options.append((-sum(n>=2 for n in count.values()),a,i,b,j))
    chosen=[]
    for _,a,i,b,j in sorted(options):
        cells={(a,i+k) for k in range(size)}|{(b,j+k) for k in range(size)}
        if not cells & used:
            used.update(cells)
            chosen.append((a,i,b,j,size))
            if len(chosen)==6:break
    return chosen,len(options)


def evaluate(windows,hist):
    identity=list(range(83))
    base=exam(windows,identity)
    def metrics(values):
        return [v for part in (values[:1],values[1:]) for v in (
                sum(x['points'] for x in part),sum(x['tie_adjusted_top'] for x in part))]
    scores=metrics(base)
    controls={}
    for mode in ('global','same_count'):
        rng=random.Random(1850)
        groups=[identity] if mode=='global' else [[v for v in identity if hist[v]==n] for n in sorted(set(hist.values()))]
        ge=[0]*4
        for _ in range(999):
            order=identity[:]
            for group in groups:
                for v,m in zip(group,rng.sample(group,len(group))):
                    order[v]=m
            for i,trial in enumerate(metrics(exam(windows,order))):
                ge[i]+=trial+1e-10>=scores[i]
        controls[mode]=ge
    return dict(base=base,controls=controls)


def main():
    source=HERE.parent/'data/corpus.json'
    prev=HERE/'eye_distance_predictions.json'
    data=json.loads(source.read_bytes())['full']
    w1=('W1',34,'W1',64,26)
    used=set()
    for a,i,b,j,n in [*json.loads(prev.read_bytes())['windows'],w1]:
        used.update((a,i+k) for k in range(n))
        used.update((b,j+k) for k in range(n))
    more,count=choose(data,used)
    names=[w1,*more]
    windows=[]
    for a,i,b,j,n in names:
        edges=Counter(zip(data[a][i:i+n],data[b][j:j+n],strict=True))
        assert len(edges)==len({x for x,y in edges})==len({y for x,y in edges})
        windows.append(edges)
    hist=Counter(v for p in data.values() for v in p)
    # A common coordinate permutation of the second labels is an exact isometry.
    def convert(x):
        h,m,l=x//25,x//5%5,x%5
        return 25*((h+1)%3 if h<3 else h)+5*({2:3,3:2}.get(m,m))+((l+1)%3 if l<3 else l)
    plants=[Counter({(x,convert(x)):n for (x,y),n in entries.items()}) for entries in windows]
    positive=evaluate(plants,hist)
    assert positive['controls']['global'][0]==0
    def shape(row):
        return tuple(row.index(v) for v in row)
    motif=shape(data['E1'][40:49])
    motif_sites=[[name,i] for name,p in data.items() for i in range(len(p)-8)
                 if shape(p[i:i+9])==motif]
    return dict(motif=motif,motif_sites=motif_sites,windows=names,available=count,target=evaluate(windows,hist),plant=positive,
                plant_key_sha256=hashlib.sha256(bytes(convert(v) for v in range(83))).hexdigest(),seed=1850,coordinates='raw0 half-open',
                metrics=['W1 rank','W1 top','additional rank','additional top'],
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        [source,prev,HERE/'eye_distance_predictions.py',Path(__file__)]})


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
