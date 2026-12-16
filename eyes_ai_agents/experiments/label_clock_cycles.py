"""Certify lower bounds for every fixed cyclic readout period using directed closed walks."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib
import json
import math
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

here=Path(__file__).resolve().parent
source=here/"label_parity_transfer.json"
corpus=here.parent/"data/corpus.json"
rows=json.loads(corpus.read_bytes())["full"]
prior=json.loads(source.read_bytes())
counts=Counter((a,b) for row in rows.values() for a,b in zip(row[1:],row[2:]))
edges=sorted(counts)
index={e:i for i,e in enumerate(edges)}
adj=defaultdict(set)
for a,b in edges:adj[a].add(b)

def cycles(lengths):
    rings=[]
    def visit(path):
        x=path[-1]
        if len(path) in lengths and path[0] in adj[x]:rings.append(tuple(path))
        if len(path)<max(lengths):
            for y in adj[x]:
                if y>path[0] and y not in path:visit(path+[y])
    for x in range(83):visit([x])
    return rings

def certificate(rings):
    ii=[];jj=[]
    for j,path in enumerate(rings):
        for a,b in zip(path,path[1:]+path[:1]):ii.append(index[a,b]);jj.append(j)
    m=coo_matrix((np.ones(len(ii)),(ii,jj)),shape=(len(edges),len(rings))).tocsr()
    result=linprog(-np.ones(len(rings)),A_ub=m,b_ub=[counts[e] for e in edges],bounds=(0,None),method="highs")
    assert result.success
    scale=100000
    # Round down and check every edge budget exactly with integers.
    used=Counter();packing=[]
    for path,x in zip(rings,result.x):
        units=max(0,math.floor(x*scale+1e-8))
        if units:
            packing.append([path,units])
            for edge in zip(path,path[1:]+path[:1]):used[edge]+=units
    assert all(used[e]<=scale*counts[e] for e in edges)
    total=sum(u for _,u in packing)
    return dict(bound=(total+scale-1)//scale,scale=scale,cycles=packing)

rings=cycles({2,3,4,5})
out={"odd":certificate([r for r in rings if len(r) in (2,4)]),
     "three":certificate([r for r in rings if len(r)!=3]),
     "five":certificate([r for r in rings if len(r)!=5]),
     "seven_or_more":certificate(rings)}
# For an odd p choose a cut of the cycle colouring alternate phases. At
# most floor((W-E)/p) correctly advancing transitions lie at its seam.
w=prior["total"];lb=prior["certificate"]["lower"]
def odd_cut(p):return max(0,(p*lb-w+p-2)//(p-1))
out["bounds"]={p:(lb if p%2==0 else max(odd_cut(p),out["three" if p==3 else "five" if p==5 else "seven_or_more"]["bound"])) for p in (2,3,5,7,9,11)}
out["scope"]="Nine canonical body streams. Every label gets one fixed phase in Z/p, normal transition increments phase by one. Arbitrary initial phase and exceptional transitions. Uses full directed bigram multiplicities. Every packed cycle length indivisible by p must include a defective transition type; capacities weighted by occurrences. Odd cut formula extends to any odd period. No plaintext or source assumptions."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print(out["bounds"],"all odd cycle-only",out["odd"]["bound"])
