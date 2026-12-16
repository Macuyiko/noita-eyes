"""Producer-side finite helper checks, independently reconstructed by check.py."""
import hashlib,itertools,json
from pathlib import Path
from search import structure,patterns,context,allowed,partial_ok
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
pack=lambda x:json.dumps(x,separators=(',',':')).encode()

def partitions(n,lo=1):
    if n==0:yield []
    for k in range(lo,n+1):
        for tail in partitions(n-k,k):yield [k]+tail

def canonical(lengths,q):
    starts,owner=structure(lengths);last={}
    for c,b in enumerate(starts):
        least=min(x for x,p in enumerate(q) if owner[p]==c)
        if q[least]!=b or (lengths[c] in last and last[lengths[c]]>=least):return False
        last[lengths[c]]=least
    return True

def main():
    h=hashlib.sha256();states=edges=cases=trueedges=0
    for m in range(1,5):
        for lengths in partitions(m):
            starts,owner=structure(lengths)
            for k in range(m+1):
                for xs in itertools.combinations(range(m),k):
                    for ps in itertools.permutations(range(m),k):
                        q=[-1]*m
                        for x,p in zip(xs,ps):q[x]=p
                        R=sum(1<<x for x,p in enumerate(q) if p<0);ok=partial_ok(q,R,starts,owner,lengths);states+=1
                        h.update(pack(['state',lengths,q,ok])+b'\n');first,mins=context(q,starts,owner)
                        for x in range(m):
                            if q[x]>=0:continue
                            for p in range(m):
                                if p in q:continue
                                nxt=q[:];nxt[x]=p
                                val=ok and allowed(x,p,R,starts,owner,lengths,first,mins) and partial_ok(nxt,R^(1<<x),starts,owner,lengths)
                                h.update(pack(['edge',lengths,q,x,p,val])+b'\n');edges+=1
    for m in range(1,6):
        for lengths in partitions(m):
            starts,owner=structure(lengths)
            for q0 in itertools.permutations(range(m)):
                q=list(q0)
                if not canonical(lengths,q):continue
                Rperm=[];b=0
                for n in lengths:Rperm.extend(b+(j+1)%n for j in range(n));b+=n
                for sbits in range(1<<m):
                    S={p for p in range(m) if sbits>>p&1};times=[]
                    for x in range(m):
                        row=[];p=q[x]
                        for t in range(2*m+1):
                            if p in S:row.append(t)
                            p=Rperm[p]
                        times.append(row)
                    B=patterns(lengths,times)
                    for bits in range(1<<m):
                        part=[q[x] if bits>>x&1 else -1 for x in range(m)];R=((1<<m)-1)^bits
                        assert partial_ok(part,R,starts,owner,lengths);A=0
                        for x,p in enumerate(part):
                            if p>=0:A|=B[x][p]
                        assert A.bit_count()<=len(S);first,mins=context(part,starts,owner);flags=[]
                        for x,p in enumerate(part):
                            if p<0:
                                yes=allowed(x,q[x],R,starts,owner,lengths,first,mins)
                                assert yes and (A|B[x][q[x]]).bit_count()<=len(S);flags.append([x,yes]);trueedges+=1
                        h.update(pack(['completion',lengths,q,sorted(S),bits,hex(A),flags])+b'\n');cases+=1
    out=dict(status='COMPLETE_DIRECT_PATTERN_HELPER_PROOF',partial_states=states,partial_edges=edges,completion_cases=cases,
             completion_edges=trueedges,receipt_sha256=h.hexdigest(),search_sha256=sha(P/'search.py'),producer_sha256=sha(Path(__file__)))
    (P/'proof.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
