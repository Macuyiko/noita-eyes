"""Recency permutations plus arbitrary periodic-five position shuffles."""
from pathlib import Path
import itertools,json,hashlib,random
import numpy as np
from numba import njit
N=83
K=8
CORPUS=Path(__file__).parent.parent/'data/corpus.json'
def ranks(body):
    recent=[]
    trace=[]
    for c in body:
        if c in recent:recent.remove(c)
        recent.insert(0,c)
        trace.append((recent[:K]+[-1]*K)[:K])
    return np.array(trace)

@njit
def norm(body,trace,rule):
    inv=np.arange(N)
    out=np.empty(len(body),np.int64)
    tmp=np.empty(K,np.int64)
    for t,c in enumerate(body):
        out[t]=inv[c]
        if trace[t,-1]<0:continue
        for j in range(K):tmp[j]=inv[trace[t,j]]
        for j in range(K):inv[trace[t,rule[j]]]=tmp[j]
    return out

@njit
def check(x,y,p,offsets):
    # All vertices in a connected component lie on one orbit of the unknown
    # five-step permutation. Give each its integer displacement around that orbit.
    root=np.arange(N)
    pot=np.zeros(N,np.int64)
    gcd=np.zeros(N,np.int64)
    for idx in offsets:
        a,b,d=x[idx],y[idx],p[idx]
        ra,rb=root[a],root[b]
        diff=pot[a]+d-pot[b]
        if ra==rb:gcd[ra]=np.gcd(gcd[ra],abs(diff))
        else:
            gcd[ra]=np.gcd(gcd[ra],gcd[rb])
            for v in range(N):
                if root[v]==rb:
                    root[v]=ra
                    pot[v]+=diff
    for r in range(N):
        if root[r]!=r:continue
        verts=np.where(root==r)[0]
        if len(verts)<=1 and gcd[r]==0:continue
        feasible=False
        for length in range(len(verts),N+1):
            if gcd[r]%length:continue
            occ=np.zeros(length,np.bool_)
            good=True
            for v in verts:
                s=pot[v]%length
                if occ[s]:good=False;break
                occ[s]=True
            if good:feasible=True;break
        if not feasible:return False
    return True

@njit
def census(w,e,tw,te,rules,weak):
    weights=np.array([1]*25+[2]*25)
    result=np.zeros((len(rules),4),np.int64)
    for i,rule in enumerate(rules):
        a,b=norm(w,tw,rule),norm(e,te,rule)
        x=np.concatenate((a[31:56],a[61:86]))
        y=np.concatenate((b[36:61],b[71:96]))
        # Separate failure to fit the early map from a new contradiction in the late map.
        for j,inds in enumerate((np.arange(25),np.arange(25,50),np.arange(50),weak)):
            result[i,j]=check(x,y,weights,inds)
    return result

def encipher(heads,rows,rule):
    deck=list(range(N))
    stream=[]
    recent=[]
    for t,h in enumerate(heads):
        c=deck[h]
        stream.append(c)
        deck=[deck[j] for j in rows[t%5]]
        if c in recent:recent.remove(c)
        recent.insert(0,c)
        if len(recent)>=K:
            rel={recent[j]:recent[rule[j]] for j in range(K)}
            deck=[rel.get(v,v) for v in deck]
    return stream

def build_clock(x,y,dist):
    # Allocate one cycle to each connected component, with unused labels in
    # gaps. A coprime cycle length gives an explicit fifth root as well.
    from math import gcd
    adj={}
    for a,b,d in zip(x,y,dist):
        adj.setdefault(a,[]).append((b,d))
        adj.setdefault(b,[]).append((a,-d))
    free=sorted(set(range(N))-set(adj))
    unseen=set(adj)
    cycles=[]
    while unseen:
        u=min(unseen)
        ranks={u:0}
        queue=[u]
        winding=0
        for a in queue:
            unseen.discard(a)
            for b,d in adj[a]:
                if b not in ranks:
                    ranks[b]=ranks[a]+d
                    queue.append(b)
                winding=gcd(winding,abs(ranks[b]-ranks[a]-d))
        for length in range(len(ranks),len(ranks)+len(free)+1):
            if gcd(5,length)!=1 or winding%length:continue
            occ={r%length:k for k,r in ranks.items()}
            if len(occ)!=len(ranks):continue
            cycle=[occ[j] if j in occ else free.pop() for j in range(length)]
            cycles.append(cycle)
            break
        else:return None
    clock=list(range(N))
    for cycle in cycles:
        jump=pow(5,-1,len(cycle))
        for i,k in enumerate(cycle):clock[k]=cycle[(i+jump)%len(cycle)]
    for a,b,d in zip(x,y,dist):
        v=a
        for _ in range(5*d):v=clock[v]
        assert v==b
    return clock

def recover_inputs(body,clock,rule):
    deck=list(range(N))
    recent=[]
    heads=[]
    for c in body:
        heads.append(deck.index(c))
        deck=[deck[j] for j in clock]
        if c in recent:recent.remove(c)
        recent.insert(0,c)
        if len(recent)>=K:
            rel={recent[j]:recent[rule[j]] for j in range(K)}
            deck=[rel.get(v,v) for v in deck]
    assert encipher(heads,[clock]*5,rule)==body
    return heads

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    w,e=[np.array(data[k][1:]) for k in ('W1','E2')]
    weak=[]
    for n,(s,t) in enumerate([(31,36),(61,71)]):
        for i in range(25):
            if sum(w[s:s+25]==w[s+i])>1 and sum(e[t:t+25]==e[t+i])>1:weak.append(25*n+i)
    weak=np.array(weak)
    rules=np.array(list(itertools.permutations(range(K))))
    tests=census(w,e,ranks(w),ranks(e),rules,weak)
    counts={}
    for width in range(1,K+1):
        m=np.all(rules[:,width:]==np.arange(width,K),axis=1)
        counts[width]=[int(m.sum()),*map(int,tests[m].sum(0)),int((tests[m,0]*tests[m,1]).sum())]
    print('width,total,early,late,both,weak,both individually',counts,flush=True)
    rp=random.Random(2062)
    for _ in range(32):
        rule=rp.sample(range(K),K)
        rows=[rp.sample(range(N),N) for _ in range(5)]
        wh,eh=[rp.choices(range(N),k=100) for _ in range(2)]
        wh[61:86]=wh[31:56]
        eh[:24]=wh[:24]
        eh[36:61]=wh[31:56];eh[71:96]=wh[61:86]
        sw,se=[np.array(encipher(h,rows,rule)) for h in (wh,eh)]
        assert census(sw,se,ranks(sw),ranks(se),np.array([rule]),weak).all()
        na,nb=norm(sw,ranks(sw),np.array(rule)),norm(se,ranks(se),np.array(rule))
        assert check(np.r_[na[31:56],na[61:86],na[31:56]],np.r_[nb[36:61],nb[71:96],na[61:86]],
                     np.repeat([1,2,6],25),np.arange(75))
        label=np.array(rp.sample(range(N),N))
        ix=rp.randrange(len(rules))
        assert np.array_equal(census(label[w],label[e],ranks(label[w]),ranks(label[e]),rules[ix:ix+1],weak)[0],tests[ix])
    physical=[]
    strong_passes=[]
    for rule in rules[tests[:,2]>0]:
        a,b=norm(w,ranks(w),rule),norm(e,ranks(e),rule)
        x=np.r_[a[31:56],a[61:86]]
        y=np.r_[b[36:61],b[71:96]]
        weights=np.repeat([1,2],25)
        if check(np.r_[x,a[31:56]],np.r_[y,a[61:86]],np.r_[weights,np.full(25,6)],np.arange(75)):
            strong_passes.append(rule.tolist())
        clock=build_clock(x.tolist(),y.tolist(),weights.tolist())
        if clock is not None:
            wh=recover_inputs(w.tolist(),clock,rule)
            eh=recover_inputs(e.tolist(),clock,rule)
            assert wh[31:56]==eh[36:61] and wh[61:86]==eh[71:96]
            physical.append(dict(rule=rule.tolist(),clock=clock))
    print('physical',len(physical),'four-way necessary survivors',len(strong_passes),flush=True)
    out=dict(physical=physical,strong_passes=strong_passes,counts=counts,columns=['rules','early passes','late passes','combined passes','repeat-supported passes','passes both separately'],
             weak_offsets=weak.tolist(),full_local_survivors=rules[tests[:,2]>0].tolist(),
             scope='Raw1 bodies; W1[32:57)/E2[37:62), W1[62:87)/E2[72:97). Common entry. k=8 distinct recent symbols, newest first. Startup dormant until eight distinct. Identical opening means any common pre-fork startup permutation cancels. Tests necessary orbit consistency only. All target exposed.',
             hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (CORPUS,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()


