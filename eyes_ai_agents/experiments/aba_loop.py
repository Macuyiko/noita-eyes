from aba_shift import C,D,sha
from three_cycle_saturated import geometries,expand
from fresh_clock import ties
from pathlib import Path
import itertools,json,random
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def get(u):return D[u[0]][u[1]]
old=[(u,v) for u,v,_,r in ties(D) if r and (get(u),get(v))==(19,13)]
new=[(('W3',i),('E3',i+1)) for i in [26,28]]
links=old+new
assert len(old)==2 and all((get(u),get(v))==(19,13)for u,v in links)
def matrices(g,l):
    a,b=expand(*g);n=len(a);ends=[g[2][0]-1,sum(g[2][:2])-1,n-1]
    trans=[(1<<j,(1<<a[j])|(1<<b[j])) for j in ends]
    mask=((1<<n)-1)^sum(x for x,y in trans)
    r=[1<<i for i in range(n)]
    out={};dates={u for pair in l for u in pair}
    for t in range(max(dates)+1):
        if t in dates:out[t]=r
        (x,h),(y,j),(z,k)=trans
        r=[((m&mask)<<1)|(h if m&x else 0)|(j if m&y else 0)|(k if m&z else 0)for m in r]
    return out
def counts(g,l):
    n=sum(g[2]);m=matrices(g,l)
    f=[];bb=[]
    for t,u in l:
        y=[0]*n
        for i,b in enumerate(m[u]):
            while b:
                q=b&-b;y[q.bit_length()-1]|=1<<i;b-=q
        r=[]
        for i,b in enumerate(m[t]):
            z=0
            while b:
                q=b&-b;z|=y[q.bit_length()-1];b-=q
            r.append(z&~(1<<i))
        f.append(r)
    for i,j in [(0,2),(1,3)]:
        bb.append(sum((a&b).bit_count()for a,b in zip(f[i],f[j])))
    bb.append(sum((a&b&c&d).bit_count()for a,b,c,d in zip(*f)))
    return bb
def run(g):
    return [counts(g,[(u[1]-s,v[1]-s)for u,v in links]) for s in [0,1]]
def audit():
    rng=random.Random(2204)
    for n in (5,7,9):
        pool=list(geometries(n))
        for _ in range(50):
            g=rng.choice(pool);a,b=expand(*g)
            l=[(rng.randrange(12),rng.randrange(12)) for _ in range(4)]
            def reach(i,t):
                r={i}
                for _ in range(t):r={f[z]for z in r for f in (a,b)}
                return r
            pairs=[{(i,j)for i,j in itertools.permutations(range(n),2) if reach(i,t)&reach(j,u)}for t,u in l]
            assert counts(g,l)==[len(pairs[0]&pairs[2]),len(pairs[1]&pairs[3]),len(set.intersection(*pairs))]
if __name__=='__main__':
    audit()
    gs=list(geometries(83))
    j=P.with_name('four_card_loop.json');o=json.loads(j.read_bytes())
    assert json.dumps(gs)==json.dumps(o['gs'])
    with ProcessPoolExecutor(6) as pool:r=list(pool.map(run,gs,chunksize=20))
    for s in [0,1]:
        prev={i for i,v in enumerate(o['counts'][s]) if v==0}
        for a in range(3):
            cuts={i for i,v in enumerate(r) if v[s][a]==0}
            print(s,a,len(cuts),len(cuts-prev),len(prev|cuts))
    files=[C,P,j]+[P.with_name(n+'.py')for n in ('fresh_clock','aba_shift','seeded_row_pair_classes','three_cycle_saturated')]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f.read_bytes()) for f in files},coordinates='all nine raw0/1 header-inclusive, N2167 geometry order, early late joint',links=links,seed=2204,results=r))+'\n')
