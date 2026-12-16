"""Can repeated correspondences identify omitted singleton partners by eye distances?"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
DIGITS=[(i//25,i//5%5,i%5) for i in range(83)]
DIST=[[sum(x!=y for x,y in zip(a,b)) for b in DIGITS] for a in DIGITS]


def exam(windows,order):
    results=[]
    for entries in windows:
        anchors=[(order[x],order[y]) for (x,y),n in entries.items() if n>1]
        single=[(order[x],order[y]) for (x,y),n in entries.items() if n==1]
        points=0
        top=0
        for x,y in single:
            ranks={v:sum(DIST[x][a]==DIST[v][b] for a,b in anchors) for _,v in single}
            points+=sum(2*(ranks[y]>value)+(ranks[y]==value) for v,value in ranks.items() if v!=y)
            if ranks[y]==max(ranks.values()):
                top+=1/sum(z==ranks[y] for z in ranks.values())
        results.append(dict(anchors=len(anchors),singletons=len(single),points=points,
                            maximum=2*len(single)*(len(single)-1),tie_adjusted_top=top))
    return results


def assess(windows,hist):
    identity=list(range(83))
    base=exam(windows,identity)
    score=sum(x['points'] for x in base)
    controls={}
    for mode in ('global','same_frequency'):
        rng=random.Random(1849)
        groups=[identity] if mode=='global' else [[v for v in identity if hist[v]==n] for n in set(hist.values())]
        values=[]
        best_trials=[]
        for _ in range(999):
            order=identity[:]
            for group in groups:
                for v,mapped in zip(group,rng.sample(group,len(group))):
                    order[v]=mapped
            trial=exam(windows,order)
            values.append(sum(x['points'] for x in trial))
            best_trials.append(max(x['points']/x['maximum'] for x in trial))
        controls[mode]=dict(ge=sum(v>=score for v in values),draws=len(values),
                            median=sorted(values)[499],
                            best_window_ge=sum(v>=max(x['points']/x['maximum'] for x in base) for v in best_trials))
    return dict(base=base,controls=controls)


def main():
    source=HERE.parent/'data/corpus.json'
    relations=HERE.parent/'data/relations.json'
    data=json.loads(source.read_bytes())['full']
    hist=Counter(v for p in data.values() for v in p)
    # First longest stored window per panel pair. Only three distinct
    # mapping tasks in the score; their overlaps remain in every target control.
    windows=[]
    names=[]
    seen=set()
    for a,i,b,j,n in sorted(json.loads(relations.read_bytes())['windows'],key=lambda x:-x[4]):
        if (a,b) in seen:continue
        seen.add((a,b))
        entries=Counter(zip(data[a][i:i+n],data[b][j:j+n],strict=True))
        assert len(entries)==len(dict(entries.keys()))==len({v for _,v in entries})
        names.append([a,i,b,j,n])
        windows.append(entries)
    e2=next(w for w,n in zip(windows,names) if n[0]==n[2]=='E2')
    identity=list(range(83))
    loo=[]
    for edge,n in e2.items():
        if n>1:
            subset=e2.copy()
            del subset[edge]
            loo.append([*edge,exam([subset],identity)[0]['points']])
    panel=data['E2']
    flanks=[]
    for sites in (range(31,39),range(71,79)):
        # E2's aligned cells are 35 positions apart. Exclude all raw cells
        # used by either side of the training window and all fitted labels
        # on their respective sides. No assumption of equal plaintext here.
        used=set(range(39,71))|set(range(74,106))
        extended=[(panel[t],panel[t+35]) for t in sites if t not in used and t+35 not in used
                  and all(panel[t]!=a and panel[t+35]!=b for a,b in e2)]
        filtered=[(a,b) for a,b in extended if sum(x==a or y==b for x,y in extended)==1]
        task=Counter({edge:n for edge,n in e2.items() if n>1})
        task.update(filtered)
        unused=set(range(83))-{b for _,b in e2}
        ranks=[]
        for x,y in filtered:
            scores={v:sum(DIST[x][a]==DIST[v][b] for (a,b),n in e2.items() if n>1) for v in unused}
            ranks.append(dict(better=sum(z>scores[y] for z in scores.values()),
                              tied=sum(z==scores[y] for z in scores.values()),size=len(scores)))
        flanks.append(dict(unused_label_ranks=ranks,sites=[sites.start,sites.stop],eligible=filtered,
                           metrics=exam([task],identity)[0]))
    maps=[]
    for i,entries in enumerate(windows):
        def change(x):
            h,m,l=DIGITS[x]
            # Coordinate permutations restricted to keep the 83-symbol support.
            return 25*((h+i+1)%3 if h<3 else h)+5*({2:3,3:2}.get(m,m))+((l+i+1)%3 if l<3 else l)
        maps.append(Counter({(x,change(x)):n for (x,_),n in entries.items()}))
    positive=assess(maps,hist)
    assert all(c['ge']==0 for c in positive['controls'].values())
    return dict(e2_leave_one_anchor_out=loo,e2_flanks=flanks,target=assess(windows,hist),plant=positive,windows=names,
                coords='full raw0 [start,start+length)',seed=1849,
                plant_maps_sha256=hashlib.sha256(str([sorted(m.items()) for m in maps]).encode()).hexdigest(),
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,relations,Path(__file__)]})


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
