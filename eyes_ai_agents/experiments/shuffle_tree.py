"""Change slot coordinates at aligned states, retaining one common starting deck."""
import json,random
import numpy as np
from pathlib import Path
from hashlib import sha256
from scipy.optimize import linear_sum_assignment
from collections import defaultdict
p=Path(__file__)
src=p.parent.parent/'data/corpus.json'
prior=p.with_name('rotation_common_compare.json')
data=json.loads(src.read_bytes())['full']
doc=json.loads(prior.read_bytes())
windows=doc['windows']
N=83
def partition(items,pairs):
    parent={x:x for x in items}
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    for a,b in pairs:parent[root(a)]=root(b)
    return {x:root(x) for x in items}
def build():
    eq=[];sites=set();after=[]
    for name,(a,i,b,j,n) in windows.items():
        for t in range(n):
            if name=='W1S' and t==0:continue
            eq.append(((a,i+t),(b,j+t)))
            after.append(((a,i+t+1),(b,j+t+1)))
            sites.update(eq[-1])
    end={k:max(j for a,j in sites if a==k)+1 for k in sorted({k for k,i in sites})}
    vertices=[(k,i) for k,n in end.items() for i in range(n+1)]
    moves=[(k,i) for k,n in end.items() for i in range(n)]
    v=partition(vertices,eq+after+[((k,0),('W1',0)) for k in end])
    h=partition(moves,eq)
    edges={}
    for k,i in moves:
        x=(v[k,i],v[k,i+1],int(doc['inputs'][k][i]))
        assert edges.setdefault(h[k,i],x)==x
    return edges,v,h
edges,vert,groups=build()
R=np.array(doc['key']['rows']);I=R.argsort(axis=1)
def gauge(chords):
    adj=defaultdict(list)
    for k,(a,b,h) in edges.items():
        if k not in chords:
            adj[a].append((b,R[h],1))
            adj[b].append((a,I[h],-1))
    root=vert['W1',0];queue=[root]
    coords={root:np.arange(N)};depth={root:0}
    for x in queue:
        for y,perm,delta in adj[x]:
            if y not in coords:
                coords[y]=coords[x][perm];depth[y]=(depth[x]+delta)%N;queue.append(y)
    if len(queue)!=len(set(vert.values())):return
    pairs={k:(int(coords[a][h]),depth[a]) for k,(a,b,h) in edges.items()}
    return coords,depth,pairs
def fit(chords,g,rng):
    coords,depth,pairs=g
    labels=defaultdict(set)
    for x,d in pairs.values():labels[x].add(d)
    if len({pairs[k] for k in chords})<len(chords):return
    if any(pairs[k] in {v for j,v in pairs.items() if j not in chords} for k in chords):return
    for _ in range(10):
        pinned={};special={}
        for k in chords:
            x,d=pairs[k]
            if x not in pinned:pinned[x]=rng.randrange(N)
            special[k]=(pinned[x]-d)%N
        if len(set(pinned.values()))!=len(pinned) or len(set(special.values()))!=len(chords):continue
        loss=np.zeros((N,N),dtype=int)
        for k,(x,d) in pairs.items():
            if k not in chords:
                for h in special.values():loss[x,(d+h)%N]=1
        for x,i in pinned.items():
            loss[x,:]+=1;loss[x,i]-=1
        ii,jj=linear_sum_assignment(loss)
        if loss[ii,jj].sum():continue
        rho=jj
        def slot(a):return (rho[coords[a]]-depth[a])%N
        base=np.roll(np.arange(N),-1)
        rows=[base.tolist()]
        classes=[0]*N
        for k in chords:
            a,b,h=edges[k]
            classes[special[k]]=len(rows)
            rows.append(slot(a)[R[h]][slot(b).argsort()].tolist())
        deck=np.array(doc['key']['deck'])[rho.argsort()].tolist()
        key=dict(deck=deck,rows=rows,classes=classes)
        inputs={}
        for k,row in data.items():
            state=deck;inputs[k]=[]
            for i,c in enumerate(row):
                h=state.index(c)
                if (k,i) in groups:
                    x,t=pairs[groups[k,i]]
                    assert h==(rho[x]-t)%N
                inputs[k].append(h)
                state=[state[j] for j in rows[classes[h]]]
        return dict(key=key,inputs=inputs,chords=chords)
def main():
    rng=random.Random(2094)
    print(len(edges),len(set(vert.values())),flush=True)
    # One cut per loop in the identified path graph.
    start=[('E2',0),('W4',0),groups['W1',63],groups['E2',69]]
    for trial in range(2000):
        if not trial:chords=start
        else:
            order=list(edges);rng.shuffle(order)
            comp={x:x for x in vert.values()};chords=[]
            for k in order:
                a,b,_=edges[k]
                if comp[a]==comp[b]:chords.append(k)
                else:comp={x:(comp[a] if y==comp[b] else y) for x,y in comp.items()}
        g=gauge(chords)
        if g is None:continue
        res=fit(chords,g,rng)
        if res:
            print(trial,chords,len(res['key']['rows']),[i for i,x in enumerate(res['key']['classes']) if x])
            break
    else:raise ValueError
    res.update(seed=2094,trial=trial,windows=windows,coordinates='raw zero-based header-inclusive common raw0',key_hash=sha256(json.dumps(res['key']).encode()).hexdigest(),hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,p,prior]})
    p.with_suffix('.json').write_text(json.dumps(res,indent=1))
if __name__=='__main__':main()
