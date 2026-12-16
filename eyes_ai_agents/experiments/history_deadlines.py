"""Cross-panel consecutive reads require different post-read locations for that card."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

ROOT=Path(__file__).resolve().parents[1]


def conflicts(rows,start):
    events=[]
    for i,j in combinations(range(len(rows)),2):
        hits=[]
        for a,b in [(i,j),(j,i)]:
            for t in range(start,min(len(rows[a]),len(rows[b])-1)):
                if rows[a][t]==rows[b][t+1]:
                    hits.append((t,a,b,rows[a][t]))
        if hits:
            events.append((min(hits),i,j))
    return sorted(events)


def coloring(graph):
    n=len(graph)
    full=(1<<n)-1
    independent=[False]*(full+1)
    independent[0]=True
    cost=[0]*(full+1)
    part=[0]*(full+1)
    for s in range(1,full+1):
        x=s&-s
        independent[s]=independent[s^x] and not graph[x.bit_length()-1]&(s^x)
        cost[s]=n+1
        t=s
        while t:
            if t&x and independent[t] and 1+cost[s^t]<cost[s]:
                cost[s]=1+cost[s^t]
                part[s]=t
            t=(t-1)&s
    groups=[]
    s=full
    while s:
        groups.append([i for i in range(n) if (part[s]>>i)&1])
        s ^= part[s]
    return groups


def run(rows,start):
    edges=conflicts(rows,start)
    graph=[0]*len(rows)
    history=[]
    for t in sorted({ev[0] for ev,_,_ in edges}):
        for ev,i,j in edges:
            if ev[0]==t:
                graph[i] |= 1<<j
                graph[j] |= 1<<i
        groups=coloring(graph)
        if not history or len(groups)!=len(history[-1]['groups']):
            history.append(dict(after_read=t,groups=groups))
    return dict(deadlines=edges,bounds=history)


def plants():
    rng=random.Random(1393)
    for _ in range(40):
        n=23
        k=13
        deck=rng.sample(range(n),n)
        perms=[]
        for j in range(3):
            dom=list(range(j,k,3))
            destinations=rng.sample(range(k,n),len(dom))
            remaining=list(set(range(n))-set(destinations))
            rng.shuffle(remaining)
            p=dict(zip(dom,destinations))
            perms.append([p[h] if h in p else remaining.pop() for h in range(n)])
        rows=[]
        states=[]
        words=[]
        for _ in range(9):
            state=deck.copy()
            row=[]
            charts=[]
            word=[]
            for h in rng.choices(range(k),k=40):
                row.append(state[h])
                word.append(h%3)
                nxt=state.copy()
                for x,y in enumerate(perms[h%3]):
                    nxt[y]=state[x]
                charts.append(nxt)
                state=nxt
            rows.append(row)
            states.append(charts)
            words.append(word)
        result=run(rows,0)
        for (t,a,b,c),_,_ in result['deadlines']:
            assert states[a][t].index(c)!=states[b][t].index(c)
        for bound in result['bounds']:
            t=bound['after_read']
            assert len(bound['groups'])<=len({tuple(w[:t+1]) for w in words})


if __name__=='__main__':
    plants()
    file=ROOT/'data/corpus.json'
    data=json.loads(file.read_text())
    rows=[data['full'][p] for p in data['names']]
    results={s:run(rows,s) for s in (0,1)}
    for s,r in results.items():
        print(s,[(v['after_read'],len(v['groups'])) for v in r['bounds']])
        print([e for e in r['deadlines'] if set(e[1:]) in ({0,1},{1,2},{0,2})])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(names=data['names'],results=results,
        coordinates='zero-based raw, after_read is inclusive; unequal history at or before this update; completed histories padded if a panel ends earlier',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (file,Path(__file__))})))
