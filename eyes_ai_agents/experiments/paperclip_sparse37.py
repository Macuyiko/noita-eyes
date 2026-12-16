"""Necessary cover for sparse paperclip inputs, including singleton head intersections."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from paperclip_alphabet_bound import rotate, cover_bound, lookup
from paperclip_hidden_predecessor import CORPUS, ties, replay

N=83
LOW=(1<<64)-1
def groups(data,rate,edges):
    times=defaultdict(set)
    for seq in data.values():
        for t,c in enumerate(seq[1:]):
            times[c].add(t)
    graph=defaultdict(list)
    for es in edges.values():
        for (k,t),(j,u) in es:
            a,b=data[k][t],data[j][u]
            graph[a].append((b,t-1,u-1))
            graph[b].append((a,u-1,t-1))
    seen=set()
    groups=[]
    for root in sorted(times):
        if root in seen:continue
        order=[root]
        seen.add(root)
        for a in order:
            for b,_,_ in graph[a]:
                if b not in seen:
                    seen.add(b)
                    order.append(b)
        shapes=set()
        def visit(pos):
            if len(pos)==len(order):
                occupied=sum(1<<p for p in pos.values())
                reads=forced=0
                for a,p in pos.items():
                    for t in times[a]:
                        reads|=1<<((p-rate*t)%N)
                    for b,t,u in graph[a]:
                        x=(p-rate*t)%N
                        y=(pos[b]-rate*u)%N
                        if (y-x)%N==1:forced|=1<<x
                shapes.add((occupied,reads,forced))
                return
            a=order[len(pos)]
            choices=set(range(N))-set(pos.values())
            for b,t,u in graph[a]:
                if b in pos:
                    choices&={(pos[b]+rate*(t-u)+j)%N for j in (-1,0,1)}
            for p in choices:visit(pos|{a:p})
        visit({root:0})
        groups.append((order,shapes))
    return sorted(groups,key=lambda pair:(-len(pair[0]),-sum(len(times[c]) for c in pair[0])))

def pack(shapes,first):
    rows=[]
    for shape in sorted(shapes):
        for i in range(1 if first else N):
            row=[]
            for mask in shape:
                v=rotate(mask,i)
                row.extend([v&LOW,v>>64])
            rows.append(row)
    return np.array(rows,dtype=np.uint64)

@njit
def pop(x):
    n=0
    while x:
        x=x&(x-np.uint64(1))
        n+=1
    return n

@njit
def bound(lo,hi,f,g,lut):
    # Edge v = {v-1,v}. Delete all edges already covered by forced vertices.
    covered_lo=f|(f<<np.uint64(1))|(g>>np.uint64(18))
    covered_hi=g|(g<<np.uint64(1))|(f>>np.uint64(63))
    return pop(f)+pop(g)+cover_bound(lo&~covered_lo,hi&~covered_hi,lut)

@njit
def search(arr,i,a,b,l,h,f,g,lut,cap,nodes,budget):
    if i==len(arr):return 1
    for z in arr[i]:
        if z[0]&a or z[1]&b:continue
        nodes[i]+=1
        if nodes[i]>budget:return -1
        ll,hh,ff,gg=l|z[2],h|z[3],f|z[4],g|z[5]
        if bound(ll,hh,ff,gg,lut)>cap:continue
        st=search(arr,i+1,a|z[0],b|z[1],ll,hh,ff,gg,lut,cap,nodes,budget)
        if st:return st
    return 0

def test(data,edges,s,cap,lut,budget):
    comps=groups(data,s,edges)
    arr=[pack(shapes,i==0) for i,(_,shapes) in enumerate(comps)]
    nodes=np.zeros(len(arr),np.int64)
    status=search(arr,0,*([np.uint64(0)]*6),lut,cap,nodes,budget)
    return dict(status=int(status),nodes=nodes.tolist(),order=[g for g,_ in comps])

def main():
    lut=lookup()
    rng=random.Random(2067)
    for _ in range(200):
        # Small cyclic instances straddling slot 82/0, exact exhaustive cover.
        v=[(i-4)%83 for i in range(9)]
        reads=sum(1<<i for i in v[1:] if rng.randrange(2))
        pins=sum(1<<i for i in v if rng.randrange(3)==0)
        def feasible(m):
            return m&pins==pins and not reads&~(m|rotate(m,1))
        oracle=min(j.bit_count() for j in range(1<<9) if feasible(sum(1<<p for i,p in enumerate(v) if j>>i&1)))
        got=bound(*(np.uint64(x) for x in (reads&LOW,reads>>64,pins&LOW,pins>>64)),lut)
        assert got==oracle
    data=json.loads(CORPUS.read_bytes())['full']
    edges=ties(data)
    old=Path(__file__).with_name('paperclip_alphabet_witness.json')
    w=json.loads(old.read_bytes())['best']
    replay(data,w)
    # Check every planted component shape is retained, including all pinned heads.
    heads=sum(1<<i for i in w['heads'])
    for labels,shapes in groups(data,w['rate'],edges):
        root=w['ranks'][labels[0]]
        occupied=sum(1<<((w['ranks'][a]-root)%83) for a in labels)
        assert any(o==occupied and not rotate(f,root)&~heads and not rotate(r,root)&~(heads|rotate(heads,1)) for o,r,f in shapes)
    out={}
    files=[Path(__file__),CORPUS,old]+[Path(__file__).with_name(f'paperclip_{x}.py') for x in ('alphabet_bound','hidden_predecessor','three_distances')]
    for s in (13,22,35,48,61,70):
        out[s]=test(data,edges,s,37,lut,300000000)
        print(s,out[s]['status'],sum(out[s]['nodes']),flush=True)
        Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cap=37,coordinates='raw zero-based header-inclusive; origin zero at raw1',results=out,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
if __name__=='__main__':main()
