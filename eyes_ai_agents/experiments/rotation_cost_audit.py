from rotation_lower import *
from collections import defaultdict,deque
from pysat.card import CardEnc
from pysat.solvers import Solver
import numpy as np
from numba import njit
@njit
def bad(a):
    rows,cols=a.shape
    j=0
    for v in range(cols):
        i=j
        while i<rows and not a[i,v]:i+=1
        if i==rows:continue
        inv=1
        while inv*a[i,v]%83!=1:inv+=1
        for k in range(v,cols):
            a[j,k],a[i,k]=a[i,k],a[j,k]
            a[j,k]=a[j,k]*inv%83
        for u in range(rows):
            if u==j or not a[u,v]:continue
            val=a[u,v]
            for k in range(v,cols):a[u,k]=(a[u,k]-val*a[j,k])%83
        j+=1
    labels=np.eye(83,dtype=np.int32)
    for u in range(j):
        if not a[u,:cols-83].any():
            i=np.argmax(a[u,cols-83:]!=0)
            for k in range(83):labels[i,k]=(labels[i,k]-a[u,cols-83+k])%83
    for i in range(83):
        for k in range(i):
            equal=True
            for t in range(83):
                if labels[i,t]!=labels[k,t]:
                    equal=False;break
            if equal:return True
    return False

def verify(data,w,o,cores):
    # Phase variables first. Read equality and equal increments.
    ids={}
    def col(k,t):return ids.setdefault((k,t),len(ids))
    for (a,i),(b,j) in (w|o).values():
        for k,t in [(a,i),(b,j)]:col(k,t);col(k,t+1)
    def block(pair):
        (a,i),(b,j)=pair
        z=np.zeros((2,len(ids)+83),dtype=np.int32)
        z[0,len(ids)+data[a][i]]+=1;z[0,len(ids)+data[b][j]]-=1
        z[0,col(a,i)]-=1;z[0,col(b,j)]+=1
        z[1,col(a,i+1)]+=1;z[1,col(a,i)]-=1
        z[1,col(b,j+1)]-=1;z[1,col(b,j)]+=1
        return z%83
    fixed=np.vstack([block(e) for e in w.values()])
    choices={k:block(e) for k,e in o.items()}
    for core in cores:assert bad(np.vstack([fixed]+[choices[v] for v in core]))
    def cost(keys):
        indices={k:i+1 for i,k in enumerate(sorted(keys))}
        cs=[[indices[v] for v in c] for c in cores if set(c)<=keys]
        for k in range(25):
            with Solver(name='cadical195',bootstrap_with=cs) as s:
                s.append_formula(CardEnc.atmost(list(indices.values()),k).clauses)
                if s.solve():return k,len(cs)
    interior={k for k in o if min(j for name,j in w if name==k[0])<k[1]<max(j for name,j in w if name==k[0])}
    return dict(all=cost(set(o)),interior=cost(interior),n_interior=len(interior))

def conflict(data):
    graph=defaultdict(list)
    for k,(u,v) in {'H5':(0,1),'W1S':(0,2),'H1':(1,3),'H6':(2,3)}.items():
        a,i,b,j,n=WINDOWS[k]
        for t in range(n):
            x=(u,data[a][i+t]);y=(v,data[b][j+t])
            graph[x].append((y,k,t));graph[y].append((x,k,t))
    paths=[]
    for root in graph:
        q=deque([(root,[])]);seen={root}
        while q:
            a,p=q.popleft()
            if a!=root and a[0]==root[0]:paths.append(p);break
            for b,k,t in graph[a]:
                if b not in seen:seen.add(b);q.append((b,p+[(a,b,k,t)]))
    return min(paths,key=len)

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    w,o=setup(data)
    p=Path(__file__)
    keyfile=p.with_name('rotation_physical_compare.json')
    doc=json.loads(keyfile.read_bytes())
    assert sha256(json.dumps(doc['key']).encode()).hexdigest()==doc['key_hash']
    rows=doc['key']['rows']
    assert all(sorted(d)==list(range(83)) for d in rows)
    inv=[[row.index(i) for i in range(83)] for row in rows]
    for k,d in doc['key']['roots'].items():
        assert sorted(d)==list(range(83))
        emitted=[]
        for h in doc['inputs'][k][1:]:
            emitted.append(d[h]);out=[None]*83
            for j,c in enumerate(d):out[inv[h][j]]=c
            d=out
        assert emitted==data[k][1:]
    def value(x):return doc['inputs'][x[0]][x[1]]
    assert [key for key,(a,b) in (w|o).items() if value(a)!=value(b)]==[('W1S',0)]
    path=conflict(data);print(path,flush=True)
    lower=p.with_name('rotation_lower.json')
    cores=[[tuple(k) for k in c] for c in json.loads(lower.read_bytes())['result']['cores']]
    bounds=verify(data,w,o,cores)
    print(bounds,flush=True)
    p.with_suffix('.json').write_text(json.dumps(dict(bounds=bounds,path=path,replay=1027,coordinates='raw zero-based header-inclusive, named window offsets',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,lower,keyfile,CORPUS,p.with_name('paperclip_three_distances.py'))}),indent=1))
if __name__=='__main__':main()
