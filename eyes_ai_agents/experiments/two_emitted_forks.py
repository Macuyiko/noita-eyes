"""Two distinct inputs, each moving its emitted label by one unspecified swap."""
import hashlib,itertools,json,random
from pathlib import Path
import z3
from frozen_map_fork_rank import bijection,rank

HERE=Path(__file__).resolve().parent
N=83
def slide(x,p,u):
    return u if x==p else (p if x==u else x)

def verify(anchor,a,b,i,j,w):
    u,v,r,s=w
    left=[(slide(x,a[i],u),slide(y,b[i],v)) for x,y in anchor+list(zip(a[:i],b[:i]))]
    right=[(slide(x,a[j],r),slide(y,b[j],s)) for x,y in zip(a[j+1:],b[j+1:])]
    chart=bijection(left+list(zip(a[i+1:j],b[i+1:j]))+right)
    assert chart is not None
    bans=[(u,v),(a[j],b[j])]
    # Complete the middle chart, reserving forbidden pairs first.
    for x,y in bans:
        if x not in chart:
            chart[x]=next(k for k in range(N) if k not in chart.values() and (x,k) not in bans)
    assert all(chart[x]!=y for x,y in bans)
    unused=iter(sorted(set(range(N))-set(chart.values())))
    mid=[chart[x] if x in chart else next(unused) for x in range(N)]
    def changed(f,a,u,b,v):
        return [slide(f[slide(k,a,u)],b,v) for k in range(N)]
    initial=changed(mid,a[i],u,b[i],v)
    f=initial
    assert all(f[x]==y for x,y in anchor)
    for k,(x,y) in enumerate(zip(a,b)):
        if k in (i,j):
            assert f[x]!=y
            h,l=(u,v) if k==i else (r,s)
            f=changed(f,x,h,y,l)
        else:assert f[x]==y
    return initial

def fit(anchor,a,b,i,j):
    pre=bijection(anchor+list(zip(a[:i],b[:i])))
    mid=bijection(zip(a[i+1:j],b[i+1:j]))
    end=bijection(zip(a[j+1:],b[j+1:]))
    if any(f is None for f in (pre,mid,end)):return False
    if rank(pre,mid)>2 or rank(mid,end)>2 or rank(pre,end)>4:return False
    S=z3.Solver();S.set(timeout=5000)
    u,v,r,s=z3.Ints('u v r s')
    for var,eye in zip((u,v,r,s),(a[i],b[i],a[j],b[j])):
        S.add(var>=0,var<N,var!=eye)
    F=z3.Function('F',z3.IntSort(),z3.IntSort())
    G=z3.Function('G',z3.IntSort(),z3.IntSort())
    def move(x,p,w):return w if x==p else z3.If(w==x,p,x)
    def edge(x,y):S.add(F(x)==y,G(y)==x)
    for x,y in pre.items():edge(move(x,a[i],u),move(y,b[i],v))
    for x,y in mid.items():edge(x,y)
    for x,y in end.items():edge(move(x,a[j],r),move(y,b[j],s))
    S.add(F(u)!=v,F(a[j])!=b[j])
    status=S.check()
    if status==z3.unknown:return None
    if status==z3.unsat:return False
    model=S.model();partners=[model[w].as_long() for w in (u,v,r,s)]
    return dict(partners=partners,initial=verify(anchor,a,b,i,j,partners))

def scan(anchor,a,b):
    successes=[];unknown=[]
    for i,j in itertools.combinations(range(len(a)),2):
        result=fit(anchor,a,b,i,j)
        if result is None:unknown.append([i,j])
        elif result:successes.append(dict(pivots=[i,j],**result))
    return dict(successes=successes,unknown=unknown)

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'forward_eye_prediction.json'
    obj=json.loads(source.read_bytes());rows=obj['full'];pr=json.loads(prior.read_bytes())
    episode=next(e for e in pr['target'] if (e['j'],e['t'])==(7,98))
    length=episode['length'];anchor=list(zip(rows['E4'][95-length:95],rows['W4'][98-length:98]))
    a,b=rows['E4'][95:111],rows['W4'][98:114]
    rng=random.Random(1874);x=rng.sample(range(N),N);y=rng.sample(range(N),N)
    key=hashlib.sha256(bytes(x+y)).hexdigest();pa=[];pb=[]
    for t in range(length+16):
        h=rng.randrange(35);k=(h+3)%35 if t-length in (3,10) else h
        for deck,head,out in ((x,h,pa),(y,k,pb)):
            out.append(deck[head]);p=(head+33)%N
            deck[head],deck[p]=deck[p],deck[head];deck[:]=deck[-8:]+deck[:-8]
    gate=fit(list(zip(pa[:length],pb[:length])),pa[length:],pb[length:],3,10)
    assert gate
    return dict(target=scan(anchor,a,b),controls=[scan(anchor,a[:1]+a[1+d:]+a[1:1+d],b) for d in (1,7)],
                plant=gate,seed=1874,plantkey=key,z3=z3.get_version_string(),budget_ms_per_pair=5000,
                frame=f'raw E4[95,111) W4[98,114); pivots local to these starts; preceding {length} cells fix partial map',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'frozen_map_fork_rank.py')})

if __name__=='__main__':print(json.dumps(main()))
