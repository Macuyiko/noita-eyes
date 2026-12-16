"""Cover enumeration plus exact class assignment decoding under specified starts."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import itertools
import json
from pathlib import Path
import random
import warnings
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from shuffle_cover import table

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(__file__).with_name('shuffle_cover.json')


def next_cover(rows,k,heads,excluded):
    n=len(rows[0])
    a=np.zeros((n+1+len(excluded),n))
    for row in [list(range(n)),*rows]:
        a[np.arange(n),row]=1
    a[n]=1
    for i,s in enumerate(excluded):
        a[n+1+i,s]=1
    bound=np.ones(n)
    bound[list(heads)]=0
    r=n-k
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        out=milp(np.zeros(n),integrality=np.ones(n),bounds=Bounds(np.zeros(n),bound),
                 constraints=LinearConstraint(a,[1]*n+[r]+[0]*len(excluded),
                                              [np.inf]*n+[r]+[r-1]*len(excluded)),
                 options={'threads':1,'time_limit':15.})
    if out.x is None:
        return ('exhausted' if out.status==2 else 'cap'),None
    reserve=[h for h,x in enumerate(out.x) if x>0.5]
    assert len(reserve)==r and not set(reserve)&heads and reserve not in excluded
    assert all(h in reserve or any(p[h] in reserve for p in rows) for h in range(n))
    return 'cover',reserve


def assignments(rows,reserve):
    options=[[-1] if h in reserve else [i for i,p in enumerate(rows) if p[h] in reserve]
             for h in range(len(rows[0]))]
    return itertools.product(*options)


def replay(ct,starts,rows,classes):
    positions=[list(map(deck.index,range(len(deck)))) for deck in starts]
    for t in range(max(map(len,ct))):
        for i,row in enumerate(ct):
            if t>=len(row):
                continue
            h=positions[i][row[t]]
            cls=classes[h]
            if cls<0:
                return t
            positions[i]=[rows[cls][x] for x in positions[i]]
    return None


def configs(perms,count):
    identity=list(range(len(perms[0])))
    return {'identity':[identity]*count,'fourth':[perms[3]]*count,'successive':perms[3:3+count]}


def trial(seed):
    source=json.loads(SOURCE.read_text())['results'][str(seed)]
    corpus=json.loads((ROOT/'data/corpus.json').read_text())
    full=[corpus['full'][n] for n in corpus['names']]
    perms=table(seed,83,12)
    rows=perms[:3]
    assert hashlib.sha256(bytes(itertools.chain.from_iterable(rows))).hexdigest()==source['key_sha256']
    report={}
    for mode,starts in configs(perms,len(full)).items():
        for reset in (0,1):
            ct=[r[reset:] for r in full]
            heads={deck.index(r[0]) for deck,r in zip(starts,ct)}
            excluded=[]
            tested=0
            best=-1
            witness=None
            status='cover cap'
            for _ in range(64):
                s,reserve=next_cover(rows,60,heads,excluded)
                if s!='cover':
                    status=s
                    break
                excluded.append(reserve)
                for cls in assignments(rows,set(reserve)):
                    tested+=1
                    fail=replay(ct,starts,rows,cls)
                    if fail is None:
                        status='fit'
                        witness=dict(reserve=reserve,classes=cls)
                        break
                    best=max(best,fail)
                if witness:
                    break
            report[f'{mode}/{reset}']=dict(status=status,covers=len(excluded),tables=tested,
                                           best_complete_layers=best,witness=witness)
    return seed,report


def checks(full,source):
    rng=random.Random(1391)
    for seed,r in list((int(s),v) for s,v in source.items() if v['status']=='yes')[:3]:
        perms=table(seed,83,12)
        rows=perms[:3]
        reserve=set(r['reserve'])
        cls=next(assignments(rows,reserve))
        for starts in configs(perms,9).values():
            ct=[]
            for start,shape in zip(starts,full):
                deck=start.copy()
                panel=[]
                for _ in shape:
                    h=rng.choice([x for x in range(83) if x not in reserve])
                    panel.append(deck[h])
                    new=deck.copy()
                    for old,dest in enumerate(rows[cls[h]]):
                        new[dest]=deck[old]
                    deck=new
                ct.append(panel)
            assert any(replay(ct,starts,rows,b) is None for b in assignments(rows,reserve))
    for seed in range(10):
        rows=table(seed+1,7,3)
        heads={seed%7}
        truth=[list(s) for s in itertools.combinations(range(7),3) if not set(s)&heads and
               all(h in s or any(p[h] in s for p in rows) for h in range(7))]
        got=[]
        while True:
            status,s=next_cover(rows,4,heads,got)
            if status=='exhausted':
                break
            assert s is not None
            got.append(s)
        assert sorted(got)==truth


if __name__=='__main__':
    corpus=ROOT/'data/corpus.json'
    source=json.loads(SOURCE.read_text())['results']
    checks(list(json.loads(corpus.read_text())['full'].values()),source)
    seeds=[int(s) for s,v in source.items() if v['status']=='yes']
    with ProcessPoolExecutor(max_workers=8) as pool:
        results=dict(pool.map(trial,seeds))
    print(Counter(v['status'] for rep in results.values() for v in rep.values()),flush=True)
    files=[corpus,SOURCE,SOURCE.with_suffix('.py'),Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='raw0/raw1 through each panel end, header-inclusive zero-based; elapsed layers across all panels',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
