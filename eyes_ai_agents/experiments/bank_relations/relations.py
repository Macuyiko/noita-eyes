"""Necessary bank colors and exact rational linear relaxation, no key fit."""
from fractions import Fraction

def events(rows,n,H):
    all_events=[]
    for row in rows:
        owner={c:c for c in range(n) if c!=H};top=H;tokens=[];last={};records=[]
        for c in row:
            if c==top:b=None
            else:b=owner.pop(c);owner[top]=b;top=c
            t=len(tokens);tokens.append(b)
            if b is None:records.append(dict(token=None,repeat=False,between=[]));continue
            repeat=b in last;start=last.get(b,-1)+1
            between=sorted({q for q in tokens[start:t] if q is not None})
            records.append(dict(token=b,repeat=repeat,between=between));last[b]=t
        all_events.append(records)
    return all_events

def compile_relations(rows,n,H,alignments,allow_center=False):
    ev=events(rows,n,H);parent={c:c for c in range(n) if c!=H}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    structural=[];pairs=[]
    if not allow_center:
        structural += [dict(kind='FORBIDDEN_IDENTITY',cell=[i,j]) for i,row in enumerate(ev) for j,e in enumerate(row) if e['token'] is None]
    for i,s,j,t,length in alignments:
        assert s>=0 and t>=0 and s+length<=len(rows[i]) and t+length<=len(rows[j])
        for z in range(length):
            a,b=ev[i][s+z],ev[j][t+z];pairs.append(([i,s+z],[j,t+z]))
            if (a['token'] is None)!=(b['token'] is None):structural.append(dict(kind='IDENTITY_MISMATCH',cells=[[i,s+z],[j,t+z]]))
            elif a['token'] is not None:
                x,y=find(a['token']),find(b['token']);parent[max(x,y)]=min(x,y)
    groups={}
    for b in parent:groups.setdefault(find(b),[]).append(b)
    components=sorted(groups.values(),key=lambda a:a[0]);column={b:i for i,g in enumerate(components) for b in g};equations=[]
    for ca,cb in pairs:
        a,b=ev[ca[0]][ca[1]],ev[cb[0]][cb[1]]
        if a['token'] is None or b['token'] is None or not (a['repeat'] and b['repeat']):continue
        delta=len(a['between'])-len(b['between']);coeff=[0]*len(components)
        for c in a['between']:coeff[column[c]]+=1
        for c in b['between']:coeff[column[c]]-=1
        coeff[column[a['token']]]+=delta
        equations.append(dict(cells=[ca,cb],coefficients=coeff,rhs=delta))
    return dict(H=H,components=components,equations=equations,structural=structural)

def eliminate(problem):
    equations=problem['equations'];basis={};certificate=None
    for i,e in enumerate(equations):
        v=[Fraction(x) for x in e['coefficients']+[e['rhs']]];w={i:Fraction(1)}
        for pivot,(old,weights) in sorted(basis.items()):
            factor=v[pivot]
            if not factor:continue
            v=[a-factor*b for a,b in zip(v,old)]
            for j,q in weights.items():
                w[j]=w.get(j,Fraction(0))-factor*q
                if not w[j]:del w[j]
        pivot=next((j for j,x in enumerate(v[:-1]) if x),None)
        if pivot is None:
            if v[-1]:certificate=dict(weights={str(j):str(q) for j,q in w.items()},nonzero_rhs=str(v[-1]));break
        else:
            scale=v[pivot];basis[pivot]=([x/scale for x in v],{j:q/scale for j,q in w.items()})
    return dict(status='STRUCTURAL_CONTRADICTION' if problem['structural'] else 'RATIONAL_INCONSISTENT' if certificate else 'REAL_CONSISTENT',
                rank=len(basis),nullity=None if certificate else len(problem['components'])-len(basis),certificate=certificate)
