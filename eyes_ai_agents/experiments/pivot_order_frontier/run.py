import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PREVIOUS=ROOT/'experiments/pivot_order_recovery/run.py'
spec=importlib.util.spec_from_file_location('source_and_decode',PREVIOUS)
S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)


def recover(rows,n,node_cap=200000,time_cap=60):
    rows=[r for r in rows if r];nodes=0;started=time.monotonic();solution=None
    class Cap(Exception):
        pass
    def add_order(reach,a,b):
        if (reach[b]>>a)&1 or a==b:
            return None
        if (reach[a]>>b)&1:
            return reach
        after=list(reach);successors=reach[b]|(1<<b)
        for p in range(n):
            if p==a or (reach[p]>>a)&1:
                after[p]|=successors
        return tuple(after)
    def walk(progress,slots,pivots,reach,initial_pivot):
        nonlocal nodes,solution
        nodes+=1
        if nodes>node_cap or time.monotonic()-started>time_cap:
            raise Cap()
        candidate=None
        for panel,row in enumerate(rows):
            t=progress[panel]
            if t==len(row):
                continue
            a,b=row[t]
            if pivots[panel] in (a,b):
                return False
            following=set(row[t+1]) if t+1<len(row) else set();options=[]
            for left,right in ((a,b),(b,a)):
                if left in following:
                    continue
                updated=add_order(reach,slots[panel][left],slots[panel][right])
                if updated is not None:
                    options.append((left,right,updated))
            if not options:
                return False
            key=(len(options),t,panel)
            if candidate is None or key<candidate[0]:
                candidate=(key,panel,options)
        if candidate is None:
            remaining=set(range(n))-{initial_pivot};order=[]
            while remaining:
                x=min(v for v in remaining if all(not ((reach[u]>>v)&1) for u in remaining))
                order.append(x);remaining.remove(x)
            solution=[initial_pivot]+order
            return True
        _,panel,options=candidate
        for left,right,updated in options:
            before=slots[panel];after=list(before)
            after[left]=initial_pivot;after[right]=before[left];after[pivots[panel]]=before[right]
            ss=list(slots);ss[panel]=tuple(after)
            pp=list(pivots);pp[panel]=left
            tt=list(progress);tt[panel]+=1
            if walk(tuple(tt),tuple(ss),tuple(pp),updated,initial_pivot):
                return True
        return False
    try:
        forbidden={x for row in rows for x in row[0]}
        for pivot in range(n):
            if pivot not in forbidden and walk((0,)*len(rows),(tuple(range(n)),)*len(rows),(pivot,)*len(rows),(0,)*n,pivot):
                return dict(status='WITNESS',deck=solution,nodes=nodes,seconds=time.monotonic()-started)
        return dict(status='EXHAUSTED',nodes=nodes,seconds=time.monotonic()-started)
    except Cap:
        return dict(status='UNKNOWN',nodes=nodes,seconds=time.monotonic()-started)


def tiny():
    old=json.loads((ROOT/'experiments/pivot_order_recovery/result.json').read_bytes())['tiny'];cases=[]
    rng=random.Random(645099)
    for n in (3,4,5):
        heads=list(itertools.combinations(range(1,n),2))
        for _ in range(8):
            deck=rng.sample(range(n),n);rows=[]
            for panel in range(3):
                cards=deck[:];row=[]
                for t in range(6):
                    i,j=rng.choice(heads);row.append(tuple(sorted((cards[i],cards[j]))))
                    cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
                rows.append(row)
            old.append(dict(n=n,rows=rows,truth=True))
    for c in old:
        r=recover(c['rows'],c['n']);truth=any(S.physical_valid(deck,c['rows']) for deck in itertools.permutations(range(c['n'])))
        assert truth==c['truth'] and r['status']!='UNKNOWN' and (r['status']=='WITNESS')==truth
        if truth:
            assert S.physical_valid(r['deck'],c['rows'])
        cases.append(dict(n=c['n'],rows=c['rows'],truth=truth,result=r))
    return cases


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[p]) for p in S.NAMES]
    assert sum(lengths)==1036
    small=tiny();controls=[]
    for seed in range(645000,645004):
        src=S.source(seed,lengths);inverse={eye:i for i,eye in enumerate(src['labels'])}
        rows=[[S.PAIRS[inverse[x]] for x in src['rows'][p] if inverse[x]<78] for p in S.TRAIN]
        r=recover(rows,13)
        if r['status']=='WITNESS':
            train=S.decode([src['rows'][p] for p in S.TRAIN],src['labels'],r['deck'])
            assert train is not None
            reserve=S.decode([src['rows'][p] for p in S.RESERVE],src['labels'],r['deck'])
            r.update(train_decoded=train,reserve_decoded=reserve,
                     exact_original_deck=r['deck']==src['deck'],reserve_exact=reserve==[src['inputs'][p] for p in S.RESERVE])
        else:
            r['reserve_exact']=False
        controls.append(dict(source=src,result=r))
        print('control',seed,r['status'],r['nodes'],round(r['seconds'],3),'reserve',r['reserve_exact'],flush=True)
    files=[ROOT/'data/corpus.json',PREVIOUS,HERE/'PLAN.md',Path(__file__),ROOT/'experiments/pivot_order_recovery/result.json']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    d=dict(hashes=hashes,tiny=small,controls=controls,train_panels=S.TRAIN,reserve_panels=S.RESERVE,
           gate_pass=all(c['result']['reserve_exact'] for c in controls),actual_fits=0)
    (HERE/'result.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
