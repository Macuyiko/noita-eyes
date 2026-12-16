"""Use relative-map slopes, then join actual stutter moves in one slot chart."""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path
import numpy as np
from numba import njit
from affine_stutter_rejoin import cycles,traces

HERE=Path(__file__).parent
sys.path.insert(0,str(HERE/'strong_pair_affine'))
from run import graph_screen, normalized

P=83
INV=np.array([0]+[pow(i,-1,P) for i in range(1,P)])


def relative(first,second):
    a,b=first
    c,d=second
    return (a*pow(c,-1,P)%P,(b-d)*pow(c,-1,P)%P)


def possible_slopes(key):
    a,_,b,_=key
    def product(n,k):return pow(a,n-k,P)*pow(b,k,P)%P
    burst={sum(word) for pair in cycles(key) for word in pair}
    small={product(4,k)*pow(product(9,j),-1,P)%P for k in burst for j in range(10)}
    big={product(47,k)*pow(product(50,j),-1,P)%P
         for k in range(min(burst),44+max(burst)) for j in range(51)}
    return big,small


@njit
def check(labels,scale,reverse,classes,aa,bb):
    # Each edge reads z[v] = A*z[u]+B. Test exact propagation plus forced
    # collisions within each component and between pinned components.
    n=len(scale)-1
    m=np.zeros(n,np.int64);k=np.zeros(n,np.int64)
    pins=np.zeros(P,np.int64)
    for seed in range(n):
        if m[seed] or scale[seed]==scale[seed+1]:continue
        m[seed]=1
        queue=[seed]
        at=0;pin=-1
        while at<len(queue):
            u=queue[at];at+=1
            for t in range(scale[u],scale[u+1]):
                v=labels[t];c=classes[t]
                a,b=aa[c],bb[c]
                if reverse[t]:a=INV[a];b=-a*b%P
                y,z=a*m[u]%P,(a*k[u]+b)%P
                if m[v]==0:
                    m[v]=y;k[v]=z;queue.append(v)
                elif m[v]==y:
                    if k[v]!=z:return False
                else:
                    val=(z-k[v])*INV[(m[v]-y)%P]%P
                    if pin>=0 and pin!=val:return False
                    pin=val
        if pin>=0:
            for u in queue:
                v=(m[u]*pin+k[u])%P
                if pins[v]:return False
                pins[v]=1
        else:
            allowed=np.ones(P,np.uint8)
            for i,u in enumerate(queue):
                for j in range(i):
                    v=queue[j]
                    if m[u]==m[v]:
                        if k[u]==k[v]:return False
                    else:allowed[(k[v]-k[u])*INV[(m[u]-m[v])%P]%P]=0
            if not np.any(allowed):return False
    return True


def arrays(maps):
    edges=[[] for _ in range(83)]
    for i,mp in enumerate(maps):
        for u,v in mp.items():
            edges[u].append((v,0,i));edges[v].append((u,1,i))
    data=[e for group in edges for e in group]
    return (np.array([v for v,r,i in data]),np.cumsum([0]+list(map(len,edges))),
            np.array([r for v,r,i in data]),np.array([i for v,r,i in data]))


@njit
def conjugates(graph,base,gs,rr,ff):
    a,b,c,d=base
    out=[]
    for g in gs:
        # Map normalized H5 to the absolute H5 with a shared coordinate change
        # z=L*q+T. Translate each burst back to normalized q coordinates.
        for L in range(1,83):
            if c==1 and L*d%83!=g:continue
            for choice in range(83 if c==1 else 1):
                T=choice if c==1 else (L*d-g)*INV[(c-1)%83]%83
                aa=np.array([a,c,rr[0],rr[1],rr[2]])
                bb=np.array([b,d,0,0,0])
                for j in range(3):bb[j+2]=((rr[j]-1)*T+ff[j])*INV[L]%83
                if check(*graph,aa,bb):out.append((g,L,T))
    return out


def projections(rows):
    def mp(p,i,q,j,n):return dict(zip(rows[p][i:i+n],rows[q][j:j+n]))
    return [mp('E4',68,'W4',71,34),mp('W1',29,'E2',34,28)]+[
        mp(p,i,q,i,2) for p,q,i in [('E1','W1',26),('E1','W1',34),('E4','E5',22)]]


def pack(ms,trans,L,T,requirements,key,guard):
    from pysat.solvers import Solver
    from pysat.card import CardEnc
    from pysat.formula import IDPool
    labeled=dict(enumerate(ms))
    sc=graph_screen(labeled,dict(enumerate(trans)),83)
    if not sc:return False
    parts=[(v['forms'],[z for z,_ in v['choices']]) for v in sc['components']]
    parts.extend(({u:(1,0)},range(83)) for u in sc['unused'] if u in requirements)
    pool=IDPool()
    heads=[[pool.id() for _ in range(83)] for _ in range(2)]
    slots=[[] for _ in range(83)]
    cnf=[]
    for i in range(83):
        cnf.append([-heads[0][i],-heads[1][i]])
        if guard:
            for g in (0,1):
                dst=(key[2*g]*i+key[2*g+1])%83
                for hs in heads:cnf.append([-heads[g][i],-hs[dst]])
    for forms,options in parts:
        opts=[]
        for root in options:
            v=pool.id()
            opts.append(v)
            for label,(a,b) in forms.items():
                z=(L*(a*root+b)+T)%83
                slots[z].append(v)
                for m,k,g in requirements.get(label,()):
                    cnf.append([-v,heads[g][(m*z+k)%83]])
        cnf.append(opts)
        if len(opts)>1:cnf.extend(CardEnc.atmost(opts,1,vpool=pool).clauses)
    for opts in slots:
        if len(opts)>1:cnf.extend(CardEnc.atmost(opts,1,vpool=pool).clauses)
    with Solver(name='cadical195',bootstrap_with=cnf) as solver:return solver.solve()


def main():
    corpus=HERE.parent/'data/corpus.json'
    prior=HERE/'affine_stutter_rejoin.json'
    rows=json.loads(corpus.read_bytes())['full']
    doc=json.loads(prior.read_bytes())
    witness=doc['guarded']['openingFork']['witness']
    key=witness['rows'];words=witness['inputs']
    bits={p:[witness['classes'][str(h)] for h in w] for p,w in words.items()}
    requirements={}
    bursts={}
    timed=[]
    for p,schedule in bits.items():
        for raw,(c,(m,k),g) in enumerate(zip(rows[p][1:],traces(key,schedule)[0],schedule),1):
            requirements.setdefault(c,set()).add((m,k,g))
            timed.append((raw,c,m,k,g))
            starts=(25,33) if p in ('E1','W1') else (21,)
            if any(start<=raw<start+4 for start in starts):
                bursts.setdefault(c,set()).add((m,k,g))
    def before(p,t):return traces(key,bits[p][:t-1])[1]
    F=[relative(before(p,t),before(q,t)) for p,q,t in
       [('E1','W1',26),('E1','W1',34),('E4','E5',22)]]
    H={relative(before('W1',29),traces(key,bits['W1'][:24]+list(extra))[1])
       for extra in itertools.product(range(2),repeat=9)}
    by={c:np.array(sorted(g for k,g in H if k==c)) for c,_ in H}
    masks=[possible_slopes(k) for k in doc['candidates']]
    maps=projections(rows)
    altered=[m.copy() for m in maps]
    u,v=list(altered[0])[:2]
    altered[0][u],altered[0][v]=altered[0][v],altered[0][u]
    out={}
    rng=random.Random(1722)
    # Generate both repeat maps and each burst map on the same hidden chart.
    # Their edge domains match the real test; the conjugator must be recovered.
    qchart=rng.sample(range(83),83)
    c,g=sorted(H)[len(H)//2]
    a,b=2,1
    if (a*g+b-c*b-g)%83==0:b=2
    planted_maps=[{u:qchart.index((m*qchart[u]+h)%83) for u in mp}
                  for mp,(m,h) in zip(maps,[(a,b),(c,g)]+F)]
    for name,ms in [('target',maps),('swapped',altered),('plant',planted_maps)]:
        graph=arrays(ms)
        allowed=set()
        survivors=[]
        old_count=0
        physical=[0,0,0]
        burst_counts=[0,0]
        target_configs=[]
        for a,b,c,d in normalized(83):
            screen=graph_screen(dict(A=ms[0],B=ms[1]),dict(A=(a,b),B=(c,d)),83)
            if not screen:continue
            old_count+=1
            allowed.add((a,c))
            if c not in by:continue
            good=conjugates(graph,(a,b,c,d),by[c],np.array([r for r,f in F]),np.array([f for r,f in F]))
            if good:survivors.append([[a,b,c,d],len(good),list(good[0])])
            if name!='plant':
                for g,L,T in good:
                    trans=[(a,b),(c,d)]+[(r,((r-1)*T+f)*pow(L,-1,83)%83) for r,f in F]
                    if name=='target':target_configs.append((trans,L,T))
                    if pack(ms,trans,L,T,bursts,key,False):
                        burst_counts[0]+=1
                        burst_counts[1]+=int(pack(ms,trans,L,T,bursts,key,True))
                    for ix,(req,guard) in enumerate([(dict(),False),(requirements,False),(requirements,True)]):
                        if not pack(ms,trans,L,T,req,key,guard):break
                        physical[ix]+=1
        out[name]=dict(normalizedPairs=old_count,freeRowKeys=sum(any(a in big and c in small for a,c in allowed)
                       for big,small in masks),survivors=survivors,packed=physical if name!='plant' else None,
                       burstOnly=burst_counts if name!='plant' else None)
        if name=='target' and physical[0] and not physical[1]:
            lo,hi=0,49
            while hi-lo>1:
                mid=(lo+hi)//2
                req={}
                for raw,c,m,k,g in timed:
                    if raw<=mid:req.setdefault(c,set()).add((m,k,g))
                if any(pack(ms,tr,L,T,req,key,False) for tr,L,T in target_configs):lo=mid
                else:hi=mid
            out[name]['firstClassFailureRaw']=hi
        print(name,old_count,out[name]['freeRowKeys'],len(survivors),physical,flush=True)
    assert out['plant']['survivors']
    # Physical packing control: retain the actual fitted opening traces and
    # generate both additional maps on that same deck using known affine moves.
    deck=witness['deck']
    newmaps=[{u:deck[(s*deck.index(u)+t)%83] for u in mp} for mp,(s,t) in zip(maps,[(2,1),(3,4)]+F)]
    assert pack(newmaps,[(2,1),(3,4)]+F,1,0,requirements,key,True)
    A,B=maps[:2]
    invB={v:k for k,v in B.items()}
    assert A[invB[63]]==60 and invB[A[63]]==49
    out['commonMultiplier']=[a for a in range(2,83) if
        pack(maps[:2],[(pow(a,-3,83),0),(pow(a,-5,83),1)],1,0,{},key,False)]
    assert len(out['commonMultiplier'])==16
    out.update(F=F,H5=len(H),key=key,plantChartHash=hashlib.sha256(bytes(qchart)).hexdigest(),
               scope='H3 raw E4[68,102) -> W4[71,105), H5 W1[29,57) -> E2[34,62); common raw1 deck; retrospective',
               hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [corpus,prior,Path(__file__),HERE/'strong_pair_affine/run.py']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))


if __name__=='__main__':main()

