"""Two East deviations, each changing its relative chart by at most one label swap."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import itertools,json,random
import numpy as np
from numba import njit

def canonical(word):
    names={}
    return tuple(names.setdefault(x,len(names)) for x in word)

@lru_cache(None)
def variants(word,edit,n):
    found={}
    for pair in itertools.chain([None],itertools.combinations(range(n),2)):
        if pair:
            a,b=pair
            w=word[:edit+1]+tuple(b if c==a else a if c==b else c for c in word[edit+1:])
        else:w=word
        found.setdefault(canonical(w),pair)
    return found

@njit
def compatible(a,b,w,i,j,strict):
    # Use E4's normalized labels as latent labels. At its edit i only,
    # choose the unknown common label from the two remaining charts.
    n=len(a)
    for latent in range(max(a)+2):
        if strict and latent==a[i]:continue
        bm=np.full(n+1,-1);br=np.full(n+2,-1)
        wm=np.full(n+1,-1);wr=np.full(n+2,-1);wr2=np.full(n+2,-1)
        ok=True
        for t in range(n):
            x=latent if t==i else a[t]
            h=w[t]
            # West's two epochs have disjoint domain names. Its inverse
            # mapping must be injective separately in each epoch.
            inv=wr if h>=0 else wr2
            k=h if h>=0 else -h-1
            if (wm[k]>=0 and wm[k]!=x) or (inv[x]>=0 and inv[x]!=k):ok=False;break
            wm[k]=x;inv[x]=k
            if t==j:continue
            y=b[t]
            if (bm[y]>=0 and bm[y]!=x) or (br[x]>=0 and br[x]!=y):ok=False;break
            bm[y]=x;br[x]=y
        if ok and (not strict or bm[b[j]]!=a[j] or i==j):
            return True
    return False

def westepochs(w,gap):
    v=canonical(w[:gap]);q=1+max(v,default=-1)
    return np.array(v+tuple(-1-q-x for x in canonical(w[gap:])),dtype=np.int64)

def solve(a,b,w,gap,i,j,n,strict=True):
    assert i!=j
    ww=westepochs(w,gap)
    for u,p in variants(tuple(a),i,n).items():
        aa=np.array(u)
        for v,q in variants(tuple(b),j,n).items():
            if compatible(aa,np.array(v),ww,i,j,strict):return [p,q]
    return None

def testsmall():
    rng=random.Random(20261)
    n=4;perms=list(itertools.permutations(range(n)))
    cases=0
    for _ in range(70):
        a,b,w=[[rng.randrange(n) for _ in range(6)] for track in range(3)]
        i,j=rng.sample(range(6),2);gap=3
        # Independently enumerate physical entry bijections on all four labels;
        # use extra labels only in the main 83-symbol chart. For small tests
        # compare to padded canonical alphabet to allow fresh common labels.
        a=list(canonical(a));b=list(canonical(b));ww=westepochs(w,gap)
        def brute():
            for latent in range(max(a)+2):
                if latent==a[i]:continue
                template=a.copy();template[i]=latent
                def accepts(word,start,end):
                    p=[(word[t],template[t]) for t in range(start,end)]
                    return len(set(p))==len(set(x for x,y in p))==len(set(y for x,y in p))
                if not accepts(w,0,gap) or not accepts(w,gap,6):continue
                p=[(b[t],template[t]) for t in range(6) if t!=j]
                if (b[j],template[j]) not in p and len(set(p))==len(set(x for x,y in p))==len(set(y for x,y in p)):return True
            return False
        assert compatible(np.array(a),np.array(b),ww,i,j,True)==brute()
        cases+=1
    t=[0,1,2,0,3,1,2,1,3,0,2,0];i,j=2,7;gap=5
    def track(edit,swap):
        word=t.copy();word[edit]=(word[edit]+1)%4
        a,b=swap
        return [v if k<=edit else b if v==a else a if v==b else v for k,v in enumerate(word)]
    assert solve(track(i,(0,3)),track(j,(1,2)),t,gap,i,j,4) is not None
    return cases

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'triple_branch_gap.json',Path(__file__)]
    w=json.loads(files[0].read_bytes())['full']
    a=w['E4'][57:102];b=w['E5'][58:103];west=w['W4'][59:67]+w['W4'][68:105]
    sols=next(r['solutions'] for r in json.loads(files[1].read_bytes())['results'] if r['w4_omitted']==67)
    oracle=testsmall();out=[]
    for sol in sols:
        i=next(t for t,p in sol if p==0);j=next(t for t,p in sol if p==2)
        assert i!=j
        witness=solve(a,b,west,8,i,j,83)
        loose=witness if witness is not None else solve(a,b,west,8,i,j,83,False)
        out.append(dict(e4=57+i,e5=58+j,strict=witness,loose=loose))
    print(len(out),sum(r['strict'] is not None for r in out),sum(r['loose'] is not None for r in out))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,oracle=oracle,coords='Retrospective E4[57:102), E5[58:103), W4[59:105) skipping raw67; fresh West chart after insertion. At each East edit the pre-edit chart reads, and at most one transposition relates before/after charts. Other columns must share a latent label. Arbitrary private chart roots. Strict requires distinct edited read, loose lets it alias.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
