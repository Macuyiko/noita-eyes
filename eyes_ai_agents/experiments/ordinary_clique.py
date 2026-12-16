from pathlib import Path
import json, hashlib, random, itertools
C=Path(__file__).resolve().parents[1]/'data/corpus.json'
def rot(x,d,n):
    return ((x<<d)|(x>>(n-d)))&((1<<n)-1)
def mask(t):
    return sum(1<<i for i in set(t))
def eligible(rows,n):
    T=[mask(i%n for a in rows for i,b in enumerate(a) if b==c) for c in range(n)]
    return {c:t for c,t in enumerate(T) if not t&rot(t,1,n)}
def clique(T,n):
    keys=sorted(T,key=lambda c:-T[c].bit_count())
    m=len(keys)
    allbits=(1<<n)-1
    allowed={}
    for i,c in enumerate(keys):
        bad=rot(T[c],1,n)|rot(T[c],n-1,n)
        for j in range(i+1,m):
            bits=mask(d for d in range(1,n) if not rot(T[keys[j]],d,n)&bad)
            allowed[i,j]=[rot(bits,k,n) for k in range(n)]
    best=[];nodes=0
    def search(chosen,options):
        nonlocal best,nodes
        nodes+=1
        if len(chosen)>len(best):
            best=chosen
            if m==30:print(len(best),nodes,flush=True)
        for q,(i,domain) in enumerate(options):
            if len(chosen)+len(options)-q<=len(best):return
            if not chosen:domain=1
            while domain:
                low=domain&-domain;domain-=low
                k=low.bit_length()-1
                nxt=[(j,s) for j,d in options[q+1:] if (s:=d&allowed[i,j][k])]
                if len(chosen)+1+len(nxt)>len(best):
                    search(chosen+[(keys[i],k)],nxt)
    search([],[(i,allbits) for i in range(m)])
    h=0
    for c,k in best:h|=rot(T[c],k,n)
    assert not h&rot(h,1,n) and len({k for c,k in best})==len(best)
    return dict(order=keys,placements=best,nodes=nodes,heads=h.bit_count())
def controls():
    r=random.Random(2164)
    for n in (5,7,9):
        for _ in range(8):
            T={i:mask(r.sample(range(0,n-1,2),r.randint(1,n//2))) for i in range(5)}
            def ok(cs,ps):
                h={(i+p)%n for c,p in zip(cs,ps) for i in range(n) if T[c]>>i&1}
                return all((i+1)%n not in h for i in h)
            exact=next(k for k in range(5,0,-1) if any(ok(cs,ps) for cs in itertools.combinations(T,k) for ps in itertools.permutations(range(n),k)))
            assert len(clique(T,n)['placements'])==exact
    keys=[]
    for n in (7,11,13,83):
        root=list(range(n));r.shuffle(root)
        heads=list(range(0,n-1,2))
        rows=[[root[(heads[(j+t//n*9)%len(heads)]-t)%n] for t in range(n*5)] for j in range(9)]
        T=eligible(rows,n)
        assert len(clique(T,n)['placements'])==n
        keys.append(hashlib.sha256(json.dumps(root).encode()).hexdigest())
    return keys
if __name__=='__main__':
    out=dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (C,Path(__file__))},coordinates='zero-based raw [start,end)',plants=controls())
    for start in (0,1):
        T=eligible([x[start:] for x in json.loads(C.read_bytes())['full'].values()],83)
        out[str(start)]=clique(T,83)
        print(out[str(start)],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')

