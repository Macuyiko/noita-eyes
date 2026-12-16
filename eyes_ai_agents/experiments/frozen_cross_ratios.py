"""Can three repeated eye correspondences predict an untrained numeric partner?"""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random

P=83
INV=[0]+[pow(i,-1,P) for i in range(1,P)]
ROOT=Path(__file__).resolve().parents[1]
CORES=[('H1','E2',39,'E2',74,32),('H3','E4',68,'W4',71,34),('H5','W1',29,'E2',34,28),('E4/E5','E4',57,'E5',58,33)]


def maps(pairs):
    # For source (u,v,w), z=(x-u)(v-w)/((x-w)(v-u)) sends it to (0,1,infinity).
    for (u,a),(v,b),(w,c) in itertools.combinations(pairs,3):
        m=(v-w)*(b-a)%P
        n=(v-u)*(b-c)%P
        yield ((m*c-n*a)%P,(-u*m*c+w*n*a)%P,(m-n)%P,(w*n-u*m)%P)


def apply(row,x):
    a,b,c,d=row;bottom=(c*x+d)%P
    return (a*x+b)*INV[bottom]%P if bottom else P


def score(windows,order):
    stats=[]
    for anchors,tests in windows:
        train=[(order[x],order[y]) for x,y in anchors]
        queries=[(order[x],order[y]) for x,y in tests]
        best=-1;models=set()
        for row in maps(train):
            scale=INV[next(v for v in row if v)]
            row=tuple(v*scale%P for v in row)
            if row in models:continue
            points=sum(apply(row,x)==y for x,y in train)
            if points>best:models=set();best=points
            if points==best:models.add(row)
        top=0.;unanimous=0;calls=0
        for x,y in queries:
            votes=Counter(apply(m,x) for m in models)
            peak=max(votes.values());choices=[v for v in votes if votes[v]==peak]
            if y in choices:top+=1/len(choices)
            if len(votes)==1:
                calls+=1;unanimous+=y in votes
        stats.append(dict(train=len(train),test=len(queries),anchor_support=best,tied_maps=len(models),
                          top_credit=top,unanimous_calls=calls,unanimous_hits=unanimous))
    return stats


def evaluate(windows,hist):
    identity=list(range(P))
    measured=score(windows,identity)
    value=sum(v['top_credit'] for v in measured)
    out={}
    for mode in ('global','frequency'):
        rng=random.Random(1909)
        groups=[identity] if mode=='global' else [[c for c in identity if hist[c]==n] for n in sorted(set(hist.values()))]
        marks=[]
        for _ in range(999):
            order=identity.copy()
            for group in groups:
                for x,y in zip(group,rng.sample(group,len(group))):order[x]=y
            marks.append(sum(v['top_credit'] for v in score(windows,order)))
        out[mode]=dict(at_least=sum(v+1e-12>=value for v in marks),mean=sum(marks)/len(marks),maximum=max(marks))
    return dict(windows=measured,pooled_credit=value,controls=out)


if __name__=='__main__':
    source=ROOT/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    hist=Counter(itertools.chain.from_iterable(rows.values()));windows=[];plants=[]
    rng=random.Random(37)
    for name,p,i,q,j,n in CORES:
        a=rows[p][i:i+n];b=rows[q][j:j+n]
        edges=Counter(zip(a,b))
        assert len(edges)==len(set(a))==len(set(b))
        anchors=[e for e,count in edges.items() if count>1];tests=[e for e,count in edges.items() if count==1]
        assert len(anchors)>=3
        windows.append((anchors,tests))
        while True:
            row=tuple(rng.randrange(P) for _ in range(4))
            if row[2] and (row[0]*row[3]-row[1]*row[2])%P and all(apply(row,x)<P for x,y in edges):break
        plant=([(x,apply(row,x)) for x,y in anchors],[(x,apply(row,x)) for x,y in tests])
        assert all(apply(m,x)==y for m in maps(plant[0]) for x,y in plant[0]+plant[1])
        plants.append(plant)
    obs=evaluate(windows,hist);control=evaluate(plants,hist)
    assert control['pooled_credit']==sum(len(q) for _,q in plants)
    print(obs,control['controls'])
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(observed=obs,plant=control,windows=CORES,
        coordinates='raw0, window starts then lengths; repeated pairs train, singleton pairs scored once per window',sha256={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (source,p)})))
