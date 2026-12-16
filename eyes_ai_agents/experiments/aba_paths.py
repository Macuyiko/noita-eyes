from aba_loop import *
from free_routes import parts,anyroute
from itertools import accumulate
F=Path(__file__)
def pair(w,start):
    n=sum(w);end=[i-1 for i in accumulate(w)];first=[0]+[i+1 for i in end[:-1]]
    # bit i at j iff i can reach j. Cross-product of roots where both paths might meet.
    z=[1<<i for i in range(n)]
    out={}
    a,b,c,d=26-start,27-start,44-start,74-start
    for t in range(d+1):
        if t in (a,b,c,d):out[t]=z
        f=0
        for i in end:f|=z[i]
        z=[0]+z[:-1]
        for i in first:z[i]=f
    def connect(t,u):
        R=[0]*n
        for m,q in zip(out[t],out[u]):
            while m:
                lo=m&-m;R[lo.bit_length()-1]|=q;m-=lo
        return R
    H=connect(a,b);L=connect(c,d)
    return sum((x&y&~(1<<i)).bit_count()for i,(x,y) in enumerate(zip(H,L)))
def calc(w):
    # Larger simultaneous traversal time can only add candidates.
    if pair(w,1):return -1
    return int(bool(pair(w,0)))
if __name__=='__main__':
    rng=random.Random(2205)
    for k in (2,3,4):
        for _ in range(25):
            w=rng.choice(list(parts(83,k)))
            x=pair(w,0)
            anypos=anyroute(w,[(26,27),(74,44)])
            assert not x or anypos
            assert x>=pair(w,1)
            if k==3:assert x>=counts([(0,1,2),(1,2,0),w],[(44,74),(48,78),(26,27),(28,29)])[0]
    reports={}
    with ProcessPoolExecutor(6) as pool:
        for k in (2,3,4):
            ws=list(parts(83,k))
            vals=list(pool.map(calc,ws,chunksize=20))
            reports[k]=dict(total=len(ws),raw0=[w for w,v in zip(ws,vals) if v==0],raw1=[w for w,v in zip(ws,vals) if v>=0])
            print(k,len(ws),len(reports[k]['raw0']),len(reports[k]['raw1']),reports[k]['raw0'][:5])
    files=[C,F]+[F.with_name(n+'.py')for n in ('aba_loop','free_routes','aba_shift','four_card_loop','fresh_clock','three_cycle_saturated','seeded_row_pair_classes')]
    F.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f.read_bytes()) for f in files},coordinates='all nine raw0/1 header-inclusive, W1[44]~[74], W3[26]~E3[27]',seed=2205,results=reports))+'\n')

