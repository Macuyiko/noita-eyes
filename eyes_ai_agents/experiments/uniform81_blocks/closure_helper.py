import hashlib
import itertools
import json
from pathlib import Path
import random
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def closure(maps,labels,pair,trace=False):
    parent = {x:x for x in labels}
    def root(x):
        while x != parent[x]:
            x = parent[x]
        return x
    proof = []
    def merge(a,b,reason):
        a,b = root(a),root(b)
        if a == b:
            return False
        parent[max(a,b)] = min(a,b)
        if trace:
            proof.append(reason)
        return True
    merge(*pair,[-1,*pair])
    operations = maps+[{y:x for x,y in m.items()} for m in maps]
    while True:
        changed = False
        for j,m in enumerate(operations):
            representative = {}
            for x,y in m.items():
                r = root(x)
                if r in representative:
                    u,v = representative[r]
                    changed |= merge(y,v,[j,u,x,v,y])
                else:
                    representative[r] = x,y
        if not changed:
            break
    groups = {}
    for x in labels:
        groups.setdefault(root(x),[]).append(x)
    return sorted(groups.values()),proof


def bounds(maps,labels):
    out = []
    for a,b in itertools.combinations(labels,2):
        groups,_ = closure(maps,labels,(a,b))
        out.append([a,b,max(map(len,groups))])
    return out


def clique(labels,forbidden,target=10):
    indices = {x:k for k,x in enumerate(labels)}
    neighbors = [0]*len(labels)
    for a,b in forbidden:
        x,y = indices[a],indices[b]
        neighbors[x] |= 1<<y
        neighbors[y] |= 1<<x
    calls = 0
    def coloring(candidates):
        order,colors,color = [],[],0
        remaining = candidates
        while remaining:
            color += 1
            available = remaining
            while available:
                bit = available & -available
                v = bit.bit_length()-1
                order.append(v); colors.append(color)
                remaining &= ~bit
                available &= ~bit & ~neighbors[v]
        return order,colors
    def visit(chosen,candidates):
        nonlocal calls
        calls += 1
        if len(chosen) >= target:
            return chosen
        order,colors = coloring(candidates)
        for k in range(len(order)-1,-1,-1):
            if len(chosen)+colors[k] < target:
                return None
            v = order[k]
            found = visit(chosen+[v],candidates & neighbors[v])
            if found is not None:
                return found
            candidates &= ~(1<<v)
        return None
    found = visit([], (1<<len(labels))-1)
    return {'clique':[labels[k] for k in found] if found else None,'calls':calls}


