"""Necessary same-card reachability between reads tied across a repeated passage."""
import hashlib
import json
from collections import defaultdict, deque
from functools import lru_cache
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[2]
WINDOWS = [('E2',40,'E2',75,31),('E4',69,'W4',72,33),('W1',30,'E2',35,27)]


def network(rows, windows, n, d, reset):
    allbits = (1<<n)-1
    parent = {}
    def root(k):
        parent.setdefault(k,k)
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    affected = set()
    for p,t,q,u,l in windows:
        for j in range(l):
            parent[root((q,u+j))] = root((p,t+j))
            affected.update([rows[p][t+j],rows[q][u+j]])
    # Reindex the tied positions densely, independently of root labels.
    vertices = {k:root(k) for k in parent}
    keys = {v:i for i,v in enumerate(sorted(set(vertices.values())))}
    vertices = {k:keys[v] for k,v in vertices.items()}
    roots = {c:len(keys)+i for i,c in enumerate(sorted(affected))}
    graph = defaultdict(list)
    @lru_cache(None)
    def move(gap):
        tab = []
        for x in range(n):
            mask = 1<<x
            for _ in range(abs(gap)):
                if gap<0:
                    mask = ((mask<<1)&allbits)|(mask>>(n-1))
                if mask & (1|(1<<d)):
                    mask |= 1|(1<<d)
                if gap>0:
                    mask = (mask>>1)|((mask&1)<<(n-1))
            tab.append(mask)
        return tab
    def link(a,b,delta):
        graph[a].append((b,move(delta)))
        graph[b].append((a,move(-delta)))
    for p in rows:
        bycard = defaultdict(list)
        for (q,t),v in vertices.items():
            if p==q:
                bycard[rows[p][t]].append((t,v))
        for c,items in bycard.items():
            history = [(reset,roots[c])]+sorted(items)
            for i,(t,v) in enumerate(history):
                for u,w in history[i+1:]:
                    link(v,w,u-t)
    def propagate(root,x):
        dom = [allbits]*(len(keys)+len(roots))
        dom[root] = 1<<x
        todo = deque([root])
        while todo:
            v = todo.popleft()
            for w,tab in graph[v]:
                mask = dom[v]
                sup = 0
                while mask and sup&dom[w]!=dom[w]:
                    bit = mask & -mask
                    sup |= tab[bit.bit_length()-1]
                    mask -= bit
                reduced = sup & dom[w]
                if not reduced:
                    return False
                if reduced != dom[w]:
                    dom[w] = reduced
                    todo.append(w)
        return True
    domains = {}
    for c,v in roots.items():
        domains[c] = [x for x in range(n) if propagate(v,x)]
        if not domains[c]:
            break
    return domains


if __name__=='__main__':
    rng = random.Random(1384)
    for _ in range(10):
        n,d=13,2
        deck=rng.sample(range(n),n)
        word=rng.choices(range(n),k=9)
        rows={}
        for name,start in [('a',4),('b',7)]:
            state=deck.copy()
            rows[name]=[]
            for h in rng.choices(range(n),k=start)+word:
                rows[name].append(state[h])
                if h%3==0:
                    state[0],state[d]=state[d],state[0]
                state=state[1:]+state[:1]
        dom=network(rows,[('a',4,'b',7,9)],n,d,0)
        assert all(deck.index(c) in xs for c,xs in dom.items())
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_text())['full']
    reports={}
    for ids in [(0,),(1,),(2,),(0,1,2)]:
        group=[WINDOWS[i] for i in ids]
        dom=network(rows,group,83,2,1)
        reports[str(ids)]=dom
        print(ids,min(map(len,dom.values())),len(dom),flush=True)
    fitted=Path(__file__).with_name('joint_anneal.json')
    rules=Path(__file__).with_name('joint_key.json')
    key=json.loads(rules.read_text())['witness']
    scores={}
    for tag,record in json.loads(fitted.read_text())['runs'].items():
        if len(record['edits'])!=9:
            continue
        heads={}
        for p,row in rows.items():
            state=record['deck'].copy()
            heads[p]=[None]
            for c in row[1:]:
                h=state.index(c)
                heads[p].append(h)
                if h in key['special']:
                    state[0],state[2]=state[2],state[0]
                state=state[1:]+state[:1]
        scores[tag]=[sum(heads[p][t+j]==heads[q][u+j] for j in range(l))
                     for p,t,q,u,l in WINDOWS]
    print('Frozen opening keys, equal inputs:',scores)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(domains=reports,windows=WINDOWS,
        frozen_scores=scores,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__),fitted,rules)},
        coordinates='zero-based header-inclusive; shared reset at raw1; window tuple ends with length')))
