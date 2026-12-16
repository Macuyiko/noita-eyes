"""Independent full-column/guard proof oracle, no producer imports."""
import hashlib,itertools,json
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pack=lambda x:json.dumps(x,separators=(',',':')).encode();r=json.loads((P/'proof.json').read_text());cut_hash=hashlib.sha256();link_hash=hashlib.sha256();cuts=admissions=link_cases=0
for T in range(1,4):
    for bits in range(1<<(2*T)):
        M=[[bool(bits>>(2*t+x)&1) for x in range(2)] for t in range(T)]
        for y in (0,1):
            for enabled in (False,True):
                e=2*T+3;C=[]
                for t in range(T-1):a=1+2*(t+1);b=1+2*t+y;C.extend([[-e,-a,b],[-e,a,-b]])
                holds=not enabled or all(M[t+1][0]==M[t][y] for t in range(T-1));link_hash.update(pack([T,bits,y,enabled,C,holds])+b'\n');link_cases+=1
for n in range(2,5):
    for T in range(1,4):
        for cap in range(n):
            valid=[]
            for u in range(n):
                labels=[x for x in range(n) if x!=u]
                for image in itertools.permutations(labels):
                    G=dict(zip(labels,image))
                    for A in itertools.combinations(labels,cap):
                        table=[]
                        for t in range(T):
                            row=0
                            for x in labels:
                                y=x
                                for _ in range(t):y=G[y]
                                if y in A:row|=1<<x
                            table.append(row)
                        valid.append((u,table))
            for u in range(n):
                choices=[sum(1<<x for x in A) for A in itertools.combinations([x for x in range(n) if x!=u],cap)]
                for M in itertools.product(choices,repeat=T):
                    L=defaultdict(list);R=defaultdict(list)
                    for x in range(n):
                        if x!=u:L[sum((M[t+1]>>x&1)<<t for t in range(T-1))].append(x);R[sum((M[t]>>x&1)<<t for t in range(T-1))].append(x)
                    bad=[s for s in L if len(L[s])>len(R[s])]
                    if not bad:continue
                    sig=min(bad);S=L[sig];N=R[sig];pairs=[[x,y] for x in S for y in range(n) if y!=u and y not in N]
                    for uu,table in valid:assert uu!=u or any(all((table[t+1]>>x&1)==(table[t]>>y&1) for t in range(T-1)) for x,y in pairs);admissions+=1
                    h=dict(status='HALL',signature=sig,S=S,N=N);cut_hash.update(pack([n,T,cap,u,list(M),h,pairs])+b'\n');cuts+=1
assert (cuts,admissions,cut_hash.hexdigest(),link_cases,link_hash.hexdigest())==(r['cuts'],r['valid_key_admissions'],r['cut_digest'],r['link_cases'],r['link_digest'])
for name,key in [('proof.py','proof_sha256'),('model.py','model_sha256'),('edges.py','edges_sha256')]:assert sha(P/name)==r[key]
assert sha(P.parent/'iv_lazy_hall/proof_audit.json')==r['padding_reused_sha256']
out=dict(status='PASS_INDEPENDENT_WHOLE_COLUMN_HALL_FIXTURES',cuts=cuts,admissions=admissions,link_cases=link_cases,proof_sha256=sha(P/'proof.json'),checker_sha256=sha(Path(__file__)));(P/'proof_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
