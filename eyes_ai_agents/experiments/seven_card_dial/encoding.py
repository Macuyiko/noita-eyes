"""Exact N754 formula relaxed to three independent relative orientation flips."""
from collections import Counter
import geometry as G

slots=G.slots
rotate=G.rotate
sign=G.sign

def action(p,t,flip=0):
    out=tuple(p[v] for v in t)
    if flip:out=(out[0],out[2],out[1])
    return rotate(out)

def build(n,labels,maps,last):
    m=G.build(n,labels,maps,last);removed=[]
    for t,s in zip(m['twists'],m['parities'],strict=True):
        for c in ([-t,m['mode']],[-t,s],[-m['mode'],-s,t]):
            assert m['clauses'].count(c)==1;m['clauses'].remove(c);removed.append(c)
    assert len(removed)==9 and not any(abs(v)==m['mode'] for c in m['clauses'] for v in c)
    m['removed_coupling_clauses']=removed
    return m

def assignment(m,chart,ps,flips):
    v=G.assignment(m,chart,ps,0)
    for z,b in zip(m['twists'],flips,strict=True):v[z]=bool(b)
    return v

dimacs=G.dimacs
