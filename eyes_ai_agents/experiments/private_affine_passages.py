"""Private per-panel card charts for corpus passage maps over F83."""
from collections import defaultdict,deque
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from stutter_affine_rows import forms,screen,allowed

HERE = Path(__file__).resolve().parent
P = 83
KEYS = np.array(list(forms(P)))
INV = np.array([0]+[pow(i,-1,P) for i in range(1,P)])
# Cumulative maps before these four cells are identity, A, identity, B.
TAPE = np.array([[1,0],[0,0],[1,1],[0,0]])
STEPS = [0,1,3]

def layout(edges):
    nodes = sorted({v for edge in edges for v in edge[:2]})
    kinds = np.array([sorted({p for p,c in nodes}).index(p) for p,c in nodes])
    index = {x:i for i,x in enumerate(nodes)}
    adj = defaultdict(list)
    for start,end,move in edges:
        x,y = index[start],index[end]
        adj[x].append((x,y,STEPS[move],1))
        adj[y].append((y,x,STEPS[move],0))
    done = set()
    parts = []
    for i in range(len(nodes)):
        if i in done:
            continue
        done.add(i)
        queue = deque([i])
        tree,loops = [],[]
        while queue:
            u = queue.popleft()
            for edge in adj[u]:
                _,v,t,f = edge
                if v not in done:
                    done.add(v)
                    queue.append(v)
                    tree.append(edge)
                elif f:
                    loops.append(edge)
        parts.append((np.array([i]+[e[1] for e in tree]),np.array(tree,dtype=np.int64).reshape(-1,4),np.array(loops,dtype=np.int64).reshape(-1,4)))
    return nodes,kinds,sorted(parts,key=lambda p:-len(p[0]))

def solve(edges):
    nodes,kinds,parts = layout(edges)
    live = np.arange(len(KEYS))
    counts = []
    for part in parts:
        ids = screen(KEYS[live],TAPE,kinds,*part,INV,P)
        live = live[np.array(ids,dtype=int)]
        counts.append(len(live))
        if not len(live):
            break
    capped = 0
    for key in KEYS[live]:
        choices = []
        for part in parts:
            ids = part[0]
            options = []
            for locs in allowed(key,TAPE,kinds,*part,INV,P):
                slots = {(kinds[n],int(v)) for n,v in zip(ids,locs)}
                options.append((slots,list(zip(ids,map(int,locs)))))
            choices.append(options)
        choices.sort(key=len)
        budget = 50000
        def visit(j,used):
            nonlocal budget
            budget -= 1
            if budget<=0 or j==len(choices):
                return [] if j==len(choices) and budget>0 else None
            for slots,pairs in choices[j]:
                if used.isdisjoint(slots):
                    rest = visit(j+1,used|slots)
                    if rest is not None:
                        return pairs+rest
                    if budget<=0:
                        break
            return None
        fit = visit(0,set())
        if fit is None:
            capped += int(budget<=0)
            continue
        charts = defaultdict(dict)
        for n,v in fit:
            p,c = nodes[n]
            charts[p][c] = v
        for chart in charts.values():
            assert len(set(chart.values()))==len(chart)
            spare = iter(sorted(set(range(P))-set(chart.values())))
            for c in range(P):
                if c not in chart:
                    chart[c] = next(spare)
        a,u,b,v = map(int,key)
        moves = [(1,0),(a,u),(b,v)]
        for (p,c),(q,d),m in edges:
            s,j = moves[m]
            assert (s*charts[p][c]+j)%P==charts[q][d]
        return dict(status='chart',moves=moves,charts=dict(charts),counts=counts,capped=capped)
    return dict(status='unknown' if capped else 'excluded',counts=counts,capped=capped)

def main():
    source = HERE.parent/'data/corpus.json'
    data = json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rng = random.Random(1674)
    clusters = {
        'W1 E2': [('W1',1,'E2',1,24,0),('W1',29,'E2',34,28,1),('E2',39,'E2',74,32,2)],
        'east late': [('E4',1,'W4',1,20,0),('E4',1,'E5',1,20,0),('E4',68,'W4',71,34,1),('E4',68,'E5',69,30,2)],
        'east early': [('E4',1,'W4',1,20,0),('E4',1,'E5',1,20,0),('E4',68,'W4',71,34,1),('E4',57,'E5',58,33,2)]}
    answers,plants = {},[]
    for name,windows in clusters.items():
        edges = sorted({((p,data[p][t+i]),(q,data[q][s+i]),m) for p,t,q,s,n,m in windows for i in range(n)})
        panels = {p for e in edges for p,c in e[:2]}
        charts = {p:rng.sample(range(P),P) for p in sorted(panels)}
        moves = [(1,0),(3,7),(8,17)]
        synthetic = []
        for (p,c),(q,d),m in edges:
            a,b = moves[m]
            synthetic.append(((p,c),(q,charts[q].index((a*charts[p][c]+b)%P)),m))
        planted = solve(synthetic)
        assert planted['status']=='chart'
        plants.append(dict(charts=charts,moves=moves,recovery=planted))
        answers[name] = solve(edges)
        ordered = sorted(panels)
        shared = {}
        from itertools import combinations
        for size in range(2,len(ordered)+1):
            for block in combinations(ordered,size):
                def join(v):
                    p,c = v
                    return (block[0] if p in block else p,c)
                merged = sorted({(join(x),join(y),m) for x,y,m in edges})
                fit = solve(merged)
                shared['='.join(block)] = fit
                print(name,block,fit['status'],flush=True)
        answers[name]['shared_orders'] = shared
    result = dict(clusters=clusters,answers=answers,plants=plants,plant_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),
                  scope='All intervals raw header-inclusive half-open, encoded as panel,start,panel,start,length,move. Free panel charts; aligned plaintext hypotheses, preexposed; no held-out fit.',
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'stutter_affine_rows.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
if __name__=='__main__':
    main()
