"""Rotation-invariant paperclip alphabet lower bound using tied label components."""
from collections import defaultdict
import hashlib,json
from pathlib import Path
import numpy as np
from numba import njit
from paperclip_three_distances import CORPUS,WINDOWS,get
MASK=(1<<83)-1

def components(data,s):
    adj=defaultdict(list)
    for k,edges in get(data,'repeat').items():
        _,t,_,u,_=WINDOWS[k]
        for a,b in edges:
            adj[a].append((b,s*(u-t)))
            adj[b].append((a,s*(t-u)))
    left=set(adj)
    blocks=[]
    while left:
        root=min(left)
        order=[root];left.remove(root)
        for a in order:
            for b,d in adj[a]:
                if b in left:left.remove(b);order.append(b)
        shapes=[]
        def dfs(pos):
            if len(pos)==len(order):
                occupied=sum(1<<p for p in pos.values())
                accessed=0
                for seq in data.values():
                    for t,c in enumerate(seq[1:]):
                        if c in pos:accessed|=1<<((pos[c]-s*t)%83)
                shapes.append((occupied,accessed))
                return
            x=order[len(pos)]
            opts=set(range(83))-set(pos.values())
            for y,d in adj[x]:
                if y in pos:opts&={(pos[y]-d+j)%83 for j in (-1,0,1)}
            for v in opts:dfs(pos|{x:v})
        dfs({root:0})
        blocks.append((order,shapes))
    return sorted(blocks,key=lambda b:-len(b[0]))

def rotate(v,i):return ((v<<i)&MASK)|(v>>(83-i))
def packed(shapes,translate):
    out=[]
    for a,b in shapes:
        for i in range(83 if translate else 1):
            x,y=rotate(a,i),rotate(b,i)
            out.append((x&((1<<64)-1),x>>64,y&((1<<64)-1),y>>64))
    return np.array(out,dtype=np.uint64)

def lookup():
    # Maximum matching on a path with the incoming vertex already used or free.
    a=np.zeros((2,256,2),np.uint8)
    for busy in range(2):
        for byte in range(256):
            last=busy;count=0
            for i in range(8):
                take=((byte>>i)&1) and not last
                count+=take
                last=int(take)
            a[busy,byte]=[count,last]
    return a
@njit
def path(lo,hi,table):
    busy=0;n=0
    for _ in range(8):
        v=int(lo&np.uint64(255))
        n+=int(table[busy,v,0]);busy=int(table[busy,v,1])
        lo=lo>>np.uint64(8)
    for _ in range(3):
        v=int(hi&np.uint64(255))
        n+=int(table[busy,v,0]);busy=int(table[busy,v,1])
        hi=hi>>np.uint64(8)
    return n

@njit
def census(a,b,table):
    best=84
    tested=0
    for z in a:
        for y in b:
            if z[0]&y[0] or z[1]&y[1]:continue
            tested+=1
            lo=z[2]|y[2];hi=z[3]|y[3]
            # Exact matching on the cycle by cases on edge 0.
            skip=path(lo&~np.uint64(1),hi,table)
            take=0
            if lo&np.uint64(1):
                take=1+path(lo&~np.uint64(3),hi&~(np.uint64(1)<<np.uint64(18)),table)
            best=min(best,max(skip,take))
    return best,tested

@njit
def cover_bound(lo,hi,table):
    skip=path(lo&~np.uint64(1),hi,table)
    if lo&np.uint64(1):
        skip=max(skip,1+path(lo&~np.uint64(3),hi&~(np.uint64(1)<<np.uint64(18)),table))
    return skip

@njit
def extend(arrays,i,used0,used1,lo,hi,table,limit,nodes):
    if i==len(arrays):return 1
    for z in arrays[i]:
        if (z[0]&used0) or (z[1]&used1):continue
        nodes[0]+=1
        if nodes[0]>80000000:return -1
        x=lo|z[2]
        y=hi|z[3]
        if cover_bound(x,y,table)>limit:continue
        status=extend(arrays,i+1,used0|z[0],used1|z[1],x,y,table,limit,nodes)
        if status:return status
    return 0

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    table=lookup()
    rng=np.random.default_rng(2066)
    for _ in range(100):
        a,b=rng.integers(0,2,size=(2,83))
        def mask(q):return sum(1<<i for i,v in enumerate(q) if v)
        z=mask(a|b)
        count,trials=census(packed([(0,mask(a))],False),packed([(0,mask(b))],False),table)
        # Exact minimum vertex cover by independent two-state dynamic program.
        def cover(first):
            dp=[999,999];dp[first]=first
            for i in range(1,83):
                dp=[min(dp[j] for j in (0,1) if j or not z>>i&1),1+min(dp)]
            return min(dp[j] for j in (0,1) if first or j or not z&1)
        assert count<=min(cover(0),cover(1)) and trials==1
    out={}
    for s in (13,22,35,48,61,70):
        blocks=components(data,s)
        a,b=blocks[:2]
        bound,num=census(packed(a[1],False),packed(b[1],True),table)
        out[s]=dict(bound=bound,placements=num,components=[a[0],b[0]],shapes=[len(a[1]),len(b[1])])
        # First two components enumerate all relative positions; only branches
        # still below the candidate cap need to try the other five components.
        arrays=[packed(shapes,i>0) for i,(_,shapes) in enumerate(blocks)]
        zero=np.uint64(0)
        gates=[]
        for cap in range(bound,42):
            nodes=np.zeros(1,dtype=np.int64)
            status=extend(arrays,0,zero,zero,zero,zero,table,cap,nodes)
            gates.append([cap,status,int(nodes[0])])
            if status:break
        out[s]['all_components_lower']=gates[-1][0]
        out[s]['gates']=gates
        print(s,gates,flush=True)
    files=[CORPUS,Path(__file__),Path(__file__).with_name('paperclip_three_distances.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

