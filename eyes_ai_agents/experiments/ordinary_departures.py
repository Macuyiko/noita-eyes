"""Lower bound on card movements away from an ordinary permutation."""
from pathlib import Path
import hashlib, json, itertools, random
import numpy as np
from scipy.optimize import linear_sum_assignment

C=Path(__file__).resolve().parents[1]/'data/corpus.json'
def sha(b):return hashlib.sha256(b).hexdigest()

def costs(rows,n,extras=None,sync=True):
    # t is a local offset. A shared observed prefix forces the same updates.
    prefix={(a,t):sum(1<<b for b,y in enumerate(rows) if y[:t]==x[:t])
            for a,x in enumerate(rows) for t in range(len(x)+1)} if sync else {
            (a,t):1<<a for a,x in enumerate(rows) for t in range(len(x)+1)}
    occ=[[] for _ in range(n)]
    for a,x in enumerate(rows):
        for t,c in enumerate(x):occ[c].append((a,t))
    def one(events,L):
        # A at t requires outside after t. B at u requires inside before u.
        # Either A departed through t or B departed strictly before u.
        choices=set()
        for a,t in events:
            for b,u in events:
                if (u-t-1)%L==0:
                    i=prefix[a,t+1]
                    j=prefix[b,u] if u else i
                    choices.add((min(i,j),max(i,j)))
        masks={0}
        for i,j in sorted(choices):
            masks={z|v for z in masks for v in (i,j)}
        if extras is not None and L==n:
            extras.append([min((z|g).bit_count() for z in masks) for g in (7,464)])
        return min(z.bit_count() for z in masks)
    return np.array([[one(e,L) for e in occ] for L in range(1,n+1)],dtype=int)

def parts(n,k,lo=1):
    if k==1:
        if n>=lo:yield (n,)
    else:
        for i in range(lo,n//k+1):
            for tail in parts(n-i,k-1,i):yield (i,)+tail

def scan(a,m):
    n=len(a)
    out=[]
    for k in range(1,m+1):
        best=10**9
        count=0
        for p in parts(n,k):
            count+=1
            mat=np.repeat(a[np.array(p)-1],p,axis=0)
            r,c=linear_sum_assignment(mat)
            v=int(mat[r,c].sum())
            if v<best:best=v;shape=p
        out.append(dict(cycles=k,checked=count,cost=best,lengths=shape))
    return out

def certify(a,floor):
    # Split off successive largest cycles. Give remaining labels free
    # independent cycle lengths up to the largest still possible.
    counts=[0,0]
    def rec(p,left,cap):
        counts[0]+=1
        mat=[a[l-1] for l in p for _ in range(l)]
        if left:mat += [a[:min(left,cap)].min(axis=0)]*left
        mat=np.array(mat)
        v=int(mat[linear_sum_assignment(mat)].sum())
        if v>=floor:
            counts[1]+=1
            return
        assert left,(p,v)
        for l in range(1,min(cap,left)+1):rec(p+[l],left-l,l)
    rec([],len(a),len(a)-1)
    return counts

def plant(seed,n=83):
    rng=random.Random(seed)
    P=list(range(n));rng.shuffle(P)
    M=rng.sample(range(n),3)
    Q=P.copy()
    for x,y in zip(M,M[1:]+M[:1]):Q[x]=P[y]
    H=[]; bits={}
    order=list(range(n));rng.shuffle(order)
    for x in order:
        bit=rng.randrange(2)
        if (P,Q)[bit][x] not in H+[x] and all((P,Q)[bits[h]][h]!=x for h in H):
            H.append(x);bits[x]=bit
    root=order.copy();rng.shuffle(root)
    rows=[];cost=0
    inputs=[rng.choices(H,k=104) for _ in range(9)]
    for i,pt in enumerate(inputs):
        pt[:18]=inputs[i//3*3][:18]
        deck=root.copy();row=[];moved=set()
        for h in pt:
            row.append(deck[h])
            if bits[h]:moved.update(deck[j] for j in M)
            nxt=deck.copy()
            for j,d in enumerate((P,Q)[bits[h]]):nxt[d]=deck[j]
            deck=nxt
        rows.append(row);cost+=len(moved)
    a=costs(rows,n)
    true=0
    for j,c in enumerate(root):
        L=1;k=P[j]
        while k!=j:L+=1;k=P[k]
        true+=int(a[L-1,c])
    assert true<=cost
    return [seed,sha(json.dumps([P,Q,H,bits,root],sort_keys=True).encode()),true,cost]

if __name__=='__main__':
    out=dict(corpus=sha(C.read_bytes()),script=sha(Path(__file__).read_bytes()),coordinates='raw zero-based header-inclusive [start,end)',plants=[plant(216300+i) for i in range(8)])
    for start in [0,1]:
        rows=[x[start:] for x in json.loads(C.read_bytes())['full'].values()]
        extras=[]
        a=costs(rows,83,extras)
        assert all((row==0).sum()<L for L,row in enumerate(a,1))
        out[str(start)]=dict(full_cycle_costs=a[-1].tolist(),unlimited=int(a.min(axis=0).sum()),bounds=scan(a,4))
        result=out[str(start)]
        result['multi_cycle_floor']=min(b['cost'] for b in result['bounds'][1:])
        result['multi_cycle_certificate']=certify(a,result['multi_cycle_floor'])
        free=costs(rows,83,sync=False)
        assert np.array_equal(free[-1],a[-1])
        result['adaptive_certificate']=certify(free,int(free[-1].sum()))
        if start:
            assert list(json.loads(C.read_bytes())['full'])==['E1','W1','E2','W2','E3','W3','E4','W4','E5']
            assert all(rows[i][:7]==rows[0][:7] for i in [1,2])
            assert all(rows[i][:7]==rows[4][:7] for i in [6,7,8])
            assert rows[0][6]==rows[4][7]==29
            result['early_group_extra_costs']=np.sort((np.array(extras)-a[-1,:,None]).T).tolist()
        print(start,sum(result['full_cycle_costs']),result['multi_cycle_floor'])
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
