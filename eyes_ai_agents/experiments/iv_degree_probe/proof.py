import hashlib,itertools,json
from pathlib import Path
from degree import frames,edge_id
from model import matching
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pack=lambda x:json.dumps(x,separators=(',',':')).encode()
def assignment(M,u,n):
    T=len(M);v={1+t*n+x:bool(M[t]>>x&1) for t in range(T) for x in range(n)};v.update({1+T*n+x:x==u for x in range(n)})
    for x in range(n):
        for y in range(n):v[edge_id(x,y,n,T)]=x!=u and y!=u and all((M[t+1]>>x&1)==(M[t]>>y&1) for t in range(T-1))
    return v
def main():
    rolling=hashlib.sha256();cases=clauses=0
    for n in range(2,5):
        for T in range(1,4):
            C=list(frames(n,T));h=hashlib.sha256(b''.join(pack(c)+b'\n' for c in C)).hexdigest()
            for u in range(n):
                labels=[x for x in range(n) if x!=u]
                for image in itertools.permutations(labels):
                    G=list(range(n))
                    for x,y in zip(labels,image):G[x]=y
                    for bits in range(1<<(n-1)):
                        A=[labels[i] for i in range(n-1) if bits>>i&1];state=list(range(n));M=[]
                        for t in range(T):M.append(sum(int(state[x] in A)<<x for x in range(n)));state=[G[x] for x in state]
                        v=assignment(M,u,n);assert all(any(v[abs(q)]==(q>0) for q in row) for row in C);clauses+=len(C);cases+=1;rolling.update(pack([n,T,u,G,A,h])+b'\n')
    M=[44,22,19];n=7;u=6;v=assignment(M,u,n);C=list(frames(n,3));assert all(any(v[abs(q)]==(q>0) for q in row) for row in C) and all(row.bit_count()==3 for row in M);hall=matching(M,u,n);assert hall['status']=='HALL' and len(hall['S'])>len(hall['N'])>=1
    old=P.parent/'iv_lazy_columns';prior=json.loads((old/'proof_audit.json').read_text());assert prior['status']=='PASS_INDEPENDENT_WHOLE_COLUMN_HALL_FIXTURES'
    out=dict(status='PASS_EAGER_DEGREE_NECESSITY_FIXTURES',key_cases=cases,clauses_checked=clauses,digest=rolling.hexdigest(),degree_not_matching_counterexample=dict(n=n,u=u,M=M,hall=hall),prior_whole_column_proof_sha256=sha(old/'proof_audit.json'),proof_sha256=sha(Path(__file__)),degree_sha256=sha(P/'degree.py'),edges_sha256=sha(P/'edges.py'),model_sha256=sha(P/'model.py'));(P/'proof.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
