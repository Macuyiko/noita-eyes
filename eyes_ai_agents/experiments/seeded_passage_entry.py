"""Class-word constrained path embeddings across seeded H5 entry charts."""
import hashlib
import json
from pathlib import Path
import random
import numpy as np
from numba import njit
from shuffle_cover import table

ROOT=Path(__file__).resolve().parents[1]


def preparation(data,word,cls,rows,start=1):
    chart=np.arange(83)
    dom=np.ones((83,83),dtype=np.bool_)
    for t in range(start,50):
        j=word[t-1]
        if t==25:
            entry=chart.copy()
        if t==30:
            left=chart.copy()
        for name in ('E1','W1'):
            dom[data[name][t]] &= cls[chart]==j
        chart=rows[j,chart]
    return dom[:,np.argsort(entry)],left[np.argsort(entry)]


def components(a,b):
    f=dict(zip(a,b))
    assert len(set(f.values()))==len(f) and all(f[c]==d for c,d in zip(a,b))
    paths=[]
    visited=set()
    for first in [*sorted(set(f)-set(f.values())),*sorted(f)]:
        if first in visited:
            continue
        path=[]
        c=first
        while c not in visited:
            visited.add(c)
            path.append(c)
            if c not in f:
                break
            c=f[c]
        paths.append((path,c in f and f[path[-1]]==first))
    paths.sort(key=lambda p:-len(p[0]))
    labels=np.full((len(paths),83),-1,np.int64)
    closed=[]
    for i,(p,loop) in enumerate(paths):
        labels[i,:len(p)]=p
        closed.append(loop)
    return labels,np.array(closed)


@njit
def scan(rows,cls,base,left,gap,labels,closed,known_code):
    reached=np.zeros(len(labels)+2,np.int64)
    known_pass=False
    survivors=[]
    for code in range(3**len(gap)):
        value=code
        dom=base.copy()
        state=np.arange(83)
        ok=True
        for c in gap:
            j=value%3
            value//=3
            available=False
            for x in range(83):
                dom[c,x] &= cls[state[x]]==j
                available |= dom[c,x]
                state[x]=rows[j,state[x]]
            if not available:
                ok=False
                break
        if not ok:
            continue
        reached[0]+=1
        inv=np.empty(83,np.int64)
        for x,y in enumerate(state):
            inv[y]=x
        mapping=inv[left]
        for i,path in enumerate(labels):
            success=False
            for x in range(83):
                y=x
                valid=True
                for offset,c in enumerate(path):
                    if c<0:
                        break
                    if not dom[c,y] or (offset>0 and y==x):
                        valid=False
                        break
                    y=mapping[y]
                if valid and (not closed[i] or y==x):
                    success=True
                    break
            if not success:
                ok=False
                break
            reached[i+1]+=1
        if ok:
            survivors.append(code)
            known_pass |= code==known_code
    return reached,known_pass,survivors


if __name__=='__main__':
    corpus=ROOT/'data/corpus.json'
    source=Path(__file__).with_name('seeded_stutter_sync.json')
    w=json.loads(source.read_text())['witness']
    data=json.loads(corpus.read_text())['full']
    rows=np.array(table(int(w['seed']),83,3))
    cls=np.array(w['classes'])
    dom,left=preparation(data,w['word'],cls,rows)
    rng=random.Random(1394)
    deck=w['deck'].copy()
    def emit(h):
        c=deck[h]
        deck[:]=np.array(deck)[np.argsort(rows[cls[h]])].tolist()
        return c
    for h in w['heads'][1][:24]:
        emit(h)
    legal=np.flatnonzero(cls>=0).tolist()
    heads=rng.choices(legal,k=10)
    plant=[emit(h) for h in heads+w['heads'][1][29:49]]
    known=sum(int(cls[h])*3**i for i,h in enumerate(heads))
    results={}
    for name,segment in [('plant',plant),('eyes',data['E2'][25:55])]:
        p,loops=components(data['W1'][30:50],segment[10:])
        count,found,passed=scan(rows,cls,dom,left,np.array(segment[:10]),p,loops,known)
        if name=='plant':
            assert found
        results[name]=dict(gap_nonempty=int(count[0]),passed=passed,components=p.tolist(),loop=loops.tolist())
        print(name,count[0],len(passed))
        if name=='eyes':
            loose,late_left=preparation(data,w['word'],cls,rows,25)
            assert np.array_equal(left,late_left)
            counts,_,codes=scan(rows,cls,loose,left,np.array(segment[:10]),p,loops,-1)
            results['free_entry_25']=dict(gap_nonempty=int(counts[0]),passed=codes)
            print('free entry at25',len(codes))
    files=[source,corpus,Path(__file__),Path(__file__).with_name('shuffle_cover.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='raw zero-based header-inclusive, common reset raw1, E1/W1 raw1:50 fitted class word; H5 W1[30:50) E2[35:55)',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
