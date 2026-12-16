import hashlib
import itertools
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'three_slot_common_opening'
GAP=BASE/'three_slot_gap_disagreements'
CORPUS=HERE.parents[1]/'data/corpus.json'
sys.path.insert(0,str(PRIOR))
from audit import load, read, transports


def sha(body):
    return hashlib.sha256(body).hexdigest()


@njit
def fitness(pivot,rows,lengths,chart,break_raw):
    first_word=np.empty(25,np.int32)
    depths=np.zeros(3,np.int32)
    n=len(pivot)
    for arm in range(3):
        slots=pivot.copy()
        positions=np.empty(n,np.int32)
        for x in range(n):
            positions[slots[x]]=x
        extent=0
        for t in range(lengths[arm]):
            card=rows[arm,t]
            head=positions[card]
            if head%2==0:
                break
            actor=(head-1)//2
            if 4<=t<25:
                if arm==0:
                    first_word[t]=actor
                if arm==1 and ((first_word[t]!=actor)!=(t+25==break_raw)):
                    return -1,depths
            tail=head+1
            attach=chart[actor]
            a,b=slots[tail],slots[attach]
            slots[head],slots[tail],slots[attach]=b,card,a
            positions[b],positions[card],positions[a]=head,tail,attach
            extent+=1
        if arm<2 and extent<25:
            return -1,depths
        depths[arm]=24+extent
    return min(depths)*1024+sum(depths),depths


@njit
def change(deck,pair):
    a,b=pair
    deck[a],deck[b]=deck[b],deck[a]


@njit
def around(seed,rows,lengths,chart,break_raw,pairs):
    work=seed.copy()
    best=seed.copy()
    score,depths=fitness(seed,rows,lengths,chart,break_raw)
    tested=0
    valid=0
    selected=np.full((2,2),-1,np.int32)
    for i in range(len(pairs)):
        pair=pairs[i]
        change(work,pair)
        new,got=fitness(work,rows,lengths,chart,break_raw)
        tested+=1
        valid+=new>=0
        if new>score:
            best,score,depths=work.copy(),new,got
            selected[0,:]=pair
            selected[1,:]=-1
        for j in range(len(pairs)):
            if i==j:
                continue
            other=pairs[j]
            a,b=pair
            c,d=other
            if j<i and a!=c and a!=d and b!=c and b!=d:
                continue
            change(work,other)
            new,got=fitness(work,rows,lengths,chart,break_raw)
            tested+=1
            valid+=new>=0
            if new>score:
                best,score,depths=work.copy(),new,got
                selected[0,:]=pair
                selected[1,:]=other
            change(work,other)
        change(work,pair)
    return best,depths,score,tested,valid,selected


def tiny_counts(n):
    pairs=list(itertools.combinations(range(n),2))
    reference=set()
    selected=set()
    processed=0
    for a,b in itertools.product(pairs,repeat=2):
        deck=list(range(n))
        for i,j in (a,b):
            deck[i],deck[j]=deck[j],deck[i]
        reference.add(tuple(deck))
        if a==b or (b<a and set(a).isdisjoint(b)):
            continue
        selected.add(tuple(deck))
        processed+=1
    assert selected==reference-{tuple(range(n))}
    return dict(slots=n,ordered_repairs=processed,distinct_double=len(selected))


def control(rows,chart,opening,break_raw,seed):
    rng=random.Random(seed)
    root=rng.sample(range(83),83)
    decks=[root.copy() for _ in rows]
    out=[[] for _ in rows]
    words=[[] for _ in rows]
    moves=transports(chart)
    actors=list(range(len(chart)))

    def act(arm,u):
        deck=decks[arm]
        out[arm].append(deck[2*u+1])
        words[arm].append(u)
        decks[arm]=[label for _,label in sorted(zip(moves[u],deck))]

    for t in range(max(map(len,rows))):
        raw=t+1
        if t<len(opening):
            for arm in range(3):
                act(arm,opening[t])
        elif t<56:
            match=rows[0][t]==rows[1][t]
            if match or (29<=raw<50 and raw!=break_raw):
                possible=[u for u in actors if (decks[0][2*u+1]==decks[1][2*u+1])==match]
                if not possible:
                    return None
                a=b=rng.choice(possible)
            else:
                a=rng.choice(actors)
                b=rng.choice([u for u in actors if u!=a and decks[0][2*a+1]!=decks[1][2*u+1]])
            act(0,a)
            act(1,b)
            c=rng.choice([u for u in actors if raw!=25 or u not in (a,b)])
            act(2,c)
        else:
            for arm,row in enumerate(rows):
                if t<len(row):
                    act(arm,rng.choice(actors))
    assert [a==b for a,b in zip(out[0][:56],out[1][:56])]==[a==b for a,b in zip(rows[0][:56],rows[1][:56])]
    assert [i for i in range(29,50) if words[0][i-1]!=words[1][i-1]]==[break_raw]
    unread=set(range(83))-{c for row in out for c in row[:52]}
    if len(unread)<4:
        return None
    near=list(dict.fromkeys(c for row in out for c in row[52:60] if c in unread))
    if not near:
        return None
    first=near[0]
    other=rng.sample(sorted(unread-{first}),3)
    labels=[(first,other[0]),(other[1],other[2])]
    damaged=root.copy()
    for a,b in labels:
        x,y=root.index(a),root.index(b)
        damaged[x],damaged[y]=damaged[y],damaged[x]
    lengths=[len(read(row,damaged,moves)[0]) for row in out]
    if min(lengths)<52 or lengths==list(map(len,out)):
        return None
    return dict(seed=seed,rows=out,root=root,damaged=damaged,
                swapped_labels=labels,damaged_lengths=lengths)


def solve(rows,chart,opening,initial,break_raw,deadline):
    moves=transports(chart)
    identity=list(range(83))
    for actor in opening:
        identity=[label for _,label in sorted(zip(moves[actor],identity))]
    observed=set(rows[0][:24])
    pivot=[initial[i] for i in identity]
    movable=[i for i,v in enumerate(pivot) if v not in observed]
    pairs=np.array(list(itertools.combinations(movable,2)),np.int32)
    lengths=np.array([len(r)-24 for r in rows],np.int32)
    tail=np.full((3,max(lengths)),-1,np.int32)
    for i,r in enumerate(rows):
        tail[i,:lengths[i]]=r[24:]
    chart_array=np.array(chart,np.int32)
    path=[]
    current=np.array(pivot,np.int32)
    score,depths=fitness(current,tail,lengths,chart_array,break_raw)
    assert score>=0
    actual=[len(read(r,initial,moves)[0]) for r in rows]
    assert actual==depths.tolist()
    full=list(map(len,rows))
    for iteration in range(3):
        if depths.tolist()==full or time.perf_counter()>deadline:
            break
        before=score
        now=time.perf_counter()
        current,depths,score,tested,valid,swaps=around(current,tail,lengths,chart_array,break_raw,pairs)
        root=[int(current[identity.index(i)]) for i in range(83)]
        outputs=[read(row,root,moves)[0] for row in rows]
        assert all(w[:24]==opening for w in outputs)
        assert [p for p in range(29,50) if outputs[0][p-1]!=outputs[1][p-1]]==[break_raw]
        assert depths.tolist()==list(map(len,outputs))
        path.append(dict(lengths=depths.tolist(),tested=tested,valid=valid,movable=len(movable),
                         pivot_swaps=[s for s in swaps.tolist() if s[0]>=0],
                         deck=root,deck_sha256=sha(bytes(root)),seconds=time.perf_counter()-now))
        if score==before:
            break
    return path


def main():
    data,data_hash=load(CORPUS)
    model,model_hash=load(PRIOR/'result.json')
    sites,sites_hash=load(GAP/'sites.json')
    gap,gap_hash=load(GAP/'result.json')
    assert data_hash==model['corpus_sha256']==sites['corpus_sha256']==gap['corpus_sha256']
    assert sites['base_sha256']==gap_hash
    full=data['full']
    assert sum(map(len,full.values()))==1036
    sources=[full[name][1:] for name in ('E1','W1','E2')]
    chart=model['chart']
    opening=gap['opening']
    out=dict(corpus_sha256=data_hash,chart_sha256=sha(bytes(chart)),model_sha256=model_hash,
             sites_sha256=sites_hash,gap_sha256=gap_hash,source_sha256=sha(Path(__file__).read_bytes()),
             tiny=[tiny_counts(n) for n in range(3,9)],controls={},targets={})
    deadline=time.perf_counter()+580

    def save():
        (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')

    for site in (33,36):
        for seed in range(1208000+100*site,1208000+100*site+64):
            positive=control(sources,chart,opening,site,seed)
            if positive:
                break
        assert positive
        positive['repair']=solve(positive['rows'],chart,opening,positive['damaged'],site,deadline)
        out['controls'][site]=positive
        save()
        if not positive['repair'] or positive['repair'][-1]['lengths']!=list(map(len,positive['rows'])):
            print(site,'control failed',flush=True)
            continue
        baseline=next(c for c in sites['cases'] if c['raw_difference']==site)['deck']
        target=solve(sources,chart,opening,baseline,site,deadline)
        out['targets'][site]=target
        save()
        print(site,'control',positive['damaged_lengths'],'->',positive['repair'][-1]['lengths'],
              'target',[(c['lengths'],c['tested']) for c in target],flush=True)


if __name__=='__main__':
    main()
