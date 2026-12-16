"""Producer recurrences and pair-graph certificate search."""
from itertools import combinations
def base(raw):
    R=list(range(83));h=raw[0];top=h;out=[]
    for c in raw[1:]:
        if c==top:raise ValueError('REPEAT')
        x=R[c];out.append(x);R[top]=x;R[c]=h;top=c
    return out
def carriers(raw,frame,u=None):
    if frame=='v':return base(raw),raw[0],1
    if frame=='s':return base(raw[1:]),raw[1],2
    h=raw[0];return [h if x==u else x for x in base(raw)],u,1
def witness(rows,pivots,offsets,a,b,bag):
    for m,row in enumerate(rows):
        if a==pivots[m] or b==pivots[m]:continue
        prev=None;at=None;parity={};index=0
        for t,c in enumerate(row):
            if c not in (a,b):continue
            if c==prev:
                edge=[at+offsets[m],t+offsets[m]]
                if not bag:return [m]+edge
                parity.setdefault((index-1)%2,edge)
                if len(parity)==2:return [m]+parity[0]+parity[1]
            prev=c;at=t;index+=1
    return None
def graph(rows,pivots,offsets,bag):
    nodes=sorted(set(c for row in rows for c in row));edges={a:set() for a in nodes}
    for a,b in combinations(nodes,2):
        if witness(rows,pivots,offsets,a,b,bag) is not None:edges[a].add(b);edges[b].add(a)
    return edges
def greedy(G,cap=31):
    best=[];starts=0
    for a in sorted(G):
        starts+=1;clique=[a];candidates=set(G[a])
        while candidates:
            b=max(candidates,key=lambda v:(len(G[v]&candidates),-v));clique.append(b);candidates&=G[b]
            if len(clique)>=cap:break
        if len(clique)>len(best):best=clique
        if len(best)>=cap:break
    return best,starts
def packed(G):return [[v,sorted(G[v])] for v in sorted(G)]
