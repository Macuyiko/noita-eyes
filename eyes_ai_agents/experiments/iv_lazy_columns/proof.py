import hashlib,itertools,json
from pathlib import Path
from model import matching
from edges import links
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pack=lambda x:json.dumps(x,separators=(',',':')).encode()
def main():
    rolling=hashlib.sha256();cuts=admissions=0;link_hash=hashlib.sha256();link_cases=0
    for T in range(1,4):
        for bits in range(1<<(2*T)):
            for y in (0,1):
                for enabled in (False,True):
                    e=2*T+3;C=list(links(e,0,y,2,T));value={j+1:bool(bits>>j&1) for j in range(2*T)};value[e]=enabled;holds=all(any(value[abs(v)]==(v>0) for v in row) for row in C);equal=all((bits>>((t+1)*2)&1)==(bits>>(t*2+y)&1) for t in range(T-1));assert holds==(not enabled or equal);link_hash.update(pack([T,bits,y,enabled,C,holds])+b'\n');link_cases+=1
    for n in range(2,5):
        for T in range(1,4):
            for cap in range(n):
                valid=[]
                for u in range(n):
                    labels=[x for x in range(n) if x!=u]
                    for image in itertools.permutations(labels):
                        G=list(range(n))
                        for x,y in zip(labels,image):G[x]=y
                        for A in itertools.combinations(labels,cap):
                            state=list(range(n));M=[]
                            for t in range(T):M.append(sum(int(state[x] in A)<<x for x in range(n)));state=[G[x] for x in state]
                            valid.append((u,M))
                for u in range(n):
                    options=[sum(1<<x for x in A) for A in itertools.combinations([x for x in range(n) if x!=u],cap)]
                    for M in itertools.product(options,repeat=T):
                        h=matching(M,u,n)
                        if h['status']=='MATCHED':continue
                        pairs=[[x,y] for x in h['S'] for y in range(n) if y!=u and y not in h['N']]
                        def allowed(M,x,y):return all((M[t+1]>>x&1)==(M[t]>>y&1) for t in range(T-1))
                        assert not any(allowed(M,x,y) for x,y in pairs)
                        for uu,MM in valid:assert uu!=u or any(allowed(MM,x,y) for x,y in pairs);admissions+=1
                        rolling.update(pack([n,T,cap,u,list(M),h,pairs])+b'\n');cuts+=1
    old=P.parent/'iv_lazy_hall';padding=json.loads((old/'proof_audit.json').read_text());assert padding['status']=='PASS_INDEPENDENT_LAZY_HALL_CUT_FIXTURES' and (P/'model.py').read_bytes()==(old/'model.py').read_bytes()
    out=dict(status='PASS_WHOLE_COLUMN_HALL_PROOF_FIXTURES',cuts=cuts,valid_key_admissions=admissions,cut_digest=rolling.hexdigest(),link_cases=link_cases,link_digest=link_hash.hexdigest(),padding_reused_sha256=sha(old/'proof_audit.json'),proof_sha256=sha(Path(__file__)),model_sha256=sha(P/'model.py'),edges_sha256=sha(P/'edges.py'));(P/'proof.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
