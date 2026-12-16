"""Fixed input ring, unknown output permutation: exact backward-gap encoding."""
import hashlib
from ortools.sat.python import cp_model
def backward(ring):
    return [next(d for d in range(1,len(ring)+1) if ring[(j-d)%len(ring)]==ring[j]) for j in range(len(ring))]
def build(rows,ring,N=83):
    L=len(ring);G=backward(ring);limit=min(max(G),N-1);m=cp_model.CpModel();q=[m.NewIntVar(0,N-1,f'q_{v}') for v in range(N)];m.AddAllDifferent(q);edges={};paths=[]
    for i,row in enumerate(rows):
        prev=None;pos=m.NewConstant(0);path=[]
        for j,raw in enumerate(row):
            edge=(prev,raw)
            if edge not in edges:
                d=m.NewIntVar(1,limit,f'd_{prev}_{raw}');wrap=m.NewBoolVar(f'outwrap_{prev}_{raw}');m.Add(d==q[raw]-(q[prev] if prev is not None else 0)+N*wrap);edges[edge]=d
            d=edges[edge];dest=m.NewIntVar(0,L-1,f'p_{i}_{j}');w=m.NewBoolVar(f'inwrap_{i}_{j}');m.Add(dest==pos+d-L*w)
            g=m.NewIntVar(min(G),max(G),f'gap_{i}_{j}');m.AddElement(dest,G,g);m.Add(d<=g);path.append(dest);pos=dest;prev=raw
        paths.append(path)
    return m,q,paths,dict(input_length=L,output_length=N,cells=sum(map(len,rows)),distinct_edges=len(edges),max_move=limit,explicit_q=N,position_variables=sum(map(len,rows)))
def proto_hash(m):return hashlib.sha256(str(m.Proto()).encode()).hexdigest()
