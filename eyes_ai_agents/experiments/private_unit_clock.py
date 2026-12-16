"""Build private 83-card wheels under a shared unit clock and selected equalities."""
from collections import defaultdict,deque
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

HERE=Path(__file__).resolve().parent
P=83
WINDOWS=[('E2',39,'E2',74,32),('E4',68,'W4',71,34),('W1',29,'E2',34,28),('E4',68,'E5',69,30)]

def components(data,windows):
    adj=defaultdict(list)
    def link(p,t,q,s):
        u,v=(p,data[p][t]),(q,data[q][s])
        adj[u].append((v,s-t))
        adj[v].append((u,t-s))
    for p,q in combinations(data,2):
        for t in range(1,min(len(data[p]),len(data[q]))):
            if data[p][t]!=data[q][t]:
                break
            link(p,t,q,t)
    for p,t,q,s,n in windows:
        for i in range(n):
            link(p,t+i,q,s+i)
    parts=[]
    seen=set()
    for p,row in data.items():
        for c in sorted(set(row)):
            root=(p,c)
            if root in seen:
                continue
            delta={root:0}
            queue=deque([root])
            while queue:
                u=queue.popleft()
                for v,step in adj[u]:
                    x=(delta[u]+step)%P
                    if v not in delta:
                        delta[v]=x
                        queue.append(v)
                    assert delta[v]==x
            assert len({(q,x) for (q,c),x in delta.items()})==len(delta)
            parts.append(delta)
            seen.update(delta)
    return parts

def solve(data,windows,seed):
    rng=random.Random(seed)
    parts=components(data,windows)
    times=defaultdict(list)
    for p,row in data.items():
        for t,c in enumerate(row):
            times[p,c].append(t)
    info=[]
    for part in parts:
        heads={(d-t)%P for v,d in part.items() for t in times[v]}
        info.append((part,heads))
    best=84
    for attempt in range(80):
        todo=sorted(info,key=lambda item:(-len(item[0]),-len(item[1]),rng.random()))
        occupied=defaultdict(set)
        heads=set()
        assignment={}
        for part,demand in todo:
            options=[]
            for offset in range(P):
                if any((v+offset)%P in occupied[p] for (p,c),v in part.items()):
                    continue
                moved={(h+offset)%P for h in demand}
                options.append((len(moved-heads),rng.random(),offset,moved))
            if not options:
                break
            _,_,off,extra=min(options)
            heads.update(extra)
            for (p,c),v in part.items():
                slot=(v+off)%P
                occupied[p].add(slot)
                assignment[p,c]=slot
        else:
            if len(heads)>=best:
                continue
            best=len(heads)
            roots={}
            decoded={}
            for p,row in data.items():
                root=[None]*P
                for c in set(row):
                    root[assignment[p,c]]=c
                spare=iter(sorted(set(range(P))-set(row)))
                root=[next(spare) if c is None else c for c in root]
                word=[(root.index(c)-t)%P for t,c in enumerate(row)]
                assert [root[(letter+t)%P] for t,letter in enumerate(word)]==row
                roots[p]=root
                decoded[p]=word
            for p,q in combinations(data,2):
                for i in range(1,min(len(data[p]),len(data[q]))):
                    if data[p][i]!=data[q][i]:
                        break
                    assert decoded[p][i]==decoded[q][i]
            for p,t,q,s,n in windows:
                assert decoded[p][t:t+n]==decoded[q][s:s+n]
            assert len(set().union(*[set(w) for w in decoded.values()]))==best
            witness=dict(K=best,roots=roots,decoded=decoded,attempt=attempt)
    return witness

def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    out=solve(data,WINDOWS,1674)
    extra=[('W4',68,'E5',66,33),('W4',34,'E5',33,33),('W1',33,'W1',63,33),
           ('E1',29,'W1',29,4),('E1',37,'W1',37,13)]
    registered=WINDOWS+extra
    bad=[]
    for size in range(1,len(registered)+1):
        for subset in combinations(range(len(registered)),size):
            if any(set(core)<=set(subset) for core in bad):
                continue
            try:
                components(data,[registered[i] for i in subset])
            except AssertionError:
                bad.append(subset)
    out['registered']=registered
    out['minimal_linear_conflicts']=bad
    extension=WINDOWS+[extra[i] for i in (0,3,4)]
    out['extension_windows']=extension
    out['extension']=solve(data,extension,1674)
    for p,t,q,s,left,right in [('W4',2,'E5',2,5,5),('E5',36,'W4',37,5,17),
                               ('W4',99,'E5',97,17,31),('E5',56,'W4',57,31,75)]:
        assert data[p][t]==left and data[q][s]==right
    out.update(windows=WINDOWS,scope='All raw cells header-inclusive; every maximal equal body opening; four source-free equal-input hypotheses. All cells exposed. Private roots, fixed clock; fitted K upper bound.',
               hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))},
               key_sha256=hashlib.sha256(json.dumps(out['roots']).encode()).hexdigest())
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print('full replay K',out['K'],'attempt',out['attempt'])
if __name__=='__main__':
    main()
