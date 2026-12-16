"""Exact fixed-H joint bank/order encoding using static tokens."""
import hashlib
import importlib.util
from pathlib import Path
from ortools.sat.python import cp_model

spec=importlib.util.spec_from_file_location('n93_frozen_tokens',Path(__file__).resolve().parent.parent/'bank_tokens/tokens.py');T=importlib.util.module_from_spec(spec);spec.loader.exec_module(T)

def build(rows,n,cap,H):
    m=cp_model.CpModel();k=m.NewIntVar(0,(n-1)//2,'insertion_mirror')
    p=[m.NewIntVar(0,n-1,f'p_{b}') for b in range(n)];m.AddAllDifferent(p);m.Add(p[H]==k)
    assert 1<=cap<=n-1
    active=[m.NewIntVar(0,n-1,f'alphabet_{j}') for j in range(cap)]
    for j,v in enumerate(active):
        m.Add(v!=k)
        if j:m.Add(active[j-1]<v)
    zero=m.NewBoolVar('insertion_zero');m.Add(k==0).OnlyEnforceIf(zero);m.Add(k!=0).OnlyEnforceIf(zero.Not())
    m.Add(active[-1]==n-1);m.Add(active[0]==0).OnlyEnforceIf(zero.Not())
    left={}
    for b in range(n):
        if b==H:continue
        left[b]=m.NewBoolVar(f'left_{b}');m.Add(p[b]<k).OnlyEnforceIf(left[b]);m.Add(p[b]>k).OnlyEnforceIf(left[b].Not())
    m.Add(sum(left.values())==k);comparisons={}
    def before(a,b):
        if a>b:return before(b,a).Not()
        key=(a,b)
        if key not in comparisons:
            z=m.NewBoolVar(f'before_{a}_{b}');m.Add(p[a]<p[b]).OnlyEnforceIf(z);m.Add(p[a]>p[b]).OnlyEnforceIf(z.Not());comparisons[key]=z
        return comparisons[key]
    slots=[];cache={};counts={'first_cells':0,'repeat_cells':0}
    for i,row in enumerate(rows):
        q=[];tokens=T.selected_tokens(row,H,n)
        for j,e in enumerate(T.masks(tokens)):
            b=e['token']
            if b is None:raise ValueError('forbidden center selection')
            first=e['first'];mask=e['mask'];key=(b,first,mask);counts['first_cells' if first else 'repeat_cells']+=1
            if key not in cache:
                members=[u for u in left if mask>>u&1];slot=m.NewIntVar(0,n-1,f'slot_expr_{len(cache)}')
                if first:
                    m.Add(slot==p[b]+len(members)*(1-left[b])-sum(before(u,b) for u in members))
                else:
                    count=sum(left[u] for u in members)
                    m.Add(slot==k+1+len(members)-count-(len(members)+2)*left[b])
                letter=m.NewIntVar(0,cap-1,f'letter_{len(cache)}');m.AddElement(letter,active,slot);cache[key]=slot
            q.append(cache[key])
        slots.append(q)
    counts.update(unique_slot_expressions=len(cache),pair_comparisons=len(comparisons))
    return m,p,k,active,slots,counts

def proto_hash(m):return hashlib.sha256(str(m.Proto()).encode()).hexdigest()
