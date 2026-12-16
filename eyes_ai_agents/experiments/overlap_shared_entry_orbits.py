"""Aligned equality under commuting moves from a common root, with completely free offsets before the windows."""
from collections import defaultdict,deque
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random
from sympy import Matrix
from overlap_commuting_differences import basis

HERE=Path(__file__).resolve().parent


def relations(rows,edits,shared):
    edges=[]
    for i in range(len(rows[0])):
        labels=[rows[0][i],rows[1][i+int(i>=8)],rows[2][i]]
        phases=[(int(p==1),int(p==2),int(p==1 and i>=8),*(int(p==ep and i>ei) for ei,ep in edits)) for p in range(3)]
        common=[p for p in range(3) if (i,p) not in edits]
        for p,q in combinations(common,2):
            # Private decks can be promoted to shared just for a designated pair.
            def name(panel):
                side='shared' if panel in shared else str(panel)
                return (side,labels[panel])
            edges.append((name(p),name(q),tuple(x-y for x,y in zip(phases[p],phases[q])),(i,p,q)))
    return edges


def conflict(edges):
    graph=defaultdict(list)
    for x,y,d,_ in edges:
        graph[x].append((y,d));graph[y].append((x,tuple(-v for v in d)))
    seen={}
    for root in graph:
        if root in seen:continue
        rel=set();stack=[root];nodes=[];seen[root]=(0,)*5
        while stack:
            x=stack.pop();nodes.append(x)
            for y,d in graph[x]:
                v=tuple(a+b for a,b in zip(seen[x],d))
                if y not in seen:seen[y]=v;stack.append(y)
                elif seen[y]!=v:rel.add(tuple(a-b for a,b in zip(v,seen[y])))
        lattice=basis(rel)
        cache={}
        for x,y in combinations(nodes,2):
            if x[0]!=y[0]:continue
            u=tuple(a-b for a,b in zip(seen[x],seen[y]))
            if u not in cache:cache[u]=not any(u) or (bool(lattice) and basis([*lattice,u])==lattice)
            if cache[u]:return dict(labels=[x,y],delta=u,lattice=lattice)
    return None


def plant(seed):
    rng=random.Random(seed)
    root=rng.sample(range(83),83)
    template=rng.choices(range(23),k=45)
    moves=[(rng.randrange(6),rng.randrange(8)) for i in range(26)]
    rows=[]
    for p in range(3):
        word=template.copy()
        if p==0:word[10]=23
        if p==2:word[41]=24
        if p==1:word.insert(8,25)
        u,v=rng.randrange(6),rng.randrange(8)
        row=[]
        for h in word:
            x,y=divmod(h,8)
            row.append(root[((x-u)%6)*8+(y-v)%8])
            dx,dy=moves[h];u+=dx;v+=dy
        rows.append(row)
    assert not conflict(relations(rows,[(10,0),(41,2)],(0,1,2)))
    return hashlib.sha256(json.dumps([root,moves,template]).encode()).hexdigest()


def main():
    src=HERE.parent/'data/corpus.json'
    data=json.loads(src.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows=[data[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    prior=HERE/'triple_branch_gap.json'
    cases=next(r['solutions'] for r in json.loads(prior.read_bytes())['results'] if r['w4_omitted']==67)
    controls=[plant(s) for s in range(1611,1627)]
    results={};small=None
    for shared in [(0,2),(0,1),(1,2),(0,1,2)]:
        out=[]
        for es in cases:
            edits=[tuple(e) for e in es]
            edges=relations(rows,edits,shared);failure=conflict(edges)
            out.append(dict(edits=es,failure=failure))
            if shared==(0,2) and set(edits)=={(10,0),(41,2)} and failure:
                reduced=edges.copy()
                for e in edges:
                    trial=reduced.copy();trial.remove(e)
                    if conflict(trial):reduced=trial
                small=dict(edges=reduced,clash=conflict(reduced))
        results[str(shared)]=out
        print(shared,sum(bool(r['failure']) for r in out))
    print('small',small)
    files=(src,prior,Path(__file__),HERE/'overlap_commuting_differences.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,small=small,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
