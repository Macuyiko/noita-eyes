"""Opening replay for initial states with the maximum number of exceptional headers."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
from double_marker_inventory import ROOT,bank_profiles,profiles_pairs,build
from bank_excursion_join import assign


def initial(data,a,b,av,bv,rows):
    d=np.ones((83,83),dtype=bool)
    for s in range(83):
        if not av>>s&1:
            d[s,20:40]=False
        if not bv>>s&1:
            d[s,40:60]=False
    for c in a+b:
        k=1 if c in a else 2
        d[c,:20*k]=False
        d[c,20*k+20:]=False
    for s in data.values():
        if s[0] not in a+b:
            d[s[0],20:]=False
        chart=np.arange(83)
        for z in s:
            if z in a+b:
                break
            ok=np.zeros(83,bool)
            ok[chart[:20]]=True
            d[z]&=ok
            chart=chart[np.argsort(rows[0])]
    return d


def solve(data,a,b,av,bv,rows,n,cap):
    init=initial(data,a,b,av,bv,rows)
    all_labels=np.arange(83)
    nodes=0
    panels=list(data.values())
    bytime=[]
    for t in range(1,n+1):
        groups=defaultdict(list)
        for p,s in enumerate(panels):
            groups[s[t]].append(p)
        bytime.extend(groups.items())
    def visit(i,d,maps):
        nonlocal nodes
        nodes+=1
        if nodes>cap:
            raise TimeoutError
        ok,slots=assign(d,all_labels)
        if not ok:
            return None
        if i==len(bytime):
            return np.argsort(slots).tolist()
        z,group=bytime[i]
        possible=defaultdict(list)
        for u in np.flatnonzero(d[z]):
            heads=[int(maps[p,u]) for p in group]
            if max(heads)>=60:
                continue
            marked=tuple(sorted({h for h in heads if h>=20}))
            if any(not any(d[l,h] for l in (a if h<40 else b)) for h in marked):
                continue
            possible[(tuple(h//20 for h in heads),marked)].append(u)
        for (act,marked),orig in possible.items():
            child=d.copy()
            child[z]=False
            child[z,orig]=True
            for h in marked:
                candidates=a if h<40 else b
                saved=child[list(candidates),h].copy()
                child[:,h]=False
                child[list(candidates),h]=saved
            nxt=maps.copy()
            for p,k in zip(group,act):
                nxt[p]=rows[k,maps[p]]
            result=visit(i+1,child,nxt)
            if result is not None:
                return result
        return None
    maps=np.stack([rows[1 if s[0] in a else 2 if s[0] in b else 0] for s in panels])
    try:
        deck=visit(0,init,maps)
    except TimeoutError:
        return dict(status='unknown',nodes=nodes)
    if deck is None:
        return dict(status='impossible',nodes=nodes)
    slots=np.argsort(deck)
    marker_heads={slots[z] for z in a+b}
    for s in panels:
        chart=np.array(deck)
        for z in s[:n+1]:
            h=int(np.flatnonzero(chart==z)[0])
            assert h<20 or h in marker_heads
            chart=chart[np.argsort(rows[h//20])]
    return dict(status='fit',deck=deck,nodes=nodes)


def main():
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    headers={s[0] for s in data.values()}
    rows,cls=build(83,[20]*3)
    rows=np.array(rows)
    rng=np.random.default_rng(1409)
    for _ in range(6):
        deck=rng.permutation(83)
        hs=[0,1,2,3,4,5,20,21,40]
        rng.shuffle(hs)
        panels={}
        for (p,s),first in zip(data.items(),hs):
            chart=deck.copy()
            w=[]
            for i in range(len(s)):
                h=first if i==0 else rng.choice([*range(20),20,21,40,41])
                w.append(int(chart[h]))
                chart=chart[np.argsort(rows[h//20])]
            panels[p]=w
        profiles={t:v for t,_,v in bank_profiles(panels)}
        a=tuple(sorted(int(deck[i]) for i in [20,21]))
        b=tuple(sorted(int(deck[i]) for i in [40,41]))
        assert solve(panels,a,b,profiles[a],profiles[b],rows,3,20000)['status']=='fit'
    cases=[(a,b,av,bv) for a,b,av,bv in profiles_pairs(data) if len(headers.intersection(a+b))==3]
    reports={}
    for n in (2,3,5,8,10,12,16,20,24):
        result={}
        for a,b,av,bv in cases:
            key=f'{a}/{b}'
            result[key]=solve(data,a,b,av,bv,rows,n,4000)
        reports[n]=result
        cases=[c for c in cases if result[f'{c[0]}/{c[1]}']['status']!='impossible']
        print(n,{s:sum(r['status']==s for r in result.values()) for s in ['fit','impossible','unknown']},flush=True)
        if not cases or any(r['status']=='unknown' for r in result.values()):
            break
    me=Path(__file__).resolve()
    me.with_suffix('.json').write_text(json.dumps(dict(reports=reports,plants=6,seed=1409,coords='nine raw[0:n+1); full panel first-use screens, retrospective',
        key_sha256=hashlib.sha256(json.dumps([cls,rows.tolist()]).encode()).hexdigest(),
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,me,me.with_name('double_marker_inventory.py'),me.with_name('bank_excursion_join.py'),me.with_name('class_return_capacity.py')]})))


if __name__=='__main__':
    main()
