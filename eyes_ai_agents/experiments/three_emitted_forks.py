"""Three fork positions, enforcing distinct physical swap edges at each fork."""
import hashlib,itertools,json,random
from pathlib import Path
import z3
from two_emitted_forks import HERE,N,slide,bijection,rank

def fit(anchor,a,b,pivots):
    cuts=[-1,*pivots,len(a)]
    segments=[bijection((anchor if j==0 else [])+list(zip(a[l+1:r],b[l+1:r]))) for j,(l,r) in enumerate(zip(cuts,cuts[1:]))]
    if any(v is None for v in segments):return False
    if any(rank(segments[i],segments[j])>2*(j-i) for i,j in itertools.combinations(range(len(segments)),2)):return False
    S=z3.Solver();S.set(timeout=3000);pars=[z3.Ints(f'u{i} v{i}') for i in range(len(pivots))]
    F=z3.Function('F',z3.IntSort(),z3.IntSort());G=z3.Function('G',z3.IntSort(),z3.IntSort())
    def move(x,p,w):return z3.If(x==p,w,z3.If(x==w,p,x))
    def coord(x,j,side):
        for i in ([0] if j==0 else reversed(range(1,j))):
            x=move(x,(a,b)[side][pivots[i]],pars[i][side])
        return x
    for j,f in enumerate(segments):
        for x,y in f.items():
            l,r=coord(x,j,0),coord(y,j,1)
            S.add(F(l)==r,G(r)==l)
    # Model F as a full permutation for all arguments used in negative tests.
    for j,(p,(u,v)) in enumerate(zip(pivots,pars)):
        x,y=a[p],b[p];S.add(u>=0,u<N,v>=0,v<N,u!=x,v!=y)
        l,r=coord(x,j,0),coord(y,j,1);lu,rv=coord(u,j,0),coord(v,j,1)
        for t in (l,lu):S.add(F(t)>=0,F(t)<N,G(F(t))==t)
        S.add(F(l)!=r,z3.Or(F(l)!=rv,F(lu)!=r))
    status=S.check()
    if status==z3.unknown:return None
    if status==z3.unsat:return False
    m=S.model()
    partners=[tuple(m[v].as_long() for v in part) for part in pars]
    chart={}
    for i in range(N):
        value=m.eval(F(i),model_completion=True).as_long()
        if 0<=value<N and m.eval(G(value),model_completion=True).as_long()==i:chart[i]=value
    spare=iter(sorted(set(range(N))-set(chart.values())))
    mid=[chart[x] if x in chart else next(spare) for x in range(N)]
    def update(f,j):
        p=pivots[j];u,v=partners[j]
        return [slide(f[slide(k,a[p],u)],b[p],v) for k in range(N)]
    initial=update(mid,0);f=initial
    assert all(f[x]==y for x,y in anchor)
    for k,(x,y) in enumerate(zip(a,b)):
        if k not in pivots:assert f[x]==y
        else:
            j=pivots.index(k);u,v=partners[j]
            assert f[x]!=y and (f[x]!=v or f[u]!=y)
            f=update(f,j)
    return dict(pivots=pivots,partners=partners,initial=initial)

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'forward_eye_prediction.json'
    rows=json.loads(source.read_bytes())['full'];pr=json.loads(prior.read_bytes())
    length=next(e['length'] for e in pr['target'] if (e['j'],e['t'])==(7,98))
    anchor=list(zip(rows['E4'][95-length:95],rows['W4'][98-length:98]))
    a,b=rows['E4'][95:111],rows['W4'][98:114]
    output=[]
    for d in (0,1,7):
        row=a if d==0 else a[:1]+a[1+d:]+a[1:1+d]
        results=[];unknown=[]
        for pivots in itertools.combinations(range(16),3):
            result=fit(anchor,row,b,pivots)
            if result is None:unknown.append(pivots)
            elif result:results.append(result)
        # Known four point errors in the unshifted direct map: try the same
        # mask first in every case, then at most 64 lexicographic alternatives.
        masks=[(7,8,13,14),*itertools.islice(itertools.combinations(range(16),4),64)]
        four=None;attempts=0
        for pivots in masks:
            attempts+=1
            four=fit(anchor,row,b,pivots)
            if four:break
        output.append(dict(rotation=d,successes=results,unknown=unknown,four_witness=four,four_attempts=attempts))
    rng=random.Random(1874);x=rng.sample(range(N),N);y=rng.sample(range(N),N)
    plantkey=hashlib.sha256(bytes(x+y)).hexdigest();pa=[];pb=[];ps=(2,7,10)
    for t in range(length+16):
        h=rng.randrange(35);k=(h+3)%35 if t-length in ps else h
        for deck,head,out in ((x,h,pa),(y,k,pb)):
            out.append(deck[head]);p=(head+33)%N
            deck[head],deck[p]=deck[p],deck[head];deck[:]=deck[-8:]+deck[:-8]
    gate=fit(list(zip(pa[:length],pb[:length])),pa[length:],pb[length:],ps)
    assert gate
    return dict(plant=gate,plantkey=plantkey,results=output,budget_ms_per_case=3000,frame='same raw starts 95,98 as two_emitted_forks; pivots local',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'two_emitted_forks.py')})

if __name__=='__main__':print(json.dumps(main()))

