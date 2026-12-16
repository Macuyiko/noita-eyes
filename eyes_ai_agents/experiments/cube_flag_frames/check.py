import hashlib
import itertools as it
import json
import time
from collections import Counter,deque
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
WORDS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33)]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def independently_enumerate():
    # Planes as affine hyperplanes n dot x = parity; no span construction.
    parity=lambda n,x:(n&x).bit_count()%2
    planes=sorted({tuple(x for x in range(8) if parity(n,x)==b) for n in range(1,8) for b in range(2)})
    flags=[(pair,plane) for plane in planes for pair in it.combinations(plane,2)]
    idx={f:i for i,f in enumerate(flags)}; maps=[]; actions=[]
    # Recover affine maps from ALL eight-point permutations, not matrix columns.
    for p in it.permutations(range(8)):
        if all(p[x^y]==p[x]^p[y]^p[0] for x in range(8) for y in range(8)):
            maps.append(p)
            actions.append(tuple(idx[(tuple(sorted(p[x] for x in a)),tuple(sorted(p[x] for x in b)))] for a,b in flags))
    assert len(actions)==1344
    return flags,maps,actions

def cycle_type(p):
    unseen=set(range(len(p))); sizes=[]
    while unseen:
        x=min(unseen); n=0
        while x in unseen: unseen.remove(x); x=p[x]; n+=1
        sizes.append(n)
    return tuple(sorted(sizes))

def literal_maps(raw,h):
    traces=[]
    for row in raw:
        board=[-1]+list(range(83)); hole=0; history={}
        for t in range(h,len(row)):
            dest=board.index(row[t]); history[t]=(hole,dest)
            board[hole],board[dest]=board[dest],board[hole]; hole=dest
        traces.append(history)
    result=[]
    for a,u,b,v,n in WORDS:
        edges=set()
        for j in range(n):
            edges.add((traces[a][u+j][0],traces[b][v+j][0]))
            edges.add((traces[a][u+j][1],traces[b][v+j][1]))
        result.append(sorted(edges))
    return result

def batched_component(maps,actions,candidates):
    # Exhaust all pairs at once. A different DFS spanning traversal and bit-set
    # injection filter replace the producer's per-tuple BFS/early rejection.
    n=len(actions[0]); cs=[candidates[0][:1],candidates[1],candidates[2]]
    first=cs[0][0]; fixed=[x for x in range(n) if actions[first][x]==x]
    second,third,roots=np.meshgrid(cs[1],cs[2],fixed,indexing='ij')
    gids=[np.full(second.size,first,dtype=np.int32),second.ravel(),third.ravel()]
    roots=roots.ravel().astype(np.uint8); N=len(roots)
    q=np.full((n,N),255,dtype=np.uint8); q[30]=roots
    low=np.left_shift(np.uint64(1),roots.astype(np.uint64)); high=np.zeros(N,dtype=np.uint64)
    # Root fixed flags in this enumeration are <64, but handle all positions.
    low=np.where(roots<64,low,0); high=np.where(roots>=64,np.left_shift(np.uint64(1),(roots%64).astype(np.uint64)),0)
    valid=np.ones(N,dtype=bool); perms=np.asarray(actions,dtype=np.uint8)
    inv=np.argsort(perms,axis=1).astype(np.uint8)
    adj=[[] for _ in range(n)]
    for c,edges in enumerate(maps):
        for a,b in edges: adj[a].append((b,c,False)); adj[b].append((a,c,True))
    stack=[30]; visited={30}; steps=0
    while stack:
        a=stack.pop()
        for b,c,back in reversed(adj[a]):
            values=(inv if back else perms)[gids[c],q[a]]
            if b not in visited:
                visited.add(b); stack.append(b); q[b]=values
                bits=np.left_shift(np.uint64(1),(values%64).astype(np.uint64))
                occupied=np.where(values<64,low,high)
                valid&=(occupied&bits)==0
                low|=np.where(values<64,bits,0); high|=np.where(values>=64,bits,0)
            else: valid&=q[b]==values
            steps+=1
            if not valid.any(): return dict(root_assignments=N,survivors=0,checked_directed_edges=steps)
    survivors=int(valid.sum())
    return dict(root_assignments=N,survivors=survivors,checked_directed_edges=steps)

def tiny_packing_audit():
    # Independently enumerate all extensions, compare producer's generic lemma.
    from run import shape,extends
    count=0; negatives=0
    for n in range(1,5):
        perms=list(it.permutations(range(n))); types={cycle_type(p) for p in perms}
        for k in range(n+1):
            for domain in it.combinations(range(n),k):
                for image in it.permutations(range(n),k):
                    edges=list(zip(domain,image)); cycles,paths=shape(edges,n)
                    for sig in types:
                        truth=any(all(p[a]==b for a,b in edges) and cycle_type(p)==sig for p in perms)
                        assert extends(cycles,paths,sig)==truth
                        count+=1; negatives+=not truth
    return dict(partial_map_signature_checks=count,negative_checks=negatives)

def main():
    start=time.monotonic(); prior=json.loads((HERE/'result.json').read_bytes()); joint=json.loads((HERE/'joint.json').read_bytes())
    for report in [prior,joint]:
        for path,digest in report['hashes'].items(): assert sha(ROOT/path)==digest,path
    flags,points,actions=independently_enumerate()
    # Convert producer indices by independently comparing eight-point maps.
    from run import geometry
    pf,pp,pa=geometry(); assert pf==flags
    bypoints={p:i for i,p in enumerate(points)}; translation=[bypoints[p] for p in pp]
    assert all(actions[j]==pa[i] for i,j in enumerate(translation))
    count=Counter(cycle_type(p) for p in actions)
    assert count=={tuple(r['cycles']):r['multiplicity'] for r in prior['cycle_types']}
    candidates=[[i for i,p in enumerate(actions) if list(cycle_type(p)) in [a['cycles'] for a in row['allowed_types']]] for row in prior['target'][:3]]
    # Normalize to precisely the producer representative via translation.
    producer_first=next(i for i,p in enumerate(pa) if cycle_type(p)==tuple(prior['target'][0]['allowed_types'][0]['cycles']))
    first=translation[producer_first]; candidates[0].remove(first); candidates[0].insert(0,first)
    p=actions[first]; invs=[tuple(np.argsort(h)) for h in actions]
    conjugates={tuple(h[p[iv[x]]] for x in range(84)) for h,iv in zip(actions,invs)}
    assert conjugates=={actions[i] for i in candidates[0]}
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes()); raw=[corpus['full'][n] for n in corpus['names']]
    assert sum(map(len,raw))==1036
    checked=[]
    for h in range(3):
        maps=literal_maps(raw,h)
        assert maps==[[tuple(e) for e in r['edges']] for r in prior['target'] if r['offset']==h]
        outcome=batched_component(maps,actions,candidates)
        assert outcome['survivors']==0 and outcome['root_assignments']==510720
        assert joint['target'][h]['status']=='UNSAT' and joint['target'][h]['main_embeddings']==0
        checked.append(dict(offset=h,**outcome)); print('AUDIT',h,outcome,flush=True)
    sources=json.loads((HERE/'sources.json').read_bytes())
    for source,found in zip(sources,joint['controls']):
        assert found['status']=='SAT'
        for chart,elements in [(source['chart'],source['elements']),(found['chart'],found['elements'])]:
            assert sorted(chart)==list(range(84))
            assert all(pa[g][chart[a]]==chart[b] for g,edges in zip(elements,source['maps']) for a,b in edges)
    result=dict(status='PASS',target=checked,sources=len(sources),tiny=tiny_packing_audit(),seconds=time.monotonic()-start,
                hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',HERE/'check.py',HERE/'result.json',HERE/'joint.json',HERE/'sources.json']})
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n'); print('PASS',result['seconds'],flush=True)

if __name__=='__main__': main()
