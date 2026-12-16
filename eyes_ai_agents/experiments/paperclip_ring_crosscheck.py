"""Independent bit-domain verification of circular rank constraints."""
from collections import defaultdict,deque
from itertools import product
import hashlib,json
from pathlib import Path
import numpy as np
from paperclip_three_distances import get,CORPUS

ALL=(1<<83)-1
def rot(v,d):
    d=d%83
    return ((v<<d)&ALL)|(v>>(83-d))
def allowed(v,d):
    return rot(v|rot(v,-1)|rot(v,1),d)

def cycles(edges):
    graphs=defaultdict(list)
    for k,es in enumerate(edges.values()):
        for a,b in es:
            graphs[a].append((b,k,1));graphs[b].append((a,k,-1))
    checks={}
    for root in graphs:
        seen={root:((0,0,0),0)}
        queue=[root]
        for a in queue:
            path,l=seen[a]
            for b,k,s in graphs[a]:
                u=list(path);u[k]+=s
                if b not in seen:
                    seen[b]=(tuple(u),l+1)
                    queue.append(b)
                else:
                    other,l2=seen[b]
                    diff=tuple(v-w for v,w in zip(u,other))
                    if not any(diff):continue
                    diff=max(diff,tuple(-v for v in diff))
                    bound=l+1+l2
                    checks[diff]=min(checks.get(diff,83),bound)
    return graphs,checks

def check(edges,verbose=False):
    g,checks=cycles(edges)
    ds=np.indices((42,83,83),dtype=np.int16).reshape(3,-1).T
    for v,l in sorted(checks.items(),key=lambda z:z[1]):
        t=(ds@v)%83
        ds=ds[np.minimum(t,83-t)<=l]
    if verbose:print('after closed walks',len(ds),flush=True)
    order=sorted(g,key=lambda a:-len(g[a]))
    vertices=set(order)
    def propagate(ds,root):
        domains={x:ALL for x in order}
        domains[root]=1
        q=deque([root])
        while q:
            a=q.popleft()
            v=domains[a]
            for b,k,s in g[a]:
                u=domains[b]&allowed(v,s*ds[k])
                if u==domains[b]:continue
                if not u:return False
                domains[b]=u
                q.append(b)
        owners={}
        def place(a,seen):
            opts=domains[a]
            while opts:
                bit=opts&-opts;opts-=bit
                if bit in seen:continue
                seen.add(bit)
                if bit not in owners or place(owners[bit],seen):
                    owners[bit]=a;return True
            return False
        return all(place(a,set()) for a in sorted(order,key=lambda a:domains[a].bit_count()))
    left=[]
    for d in ds.tolist():
        if all(propagate(d,r) for r in order):left.append(d)
    if verbose:print('after rooted domain and matching checks',len(left),flush=True)
    return dict(cycle_survivors=len(ds),remaining=left)
if __name__=='__main__':
    data=json.loads(CORPUS.read_bytes())['full']
    e=get(data,'full')
    full={k:e[k] for k in ('H1','H3','H5')}
    out=check(full,True)
    weak=get(data,'repeat')
    out['drop_singleton']=[]
    for k,edges in full.items():
        for pair in edges:
            if pair in weak[k]:continue
            reduced=dict(full)
            reduced[k]=[p for p in edges if p!=pair]
            result=check(reduced)
            out['drop_singleton'].append(dict(passage=k,pair=pair,remaining_centers=result['remaining']))
    print('deletions',len(out['drop_singleton']),'with possible centers',
          sum(bool(r['remaining_centers']) for r in out['drop_singleton']),flush=True)
    out['hashes']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (CORPUS,Path(__file__),Path(__file__).with_name('paperclip_three_distances.py'))}
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

