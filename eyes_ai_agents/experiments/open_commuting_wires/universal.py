"""Produce checkable shifted XOR sums of loop equations in the Laurent polynomial ring."""
from run import HERE,ROOT,getmaps,graph,combinations,json,hashlib
from itertools import product
Z=(0,0,0)
def shift(terms,delta):
    a,b,c=delta
    return {(g,x+a,y+b,z+c) for g,x,y,z in terms}
def displacement(k,sign):
    return tuple(sign*int(i==k) for i in range(3))
def affine(v,k,back):
    unit={(k,*Z)}
    if back:return shift(v^unit,displacement(k,-1))
    return shift(v,displacement(k,1))^unit
def equations(ms):
    nodes,tree,_=graph(ms)[0]
    labels={nodes[0]:set()}
    for a,k,b in tree:labels[b]=affine(labels[a],k//2,k%2)
    eq=[]
    for k,m in enumerate(ms):
        for a,b in m:
            if a not in labels:continue
            rel=affine(labels[a],k,False)^labels[b]
            if rel:eq.append(((a,k,b),rel))
    return nodes[0],tree,labels,eq
def solve(ms,r):
    root,tree,labels,eq=equations(ms)
    ids={}
    def bits(s):
        return sum(1<<ids.setdefault(term,len(ids)) for term in sorted(s))
    targets=[bits({(k,*Z)}) for k in range(3)]
    piv={}
    cert={}
    ops=[]
    def reduce(x,w):
        while x and x.bit_length() in piv:
            k=x.bit_length()
            x^=piv[k];w^=cert[k]
        return x,w
    shifts=sorted(product(range(-r,r+1),repeat=3),key=lambda d:(sum(map(abs,d)),d))
    for delta in shifts:
        for edge,rel in eq:
            x=bits(shift(rel,delta));w=1<<len(ops)
            ops.append((edge,delta))
            x,w=reduce(x,w)
            if x:piv[x.bit_length()]=x;cert[x.bit_length()]=w
        found=[reduce(t,0) for t in targets]
        if all(not x for x,w in found):break
    def unpack(w):
        return [ops[j] for j in range(len(ops)) if w>>j&1]
    return dict(root=root,tree=tree,terms=len(ids),rank=len(piv),probes=len(ops),
                certificates=[unpack(w) if not x else None for x,w in found])
if __name__=='__main__':
    maps=getmaps()
    for r in range(4):
        proof=solve(maps,r)
        lengths=[None if p is None else len(p) for p in proof['certificates']]
        print(r,proof['terms'],lengths,flush=True)
        if all(lengths):break
    (HERE/'proof.json').write_text(json.dumps(proof,indent=2))
