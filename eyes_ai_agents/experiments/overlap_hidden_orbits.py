"""Fold full two-class histories through abelian orbit coordinates for one hidden trigger."""
import json
import hashlib
from pathlib import Path
from itertools import combinations
from overlap_commuting_differences import basis,add,neg,make

HERE=Path(__file__).resolve().parent


def test(args):
    ct,starts,ends,classes,tokens=args
    graph={}
    forbid=set()
    reserve=set();read=set();panel_nodes=[]
    for p,(start,end) in enumerate(zip(starts,ends)):
        phase=(0,0);nodes=set()
        for t in range(start,end):
            kind=int(classes[t])
            delta=(1-kind,kind)
            a=('card',p,int(ct[t]));b=('head',int(tokens[t]))
            post=('post',int(tokens[t]))
            read.add(b);nodes.add(a);reserve.add(post)
            for x,y,d in ((a,b,phase),(b,post,delta)):
                graph.setdefault(x,[]).append((y,d))
                graph.setdefault(y,[]).append((x,neg(d)))
            phase=add(phase,delta)
        panel_nodes.append(nodes)
    def pair(a,b):return tuple(sorted((a,b)))
    for nodes in panel_nodes:forbid.update(pair(a,b) for a,b in combinations(nodes,2))
    forbid.update(pair(a,b) for a in reserve for b in read)
    forbid.update(pair(('head',46),b) for b in read if b!=('head',46))
    seen={}
    for root in graph:
        if root in seen:continue
        rel=set();stack=[root];nodes=[];seen[root]=(0,0)
        while stack:
            a=stack.pop();nodes.append(a)
            for b,d in graph[a]:
                u=add(seen[a],d)
                if b not in seen:seen[b]=u;stack.append(b)
                elif u!=seen[b]:rel.add(add(u,neg(seen[b])))
        lattice=basis(rel)
        cache={}
        for a,b in combinations(nodes,2):
            if pair(a,b) not in forbid:continue
            u=add(seen[a],neg(seen[b]))
            if u not in cache:cache[u]=u==(0,0) or (bool(lattice) and basis([*lattice,u])==lattice)
            if cache[u]:return dict(left=a,right=b,delta=u,lattice=lattice)
    return None

if __name__=='__main__':
    source=HERE.parent/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    rows=[rows[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    previous=HERE/'overlap_commuting_differences.json'
    cases=[]
    for later,i in json.loads(previous.read_bytes())['hidden']:
        args=make(rows,[(10,0),(later,2)],True);m=args[-1]==i
        args[-1][m]=46;args[-2][m]=1
        cases.append(dict(later=later,i=i,collision=test(args)))
    # Physical commuting plants with the very same alignment, classes, and guard.
    import random
    controls=[]
    for seed in range(16):
        rng=random.Random(160900+seed)
        args=make(rows,[(10,0),(41,2)],True);m=args[-1]==12
        args[-1][m]=46;args[-2][m]=1
        tokens=set(int(x) for x in args[-1] if x>=0)
        heads={x:(0 if x==46 else 2*rng.randrange(1,17)) for x in tokens}
        roots=[rng.sample(range(83),83) for _ in range(3)]
        for p,(start,end) in enumerate(zip(args[1],args[2])):
            phase=0
            for t in range(start,end):
                h=heads[int(args[-1][t])]
                args[0][t]=roots[p][(h-phase)%83]
                phase+=3 if args[-2][t] else 1
        assert test(args) is None
        controls.append(hashlib.sha256(json.dumps([roots,heads],sort_keys=True).encode()).hexdigest())
    print('full abelian collisions',sum(r['collision'] is not None for r in cases),'of',len(cases))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cases=cases,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,previous,Path(__file__),HERE/'overlap_commuting_differences.py')})))
