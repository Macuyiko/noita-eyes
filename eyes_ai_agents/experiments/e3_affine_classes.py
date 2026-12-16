"""Screen fixed 83-slot affine rows with free head positions and entry deck."""
import hashlib
import itertools
import json
import random
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).parent
MOD = 83
INV = np.array([0] + [pow(x,-1,MOD) for x in range(1,MOD)])


def representatives():
    for a,b in itertools.product(range(1,83),repeat=2):
        if a != 1:
            yield (a,0,b,0)
            yield (a,0,b,1)
        elif b != 1:
            yield (1,0,b,0)
            yield (1,1,b,0)
        else:
            yield (1,0,1,0)
            yield (1,0,1,1)
            for d in range(83):
                yield (1,1,1,d)


@njit
def root(par,scale,shift,x):
    a,b=1,0
    while par[x]!=x:
        b=(a*shift[x]+b)%83
        a=a*scale[x]%83
        x=par[x]
    return x,a,b


@njit
def prefix(key,p,g,ct):
    # Head h and original slot v of the emitted label satisfy h = m*v+k.
    # Maintain each connected component as affine functions of one free slot.
    nodes=83+len(g)
    par=np.arange(nodes)
    scale=np.ones(nodes,np.int64)
    shift=np.zeros(nodes,np.int64)
    pinned=np.full(nodes,-1)
    m,k=1,0
    for i in range(len(p)):
        h,a,b=root(par,scale,shift,83+p[i])
        v,c,d=root(par,scale,shift,ct[i])
        # hRoot = slope * vRoot + offset
        slope=INV[a]*m*c%83
        offset=INV[a]*(m*d+k-b)%83
        if h==v:
            if slope==1:
                if offset!=0:return i
            else:
                val=offset*INV[(1-slope)%83]%83
                if pinned[v]>=0 and pinned[v]!=val:return i
                pinned[v]=val
        else:
            if pinned[h]>=0:
                val=(pinned[h]-offset)*INV[slope]%83
                if pinned[v]>=0 and pinned[v]!=val:return i
                pinned[v]=val
            par[h]=v
            scale[h],shift[h]=slope,offset
        # Identity rows always admit the degenerate assignment of all slots to
        # one point. Enforce distinctness whenever positions become pinned.
        if pinned[v]>=0:
            for side in range(2):
                occupied=np.zeros(83,np.bool_)
                for x in range(83 if side else 0,nodes if side else 83):
                    r,coef,const=root(par,scale,shift,x)
                    if pinned[r]>=0:
                        z=(coef*pinned[r]+const)%83
                        if occupied[z]:return i
                        occupied[z]=True
        if i>0 and ct[i]!=ct[i-1] and p[i]==p[i-1] and key[2*g[p[i-1]]]==1 and key[2*g[p[i-1]]+1]==0:
            return i
        j=2*g[p[i]]
        m,k=key[j]*m%83,(key[j]*k+key[j+1])%83
    # Also detect forced coincidences of two unpinned expressions.
    for low,high in ((0,83),(83,nodes)):
        seen=set()
        for x in range(low,high):
            expr=root(par,scale,shift,x)
            if expr in seen:return len(p)-1
            seen.add(expr)
    return len(p)


@njit
def scan(keys,p,g,ct):
    return np.array([prefix(key,p,g,ct) for key in keys])


def predict(k,p,g,training):
    # Independently solve the training graph by trying all 83 origins per
    # component. Only use head and card coordinates fixed by the training data.
    graph={}
    transforms=[]
    m,b=1,0
    for i,h in enumerate(p):
        transforms.append((m,b))
        if i<len(training):
            v=training[i]
            head=83+h
            graph.setdefault(v,[]).append((head,m,b))
            graph.setdefault(head,[]).append((v,INV[m],-INV[m]*b))
        j=2*g[h]
        m,b=k[j]*m%83,(k[j]*b+k[j+1])%83
    todo=set(graph)
    fixed={}
    while todo:
        start=min(todo)
        fits=[]
        for origin in range(83):
            values={start:origin}
            stack=[start]
            consistent=True
            while stack and consistent:
                v=stack.pop()
                for w,a,b in graph[v]:
                    val=(a*values[v]+b)%83
                    if w not in values:
                        values[w]=val
                        stack.append(w)
                    elif values[w]!=val:
                        consistent=False
                        break
            if consistent and all(len(s)==len(set(s)) for s in
                                  [[val for v,val in values.items() if (v>=83)==side] for side in (0,1)]):
                fits.append(values)
        assert fits
        todo.difference_update(fits[0])
        for v,val in fits[0].items():
            if all(f[v]==val for f in fits):fixed[v]=val
    slots={x:v for v,x in fixed.items() if v<83}
    out=[]
    for i in range(len(training),len(p)):
        m,b=transforms[i]
        h=83+p[i]
        out.append(slots.get((fixed[h]-b)*INV[m]%83) if h in fixed else None)
    return out


def main():
    source=HERE/'e3_class_distinctions.json'
    corpus=HERE.parent/'data/corpus.json'
    prior=json.loads(source.read_bytes())
    chars=prior['letters']
    p=np.array([chars.index(c) for c in prior['word']])
    ct=np.array(json.loads(corpus.read_bytes())['full']['E3'])
    keys=np.array(list(representatives()))
    rng=random.Random(prior['seed'])
    groups=[np.array([rng.randrange(2) for _ in chars]) for _ in range(256)]
    # Plant on the same text with a shuffled deck and unknown distinct heads.
    g=groups[0]
    deck=np.array(rng.sample(range(83),83))
    heads=np.array(rng.sample(range(83),len(chars)))
    k=(7,0,11,1)
    current=deck.copy()
    plant=[]
    for h in p:
        plant.append(current[heads[h]])
        a,b=k[2*g[h]:2*g[h]+2]
        current[(a*np.arange(83)+b)%83]=current.copy()
    train=scan(keys,p[:100],g,np.array(plant[:100]))
    train_keys=keys[train==100]
    assert train_keys.tolist()==[list(k)]
    assert prefix(np.array(k),p,g,np.array(plant))==len(p)
    predictions=predict(train_keys[0],p,g,plant[:100])
    assert any(x is not None for x in predictions)
    assert all(x is None or x==y for x,y in zip(predictions,plant[100:],strict=True))
    for key in [keys[0],keys[-1],*keys[rng.sample(range(len(keys)),64)]]:
        cur=deck.copy()
        vals=[]
        for h in p:
            vals.append(cur[heads[h]])
            a,b=key[2*g[h]:2*g[h]+2]
            cur[(a*np.arange(83)+b)%83]=cur.copy()
        assert prefix(key,p,g,np.array(vals))==len(p)
    results={}
    sparse=[np.array([int(i in chosen) for i in range(len(chars))]) for size in range(4)
            for chosen in itertools.combinations(range(len(chars)),size)]
    for name,row in [('target',ct),('rotation',np.roll(ct,-68))]:
        survivors=[]
        for i,grp in enumerate(groups+sparse):
            lengths=scan(keys,p,grp,row)
            survivors.extend((i,keys[j].tolist()) for j in np.flatnonzero(lengths==len(p)))
        results[name]=survivors
    out=dict(results=results,rows=len(keys),assignments=len(groups),plantTrainingKeys=train_keys.tolist(),
             sparseAssignments=len(sparse),
             plantPredictions=[None if x is None else int(x) for x in predictions],
             plantKeyHash=hashlib.sha256(deck.tobytes()+heads.tobytes()+bytes(k)+g.tobytes()).hexdigest(),
             scope='E3 raw[0,137), source literal[41,178); retrospective, relaxation allows unforced slot collisions',
             hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [source,corpus,Path(__file__)]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(len(keys),len(train_keys),{n:len(v) for n,v in results.items()})


if __name__=='__main__':
    main()
