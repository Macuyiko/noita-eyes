"""Exact fixed-ring order, split into relative permutation and shared phase."""
import hashlib
from ortools.sat.python import cp_model
def build(rows,ring,N=83):
    L=len(ring);G=[next(d for d in range(1,L+1) if ring[(p-d)%L]==ring[p]) for p in range(L)];limit=min(max(G),N-1)
    m=cp_model.CpModel();r=[m.NewIntVar(0,N-1,f'r_{c}') for c in range(N)];h=m.NewIntVar(0,N-1,'phase');m.AddAllDifferent(r);m.Add(r[0]==0);edges={};paths=[]
    for panel,row in enumerate(rows):
        prev=None;pos=m.NewConstant(0);path=[]
        for j,cur in enumerate(row):
            key=(prev,cur)
            if key not in edges:
                d=m.NewIntVar(1,limit,f'd_{prev}_{cur}');wrap=m.NewBoolVar(f'outwrap_{prev}_{cur}')
                m.Add(d==r[cur]+h-N*wrap if prev is None else d==r[cur]-r[prev]+N*wrap);edges[key]=d
            d=edges[key];dest=m.NewIntVar(0,L-1,f'p_{panel}_{j}');wrap=m.NewBoolVar(f'inwrap_{panel}_{j}');m.Add(dest==pos+d-L*wrap);gap=m.NewIntVar(min(G),max(G),f'gap_{panel}_{j}');m.AddElement(dest,G,gap);m.Add(d<=gap);path.append(dest);pos=dest;prev=cur
        paths.append(path)
    return m,r,h,paths,dict(input_length=L,output_length=N,cells=sum(map(len,rows)),distinct_edges=len(edges),max_move=limit,relative_variables=N,phase_variables=1)
def add_hint(m,r,h,q):
    N=len(r);phase=q[0]
    for v,value in zip(r,q):m.AddHint(v,(value-phase)%N)
    m.AddHint(h,phase)
    return dict(relative=[(value-phase)%N for value in q],phase=phase)
def proto_hash(m):return hashlib.sha256(str(m.Proto()).encode()).hexdigest()
