"""Find necessary moved-label sets by tracing inconsistent modular slot equations."""
import hashlib
import itertools
import json
import random
from collections import defaultdict, deque
from pathlib import Path
from four_copy_ordinary_orbits import ROOT, layout


def constraints(rows,k):
    edges=[]
    for panel,cells in layout(k).items():
        cuts=[(t,h-100) for t,h in cells.items() if 100<=h<104]
        for (t,g),(u,h) in itertools.combinations(sorted(cells.items()),2):
            c,d=rows[panel][t],rows[panel][u]
            boundaries=[b for at,b in cuts if t<=at<u]
            alternatives=[tuple((b,s) for b in boundaries) for s in sorted({c,d})]
            edges.append((g,h,(t-u)%83,c==d,alternatives))
    for g,h in itertools.combinations(range(100,104),2):
        edges.append((g,h,0,False,[]))
    return sorted(edges,key=lambda e:(not e[3],bool(e[4] and e[4][0])))


def conflict(edges,touches):
    graph=defaultdict(list)
    parent={}
    def root(h):
        if h not in parent:parent[h]=(h,0)
        x,d=parent[h]
        if x!=h:
            x,more=root(x)
            parent[h]=(x,(d+more)%83)
        return parent[h]
    def path(g,h):
        todo=deque([(g,[])])
        seen={g}
        while todo:
            x,via=todo.popleft()
            if x==h:return via
            for y,proof in graph[x]:
                if y not in seen:
                    todo.append((y,via+[proof]))
                    seen.add(y)
        raise AssertionError
    for g,h,delta,equal,alternatives in edges:
        # Distinct labels can occupy the same clock slot only if BOTH have moved.
        unhit=[options for options in alternatives if touches.isdisjoint(options)]
        if alternatives and not unhit:continue
        reason=unhit[0] if unhit else ()
        a,i=root(g)
        b,j=root(h)
        if a==b:
            if ((j-i)%83==delta)!=equal:
                return sorted(set(itertools.chain.from_iterable(path(g,h)+[reason])))
        elif equal:
            parent[b]=(a,(i+delta-j)%83)
            graph[g].append((h,reason))
            graph[h].append((g,reason))
    return None


def solve(rows,k,cap=2):
    edges=constraints(rows,k)
    seen=set()
    def visit(touches):
        if touches in seen:return None
        seen.add(touches)
        options=conflict(edges,touches)
        if options is None:return sorted(touches)
        for b,s in options:
            if sum(x==b for x,_ in touches)<cap:
                answer=visit(touches|{(b,s)})
                if answer is not None:return answer
        return None
    answer=visit(frozenset())
    return dict(allowed=answer is not None,touches=answer,nodes=len(seen))


def plant(k,seed):
    rng=random.Random(seed)
    panels=layout(k)
    types=set().union(*(set(d.values()) for d in panels.values()))
    heads=dict(zip(sorted(types),rng.sample(range(83),len(types))))
    rows={}
    for name,cells in panels.items():
        deck=rng.sample(range(83),83)
        rows[name]=[None]*(max(cells)+1)
        for t,h in sorted(cells.items()):
            rows[name][t]=deck[heads[h]]
            if 100<=h<104:
                a,b=rng.sample(range(83),2)
                deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
    return rows


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    result={k:solve(rows,k) for k in (4,5,6)}
    three_moved={k:solve(rows,k,3) for k in (4,5,6)}
    controls=[solve(plant(k,s),k) for k in (4,5,6) for s in range(8)]
    assert all(c['allowed'] for c in controls)
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),Path(__file__).with_name('four_copy_ordinary_orbits.py'))}
    print(result)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(result=result,three_moved_projection=three_moved,controls=controls,sha256=hashes,coordinates='raw W1 50/80 E2 55/90, offsets [-18,16), ordinary E2 gap'),indent=2))
