import hashlib,itertools,json
from pathlib import Path
from model import matching,witnesses,equality
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    rolling=hashlib.sha256();cuts=admissions=padding=0
    for bits in itertools.product((False,True),repeat=3):
        a,b,e=bits;value={1:a,2:b,3:e};holds=all(any(value[abs(v)]==(v>0) for v in clause) for clause in equality(3,1,2));assert holds==(e==(a==b))
    for n in range(2,5):
        for T in range(1,4):
            for cap in range(n):
                valid=[]
                for u in range(n):
                    labels=[x for x in range(n) if x!=u]
                    for pp in itertools.permutations(labels):
                        G=list(range(n))
                        for x,y in zip(labels,pp):G[x]=y
                        for ss in itertools.combinations(labels,cap):
                            A=set(ss);state=list(range(n));M=[]
                            for t in range(T):M.append(sum(int(state[x] in A)<<x for x in range(n)));state=[G[x] for x in state]
                            valid.append((u,M))
                        for size in range(cap+1):
                            for aa in itertools.combinations(labels,size):
                                A=set(aa);B=A|set([x for x in labels if x not in A][:cap-size]);assert len(B)==cap
                                for t in range(T):
                                    for x in labels:
                                        y=x
                                        for _ in range(t):y=G[y]
                                        assert not(y in A) or y in B
                                padding+=1
                for u in range(n):
                    labels=[x for x in range(n) if x!=u];options=[sum(1<<x for x in ss) for ss in itertools.combinations(labels,cap)]
                    for M in itertools.product(options,repeat=T):
                        h=matching(M,u,n)
                        if h['status']=='MATCHED':continue
                        ws=witnesses(M,u,n,h['S'],h['N']);assert ws
                        for uu,MM in valid:
                            holds=uu!=u or any((MM[t+1]>>x&1)==(MM[t]>>y&1) for x,y,t,a,b in ws);assert holds;admissions+=1
                        assert not any((M[t+1]>>x&1)==(M[t]>>y&1) for x,y,t,a,b in ws)
                        rolling.update(json.dumps([n,T,cap,u,list(M),h,ws],separators=(',',':')).encode()+b'\n');cuts+=1
    out=dict(status='PASS_LAZY_HALL_CUT_SOUNDNESS_FIXTURES',cuts=cuts,valid_key_cut_admissions=admissions,padding_cases=padding,equality_assignments=8,digest=rolling.hexdigest(),proof_sha256=sha(Path(__file__)),model_sha256=sha(P/'model.py'));(P/'proof.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
