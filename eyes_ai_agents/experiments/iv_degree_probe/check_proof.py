"""Independent clause reconstruction/key admission; no producer imports."""
import hashlib,itertools,json
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pack=lambda x:json.dumps(x,separators=(',',':')).encode()
def clauses(n,T):
    C=[];E=lambda x,y:n*T+n+1+n*x+y;Z=lambda x:n*T+1+x
    for x in range(n):
        for y in range(n):
            for t in range(T-1):a=1+(t+1)*n+x;b=1+t*n+y;C.extend([[-E(x,y),-a,b],[-E(x,y),a,-b]])
            C.extend([[-E(x,y),-Z(x)],[-E(x,y),-Z(y)]])
    C.extend([[Z(x)]+[E(x,y) for y in range(n)] for x in range(n)]);C.extend([[Z(y)]+[E(x,y) for x in range(n)] for y in range(n)]);return C
def values(M,u,n):
    T=len(M);v={1+t*n+x:bool(M[t]>>x&1) for t in range(T) for x in range(n)};v.update({1+T*n+x:x==u for x in range(n)})
    for x in range(n):
        for y in range(n):v[n*T+n+1+n*x+y]=x!=u and y!=u and tuple(M[t+1]>>x&1 for t in range(T-1))==tuple(M[t]>>y&1 for t in range(T-1))
    return v
r=json.loads((P/'proof.json').read_text());rolling=hashlib.sha256();cases=count=0
for n in range(2,5):
    for T in range(1,4):
        C=clauses(n,T);h=hashlib.sha256(b''.join(pack(c)+b'\n' for c in C)).hexdigest()
        for u in range(n):
            labels=[x for x in range(n) if x!=u]
            for image in itertools.permutations(labels):
                G=list(range(n))
                for x,y in zip(labels,image):G[x]=y
                for mask in range(1<<(n-1)):
                    A=[x for i,x in enumerate(labels) if mask>>i&1];M=[]
                    for t in range(T):
                        row=0
                        for x in labels:
                            y=x
                            for _ in range(t):y=G[y]
                            if y in A:row|=1<<x
                        M.append(row)
                    v=values(M,u,n);assert all(any(v[abs(q)]==(q>0) for q in c) for c in C);cases+=1;count+=len(C);rolling.update(pack([n,T,u,G,A,h])+b'\n')
assert (cases,count,rolling.hexdigest())==(r['key_cases'],r['clauses_checked'],r['digest'])
ex=r['degree_not_matching_counterexample'];M=ex['M'];n=ex['n'];u=ex['u'];v=values(M,u,n);assert all(any(v[abs(q)]==(q>0) for q in c) for c in clauses(n,3));L=Counter(tuple(M[t+1]>>x&1 for t in range(2)) for x in range(n) if x!=u);R=Counter(tuple(M[t]>>x&1 for t in range(2)) for x in range(n) if x!=u);assert L!=R and set(L)==set(R)
for name,key in [('proof.py','proof_sha256'),('degree.py','degree_sha256'),('edges.py','edges_sha256'),('model.py','model_sha256')]:assert sha(P/name)==r[key]
assert sha(P.parent/'iv_lazy_columns/proof_audit.json')==r['prior_whole_column_proof_sha256']
out=dict(status='PASS_INDEPENDENT_EAGER_DEGREE_FIXTURES',key_cases=cases,clauses_checked=count,counterexample=True,proof_sha256=sha(P/'proof.json'),checker_sha256=sha(Path(__file__)));(P/'proof_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
