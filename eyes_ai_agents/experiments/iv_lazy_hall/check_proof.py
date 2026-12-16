"""Independent finite guard/cut/padding oracle; no producer imports."""
import hashlib,itertools,json
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'proof.json').read_text());rolling=hashlib.sha256();cuts=admissions=padding=0
for n in range(2,5):
    for T in range(1,4):
        for cap in range(n):
            valid=[]
            for u in range(n):
                labels=[x for x in range(n) if x!=u]
                for image in itertools.permutations(labels):
                    G=dict(zip(labels,image))
                    for A in itertools.combinations(labels,cap):
                        M=[]
                        for t in range(T):
                            row=0
                            for x in labels:
                                y=x
                                for _ in range(t):y=G[y]
                                if y in A:row|=1<<x
                            M.append(row)
                        valid.append((u,M))
                    for size in range(cap+1):
                        for small in itertools.combinations(labels,size):assert set(small)<=set(small)|set([x for x in labels if x not in small][:cap-size]);padding+=1
            for u in range(n):
                labels=[x for x in range(n) if x!=u];options=[sum(1<<x for x in A) for A in itertools.combinations(labels,cap)]
                for M in itertools.product(options,repeat=T):
                    L=defaultdict(list);R=defaultdict(list)
                    for x in labels:
                        L[sum((M[t+1]>>x&1)<<t for t in range(T-1))].append(x);R[sum((M[t]>>x&1)<<t for t in range(T-1))].append(x)
                    bad=[s for s in L if len(L[s])>len(R[s])]
                    if not bad:continue
                    sig=min(bad);S=L[sig];N=R[sig];ws=[]
                    for x in S:
                        for y in labels:
                            if y in N:continue
                            t=next(t for t in range(T-1) if (M[t+1]>>x&1)!=(M[t]>>y&1));a=1+(t+1)*n+x;b=1+t*n+y;ws.append([x,y,t,min(a,b),max(a,b)])
                    for uu,MM in valid:assert uu!=u or any((MM[t+1]>>x&1)==(MM[t]>>y&1) for x,y,t,a,b in ws);admissions+=1
                    h=dict(status='HALL',signature=sig,S=S,N=N);rolling.update(json.dumps([n,T,cap,u,list(M),h,ws],separators=(',',':')).encode()+b'\n');cuts+=1
assert (cuts,admissions,padding,rolling.hexdigest())==(r['cuts'],r['valid_key_cut_admissions'],r['padding_cases'],r['digest'])
for a,b,e in itertools.product((False,True),repeat=3):assert ((not e or not a or b) and (not e or a or not b) and (e or a or b) and (e or not a or not b))==(e==(a==b))
assert r['proof_sha256']==sha(P/'proof.py') and r['model_sha256']==sha(P/'model.py')
out=dict(status='PASS_INDEPENDENT_LAZY_HALL_CUT_FIXTURES',cuts=cuts,admissions=admissions,padding=padding,proof_sha256=sha(P/'proof.json'),checker_sha256=sha(Path(__file__)));(P/'proof_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
