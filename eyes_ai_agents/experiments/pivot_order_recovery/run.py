import hashlib
import itertools
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
TRAIN=[0,1,2,6,7,8];RESERVE=[3,4,5]
PAIRS=list(itertools.combinations(range(13),2));HEADS=list(itertools.combinations(range(1,13),2))


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def recover(rows,n,node_cap=200000,time_cap=60):
    rows=[r for r in rows if r];nodes=0;started=time.monotonic();solution=None
    class Cap(Exception):
        pass
    def add_order(reach,a,b):
        if a==b or (reach[b]>>a)&1:
            return None
        if (reach[a]>>b)&1:
            return reach
        after=list(reach);successors=reach[b]|(1<<b)
        for predecessor in range(n):
            if predecessor==a or (reach[predecessor]>>a)&1:
                after[predecessor]|=successors
        return tuple(after)
    def walk(panel,t,slots,pivot,reach,initial_pivot):
        nonlocal nodes,solution
        nodes+=1
        if nodes>node_cap or time.monotonic()-started>time_cap:
            raise Cap()
        if t==len(rows[panel]):
            if panel+1<len(rows):
                return walk(panel+1,0,tuple(range(n)),initial_pivot,reach,initial_pivot)
            remaining=set(range(n))-{initial_pivot};order=[]
            while remaining:
                selected=min(x for x in remaining if all(not ((reach[y]>>x)&1) for y in remaining))
                order.append(selected);remaining.remove(selected)
            solution=[initial_pivot]+order
            return True
        a,b=rows[panel][t]
        if pivot in (a,b):
            return False
        following=set(rows[panel][t+1]) if t+1<len(rows[panel]) else set()
        for left,right in ((a,b),(b,a)):
            if left in following:
                continue
            before_left,before_right=slots[left],slots[right]
            new_reach=add_order(reach,before_left,before_right)
            if new_reach is None:
                continue
            new_slots=list(slots)
            new_slots[left]=initial_pivot
            new_slots[right]=before_left
            new_slots[pivot]=before_right
            if walk(panel,t+1,tuple(new_slots),left,new_reach,initial_pivot):
                return True
        return False
    try:
        impossible_initial=set(x for row in rows for x in row[0])
        for pivot in range(n):
            if pivot in impossible_initial:
                continue
            if walk(0,0,tuple(range(n)),pivot,(0,)*n,pivot):
                return dict(status='WITNESS',deck=solution,nodes=nodes,seconds=time.monotonic()-started)
        return dict(status='EXHAUSTED',nodes=nodes,seconds=time.monotonic()-started)
    except Cap:
        return dict(status='UNKNOWN',nodes=nodes,seconds=time.monotonic()-started)


def physical_valid(deck,rows):
    for row in rows:
        cards=list(deck)
        for a,b in row:
            i,j=sorted((cards.index(a),cards.index(b)))
            if i==0:
                return False
            cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
    return True


def tiny():
    rng=random.Random(644099);cases=[]
    for n in (3,4,5):
        pairs=list(itertools.combinations(range(n),2))
        for i in range(20):
            rows=[[rng.choice(pairs) for _ in range(4+i%4)] for _ in range(2)]
            truth=any(physical_valid(deck,rows) for deck in itertools.permutations(range(n)))
            got=recover(rows,n)
            assert got['status']!='UNKNOWN' and (got['status']=='WITNESS')==truth
            if truth:
                assert physical_valid(got['deck'],rows)
            cases.append(dict(n=n,rows=rows,truth=truth,result=got))
    assert any(c['truth'] for c in cases) and any(not c['truth'] for c in cases)
    return cases


def source(seed,lengths):
    rng=random.Random(seed);labels=rng.sample(range(83),83);deck=rng.sample(range(13),13)
    inputs=[[rng.randrange(71) for _ in range(n)] for n in lengths];rows=[]
    for ops in inputs:
        cards=deck[:];row=[]
        for code in ops:
            if code>=66:
                row.append(labels[78+code-66])
            else:
                i,j=HEADS[code];row.append(labels[PAIRS.index(tuple(sorted((cards[i],cards[j]))))])
                cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
        rows.append(row)
    return dict(seed=seed,labels=labels,deck=deck,inputs=inputs,rows=rows,
                source_sha256=digest(rows),input_sha256=digest(inputs),key_sha256=digest(dict(labels=labels,deck=deck)))


def decode(rows,labels,deck):
    inverse={eye:i for i,eye in enumerate(labels)};out=[]
    for row in rows:
        cards=deck[:];ops=[]
        for eye in row:
            value=inverse[eye]
            if value>=78:
                ops.append(66+value-78)
            else:
                a,b=PAIRS[value];i,j=sorted((cards.index(a),cards.index(b)))
                if i==0:
                    return None
                ops.append(HEADS.index((i,j)))
                cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
        out.append(ops)
    return out


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    lengths=[len(full[p]) for p in NAMES];assert sum(lengths)==1036
    small=tiny();controls=[]
    for seed in range(644000,644004):
        src=source(seed,lengths);inverse={eye:i for i,eye in enumerate(src['labels'])}
        pair_rows=[[PAIRS[inverse[eye]] for eye in src['rows'][p] if inverse[eye]<78] for p in TRAIN]
        result=recover(pair_rows,13)
        if result['status']=='WITNESS':
            train=decode([src['rows'][p] for p in TRAIN],src['labels'],result['deck'])
            assert train is not None
            reserve=decode([src['rows'][p] for p in RESERVE],src['labels'],result['deck'])
            exact=reserve==[src['inputs'][p] for p in RESERVE]
            result.update(exact_original_deck=result['deck']==src['deck'],reserve_exact=exact,
                          reserve_decoded=reserve,train_decoded=train)
        else:
            result['reserve_exact']=False
        controls.append(dict(source=src,result=result))
        print('control',seed,result['status'],'nodes',result['nodes'],'reserve',result['reserve_exact'],flush=True)
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]}
    out=dict(hashes=hashes,train_panels=TRAIN,reserve_panels=RESERVE,tiny=small,controls=controls,
             gate_pass=all(c['result']['reserve_exact'] for c in controls),actual_fits=0)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
